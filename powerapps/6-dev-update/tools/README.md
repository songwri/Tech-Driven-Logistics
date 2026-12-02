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
| scrMy 내 신청 | 신청자에게 필요한 것만: 방문 일정(크게) · 투어 · 참석자 입력 현황 · 링크. 개인정보 안내 문장 삭제, 신청 정보 5줄 → 3줄(방문 정보 한 줄 · 사전 정보는 있을 때만), 거절 · 취소 사유는 빨간 상자로 크게 |
| scrStats 통계 | 기간 지정 날짜 칸 넓힘(연 · 월 · 일이 다 보이게), 파트너사 묶는 규칙 설명 등 관리자에게 필요 없는 문구 삭제 |

개발자 소스가 바뀌어 찾을 곳이 없으면 어느 항목인지 알려 주고 멈춥니다(조용히 넘어가지 않음).
