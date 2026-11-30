#!/usr/bin/env python3
"""KOSIS OpenAPI nationwide tourism-business statistics collector."""
import csv, json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"
ENDPOINT="https://kosis.kr/openapi/Param/statisticsParameterData.do"

def stop(msg):
    print("::error::"+msg)
    raise SystemExit(1)

def get_json(params):
    url=ENDPOINT+"?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"tourism-statistics-dashboard/1.0"})
    try:
        with urllib.request.urlopen(req,timeout=60) as r:
            raw=r.read().decode("utf-8-sig")
    except Exception as e:
        stop("KOSIS API 연결 실패: "+str(e))
    try: data=json.loads(raw)
    except Exception: stop("KOSIS가 JSON이 아닌 응답을 반환했습니다. 인증키와 요청변수를 확인하세요: "+raw[:500])
    if isinstance(data,dict):
        stop("KOSIS API 오류 응답: "+json.dumps(data,ensure_ascii=False)[:1000])
    if not isinstance(data,list):
        stop("예상하지 못한 KOSIS 응답 형식입니다.")
    if data and isinstance(data[0],dict) and any(k in data[0] for k in ("err","ERR","error")):
        stop("KOSIS API 오류: "+str(data[0])[:1000])
    return data

def num(v):
    s=str(v or "").strip().replace(",","")
    if not s or s in {"-","…",".."}: return None
    try: return float(s)
    except ValueError: return None

def classify(row):
    # KOSIS item labels differ between tables; only map clearly matching labels.
    label=" ".join(str(row.get(k,"")) for k in ("ITM_NM","ITM_NM_ENG","ITM_NM2"))
    s=re.sub(r"\s+","",label).lower()
    if any(x in s for x in ("사업체수","업체수")): return "businesses"
    if any(x in s for x in ("종사자수","종사자수(명)","고용인원")): return "employees"
    if any(x in s for x in ("매출액","매출금액","매출")): return "revenue"
    return None

def main():
    key=os.getenv("KOSIS_API_KEY","").strip()
    org=os.getenv("KOSIS_ORG_ID","").strip()
    tbl=os.getenv("KOSIS_TBL_ID","").strip()
    if not key: stop("KOSIS_API_KEY secret이 없습니다. 저장소 Settings > Secrets and variables > Actions에서 등록하세요.")
    if not org or not tbl: stop("KOSIS_ORG_ID와 KOSIS_TBL_ID Variables가 필요합니다. KOSIS 통계자료 URL 생성 화면에서 확인하세요.")
    start=os.getenv("KOSIS_START_YEAR","2019").strip()
    end=os.getenv("KOSIS_END_YEAR","").strip() or str(datetime.now().year)
    params={"method":"getList","apiKey":key,"format":"json","jsonVD":"Y",
            "orgId":org,"tblId":tbl,"objL1":os.getenv("KOSIS_OBJ_L1","ALL"),
            "itmId":os.getenv("KOSIS_ITM_ID","ALL"),"prdSe":os.getenv("KOSIS_PRD_SE","Y"),
            "startPrdDe":start,"endPrdDe":end}
    # Optional dimensions objL2...objL8 can be supplied without changing the script.
    for i in range(2,9):
        value=os.getenv(f"KOSIS_OBJ_L{i}","").strip()
        if value: params[f"objL{i}"]=value
    rows=get_json(params)
    if not rows: stop("조회 결과가 없습니다. 표 ID, 분류/항목 코드, 연도 범위를 확인하세요.")
    DATA.mkdir(exist_ok=True)
    (DATA/"kosis_raw.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    grouped={}
    found=set()
    region_terms=("서울","부산","대구","인천","광주","대전","울산","세종","경기","강원","충북","충남","전북","전남","경북","경남","제주")
    for row in rows:
        period=str(row.get("PRD_DE",""))
        m=re.search(r"(?:19|20)\d{2}",period)
        if not m: continue
        year=int(m.group())
        metric=classify(row)
        if not metric: continue
        found.add(metric)
        names=[str(row.get(f"C{i}_NM","")).strip() for i in range(1,9)]
        names=[x for x in names if x and x not in {"전체","계","전국"}]
        all_names=" ".join(names)
        # Keep only nationwide totals or industry categories, excluding regional breakdowns.
        if any(region in all_names for region in region_terms): continue
        category=names[-1] if names else "전국 전체"
        value=num(row.get("DT"))
        if value is None: continue
        k=(year,category)
        grouped.setdefault(k,{"year":year,"category":category})
        grouped[k][metric]=value
    if not grouped:
        stop("수집 데이터에서 사업체 수·종사자 수·매출액 항목을 식별하지 못했습니다. KOSIS 통계표 항목명과 분류구조를 확인하세요. 원본은 data/kosis_raw.json에 저장했습니다.")
    normalized=sorted(grouped.values(),key=lambda x:(x["year"],x["category"]))
    for r in normalized:
        for keyname in ("businesses","employees","revenue"): r.setdefault(keyname,None)
    # Do not publish incomplete totals as if they were complete.
    dashboard={"source":"KOSIS 국가통계포털 OpenAPI","source_url":"https://kosis.kr/",
       "org_id":org,"table_id":tbl,"updated_at":datetime.now(timezone.utc).isoformat(),
       "latest_year":max(r["year"] for r in normalized),"unit":os.getenv("KOSIS_UNIT","원 통계표 단위 확인 필요"),
       "metrics_detected":sorted(found),"raw_row_count":len(rows),"rows":normalized}
    (DATA/"tourism_dashboard.json").write_text(json.dumps(dashboard,ensure_ascii=False,indent=2),encoding="utf-8")
    with (DATA/"tourism_stats.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["year","category","businesses","employees","revenue"])
        w.writeheader(); w.writerows(normalized)
    print(f"KOSIS rows={len(rows)}, normalized={len(normalized)}, years={dashboard['latest_year']}, metrics={sorted(found)}")

if __name__=="__main__": main()
