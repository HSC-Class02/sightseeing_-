# 대한민국 관광사업체 통계 대시보드

관광진흥법 기준 관광사업체 수·종사자 수·매출액(2019~2024)을 정리한 정적 대시보드입니다.

## 구성
- `index.html`: GitHub Pages용 대시보드(Chart.js 그래프, 연도 선택, 업종별 표)
- `data/tourism_stats.csv`: 연도·업종별 원자료
- `scripts/analyze.py`: CSV 검증 및 연도별 증감률 분석
- `.github/workflows/pages.yml`: GitHub Pages 자동 배포

## 통계 요약(2024년)
- 관광사업체: 43,928개
- 종사자: 219,133명
- 매출액: 276,011억 원(약 27.60조 원)
- 2023년 대비 사업체 수 +13.5%, 매출액 +13.2%

## 실행
브라우저에서 `index.html`을 열거나 GitHub Pages를 활성화하세요. 대시보드의 Chart.js는 CDN을 사용하므로 인터넷 연결이 필요합니다.

## 통계 출처
1. e-나라지표, 관광사업체 업종별 주요지표(문화체육관광부·한국문화관광연구원, 관광산업조사): https://www.index.go.kr/unity/potal/eNara/sub/showStblGams3.do?freq=Y&idx_cd=1651&period=N&stts_cd=165101
2. e-나라지표 지표해석 및 조사대상·정의: https://www.index.go.kr/unity/potal/main/EachDtlPageDetail.do?idx_cd=1651
3. 관광지식정보시스템 조사결과: https://know.tour.go.kr/stat/bResearchExpSummaryDis19Re.do

## 유의사항
- 2019년과 2020년 이후는 조사체계가 개편되어 단순 비교에 주의해야 합니다.
- 2024년 원 통계표의 세부 업종 명칭 ‘테마파크업’을 대시보드에서는 ‘유원시설업(테마파크업)’으로 병기했습니다.
- 전체 매출액은 공식 표의 합계값을 사용했습니다. 세부 업종의 반올림 합계와 소액 차이가 발생할 수 있습니다.
- 본 저장소 데이터는 공개된 공식 통계표를 정리한 정적 자료이며, 자동 원천 API 연동은 포함하지 않습니다. 새 통계 발표 시 CSV 갱신이 필요합니다.
