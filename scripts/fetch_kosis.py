#!/usr/bin/env python3
"""Fetch nationwide tourism-business statistics from KOSIS OpenAPI.

Required GitHub Actions variables:
  KOSIS_ORG_ID, KOSIS_TBL_ID
Required secret:
  KOSIS_API_KEY

Optional variables:
  KOSIS_START_YEAR (default 2019)
  KOSIS_NATION_FILTER (default 전국)
"""
import csv, json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
API = "https://kosis.kr/openapi/Param/statisticsParameterData.do"

def fail(message):
    print(f"::error::{message}")
    raise SystemExit(1)

def api_get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "tourism-stats-dashboard/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            body = response.read().decode("utf-8-sig")
    except Exception as exc:
        fail(f"KOSIS API 요청 실패: {exc}")
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        fail("KOSIS 응답이 JSON이 아닙니다. 인증키와 API 요청 조건을 확인하세요.")
    if isinstance(payload, dict) and any(k in payload for k in ("err", "ERR", "error")):
        fail(f"KOSIS 오류 응답: {payload}")
    if isinstance(payload, dict):
        # KOSIS may return an error object instead of a row list.
        if payload.get("RESULT") or payload.get("result"):
            fail(f"KOSIS 오류: {payload.get('RESULT') or payload.get('result')}")
    if not isinstance(payload, list):
        fail(f"예상하지 못한 KOSIS 응답 형식: {str(payload)[:500]}")
    if payload and isinstance(payload[0], dict) and ("err" in payload[0] or "ERR" in payload[0]):
        fail(f"KOSIS 오류 응답: {payload[0]}")
    return payload

def metric_for(name):
    s = re.sub(r"\s+", "", str(name)).lower()
    if any(x in s for x in ("사업체수", "사업체수(개)", "업체수")):
        return "businesses"
    if any(x in s for x in ("종사자수", "종사자수(명)", "고용인원")):
        return "employees"
    if any(x in s for x in ("매출액", "매출금액", "수입액", "총수입")):
        return "revenue"
    return None

def numeric(value):
    s = str(value or "").replace(",", "").strip()
    if not s or s in ("-", "…", "..", "N/A", "nan"):
        return None
    try:
        return float(s)
    except ValueError:
        return None

def main():
    key = os.getenv("KOSIS_API_KEY", "").strip()
    org = os.getenv("KOSIS_ORG_ID", "").strip()
    table = os.getenv("KOSIS_TBL_ID", "").strip()
    if not key:
        fail("GitHub Secret KOSIS_API_KEY가 설정되지 않았습니다.")
    if not org or not table:
        fail("GitHub Actions Variables KOSIS_ORG_ID와 KOSIS_TBL_ID를 설정해야 합니다. KOSIS 통합검색에서 '관광사업체 업종별 주요지표' 통계표를 확인하세요.")
    start = os.getenv("KOSIS_START_YEAR", "2019").strip()
    end = str(datetime.now().year)
    params = {
        "method": "getList", "apiKey": key, "format": "json", "jsonVD": "Y",
        "orgId": org, "tblId": table, "objL1": "ALL", "itmId": "ALL",
        "prdSe": "Y", "startPrdDe": start, "endPrdDe": end,
    }
    rows = api_get(params)
    if not rows:
        fail("KOSIS가 조회 결과를 반환하지 않았습니다. 통계표 ID·분류·항목·연도를 확인하세요.")
    raw_path = DATA / "kosis_raw.json"
    raw_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    nation = os.getenv("KOSIS_NATION_FILTER", "전국").strip()
    grouped = {}
    detected = set()
    for r in rows:
        year_raw = str(r.get("PRD_DE", "")).strip()
        year_match = re.search(r"(19|20)\d{2}", year_raw)
        if not year_match:
            continue
        year = int(year_match.group(0))
        item = str(r.get("ITM_NM", r.get("ITM_NM_ENG", "")))
        metric = metric_for(item)
        if not metric:
            # Some tables put the measure name in the unit or item code label.
            metric = metric_for(r.get("ITM_NM", "")) or metric_for(r.get("ITM_NM_ENG", ""))
        if not metric:
            continue
        detected.add(metric)
        names = [str(r.get(f"C{i}_NM", "")).strip() for i in range(1, 9)]
        names = [n for n in names if n and n not in ("전체", "계", "전국")]
        # Nationwide scope: discard explicitly non-national region rows.
        all_names = " ".join(str(r.get(f"C{i}_NM", "")).strip() for i in range(1, 9))
        if nation and any(x in all_names for x in ("서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종", "경기", "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주")):
            continue
        category = names[-1] if names else "전국 전체"
        value = numeric(r.get("DT"))
        if value is None:
            continue
        k = (year, category)
        grouped.setdefault(k, {"year": year, "category": category})
        grouped[k][metric] = value
    if not detected or not grouped:
        sample = rows[:3]
        fail("조회는 성공했지만 사업체 수·종사자 수·매출액 항목을 자동 식별하지 못했습니다. 통계표의 항목명/분류 구조 확인이 필요합니다. 원본 응답은 data/kosis_raw.json에 저장됩니다. 예시: " + json.dumps(sample, ensure_ascii=False)[:1200])
    normalized = sorted(grouped.values(), key=lambda x: (x["year"], x["category"]))
    # Do not invent missing measures; preserve nulls for unprovided indicators.
    for r in normalized:
        for m in ("businesses", "employees", "revenue"):
            r.setdefault(m, None)
    latest_year = max(x["year"] for x in normalized)
    dashboard = {
        "source": "KOSIS 국가통계포털 OpenAPI",
        "source_url": "https://kosis.kr/",
        "org_id": org, "table_id": table,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "latest_year": latest_year,
        "unit_note": "원 통계표의 단위와 항목 정의를 확인하세요. 값은 KOSIS 응답의 원 단위를 유지합니다.",
        "metrics_detected": sorted(detected),
        "rows": normalized,
        "raw_row_count": len(rows)
    }
    (DATA / "tourism_dashboard.json").write_text(json.dumps(dashboard, ensure_ascii=False, indent=2), encoding="utf-8")
    # Export normalized CSV for Excel and further analysis.
    with (DATA / "tourism_stats.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["year", "category", "businesses", "employees", "revenue"])
        w.writeheader()
        w.writerows(normalized)
    print(f"Fetched {len(rows)} KOSIS cells; normalized {len(normalized)} year/category rows. Latest year: {latest_year}")
    print("Detected measures: " + ", ".join(sorted(detected)))

if __name__ == "__main__":
    main()
