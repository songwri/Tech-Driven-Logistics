# v3_patch.py 에서 불러 쓰는 화면 디자인 수정 (내 신청 · 통계 · 예약 관리). 단독 실행하지 않음.
# 원칙: 글자 크기 12 / 14 / 18 / 30, 가장 연한 회색은 비활성에만, 빨강은 주 행동과 오류에만, 상태는 배지 + 한 문장

STATUS_KO = 'Switch({s}, "대기", "승인 대기", "승인", "승인 완료", "완료", "방문 완료", "거절", "거절됨", "취소됨")'
DOW = 'Mid("일월화수목금토", Max(1, Weekday({d}, StartOfWeek.Sunday)), 1)'
BTN_PLAIN = {'BorderThickness': '=0', 'BorderColor': '=Color.Transparent', 'Fill': '=Color.Transparent', 'HoverFill': '=Color.Transparent', 'PressedFill': '=Color.Transparent',
             'DisabledFill': '=Color.Transparent'}


def btn_style(screen, name, fill, color, border=None):
    """버튼 색을 한꺼번에 (보통 · 누름 · 올림 · 비활성 모두 같게)"""
    for k in ('Fill', 'HoverFill', 'PressedFill', 'DisabledFill'):
        put_prop(screen, name, k, fill, f'{name}.{k}')
    for k in ('Color', 'HoverColor', 'PressedColor', 'DisabledColor'):
        put_prop(screen, name, k, color, f'{name}.{k}')
    put_prop(screen, name, 'BorderThickness', '=1' if border else '=0', f'{name} 테두리')
    put_prop(screen, name, 'BorderColor', border or '=Color.Transparent', f'{name} 테두리 색')


def geo(screen, name, x=None, y=None, w=None, h=None):
    for k, v in (('X', x), ('Y', y), ('Width', w), ('Height', h)):
        if v is not None:
            put_prop(screen, name, k, v if isinstance(v, str) else f'={v}', f'{name}.{k}')


# =====================================================================================================
# 1. 내 신청 (scrMy)
# =====================================================================================================
M = 'scrMy'
S = 'galMy.Selected'
DONE_ST = '["완료", "거절", "취소"]'
OPEN_C = f'!(Status in {DONE_ST}) && VisitDate >= Today()'
CLOSED = f'={S}.Status in ["취소", "거절"]'
OPEN = f'=!({S}.Status in ["취소", "거절"])'
UP = f'If({S}.Status in ["취소", "거절"], -120, 0)'
CUR = f'Switch({S}.Status, "대기", 2, "승인", 3, "완료", 5, 0)'

# 이름 붙인 수식: 진행 중 / 지난 신청 (App)
ap = mfiles[yname('App')].decode('utf-8')
m_ = re.search(r'\n( *)MyReqs = [^\n]*\n', ap)
assert m_
ind = m_.group(1)
edit('App', m_.group(0), m_.group(0)
     + f'{ind}// [PA 전용] 내 신청을 진행 중 · 지난 신청으로 나눔 (웹은 신청 이력 화면이 따로 없음)\n'
     + f'{ind}MyShow = Filter(MyReqs, If(gMyTab = "past", Status in {DONE_ST} || VisitDate < Today(), {OPEN_C}));\n'
     + f'{ind}MyOpenN = CountRows(Filter(MyReqs, {OPEN_C}));\n'
     + f'{ind}MyPastN = CountRows(MyReqs) - MyOpenN;\n', why='내 신청 진행 중 / 지난 신청 수식')
edit(M, 'Set(gMyDef, With({hit: LookUp(MyReqs, Title = gMyPick)}, If(IsBlank(hit), First(MyReqs), hit)));',
     f'Set(gMyTab, "open"); Set(gMyDef, With({{hit: LookUp(MyReqs, Title = gMyPick)}}, If(IsBlank(hit), First(Filter(MyReqs, {OPEN_C})), hit)));', why='내 신청: 처음엔 진행 중 탭')
# 머리: 제목 + 새 신청 + 탭
put_prop(M, 'lblMyH', 'Size', '=18', '내 신청 제목 크기')
put_prop(M, 'lblMyH', 'Width', '=200', '내 신청 제목 폭')
delete(M, 'lblMyHint', '최근 순 문구 삭제')
clone(M, 'btnMyCopy', 'btnMyNew', 'lblMyH', {'Text': '="+ 새 방문 신청"', 'X': '=380', 'Y': '=84', 'Width': '=144', 'Height': '=32', 'Size': '=14', 'Visible': '=true',
                                            'OnSelect': '=Set(gNeedReset, true); Navigate(scrBook, ScreenTransition.None)'}, '새 방문 신청 링크')
btn_style(M, 'btnMyNew', '=Color.Transparent', '=cPrimary')
for nm, x, w, key, txt in [('btnMyTabOpen', 44, 100, 'open', '="진행 중 " & MyOpenN'), ('btnMyTabPast', 148, 120, 'past', '="지난 신청 " & MyPastN')]:
    clone(M, 'btnMyCopy', nm, 'btnMyNew', {'Text': txt, 'X': f'={x}', 'Y': '=124', 'Width': f'={w}', 'Height': '=32', 'Size': '=14', 'Visible': '=true',
                                        'FontWeight': f'=If(gMyTab = "{key}", FontWeight.Semibold, FontWeight.Normal)',
                                        'OnSelect': f'=Set(gMyTab, "{key}"); UpdateContext({{locCancelAsk: false}}); Reset(galMy)'}, f'{nm} 탭')
    btn_style(M, nm, '=Color.Transparent', f'=If(gMyTab = "{key}", cInk, cInk2)')
clone(M, 'lineMy1', 'recMyTabBase', 'btnMyTabPast', {'X': '=44', 'Y': '=158', 'Width': '=480', 'Height': '=1'}, '탭 밑줄 바탕')
clone(M, 'lineMy1', 'recMyTabLine', 'recMyTabBase', {'X': '=If(gMyTab = "past", 148, 44)', 'Y': '=156', 'Width': '=If(gMyTab = "past", 120, 100)', 'Height': '=3', 'Fill': '=cPrimary'}, '현재 탭 표시')
put_prop(M, 'lblMyEmpty', 'Y', '=300', '빈 목록 문구 위치')
put_prop(M, 'lblMyEmpty', 'Text', '=If(gMyTab = "past", "지난 신청이 없습니다", "진행 중인 신청이 없습니다")', '빈 목록 문구')
put_prop(M, 'lblMyEmpty', 'Color', '=cInk2', '빈 목록 문구 색 (연한 회색은 비활성에만)')
# 목록
put_prop(M, 'galMy', 'Items', '=MyShow', '목록: 진행 중 / 지난')
put_prop(M, 'galMy', 'Default', '=With({hit: LookUp(MyShow, Title = gMyDef.Title)}, If(IsBlank(hit), First(MyShow), hit))', '목록 기본 선택')
put_prop(M, 'galMy', 'Y', '=164', '목록 위치')
put_prop(M, 'galMy', 'Height', '=572', '목록 높이')
put_prop(M, 'galMy', 'TemplateSize', '=96', '목록 한 줄 높이')
put_prop(M, 'recMy', 'Height', '=96', '목록 항목 높이')
put_prop(M, 'recMy', 'BorderThickness', '=0', '목록 항목 테두리 없앰')
put_prop(M, 'recMy', 'Fill', '=If(ThisItem.Title = galMy.Selected.Title, cSel, cSurface)', '선택 항목 바탕')
clone(M, 'recMy', 'recMyDiv', 'recMy', {'Y': '=95', 'Height': '=1', 'Fill': '=cLine', 'BorderColor': '=Color.Transparent', 'OnSelect': '=Select(Parent)'}, '항목 구분선')
clone(M, 'recMy', 'recMySel', 'recMy', {'X': '=0', 'Width': '=4', 'Height': '=96', 'Fill': '=If(ThisItem.Title = galMy.Selected.Title, cPrimary, Color.Transparent)', 'BorderColor': '=Color.Transparent'}, '선택 표시 막대')
clone(M, 'recMy', 'recMyDate', 'recMySel', {'X': '=20', 'Y': '=16', 'Width': '=56', 'Height': '=64', 'Fill': '=cSoft', 'BorderColor': '=Color.Transparent'}, '날짜 블록')
clone(M, 'lblMyCo', 'lblMyMon', 'recMyDate', {'X': '=20', 'Y': '=22', 'Width': '=56', 'Height': '=16', 'Size': '=12', 'FontWeight': '=FontWeight.Normal', 'Color': '=cInk2', 'Align': '=Align.Center',
                                              'Text': '=Month(ThisItem.VisitDate) & "월"'}, '날짜 블록: 월')
clone(M, 'lblMyCo', 'lblMyDay', 'lblMyMon', {'X': '=20', 'Y': '=38', 'Width': '=56', 'Height': '=32', 'Size': '=24', 'Color': '=cInk', 'Align': '=Align.Center', 'Text': '=Day(ThisItem.VisitDate)'}, '날짜 블록: 일')
put_prop(M, 'lblMyCo', 'X', '=92', '투어 이름 위치')
put_prop(M, 'lblMyCo', 'Y', '=14', '투어 이름 위치')
put_prop(M, 'lblMyCo', 'Width', '=372', '투어 이름 폭')
put_prop(M, 'lblMyCo', 'Text', '=ThisItem.TourName', '목록 첫 줄: 투어 이름')
put_prop(M, 'lblMyWhen', 'X', '=92', '일정 줄 위치')
put_prop(M, 'lblMyWhen', 'Y', '=42', '일정 줄 위치')
put_prop(M, 'lblMyWhen', 'Width', '=372', '일정 줄 폭')
put_prop(M, 'lblMyWhen', 'Color', '=cInk2', '일정 줄 색')
put_prop(M, 'lblMyWhen', 'Text', '=' + DOW.format(d='ThisItem.VisitDate') + ' & " " & ThisItem.ScheduleText & " · " & ThisItem.Company', '목록 둘째 줄: 요일 시간 · 업체')
put_prop(M, 'lblMySub', 'X', '=92', '상태 줄 위치')
put_prop(M, 'lblMySub', 'Y', '=66', '상태 줄 위치')
put_prop(M, 'lblMySub', 'Width', '=372', '상태 줄 폭')
put_prop(M, 'lblMySub', 'Height', '=20', '상태 줄 높이')
put_prop(M, 'lblMySub', 'Size', '=12', '상태 줄 크기')
put_prop(M, 'lblMySub', 'FontWeight', '=FontWeight.Semibold', '상태 줄 굵게')
put_prop(M, 'lblMySub', 'Color', '=Switch(ThisItem.Status, "대기", cYellow, "승인", cGreen, "완료", cBlue, cGray)', '상태 줄 색')
put_prop(M, 'lblMySub', 'Text', '="● " & ' + STATUS_KO.format(s='ThisItem.Status') + ' & If(ThisItem.Status in ["대기", "승인"], " · 참석자 " & Coalesce(ThisItem.AttendeeCount, 0) & "/" & Coalesce(ThisItem.ExpectedHeadcount, 0) & "명", "")', '목록 셋째 줄: 상태 + 참석자')
delete(M, 'tagMy', '목록 상태 배지 삭제 (셋째 줄 문장으로)')
# 오른쪽 상세: 상태 → 일정(크게) → 진행 단계 → 할 일 → 신청 정보
geo(M, 'tagMyDetail', y=94, w=84, h=28)
put_prop(M, 'tagMyDetail', 'Size', '=13', '상태 배지 크기')
put_prop(M, 'tagMyDetail', 'Text', '=' + STATUS_KO.format(s=f'{S}.Status'), '상태 배지 문구')
geo(M, 'lblMyNo', x=900, y=98, w=414)
put_prop(M, 'lblMyNo', 'Align', '=Align.Right', '신청번호 오른쪽 정렬')
put_prop(M, 'lblMyNo', 'Color', '=cInk2', '신청번호 색')
put_prop(M, 'lblMyNo', 'Text', f'="신청번호 " & {S}.Title', '신청번호')
geo(M, 'lblMyCoBig', y=134, h=42)
put_prop(M, 'lblMyCoBig', 'Size', '=30', '일정 크게')
put_prop(M, 'lblMyCoBig', 'Text', f'=Month({S}.VisitDate) & "월 " & Day({S}.VisitDate) & "일 (" & ' + DOW.format(d=f'{S}.VisitDate') + f' & ")  " & {S}.ScheduleText', '맨 위: 방문 일정')
geo(M, 'lblMyTour', y=182)
put_prop(M, 'lblMyTour', 'Size', '=15', '투어 줄 크기')
put_prop(M, 'lblMyTour', 'Color', '=cInk2', '투어 줄 색')
put_prop(M, 'lblMyTour', 'Text', f'={S}.TourName & " · " & {S}.Company', '투어 · 업체')
geo(M, 'lineMy1', y=216)
# 진행 단계 (대기 · 승인 · 완료일 때)
STEPS = ['접수 완료', '센터 승인', '방문', '완료']
for i, nm in enumerate(STEPS, 1):
    col = 588 + (i - 1) * 150
    clone(M, 'tagMyDetail', f'numMy{i}', 'lineMy1', {
        'X': f'={col + 61}', 'Y': '=234', 'Width': '=28', 'Height': '=28', 'Size': '=13', 'Visible': OPEN,
        'Text': f'=If({i} < {CUR}, "✓", "{i}")',
        'Fill': f'=If({i} < {CUR}, cGreen, cSurface)', 'HoverFill': f'=If({i} < {CUR}, cGreen, cSurface)', 'PressedFill': f'=If({i} < {CUR}, cGreen, cSurface)', 'DisabledFill': f'=If({i} < {CUR}, cGreen, cSurface)',
        'Color': f'=If({i} < {CUR}, cWhite, If({i} = {CUR}, cPrimary, cInk2))', 'HoverColor': f'=If({i} < {CUR}, cWhite, If({i} = {CUR}, cPrimary, cInk2))',
        'PressedColor': f'=If({i} < {CUR}, cWhite, If({i} = {CUR}, cPrimary, cInk2))', 'DisabledColor': f'=If({i} < {CUR}, cWhite, If({i} = {CUR}, cPrimary, cInk2))',
        'BorderThickness': '=2', 'BorderColor': f'=If({i} < {CUR}, cGreen, If({i} = {CUR}, cPrimary, cLine))',
        'RadiusTopLeft': '=14', 'RadiusTopRight': '=14', 'RadiusBottomLeft': '=14', 'RadiusBottomRight': '=14'}, f'단계 {i} 원')
    clone(M, 'lblMyTour', f'lblMyStep{i}', f'numMy{i}', {
        'X': f'={col}', 'Y': '=268', 'Width': '=150', 'Height': '=20', 'Size': '=13', 'Align': '=Align.Center', 'Visible': OPEN,
        'Text': f'="{nm}"', 'Color': f'=If({i} = {CUR}, cInk, cInk2)', 'FontWeight': f'=If({i} = {CUR}, FontWeight.Semibold, FontWeight.Normal)'}, f'단계 {i} 이름')
    if i < 4:
        clone(M, 'lineMy1', f'lineMyStep{i}', f'lblMyStep{i}', {'X': f'={col + 61 + 28 + 6}', 'Y': '=247', 'Width': '=110', 'Height': '=2', 'Visible': OPEN,
                                                               'Fill': f'=If({i} < {CUR}, cGreen, cLine)'}, f'단계 {i}-{i + 1} 선')   # 끝난 단계에서 다음 단계로 가는 선까지 초록
# 지금 할 일 (진행 중만)
clone(M, 'lineMy1', 'recMyAct', 'lineMyStep3', {'X': '=588', 'Y': '=306', 'Width': '=726', 'Height': '=178', 'Fill': '=cSel', 'Visible': OPEN}, '할 일 카드')
clone(M, 'lineMy1', 'recMyActBar', 'recMyAct', {'X': '=588', 'Y': '=306', 'Width': '=4', 'Height': '=178', 'Fill': '=cPrimary', 'Visible': OPEN}, '할 일 카드 강조선')
HEADS_DONE = f'Coalesce({S}.AttendeeCount, 0) >= Coalesce({S}.ExpectedHeadcount, 0)'
geo(M, 'lblAttH', x=612, y=322, h=24)
put_prop(M, 'lblAttH', 'Text', f'=If({HEADS_DONE}, "참석자 입력 완료", "지금 할 일 · 참석자 정보 입력")', '할 일 제목')
put_prop(M, 'lblAttH', 'Size', '=14', '할 일 제목 크기')
put_prop(M, 'lblAttH', 'FontWeight', '=FontWeight.Semibold', '할 일 제목 굵게')
put_prop(M, 'lblAttH', 'Color', '=cInk', '할 일 제목 색')
put_prop(M, 'lblAttH', 'Visible', OPEN, '할 일 제목: 진행 중만')
geo(M, 'lblAttCount', x=612, y=350, w=400, h=40)
put_prop(M, 'lblAttCount', 'Size', '=30', '제출 수 크게')
put_prop(M, 'lblAttCount', 'FontWeight', '=FontWeight.Semibold', '제출 수 굵게')
put_prop(M, 'lblAttCount', 'Text', f'=Coalesce({S}.AttendeeCount, 0) & " / " & Coalesce({S}.ExpectedHeadcount, 0) & "명 입력"', '제출 수')
put_prop(M, 'lblAttCount', 'Visible', OPEN, '제출 수: 진행 중만')
geo(M, 'recBarBg', x=612, y=398, w=678)
put_prop(M, 'recBarBg', 'Visible', OPEN, '막대 바탕: 진행 중만')
geo(M, 'recBarFill', x=612, y=398)
put_prop(M, 'recBarFill', 'Width', f'=Min(678, Round(678 * {S}.AttendeeCount / Max(1, {S}.ExpectedHeadcount), 0))', '막대 길이')
put_prop(M, 'recBarFill', 'Visible', OPEN, '막대: 진행 중만')
delete(M, 'lblAttHint', '개인정보 안내 문장 삭제')
delete(M, 'lblMyLinkCap', '링크 제목 삭제 (할 일 제목이 대신함)')
geo(M, 'txtMyLink', x=612, y=424, w=560)
geo(M, 'btnMyCopy', x=1182, y=422, w=112, h=40)
btn_style(M, 'btnMyCopy', '=cSurface', '=cInk', '=cLine')   # 보조 행동이라 빨간 채움을 쓰지 않음
put_prop(M, 'btnMyCopy', 'Text', '="링크 열기"', '링크 열기')
# 거절 · 취소: 사유 + 다시 신청
clone(M, 'lineMy1', 'recMyReason', 'recMyActBar', {'X': '=588', 'Y': '=224', 'Width': '=726', 'Height': '=140', 'Fill': '=cRedBg', 'Visible': CLOSED}, '사유 상자')
clone(M, 'lineMy1', 'recMyReasonBar', 'recMyReason', {'X': '=588', 'Y': '=224', 'Width': '=4', 'Height': '=140', 'Fill': '=cPrimary', 'Visible': CLOSED}, '사유 상자 강조선')
geo(M, 'myr6K', x=612, y=238, w=300, h=20)
put_prop(M, 'myr6K', 'Size', '=12', '사유 제목 크기')
put_prop(M, 'myr6K', 'Color', '=cRed', '사유 제목 빨강')
put_prop(M, 'myr6K', 'Text', f'=If({S}.Status = "취소", "취소 사유", "거절 사유")', '사유 제목')
put_prop(M, 'myr6K', 'Visible', CLOSED, '사유 제목: 거절 · 취소')
geo(M, 'myr6V', x=612, y=262, w=686, h=46)
put_prop(M, 'myr6V', 'Size', '=15', '사유 크기')
put_prop(M, 'myr6V', 'Text', f'=If({S}.Status = "취소", Coalesce({S}.CancelReason, "-"), Coalesce({S}.AdminMemo, "-"))', '사유 문구')
put_prop(M, 'myr6V', 'Visible', CLOSED, '사유: 거절 · 취소')
clone(M, 'btnMyCopy', 'btnMyRetry', 'myr6V', {'X': '=612', 'Y': '=316', 'Width': '=200', 'Height': '=36', 'Size': '=13', 'Text': '="다른 날짜로 다시 신청"', 'Visible': CLOSED,
                                              'OnSelect': '=Set(gNeedReset, true); Navigate(scrBook, ScreenTransition.None)'}, '다시 신청 버튼')
btn_style(M, 'btnMyRetry', '=cPrimary', '=cWhite')
# 신청 정보 (3줄)
put_prop(M, 'lineMy2', 'Y', f'=504 + {UP}', '구분선 2')
put_prop(M, 'lblMyInfoH', 'Text', '="신청 정보"', '신청 정보 제목')
put_prop(M, 'lblMyInfoH', 'Y', f'=520 + {UP}', '신청 정보 제목 위치')
put_prop(M, 'lblMyInfoH', 'Height', '=20', '신청 정보 제목 높이')
put_prop(M, 'lblMyInfoH', 'Size', '=14', '신청 정보 제목 크기')
put_prop(M, 'lblMyInfoH', 'Color', '=cInk', '신청 정보 제목 색')
for c, y in [('myr1K', 548), ('myr1V', 548), ('myr2K', 584), ('myr2V', 584), ('myr5K', 636), ('myr5V', 636)]:
    put_prop(M, c, 'Y', f'={y} + {UP}', f'{c} 위치')
put_prop(M, 'myr2K', 'Text', '="방문 정보"', '방문 정보 제목')
put_prop(M, 'myr2V', 'Height', '=46', '방문 정보 높이 (두 줄)')
put_prop(M, 'myr2V', 'VerticalAlign', '=VerticalAlign.Top', '방문 정보 위쪽 정렬')
put_prop(M, 'myr2V', 'Text', f'=With({{s: {S}}}, s.Category & If(s.ClientType = "-", "", " · " & s.ClientType) & If(s.Industry = "-", "", " · " & s.Industry) & " · " & s.Purpose & " · " & s.Language & If(s.Interpreter = "Y", " · 통역 동반(" & s.InterpreterLanguage & ")", ""))', '방문 유형 · 업종 · 목적 · 언어를 한 줄로')
for c in ('myr3K', 'myr3V', 'myr4K', 'myr4V'):
    delete(M, c, f'{c} 삭제 (방문 정보에 합침)')
put_prop(M, 'myr5K', 'Text', '="사전 정보"', '사전 정보 제목')
put_prop(M, 'myr5V', 'Height', '=44', '사전 정보 높이')
put_prop(M, 'myr5V', 'VerticalAlign', '=VerticalAlign.Top', '사전 정보 위쪽 정렬')
for c in ('myr5K', 'myr5V'):
    put_prop(M, c, 'Visible', f'=!IsBlank(Trim({S}.HostComment)) && Trim({S}.HostComment) <> "-"', f'{c}: 입력했을 때만')
# 신청 취소는 윤곽 버튼이 아니라 작은 글자 (실수 방지, 주 행동과 구분)
geo(M, 'btnMyCancel', x=588, y=706, w=120, h=32)
put_prop(M, 'btnMyCancel', 'Size', '=13', '신청 취소 크기')
put_prop(M, 'btnMyCancel', 'Align', '=Align.Left', '신청 취소 왼쪽 정렬')
btn_style(M, 'btnMyCancel', '=Color.Transparent', '=cRed')

# =====================================================================================================
# 2. 통계 (scrStats)
# =====================================================================================================
ST = 'scrStats'
set_prop(ST, 'dpFrom', 'Width', '=200', '시작일 칸 넓힘 (연 · 월 · 일이 다 보이게)')
set_prop(ST, 'lblTilde', 'X', '=612', '~ 위치')
set_prop(ST, 'dpTo', 'X', '=636', '종료일 위치')
set_prop(ST, 'dpTo', 'Width', '=200', '종료일 칸 넓힘')
# KPI 5개 → 4개 (건당 평균 인원은 방문 인원 카드의 보조 줄로), 비교할 데이터가 있을 때만 증감을 작게
for c in ('kpi4', 'kpiK4', 'kpiV4', 'kpiD4'):
    delete(ST, c, f'{c} 삭제')
for i in range(4):
    x = 24 + i * 334
    geo(ST, f'kpi{i}', x=x, w=316, h=108)
    geo(ST, f'kpiK{i}', x=x + 20, y=146, w=276)
    put_prop(ST, f'kpiK{i}', 'Size', '=13', f'kpiK{i} 크기')
    put_prop(ST, f'kpiK{i}', 'Color', '=cInk2', f'kpiK{i} 색')
    geo(ST, f'kpiV{i}', x=x + 20, y=166, w=276, h=44)
    put_prop(ST, f'kpiV{i}', 'Size', '=34', f'kpiV{i} 크게')
    geo(ST, f'kpiD{i}', x=x + 20, y=214, w=276, h=18)
    put_prop(ST, f'kpiD{i}', 'Size', '=12', f'kpiD{i} 크기')
for i in (0, 1, 2):
    unit = '%p' if i == 2 else '%'
    diff = 'Abs(Round(KpiCur2 - KpiPrev2, 0))' if i == 2 else f'Abs(Round((KpiCur{i} - KpiPrev{i}) / Max(1, KpiPrev{i}) * 100, 0))'
    put_prop(ST, f'kpiD{i}', 'Text', f'=If(gStatPeriod = "all" || IsBlank(KpiPrev{i}) || KpiPrev{i} = 0, "", If(KpiCur{i} >= KpiPrev{i}, "▲ ", "▼ ") & {diff} & "{unit} 직전 동기간 대비")', f'kpiD{i}: 비교할 데이터가 있을 때만')
    put_prop(ST, f'kpiD{i}', 'Color', f'=If(KpiCur{i} >= KpiPrev{i}, cGreen, cRed)', f'kpiD{i} 증감 색')
put_prop(ST, 'kpiD3', 'Text', '=If(KpiCur0 = 0, "", "건당 평균 " & Text(KpiCur4, "0.0") & "명")', '방문 인원 카드: 건당 평균')
put_prop(ST, 'kpiD3', 'Color', '=cInk2', '건당 평균 색')
put_prop(ST, 'kpiK2', 'Text', '="승인률"', '승인률 제목 단순화')
put_prop(ST, 'kpiK3', 'Text', '="방문 인원"', '방문 인원 제목')
put_prop(ST, 'lblStatNote', 'Y', '=242', '기간 문구 위치 (KPI 카드 바로 아래, 본문과 겹치지 않게)')
put_prop(ST, 'lblStatNote', 'Height', '=18', '기간 문구 높이')
# 파트너사 표: 열 7개 → 5개 (순위 · 파트너사 · 건수 막대 · 방문 인원), 1위만 강조
set_prop(ST, 'lblPartSub', 'Text', '="파트너사 소개 고객 " & PartnerTotal & "건 · 파트너사 " & CountRows(PartnerRows) & "곳"', '파트너사: 묶는 규칙 설명 삭제')
for c in ('lblPtTh4', 'lblPtTh5', 'lblPtCos', 'lblPtLast'):
    delete(ST, c, f'파트너사 표 {c} 삭제')
put_prop(ST, 'recPtBar', 'Fill', '=If(ThisItem.N = First(PartnerRows).N, cPrimary, cBarDim)', '파트너사 막대: 1위만 강조')
set_prop(ST, 'lblW1Sub', 'Text', '="신청 건수"', '담당(실) 설명 짧게')
set_prop(ST, 'lblW2Sub', 'Text', '=""', '투어 언어: 고정 숫자(3건) 설명 삭제 (아래에 실제 건수 표시)')
set_prop(ST, 'lblW3Sub', 'Text', '="참석자 수 기준"', '참석자 직무 설명 짧게')
set_prop(ST, 'lblTrendSub', 'Text', '=StatYear & "년 · 선택 기간 밖의 달은 흐리게"', '추이 설명 짧게')

# =====================================================================================================
# 3. 예약 관리 (scrAdmin): 처리하는 사람이 먼저 봐야 할 것 = 상태 · 일정 · 누가 · 참석자
# =====================================================================================================
A = 'scrAdmin'
# 목록: 날짜 블록 + 투어 약칭, 대기 건은 왼쪽 빨간 막대로 '처리할 일' 강조
put_prop(A, 'recAdm', 'BorderThickness', '=0', '목록 항목 테두리 없앰')
put_prop(A, 'recAdm', 'Height', '=122', '목록 항목 높이')
put_prop(A, 'recAdm', 'Fill', '=If(ThisItem.Title = gSel.Title, cSel, cSurface)', '선택 항목 바탕')
clone(A, 'recAdm', 'recAdmDiv', 'recAdm', {'Y': '=121', 'Height': '=1', 'Fill': '=cLine', 'BorderColor': '=Color.Transparent', 'OnSelect': '=Select(Parent)'}, '항목 구분선')
clone(A, 'recAdm', 'recAdmBar', 'recAdm', {'X': '=0', 'Width': '=4', 'Height': '=122', 'Fill': '=If(ThisItem.Status = "대기", cPrimary, Color.Transparent)', 'BorderColor': '=Color.Transparent'}, '대기 건 강조 막대')
clone(A, 'recAdm', 'recAdmDate', 'recAdmBar', {'X': '=18', 'Y': '=20', 'Width': '=56', 'Height': '=64', 'Fill': '=cSoft', 'BorderColor': '=Color.Transparent'}, '날짜 블록')
clone(A, 'lblAdmCo', 'lblAdmMon', 'recAdmDate', {'X': '=18', 'Y': '=26', 'Width': '=56', 'Height': '=16', 'Size': '=12', 'FontWeight': '=FontWeight.Normal', 'Color': '=cInk2', 'Align': '=Align.Center',
                                                'Text': '=Month(ThisItem.VisitDate) & "월"'}, '날짜 블록: 월')
clone(A, 'lblAdmCo', 'lblAdmDay', 'lblAdmMon', {'X': '=18', 'Y': '=42', 'Width': '=56', 'Height': '=32', 'Size': '=24', 'Align': '=Align.Center', 'Text': '=Day(ThisItem.VisitDate)'}, '날짜 블록: 일')
put_prop(A, 'lblAdmCo', 'X', '=90', '업체명 위치')
put_prop(A, 'lblAdmCo', 'Y', '=14', '업체명 위치')
put_prop(A, 'lblAdmCo', 'Width', '=240', '업체명 폭')
put_prop(A, 'lblAdmWhen', 'X', '=90', '일정 줄 위치')
put_prop(A, 'lblAdmWhen', 'Y', '=46', '일정 줄 위치')
put_prop(A, 'lblAdmWhen', 'Width', '=300', '일정 줄 폭')
put_prop(A, 'lblAdmWhen', 'Text', '=' + DOW.format(d='ThisItem.VisitDate') + ' & " " & ThisItem.ScheduleText & " · " & Coalesce(LookUp(Tours, Id = ThisItem.Tour).Short, ThisItem.TourName)', '목록 둘째 줄: 요일 시간 · 투어 약칭')
put_prop(A, 'lblAdmSub', 'X', '=90', '신청자 줄 위치')
put_prop(A, 'lblAdmSub', 'Y', '=74', '신청자 줄 위치')
put_prop(A, 'lblAdmSub', 'Width', '=300', '신청자 줄 폭')
put_prop(A, 'lblAdmSub', 'Height', '=22', '신청자 줄 높이')
put_prop(A, 'lblAdmSub', 'Color', '=cInk2', '신청자 줄 색 (연한 회색은 비활성에만)')
put_prop(A, 'tagAdm', 'X', '=322', '상태 배지 위치')
put_prop(A, 'tagAdm', 'Width', '=64', '상태 배지 폭')
put_prop(A, 'tagAdm', 'Height', '=24', '상태 배지 높이')
put_prop(A, 'tagAdm', 'Size', '=12', '상태 배지 크기')
put_prop(A, 'galAdm', 'TemplateSize', '=122', '목록 한 줄 높이')
# 상세: 상태 → 일정(크게) → 투어 · 업체 → 신청자 · 방문 정보 → 참석자 → 메모
geo(A, 'tagAdmDetail', y=94, w=84, h=28)
put_prop(A, 'tagAdmDetail', 'Size', '=13', '상태 배지 크기')
put_prop(A, 'tagAdmDetail', 'Text', '=' + STATUS_KO.format(s='gSel.Status'), '상태 배지 문구')
geo(A, 'lblAdmNo', x=602, y=98, w=420)
put_prop(A, 'lblAdmNo', 'Color', '=cInk2', '신청번호 색')
geo(A, 'lblAdmCoBig', y=134, h=42)
put_prop(A, 'lblAdmCoBig', 'Size', '=30', '일정 크게')
put_prop(A, 'lblAdmCoBig', 'Width', '=560', '일정 폭')
put_prop(A, 'lblAdmCoBig', 'Text', '=Month(gSel.VisitDate) & "월 " & Day(gSel.VisitDate) & "일 (" & ' + DOW.format(d='gSel.VisitDate') + ' & ")  " & gSel.ScheduleText', '맨 위: 방문 일정')
clone(A, 'lblAdmCoBig', 'lblAdmTour', 'lblAdmCoBig', {'Y': '=182', 'Height': '=22', 'Size': '=15', 'FontWeight': '=FontWeight.Normal', 'Color': '=cInk2', 'Text': '=gSel.TourName & " · " & gSel.Company'}, '투어 · 업체 줄')
clone(A, 'recThBg', 'recAdmLine', 'lblAdmTour', {'X': '=508', 'Y': '=218', 'Width': '=802', 'Height': '=1', 'Fill': '=cLine'}, '구분선')
for c in ('ar1K', 'ar1V', 'ar2K', 'ar2V', 'ar6K', 'ar6V', 'ar7K', 'ar7V'):
    delete(A, c, f'{c} 삭제 (일정 · 투어는 맨 위, 나머지는 방문 정보에 합침)')
geo(A, 'ar3K', y=236)
geo(A, 'ar3V', y=236)
geo(A, 'ar5K', y=272)
put_prop(A, 'ar5K', 'Text', '="방문 정보"', '방문 정보 제목')
geo(A, 'ar5V', y=272, w=712, h=46)
put_prop(A, 'ar5V', 'VerticalAlign', '=VerticalAlign.Top', '방문 정보 위쪽 정렬')
put_prop(A, 'ar5V', 'Text', '=With({s: gSel}, s.Category & If(s.ClientType = "-", "", " · " & s.ClientType & If(s.ClientType = "파트너사 소개 고객" && s.PartnerName <> "-", " (" & s.PartnerName & ")", "")) & If(s.Industry = "-", "", " · " & s.Industry) & " · " & s.Purpose & " · " & s.Language & If(s.Interpreter = "Y", " · 통역 동반(" & s.InterpreterLanguage & ")", ""))', '방문 유형 · 업종 · 목적 · 언어를 한 줄로')
BOTH = 'gSel.ForMain = "Y" && gSel.ForMtv = "Y"'
geo(A, 'ar8K', y=326)
geo(A, 'ar8V', y=326)
and_visible(A, 'ar8K', BOTH, '센터별 승인: 두 센터가 함께일 때만')
and_visible(A, 'ar8V', BOTH, '센터별 승인: 두 센터가 함께일 때만')
for c in ('arK9', 'arV9'):
    put_prop(A, c, 'Y', f'=326 + If({BOTH}, 34, 0)', f'{c} 위치')
    and_visible(A, c, '!IsBlank(Trim(gSel.HostComment)) && Trim(gSel.HostComment) <> "-"', f'{c}: 입력했을 때만')
put_prop(A, 'arK9', 'Text', '="사전 정보"', '사전 정보 제목')
put_prop(A, 'arV9', 'Height', '=36', '사전 정보 높이')
# 참석자: 제목에 현황을 합침, 표는 필요한 열만
delete(A, 'lblAttAdmSub', '참석자 현황 줄 삭제 (제목에 합침)')
put_prop(A, 'lblAttAdmH', 'Width', '=500', '참석자 제목 폭')
put_prop(A, 'lblAttAdmH', 'Text', '=With({n: CountRows(galAtt.AllItems)}, "참석자 " & Coalesce(n, 0) & " / " & Coalesce(gSel.ExpectedHeadcount, 0) & "명 제출" & If(Coalesce(n, 0) > Coalesce(gSel.ExpectedHeadcount, 0), "  (+" & (Coalesce(n, 0) - Coalesce(gSel.ExpectedHeadcount, 0)) & ")", "") & If(IsBlank(gSel.ActualHeadcount), "", " · 실제 방문 " & gSel.ActualHeadcount & "명"))', '참석자 제목: 제출 현황')
for c in ('th5', 'th6', 'lblAttf'):
    delete(A, c, f'참석자 표 {c} 삭제 (제출 시각 · 구분)')
put_prop(A, 'lblMemo', 'Text', '="관리자 메모 (내부용)"', '메모 제목 짧게')
delete(A, 'lblAdmFoot', '승인 안내 문장 삭제 (메일 미리보기 창에서 안내)')

# =====================================================================================================
# 4. 메일 미리보기 문구: 일정 · 상태는 메일 서식(흐름)이 넣으므로 본문에는 중복 줄을 빼고 제목 규칙을 통일
# =====================================================================================================
s_ = mfiles[yname('scrAdmin')].decode('utf-8')
pat_ok = re.compile(r'"방문이 확정되었습니다" & Char\(10\) & "신청번호 " & gSel\.Title & Char\(10\) & Char\(10\) &\s*\n\s*"일정: " & plan & Char\(10\) &\s*\n(\s*)"참석자: "')
m_ = pat_ok.search(s_)
assert m_, '승인 미리보기 문구를 찾지 못함'
edit(A, m_.group(0), '"참석자: "', why='승인 미리보기: 제목 · 신청번호 · 일정 줄 삭제 (메일 서식이 넣음)')
s_ = mfiles[yname('scrAdmin')].decode('utf-8')
pat_rej = re.compile(r'"요청하신 일정으로는 방문이 어렵습니다".*?"다른 날짜로 다시 신청해 주시거나, 이 메일에 회신해 문의해 주세요\."', re.S)
m_ = pat_rej.search(s_)
assert m_, '거절 미리보기 문구를 찾지 못함'
edit(A, m_.group(0), 'Coalesce(msg, "-")', why='거절 미리보기: 사유만 (메일 서식이 사유 상자와 다시 신청 버튼을 만듦)')
s_ = mfiles[yname('scrAdmin')].decode('utf-8')
pat_can = re.compile(r'"방문 일정이 취소되었습니다".*?"다시 방문을 원하시면 새로 신청해 주세요\."', re.S)
m_ = pat_can.search(s_)
assert m_, '취소 미리보기 문구를 찾지 못함'
edit(A, m_.group(0), 'Coalesce(msg, "-")', why='취소 미리보기: 사유만')
old_subj = 'subj: Switch(gMailMode, "승인", "[방문 확정] ", "거절", "[방문 요청 결과] ", "[방문 일정 취소] ") & gSel.Company & If(gMailMode = "승인", " · " & gSel.DateKey & " " & gSel.ScheduleText, "")'
new_subj = ('subj: "[TDL] " & Switch(gMailMode, "승인", "방문 확정", "거절", "방문 거절", "일정 취소") & " · " & gSel.Company & " " & Month(gSel.VisitDate) & "/" & Day(gSel.VisitDate) & "(" & '
            + DOW.format(d='gSel.VisitDate') + ' & ") " & Left(gSel.Slot, 5)')
edit(A, old_subj, new_subj, why='메일 제목 규칙: [TDL] 상태 · 업체 날짜 시간')

# =====================================================================================================
# 5. 예약 관리 목록 머리: 처리 화면에 '일정 막기'(달력의 일)와 '새로고침'(보조 기능)이 주 행동처럼 놓여 있던 것을 정리
#    - 일정 막기는 날짜를 보며 하는 일이라 달력 화면(이 날 막기)에 이미 있음 → 이 화면에서는 뺌
#    - 수기 등록은 이 화면의 '만드는' 행동이라 제목 줄 오른쪽으로, 새로고침은 필터 줄 끝의 작은 글자로
# =====================================================================================================
delete(A, 'btnBlockOpen', '예약 관리의 일정 막기 버튼 삭제 (달력 화면에 있음)')
put_prop(A, 'lblAdmH', 'Size', '=18', '목록 제목 크기')
geo(A, 'lblAdmH', w=96)
geo(A, 'lblAdmSite', x=140, y=92, w=180)
put_prop(A, 'lblAdmSite', 'Size', '=12', '센터 이름 크기')
geo(A, 'btnManualOpen', x=330, y=82, w=114, h=32)
put_prop(A, 'btnManualOpen', 'Size', '=13', '수기 등록 크기')
btn_style(A, 'btnManualOpen', '=cSurface', '=cInk', '=cLine')
for nm, x in (('btnFltWait', 44), ('btnFltOk', 144), ('btnFltAll', 244)):
    geo(A, nm, x=x, y=138, w=100, h=32)
geo(A, 'btnAdmRefresh', x=352, y=138, w=92, h=32)
put_prop(A, 'btnAdmRefresh', 'Size', '=12', '새로고침 크기')
btn_style(A, 'btnAdmRefresh', '=Color.Transparent', '=cInk2')
geo(A, 'lblAdmRefAt', x=256, y=118, w=188, h=16)
put_prop(A, 'lblAdmRefAt', 'Size', '=12', '갱신 시각 크기')
put_prop(A, 'lblAdmRefAt', 'Align', '=Align.Right', '갱신 시각 오른쪽 정렬')

# 달력 위쪽 줄: 새로고침을 오른쪽 끝 작은 글자로, 갱신 시각은 그 아래
C = 'scrCalendar'
geo(C, 'btnCalRefresh', x=1230, y=74, w=112, h=30)
put_prop(C, 'btnCalRefresh', 'Size', '=12', '새로고침 크기')
btn_style(C, 'btnCalRefresh', '=Color.Transparent', '=cInk2')
geo(C, 'lblCalRefAt', x=1200, y=104, w=142, h=16)
put_prop(C, 'lblCalRefAt', 'Size', '=12', '갱신 시각 크기')
put_prop(C, 'lblCalRefAt', 'Align', '=Align.Right', '갱신 시각 오른쪽 정렬')

# 신청 단계: 고객 유형 버튼 글자 11 → 12
for nm in ('btnClientOld', 'btnClientNew', 'btnClientPartner'):
    put_prop('scrBook', nm, 'Size', '=12', f'{nm} 글자 크기')

# =====================================================================================================
# 6. 모든 화면 공통: 정보 글자(라벨)에 쓰던 가장 연한 회색(대비 2.4 : 1)을 한 단계 진한 회색으로
#    (가장 연한 회색은 입력 칸 안내 글자 · 비활성 버튼에만)
# =====================================================================================================
n_fix = 0
for nm in list(ms_order):
    if not (nm.replace('\\', '/').startswith('Src/scr') and nm.endswith('.pa.yaml')):
        continue
    t = mfiles[nm].decode('utf-8')
    hits = [m_ for m_ in re.finditer(r'^( *)Color: =cInk3\n', t, re.M) if 'Control: Label@' in t[t.rfind('Control: ', 0, m_.start()):t.rfind('Control: ', 0, m_.start()) + 40]]
    for m_ in reversed(hits):
        t = t[:m_.start()] + m_.group(1) + 'Color: =cInk2\n' + t[m_.end():]
    mfiles[nm] = t.encode('utf-8')
    n_fix += len(hits)
log.append(f'전체 화면: 연한 회색 글자 {n_fix}곳을 한 단계 진하게')
