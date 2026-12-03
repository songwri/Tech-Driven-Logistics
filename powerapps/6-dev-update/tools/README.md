# 가져오기용 솔루션 zip 만들기

개발자 솔루션 zip(예: `TDL_VISITOR_1_0_0_1.zip`)과 이 저장소의 화면 소스(`../Src`)로, 개발자 솔루션과 **같은 폴더 · 파일 · 순서**의 가져오기용 zip 을 만듭니다.
회사 값(사이트 주소 · 목록 ID · Forms 링크)은 이 폴더에 없고, 실행할 때 개발자 zip 에서 읽어 채웁니다. **결과 zip 은 공개 저장소에 올리지 마세요.**

```bash
W=/작업/폴더                                   # 저장소 밖
mkdir -p $W/msapp && cd $W
python3 -c "import zipfile,io,os; z=zipfile.ZipFile('TDL_VISITOR_1_0_0_1.zip'); m=zipfile.ZipFile(io.BytesIO(z.read('CanvasApps/crebc_tdl_0bea4_DocumentUri.msapp')));
[ (os.makedirs(os.path.dirname('msapp/'+n.replace(chr(92),'/')) or '.', exist_ok=True), open('msapp/'+n.replace(chr(92),'/'),'wb').write(m.read(n))) for n in m.namelist() ]"

cd <저장소>/powerapps
python3 6-dev-update/tools/msapp_build.py   $W/msapp 6-dev-update/Src $W/msapp_new          # 점검 문제 0건이어야 함
python3 6-dev-update/tools/solution_pack.py $W/TDL_VISITOR_1_0_0_1.zip $W/msapp_new 4-power-automate/mail-templates.md $W/TDL_VISITOR_1_0_0_2.zip
```

| 파일 | 하는 일 |
| --- | --- |
| `msapp_build.py` | `Src/*.pa.yaml` → Studio 가 읽는 `Controls/*.json`. 있는 컨트롤은 바뀐 속성만, 새 컨트롤은 같은 종류의 개발자 컨트롤을 본떠 만듦. 컨테이너 · 타이머는 풀어 냄. 이름 중복 · 괄호 · 없는 컨트롤 참조 점검 |
| `solution_pack.py` | 앱 파일 교체, 흐름 4개 수정(접수 M 제외 · 완료 메일 · 동의 안 한 응답 저장 안 함 · 3개월 삭제 · 방명록 1년 삭제), 새 흐름 2개 추가(`TDLSetup` · `TDLImportHistory`, 솔루션 XML 에 등록), 버전 +1, 원본 순서로 묶기 |
| `history_convert.py` | 웹 시트를 엑셀로 내려받은 파일 → `tdl_history.json` (흐름 TDLImportHistory 가 읽음). 방문자 명단 등 개인정보 열은 옮기지 않음. `python3 history_convert.py 내려받은.xlsx tdl_history.json` |

필요: Python 3, PyYAML · openpyxl (`pip install pyyaml openpyxl`)

## 자동 점검 (GitHub)

`Src/` · `tools/` 를 고쳐 올리면 GitHub 가 `check_src.py` 로 자동 점검합니다 (`.github/workflows/powerapps-check.yml`).
이름 중복 · 수식 괄호 · 없는 컨트롤 참조 · 없는 화면 이동 · 쓸 수 없는 컨트롤 종류를 잡습니다. 빨간 X 가 뜨면 zip 을 만들기 전에 고칩니다.

## 개발자 v3 (TDL_VISITOR 3.x) 에 결정 사항 얹기 — `v3_patch.py`

개발자가 자체 생성기로 만든 v3 솔루션은 Studio 가 화면 YAML(`Src/*.pa.yaml`)을 원본으로 읽습니다(`packed.json` 의 `LoadFromYaml`).
그래서 YAML 과 흐름만 고치고 나머지 파일은 그대로 두어 **파일 이름 · 개수 · 순서가 같은** zip 을 만듭니다.

```bash
python3 6-dev-update/tools/v3_patch.py <개발자 또는 Studio 내보내기 zip> <출력 zip> <새 버전> <흐름 B 알림 받을 메일> 6-dev-update/Src
```

| 바꾸는 것 | 내용 |
| --- | --- |
| scrBook | 담당자 동의 체크 삭제(보안팀) · 대기 신청도 시간 차지 · 무작위 신청번호 · 사전 정보 칸 이름 |
| App · scrAdmin · scrData | 공휴일 목록 끝 뒤 날짜 닫기 · 실제 방문 인원(ActualHeadcount) · 수기 건 방명록 메일 선택(FeedbackMailOn) · 대기 자리 승인 · 거절 · 수정 · 동기화 |
| 흐름 C | 후기 메일 미래 방문일 막기 · 수기 건 FeedbackMailOn · 외국인 이름 영문 메일 |
| 흐름 A | 참석자에게 가는 안내 메일의 보유기간 문구를 '방문 종료일로부터 3개월 후 파기' 로 (개발자 원본은 1년) |
| 흐름 D | 매일 · 참석자 3개월 |
| 흐름 B | 동의 안 한 응답 저장 안 함 · 알림 메일 받는 사람 |
| scrBook 3단계 화면 | 담당자 이름 기본값에서 괄호 영문명 · /부서 제거, 요약 '신청 담당자' 와 '연락처' 줄 분리, 참석자 Forms 안내를 짧게(이메일을 적으면 무엇이 가고 왜 쓰는지 중심) |
| scrDone 신청 완료 화면 | 문장을 줄이고 핵심 안내 한 가지만 크게(참석자 메일을 적었으면 'N명에게 입력 링크를 보냈습니다', 아니면 '링크를 전달해 주세요'), 3줄 설명을 진행 단계(접수 완료 · 참석자 입력 · 센터 승인)로 |
| scrMy 내 신청 (`v3_design.py`) | 진행 중 / 지난 신청 탭, 날짜 블록 목록, 맨 위에 상태 + 방문 일정(크게), 4단계 진행 표시(접수 · 승인 · 방문 · 완료), '지금 할 일' 카드(참석자 입력 현황 + 링크), 거절 · 취소는 사유 상자 + 다시 신청, 신청 정보 3줄, 신청 취소는 작은 글자 |
| scrStats 통계 | 기간 날짜 칸 넓힘, KPI 5 → 4(비교할 데이터가 있을 때만 증감), 파트너사 표 열 축소(순위 · 파트너사 · 건수 막대 · 방문 인원, 1위만 강조), 관리자에게 필요 없는 설명 문구 삭제 |
| scrAdmin 예약 관리 | 목록: 날짜 블록 + 대기 건 왼쪽 강조 막대, 상세: 상태 → 방문 일정(크게) → 투어 · 업체 → 신청자 → 방문 정보(한 줄) → 참석자 n / m명 제출(표는 필요한 열만) → 메모. 메일 미리보기 문구는 일정 · 제목 줄을 빼고 사유만, 제목 규칙 `[TDL] 상태 · 업체 날짜 시간` |
| 흐름 메일 서식 (`v3_mails.py`) | 접수 · 확정 · 거절 · 취소 · 참석자 안내 · 관리자 알림을 같은 틀(빨간 머리띠 → 상태 칩 → 제목 → 일정 블록 → 행동 버튼 하나 → 푸터)로. 접수 메일은 참석자 이메일을 적었는지에 따라 안내가 달라짐 |
| 흐름 B 정리 | 신청번호를 못 찾은 응답의 알림 받는 사람을 흐름에 적지 않고 관리자 목록(TourAdmins, main)에서 읽음(없으면 zip 을 만들 때 받은 주소). 연결 참조를 다른 흐름과 같은 것으로 통일. 알림 메일 서식 |
| 예약 관리 · 달력 머리 | '일정 막기'는 달력의 일이라 예약 관리에서 뺌, '수기 등록'은 제목 줄 오른쪽, '새로고침'은 작은 글자로, 달력의 새로고침도 오른쪽 끝 작은 글자로 |
| 신청 완료 · 내 신청 취소 | 링크 주소를 숨기고 참석자 이메일을 적었는지에 따라 안내(보냈습니다 / [메일로 전달하기] 버튼), 신청번호는 우측 상단 작게. 신청 취소는 오른쪽 아래 빨간 테두리 버튼 |
| 방문 신청 · 달력 · 예약 관리 | 단계 표시를 오른쪽 끝에 맞춰 연결선과 함께, 달 선택을 ‹ 2026년 12월 › 한 덩어리로, 달력 범례 삭제, 일정 막기 버튼을 위쪽 줄과 오른쪽 패널 아래에 크게, 예약 관리에서 '달력에서 보기' |
| 글자 · 색 · 입체감 | 숫자 · 영문용 글꼴 `FontNum`(Montserrat), 큰 제목 · 숫자 색 `cInk0`, 카드 아래 옅은 그림자(네모 모서리 유지) |
| 전체 화면 공통 | 정보 글자의 가장 연한 회색(대비 2.4 : 1)을 한 단계 진하게 |
| 움직임 · 인포그래픽 (`v3_design.py` 11절) | 화면 전환 Fade, 데이터 읽는 동안 회전 표시, 목록 마우스 올림 밀림(예약 관리 · 내 신청 · 방명록), 바탕과 같던 버튼 올림 · 눌림 색, 마우스 올림 설명(달력 칸 · 일정 막기 · KPI), 달력 칸 예약 수 농도, 통계 이번 달 강조 · 월 평균선 · 상태 비율 띠 · 요일 × 오전/오후 분포, 예약 관리 대기 n일째 · 참석자 제출 막대, 내 신청 D-day · 제출 막대, 방명록 별점 분포 |
| 그림 부품 (`v3_design.py` 12절) | 그림(Image 2.2.3) 부품을 앱에 등록(`templates/image_2.2.3.json`, Microsoft PowerApps-Language-Tooling 공개 시험 앱에서 가져옴), 머리말 'TDL LAB' 글자를 웹 로고 그림(`public/tdl-logo-light.png`)으로, 통계 KPI 추이선 · 신청 완료 체크를 SVG 애니메이션으로 (타이머 없음) |
| 예약 한 화면 (`v3_design.py` 13절) | 스크롤 영역(groupContainer 1.3.0) 부품 등록(`templates/groupContainer_1.3.0.json`, 같은 공개 시험 앱), 예약 관리에 작은 달력 · 그 날 예약을 넣고 목록 항목 높이 122 → 88, 오른쪽은 선택 건 요약(날짜 · 업체 · 일정 · D-day · 참석자 제출 · 같은 날 다른 예약)과 승인 · 거절 · 수정, 참석자 명단 · 메모는 아래 스크롤. 목록에서 고르면 달력도 그 날로, 날짜를 고르면 '그 날만 보기'. 모든 화면 메뉴에서 '달력' 탭을 빼고 '예약 관리' → '예약' |
| 관리자 3개 센터 (`v3_design.py` 14절 · `v3_mails.py` 끝) | Site = center(메가와이즈) · lab(TDL Lab) · mtv(시화MTV) · hq · data, 예전 main 은 메가+Lab 함께. 센터별로 보이는 예약 · 승인 버튼 · 확정 조건(모든 센터 승인), 새 열 ApproveLab(빈 옛 행은 ApproveMain 이 Lab 몫도 뜻함), 시화 관리자 로그인 허용, 흐름 A · B 알림 받는 사람에 center · lab 추가 |
| 직무 수집 제거 (`v3_design.py` 15절 · `v3_mails.py` 끝) | 12/2 웹과 맞춤: 통계 '참석자 직무' 카드 삭제 → 담당(실) · 투어 언어 카드를 반씩 넓힘, `JobOptions` · `colStatJobs` 삭제, 흐름 B 가 Forms 직무 답을 `VisitAttendees.Jobs` 에 넣던 칸 삭제 (옛 값은 목록에 그대로 남음) |
| 방문 신청 2단계 (`v3_design.py` 16절) | ① 일정 선택 ② 정보 입력 → [신청하기]. 확인 단계(요약 · Forms 안내 카드) 삭제 — 요약은 아래 고정 줄이 계속 보여 줌. 담당자 6칸을 3열 2줄로, 참석자 이메일 칸은 담당자 카드 아래 한 줄, 고객 유형 단추는 기존 · 신규 · 파트너 소개 |
| 내 신청 · 통계 (`v3_design.py` 17절) | 내 신청 링크 옆 [링크 복사](`Copy()`), 통계 월 평균 글자를 흰 바탕 + 빨간 테두리 · 굵은 빨강, 평균선은 진한 색 |
| 글자 잘림 정리 (`v3_design.py` 18절, 맨 마지막) | 한 줄 높이 글자칸은 모두 `Wrap: false`(반쪽 두 줄 방지). 고정 문구는 웹 실행기 글꼴 기준 폭을 어림해 오른쪽이 비어 있으면 넓히고, 아니면 글자 크기를 1씩 줄임(글자 10 · 단추 11 까지). 단추도 같은 방식. 관리자 묶음 폭 556 |

개발자 소스가 바뀌어 찾을 곳이 없으면 어느 항목인지 알려 주고 멈춥니다(조용히 넘어가지 않음).
