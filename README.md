# 대한민국 관광사업체 통계 대시보드

이 저장소의 `index.html`이 GitHub Pages 웹사이트의 시작 페이지입니다.

## 대시보드 접속
https://hsc-class02.github.io/sightseeing_-/ 

## 저장소 구성
- `index.html`: 전국 관광사업체 수·종사자 수·매출액 시각화
- `data/tourism_dashboard.json`: 대시보드에서 읽는 JSON 자료
- `data/tourism_stats.csv`: 내려받아 분석할 수 있는 CSV 자료
- `scripts/fetch_kosis.py`: KOSIS API 수집 프로그램
- `.github/workflows/pages.yml`: GitHub Pages 배포
- `.github/workflows/kosis-update.yml`: KOSIS 정기 수집
- `.github/workflows/find-kosis-table.yml`: KOSIS 통계표 검색

## GitHub Pages
저장소 Settings → Pages → Build and deployment에서 Source를 **GitHub Actions**로 설정합니다. `.github/workflows/pages.yml`이 main 브랜치 변경을 감지해 사이트를 배포합니다.

## KOSIS 설정
Settings → Secrets and variables → Actions에 다음 값을 설정합니다.
- Secret: `KOSIS_API_KEY`
- Variables: `KOSIS_ORG_ID`, `KOSIS_TBL_ID`, `KOSIS_OBJ_L1`, `KOSIS_ITM_ID`, `KOSIS_START_YEAR`, `KOSIS_END_YEAR`, `KOSIS_PRD_SE`, `KOSIS_UNIT`

인증키는 공개 코드에 저장하지 않습니다. 통계표 ID와 분류·항목 코드는 KOSIS에서 실제 표를 확인한 후 설정해야 정확한 전국 통계가 수집됩니다.
