#!/usr/bin/env python3
"""Validate and summarize official tourism-business statistics."""
import csv
from collections import defaultdict
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "data" / "tourism_stats.csv"
data = defaultdict(dict)
with PATH.open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        year = int(row["year"])
        data[year][row["category"]] = row

years = sorted(data)
print("연도별 관광사업체 주요 통계")
for year in years:
    total = data[year]["전체 합계"]
    businesses = int(total["businesses"])
    employees = int(total["employees"])
    revenue = int(total["revenue_100m_krw"])
    print(f"{year}: 사업체 {businesses:,}개 | 종사자 {employees:,}명 | 매출 {revenue:,}억 원")
    if year - 1 in data:
        prev = data[year - 1]["전체 합계"]
        for label, key in [("사업체 수", "businesses"), ("매출액", "revenue_100m_krw")]:
            rate = (int(total[key]) / int(prev[key]) - 1) * 100
            print(f"  {label} 증감률: {rate:+.1f}%")

# Check that category totals reconcile with the published total (sales may differ by rounding).
for year in years:
    categories = [r for k, r in data[year].items() if k != "전체 합계"]
    total = data[year]["전체 합계"]
    for key in ("businesses", "employees"):
        summed = sum(int(r[key]) for r in categories)
        assert summed == int(total[key]), (year, key, summed, total[key])
print("검증 완료: 사업체 수·종사자 수 업종 합계 일치")
