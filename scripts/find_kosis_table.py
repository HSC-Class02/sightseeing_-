#!/usr/bin/env python3
"""Search several KOSIS keywords and save nationwide tourism table candidates."""
import json, os, urllib.parse, urllib.request
from pathlib import Path

KEY=os.getenv("KOSIS_API_KEY","").strip()
if not KEY:
    raise SystemExit("KOSIS_API_KEY secret is missing.")
TERMS=["관광사업체","관광사업체조사","관광산업조사","관광사업체 업종별 주요지표"]
BASE="https://kosis.kr/openapi/statisticsSearch.do"
fields=("ORG_ID","ORG_NM","TBL_ID","TBL_NM","STAT_ID","STAT_NM","VW_CD","STRT_PRD_DE","END_PRD_DE","PRD_SE","LINK_URL","TBL_VIEW_URL")
all_rows={}
for term in TERMS:
    params={"method":"getList","apiKey":KEY,"format":"json","jsonVD":"Y","searchNm":term,"startCount":"1","resultCount":"100","sort":"RANK"}
    url=BASE+"?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"tourism-dashboard/1.0"})
    with urllib.request.urlopen(req,timeout=60) as response:
        raw=response.read().decode("utf-8-sig")
    try: data=json.loads(raw)
    except Exception: raise SystemExit("KOSIS returned non-JSON for "+term+": "+raw[:500])
    if isinstance(data,dict):
        # KOSIS err=30 means this keyword has no matches; try the next keyword.
        if str(data.get("err",""))=="30":
            print("No KOSIS matches for keyword: "+term)
            continue
        raise SystemExit("KOSIS search error for "+term+": "+json.dumps(data,ensure_ascii=False)[:1000])
    if not isinstance(data,list):
        raise SystemExit("Unexpected KOSIS response for "+term)
    for row in data:
        if not isinstance(row,dict): continue
        key=(str(row.get("ORG_ID","")),str(row.get("TBL_ID","")))
        item={k:row.get(k) for k in fields if row.get(k) is not None}
        item["matched_keywords"]=sorted(set(item.get("matched_keywords",[])+[term]))
        all_rows[key]=item
candidates=sorted(all_rows.values(),key=lambda x:(x.get("ORG_NM",""),x.get("TBL_NM","")))
if not candidates:
    raise SystemExit("No candidate tables returned for any keyword. Identify the exact table ID using KOSIS integrated search or table URL generator.")
out=Path("data/kosis_table_candidates.json")
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps({"search_terms":TERMS,"candidate_count":len(candidates),"candidates":candidates},ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Saved {len(candidates)} unique KOSIS candidate tables to {out}")
for item in candidates[:30]:
    print(item.get("ORG_ID"),item.get("TBL_ID"),item.get("TBL_NM"),item.get("STRT_PRD_DE"),item.get("END_PRD_DE"))
