# 대한민국 관광사업체 통계 대시보드 — KOSIS 자동 수집

전국 기준 관광사업체 수·종사자 수·매출액을 KOSIS OpenAPI로 수집해 GitHub Pages 대시보드에 표시합니다.

## 1. KOSIS 인증키 등록
1. [KOSIS 공유서비스](https://kosis.kr/openapi/)에 로그인하여 OpenAPI 인증키를 신청합니다.
2. 저장소 Settings → Secrets and variables → Actions → **Secrets** → New repository secret
   - Name: `KOSIS_API_KEY`
   - Secret: 발급받은 키 (코드나 CSV에 직접 넣지 마세요)

## 2. 통계표 ID 설정
KOSIS 개발가이드의 통계자료 URL 생성 화면에서 전국 관광사업체 수, 종사자 수, 매출액을 포함하는 연간 통계표를 선택합니다. 통계표의 기관 ID(`ORG_ID`), 통계표 ID(`TBL_ID`), 분류코드(`objL1` 등), 항목코드(`itmId`)를 확인해야 합니다.

Settings → Secrets and variables → Actions → **Variables**에 등록:
- `KOSIS_ORG_ID`: 기관 ID
- `KOSIS_TBL_ID`: 통계표 ID
- `KOSIS_OBJ_L1`: 전국 분류코드 (기본값 ALL; 통계표에 맞게 지정)
- `KOSIS_ITM_ID`: 항목 코드 (기본값 ALL; 통계표에 맞게 지정)
- `KOSIS_START_YEAR`: 시작연도 (기본 2019)
- `KOSIS_END_YEAR`: 종료연도 (비우면 올해)
- `KOSIS_PRD_SE`: 주기 (연간 Y)
- `KOSIS_UNIT`: 매출액 표시 단위 설명 (예: 억 원; 실제 표 단위 확인 후 입력)

**중요:** 통계표 ID/분류/항목 코드는 표마다 다릅니다. 임의의 코드를 사용하면 다른 통계가 나오거나 조회가 실패합니다. 인증키만으로 자동으로 올바른 표를 확정할 수 없으므로 KOSIS URL 생성 화면에서 확인한 코드를 Variables에 입력해야 합니다.

## 3. 통계표 후보 자동 검색\n- 먼저 Settings에서 KOSIS_API_KEY를 등록합니다.\n- Actions → `Find KOSIS Tourism Statistics Table` → Run workflow를 실행합니다.\n- 검색 결과는 `data/kosis_table_candidates.json`에 저장됩니다. 표 제목, 기관 ID, 통계표 ID, 수록기간을 확인한 뒤 Variables에 ORG_ID/TBL_ID를 입력합니다.\n- 후보 검색은 자동으로 비슷한 표를 찾아줄 뿐, 전국 사업체 수·종사자 수·매출액을 모두 포함하는지 사람이 표 설명과 항목/분류를 확인해야 합니다.\n\n## 4. 자동 수집
- 매주 월요일 오전 6시 23분(한국시간)에 실행됩니다.
- Actions → `KOSIS Tourism Statistics Auto Update` → Run workflow로 수동 실행할 수 있습니다.
- 성공 시 `data/kosis_raw.json`, `data/tourism_dashboard.json`, `data/tourism_stats.csv`를 갱신하고 커밋합니다.
- API 오류나 항목 식별 실패 시 workflow가 실패하며 기존 데이터는 유지됩니다.

## 5. 대시보드 공개
Settings → Pages → Build and deployment → Source: **GitHub Actions**. 배포 workflow가 완료되면 Pages URL에서 확인합니다.

## 공식 문서
- [KOSIS OpenAPI 안내/인증키 신청](https://kosis.kr/openapi/)
- [통계자료 API 개발가이드](https://sso.kosis.kr/openapi/devGuide/devGuide_0201List.do)
- [KOSIS OpenAPI 이용 안내](https://sso.kosis.kr/serviceInfo/openAPIGuide.do)

## 데이터 품질
KOSIS 응답의 단위와 항목 정의를 통계표 설명에서 확인해야 합니다. 매출액 단위가 원/천원/백만원/억원 중 무엇인지 확인하기 전에는 다른 단위로 변환하지 않습니다. 전국 합계와 업종별 값이 함께 반환되면 중복 합산하지 않도록 전국 합계 행을 별도 취급해야 합니다.
