#!/usr/bin/env python3
"""Search KOSIS metadata for the tourism-business statistics table."""
import json, os, urllib.parse, urllib.request
from pathlib import Path

KEY=os.getenv("KOSIS_API_KEY","").strip()
if not KEY:
    raise SystemExit("KOSIS_API_KEY secret is missing.")
params={"method":"getList","apiKey":KEY,"format":"json","jsonVD":"Y",
        "searchNm":os.getenv("KOSIS_SEARCH_TERM","관광사업체 업종별 주요지표"),
        "startCount":"1","resultCount":"50","sort":"RANK"}
url="https://kosis.kr/openapi/statisticsSearch.do?"+urllib.parse.urlencode(params)
req=urllib.request.Request(url,headers={"User-Agent":"tourism-dashboard/1.0"})
with urllib.request.urlopen(req,timeout=60) as r:
    raw=r.read().decode("utf-8-sig")
try: data=json.loads(raw)
except Exception: raise SystemExit("KOSIS search returned non-JSON: "+raw[:500])
if isinstance(data,dict):
    raise SystemExit("KOSIS search error: "+json.dumps(data,ensure_ascii=False)[:1000])
if not isinstance(data,list):
    raise SystemExit("Unexpected KOSIS search response.")
# Keep useful metadata only; never write the API key to repository files.
fields=("ORG_ID","ORG_NM","TBL_ID","TBL_NM","STAT_ID","STAT_NM","STAT_PD","END_PD","UNIT","FULL_PATH")
candidates=[{k:row.get(k) for k in fields if k in row} for row in data if isinstance(row,dict)]
out=Path("data/kosis_table_candidates.json")
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps({"search_term":params["searchNm"],"candidate_count":len(candidates),"candidates":candidates},ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Saved {len(candidates)} KOSIS candidate tables to {out}")
for c in candidates[:15]:
    print(c.get("ORG_ID"),c.get("TBL_ID"),c.get("TBL_NM"),c.get("STAT_PD"),c.get("END_PD"))
