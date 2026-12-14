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
# 신청 취소: 오른쪽 아래, 빨간 테두리 버튼 (주 행동 '링크' 와 구분되면서 놓치지 않게). 확인 단계에서는 빨간 채움
geo(M, 'btnMyCancel', x=1174, y=696, w=140, h=40)
put_prop(M, 'btnMyCancel', 'Size', '=14', '신청 취소 크기')
btn_style(M, 'btnMyCancel', '=If(locCancelAsk, cRed, cSurface)', '=If(locCancelAsk, cWhite, cRed)', '=cRed')
put_prop(M, 'btnMyCancel', 'HoverFill', '=If(locCancelAsk, cRed, cRedBg)', '신청 취소 올림 색')
put_prop(M, 'btnMyCancel', 'PressedFill', '=cRedBg', '신청 취소 누름 색')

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

# =====================================================================================================
# 7. 글자 · 색 · 입체감 (12/4)
#    - 한글은 기기 글꼴로 나와 앱에서 바꿀 수 없으므로, 숫자 · 영문만 별도 글꼴(FontNum)로 큰 숫자에 사용
#    - 큰 제목 · 숫자는 한 단계 진한 색(cInk0), 카드에는 아주 옅은 그림자(네모 모서리는 웹 디자인과 같게 유지)
# =====================================================================================================
ap = mfiles[yname('App')].decode('utf-8')
m_ = re.search(r'\n( *)cInk = ColorValue\([^\n]*\n', ap)
assert m_, 'cInk 색 정의를 찾지 못함'
ind = m_.group(1)
edit('App', m_.group(0), m_.group(0)
     + f'{ind}cInk0 = ColorValue("#1E2229");        // 큰 제목 · 숫자용 (본문 cInk 보다 한 단계 진함)\n'
     + f'{ind}FontNum = Font.Montserrat;            // 숫자 · 영문용 글꼴 (한글은 기기 글꼴). 목록에 없다는 오류가 나면 Font.\'Open Sans\' 등으로 바꾸면 전체가 따라감\n', why='cInk0 · FontNum 정의')
BIGNUM = [('scrMy', 'lblMyDay'), ('scrMy', 'lblMyCoBig'), ('scrMy', 'lblAttCount'), ('scrAdmin', 'lblAdmDay'), ('scrAdmin', 'lblAdmCoBig'),
          ('scrDone', 'lblDoneInfo'), ('scrBook', 'lblMonth'), ('scrCalendar', 'lblCalMonth'), ('scrCalendar', 'lblDayTitle')] + [('scrStats', f'kpiV{i}') for i in range(4)]
for scr_, c_ in BIGNUM:
    put_prop(scr_, c_, 'Font', '=FontNum', f'{c_}: 숫자 글꼴')
    if c_ not in ('lblMonth', 'lblCalMonth'):
        put_prop(scr_, c_, 'Color', '=cInk0', f'{c_}: 큰 글자는 한 단계 진하게')
for scr_, cards_ in (('scrBook', ('cardTour', 'cardDate', 'cardTime', 'cardHost', 'cardBiz', 'cardSum', 'cardForms')), ('scrDone', ('cardDone',)),
                     ('scrMy', ('cardMyList', 'cardMyDetail')), ('scrAdmin', ('cardAdmList', 'cardAdmDetail')), ('scrCalendar', ('cardCal', 'cardCalDay')), ('scrStats', ('cardStatFilter',))):
    for c_ in cards_:
        b_ = block(scr_, c_)
        y_ = int(re.search(r'^ *Y: =(-?\d+)\n', b_, re.M).group(1))
        sh = b_.replace(f'- {c_}:', f'- sh{c_[0].upper()}{c_[1:]}:', 1)
        sh = re.sub(r'^( *)Y: =-?\d+\n', lambda m: f'{m.group(1)}Y: ={y_ + 3}\n', sh, count=1, flags=re.M)
        for k_, v_ in (('Fill', '=RGBA(30, 34, 41, 0.07)'), ('BorderColor', '=Color.Transparent')):
            sh = re.sub(r'^( *)' + k_ + r': .*\n', lambda m: f'{m.group(1)}{k_}: {v_}\n', sh, count=1, flags=re.M)
        sh = re.sub(r'^( *)BorderThickness: .*\n', lambda m: f'{m.group(1)}BorderThickness: =0\n', sh, count=1, flags=re.M)
        edit(scr_, b_, sh + b_, why=f'{c_} 그림자')

# =====================================================================================================
# 8. 방문 신청: 단계 표시를 오른쪽 끝에 맞춰 연결선과 함께, 달 선택을 한 덩어리로
# =====================================================================================================
B = 'scrBook'
for i, (x_no, x_tx, w_tx) in enumerate([(882, 914, 84), (1058, 1090, 72), (1222, 1254, 88)], 1):
    geo(B, f'stepNo{i}', x=x_no, y=79, w=22, h=22)
    geo(B, f'stepTx{i}', x=x_tx, y=76, w=w_tx, h=28)
    put_prop(B, f'stepTx{i}', 'Size', '=14', f'단계 {i} 글자 크기')
    put_prop(B, f'stepTx{i}', 'FontWeight', f'=If(gStep = {i}, FontWeight.Semibold, FontWeight.Normal)', f'단계 {i}: 지금 단계만 굵게')
for i, x_ in ((1, 1014), (2, 1178)):
    clone(B, 'lineHost', f'lineStep{i}', f'stepTx{i}', {'X': f'={x_}', 'Y': '=89', 'Width': '=28', 'Height': '=2', 'Visible': '=true', 'Fill': f'=If(gStep > {i}, cPrimary, cLine)'}, f'단계 연결선 {i}')
put_prop(B, 'lblWarn', 'Size', '=12', '경고 문구 크기')
# 달 선택: ‹ 2026년 12월 › 한 덩어리 (네모, 테두리)
geo(B, 'btnMonthPrev', x=744, y=130, w=36, h=36)
geo(B, 'btnMonthNext', x=904, y=130, w=36, h=36)
clone(B, 'lineHost', 'recMonthBox', 'lblDateH', {'X': '=780', 'Y': '=130', 'Width': '=124', 'Height': '=36', 'Visible': '=true', 'Fill': '=cSurface', 'BorderColor': '=cLine', 'BorderThickness': '=1'}, '달 표시 상자')
geo(B, 'lblMonth', x=780, y=130, w=124, h=36)
put_prop(B, 'lblMonth', 'Align', '=Align.Center', '달 표시 가운데')
put_prop(B, 'lblMonth', 'Size', '=15', '달 표시 크기')
put_prop(B, 'lblMonth', 'FontWeight', '=FontWeight.Semibold', '달 표시 굵게')
for nm in ('btnMonthPrev', 'btnMonthNext'):
    btn_style(B, nm, '=cSurface', '=cInk', '=cLine')
    put_prop(B, nm, 'HoverFill', '=cSoft', f'{nm} 올림')

# =====================================================================================================
# 9. 달력: 범례(칩 색 · 왼쪽 띠 · EN/ZH) 삭제, 일정 막기를 위쪽 줄과 오른쪽 패널 아래에 눈에 띄게
# =====================================================================================================
C = 'scrCalendar'
for c_ in ('lineLeg', 'lblLegCap', 'tagL1', 'tagL2', 'tagL3', 'tagL4', 'tagL5', 'lblLegEn'):
    delete(C, c_, f'범례 {c_} 삭제 (과도한 정보)')
block_on = get_prop(C, 'btnDayBlock', 'OnSelect')
geo(C, 'galDay', h=480)
geo(C, 'btnDayBlock', x=1040, y=690, w=282, h=44)
put_prop(C, 'btnDayBlock', 'Size', '=14', '이 날 막기 크기')
put_prop(C, 'btnDayBlock', 'FontWeight', '=FontWeight.Semibold', '이 날 막기 굵게')
btn_style(C, 'btnDayBlock', '=cPrimary', '=cWhite')
put_prop(C, 'btnDayBlock', 'HoverFill', '=cPrimaryHover', '이 날 막기 올림')
put_prop(C, 'btnDayBlock', 'DisabledFill', '=cSoft', '이 날 막기 비활성 바탕')
put_prop(C, 'btnDayBlock', 'DisabledColor', '=cInk2', '이 날 막기 비활성 글자')
put_prop(C, 'btnDayBlock', 'DisplayMode', '=If(DateValue(gCalDay) < Today() || !(Weekday(DateValue(gCalDay), StartOfWeek.Monday) in [1, 3, 5]), DisplayMode.Disabled, DisplayMode.Edit)', '이 날 막기: 막을 수 없는 날은 비활성')
for nm, x_ in (('btnTfLab', 656), ('btnTfCenter', 810), ('btnTfComb', 964)):
    geo(C, nm, x=x_, w=150)
blk_top = block_on.replace('DateValue(gCalDay)', 'If(IsBlank(gCalDay) || DateValue(gCalDay) < Today(), NextOpDay, DateValue(gCalDay))')
assert 'NextOpDay' in blk_top
clone(C, 'btnDayBlock', 'btnCalBlock', 'btnTfComb', {'Text': '="일정 막기"', 'X': '=1124', 'Y': '=74', 'Width': '=100', 'Height': '=30', 'Size': '=13', 'OnSelect': blk_top,
                                                    'DisplayMode': '=DisplayMode.Edit'}, '위쪽 줄 일정 막기 버튼')
btn_style(C, 'btnCalBlock', '=cSurface', '=cPrimary', '=cPrimary')
put_prop(C, 'btnCalBlock', 'HoverFill', '=cRedBg', '일정 막기 올림')

# =====================================================================================================
# 10. 예약 관리 → 달력 연결 (같은 건의 날짜로 바로 이동)
# =====================================================================================================
vis_detail = get_prop(A, 'tagAdmDetail', 'Visible')
geo(A, 'lblAdmNo', w=330)
clone(A, 'btnAdmRefresh', 'btnAdmToCal', 'tagAdmDetail', {'Text': '="달력에서 보기 ›"', 'X': '=940', 'Y': '=96', 'Width': '=128', 'Height': '=28', 'Size': '=13', 'Visible': vis_detail,
                                                      'OnSelect': '=Set(gCalMonth, Date(Year(gSel.VisitDate), Month(gSel.VisitDate), 1)); Set(gCalDay, gSel.DateKey); Navigate(scrCalendar, ScreenTransition.None)'}, '달력에서 보기')
btn_style(A, 'btnAdmToCal', '=Color.Transparent', '=cPrimary')

# =====================================================================================================
# 11. 움직임 · 인포그래픽 (지금 있는 부품만: 사각형 · 글자 · 목록)
#   - 화면 전환 Fade, 목록 마우스 올림 Push, 데이터 읽는 동안 회전 표시, 버튼 올림 · 눌림 색 통일, 마우스 올림 설명
#   - 달력 칸 예약 수 농도, 통계 상태 비율 띠 · 이번 달 강조 · 평균선 · 요일 × 오전/오후 분포,
#     예약 관리 대기 n일째 · 참석자 제출 막대, 내 신청 D-day · 제출 막대, 방명록 별점 분포
# =====================================================================================================
LBL = {'Font': "=Font.'Segoe UI'", 'FontWeight': '=FontWeight.Normal', 'PaddingBottom': '=0', 'PaddingLeft': '=0', 'PaddingRight': '=0', 'PaddingTop': '=0'}
RECT = {'BorderColor': '=Color.Transparent', 'BorderThickness': '=0'}


def ctl_yaml(name, control, props, ind, children=None, variant=None):
    """새 컨트롤 YAML 한 덩어리 (ind = '- 이름:' 앞 공백 수)"""
    out = ' ' * ind + f'- {name}:\n' + ' ' * (ind + 4) + f'Control: {control}\n'
    if variant:
        out += ' ' * (ind + 4) + f'Variant: {variant}\n'
    out += ' ' * (ind + 4) + 'Properties:\n' + ''.join(fmt_prop(k, v, ind + 6) for k, v in props.items())
    if children:
        out += ' ' * (ind + 4) + 'Children:\n' + ''.join(children)
    return out


def lbl(name, ind, **p):
    return ctl_yaml(name, 'Label@2.5.1', {**LBL, **p}, ind)


def rect(name, ind, **p):
    return ctl_yaml(name, 'Rectangle@2.3.0', {**RECT, **p}, ind)


def gal(name, ind, children, **p):
    base = {'BorderThickness': '=0', 'Fill': '=Color.Transparent', 'ShowNavigation': '=false', 'ShowScrollbar': '=false', 'TemplateFill': '=Color.Transparent',
            'TemplatePadding': '=0'}
    variant = p.pop('Variant', 'Vertical')
    return ctl_yaml(name, 'Gallery@2.15.0', {**base, **p}, ind, children, variant=variant)


def after(screen, control, text, why):
    b = block(screen, control)
    edit(screen, b, b + text, why=why)


ALL_SCR = ['scrAdmin', 'scrBook', 'scrCalendar', 'scrData', 'scrDone', 'scrGuest', 'scrGuestAdmin', 'scrGuides', 'scrMy', 'scrStats']

# 11-1 화면 전환: 끊김 없이 겹쳐 바뀜
for s_ in ALL_SCR:
    n_ = mfiles[yname(s_)].decode('utf-8').count('ScreenTransition.None')
    if n_:
        edit(s_, 'ScreenTransition.None', 'ScreenTransition.Fade', count=n_, why=f'화면 전환 Fade {n_}곳')

# 11-2 데이터 읽는 동안 회전 표시 (빈 화면 대신)
for s_ in ('scrAdmin', 'scrCalendar', 'scrStats', 'scrMy', 'scrGuest', 'scrGuestAdmin', 'scrGuides', 'scrData'):
    head_ = f'  {s_}:\n    Properties:\n'
    edit(s_, head_, head_ + '      LoadingSpinner: =LoadingSpinner.Data\n      LoadingSpinnerColor: =cPrimary\n', why='로딩 회전 표시')

# 11-3 목록 항목 마우스 올림 시 살짝 밀림
for s_, g_ in (('scrAdmin', 'galAdm'), ('scrMy', 'galMy'), ('scrGuest', 'galGbLane')):
    put_prop(s_, g_, 'Transition', '=Transition.Push', f'{g_} 마우스 올림 효과')

# 11-4 버튼 올림 · 눌림 색: 바탕과 같아서 반응이 없던 버튼
for s_ in ALL_SCR:
    t_ = mfiles[yname(s_)].decode('utf-8')
    for m_ in re.finditer(r'^( *)- (\w+):\n\1    Control: Classic/Button', t_, re.M):
        nm = m_.group(2)
        b_ = block(s_, nm)
        if 'DisplayMode: =DisplayMode.View' in b_:
            continue
        f_ = re.search(r'^ *Fill: (.*)\n', b_, re.M)
        h_ = re.search(r'^ *HoverFill: (.*)\n', b_, re.M)
        if f_ and h_ and f_.group(1) == h_.group(1) and f_.group(1) in ('=cBg', '=cSurface'):
            put_prop(s_, nm, 'HoverFill', '=cSoft', f'{nm} 올림 색')
            put_prop(s_, nm, 'PressedFill', '=cLine', f'{nm} 눌림 색')

# 11-5 마우스 올림 설명
C = 'scrCalendar'
edit(C, 'Wait: CountRows(Filter(E, St = "대기"))}', 'Wait: CountRows(Filter(E, St = "대기")), B: CountRows(Filter(E, Tour <> "block"))}', why='달력 칸: 예약 수(막기 제외)')
put_prop(C, 'recDay', 'Tooltip', '=If(ThisItem.N = 0, "", "예약 " & ThisItem.B & "건 · 대기 " & ThisItem.Wait & "건" & If(ThisItem.N > ThisItem.B, " · 막기 " & (ThisItem.N - ThisItem.B) & "건", ""))', '달력 칸 설명')
put_prop(C, 'btnCalBlock', 'Tooltip', '="선택한 날(지났으면 다음 운영일)의 시간을 막아 신청을 받지 않습니다"', '일정 막기 설명')
put_prop(C, 'btnDayBlock', 'Tooltip', '="이 날의 시간을 막아 신청을 받지 않습니다"', '이 날 막기 설명')
KPI_TIP = ['선택 기간 방문일 기준 · 거절 · 취소 제외', '승인되었거나 방문을 마친 건', '승인 · 완료 ÷ (승인 · 완료 + 거절) · 대기 · 취소 제외',
           '실제 방문 인원(없으면 신청 인원) 합계']
for i, tip in enumerate(KPI_TIP):
    for c_ in (f'kpi{i}', f'kpiK{i}', f'kpiV{i}'):
        put_prop('scrStats', c_, 'Tooltip', f'="{tip}"', f'{c_} 설명')

# 11-6 달력 칸 농도: 예약이 많을수록 진한 남색 (선택한 날의 분홍과 구분)
put_prop(C, 'recDay', 'Fill', '=If(ThisItem.Key = gCalDay, cSel, If(ThisItem.Out || !(Weekday(ThisItem.D, StartOfWeek.Monday) in [1, 3, 5]) || ThisItem.Key in HolidayKeys.Value, cBg, '
         'If(ThisItem.B = 0, cSurface, RGBA(31, 108, 159, Min(ThisItem.B, 4) * 0.05))))  // [PA 전용] 예약 수 농도 · 웹에는 없음', '달력 칸 예약 수 농도')

# 11-7 통계: 이름 붙인 수식 (이번 달 강조 · 평균 · 상태 비율 · 요일 × 오전/오후)
ap = mfiles[yname('App')].decode('utf-8')
m_ = re.search(r'\n( *)TrendMax = [^\n]*\n', ap)
ind = m_.group(1)
NEW_F = [
    '// [PA 전용] 통계 인포그래픽(강조 달 · 평균선 · 상태 비율 띠 · 요일 × 오전/오후 분포) · 웹은 기간 × 지표 히트맵 표',
    'TrendHi = If(StatYear = Year(Today()), Month(Today()), First(SortByColumns(TrendRows, "v", SortOrder.Descending)).m);',
    'TrendAvg = With({r: Filter(TrendRows, !dim && (StatYear < Year(Today()) || m <= Month(Today())))}, If(IsEmpty(r), 0, Average(r, v)));',
    'MixOk = CountIf(colStat, Status = "승인" || Status = "완료");',
    'MixWait = CountIf(colStat, Status = "대기");',
    'MixRej = CountIf(colStat, Status = "거절");',
    'MixCan = CountIf(colStat, Status = "취소");',
    'MixTotal = Max(1, MixOk + MixWait + MixRej + MixCan);',
    'HeatRows = ForAll(Sequence(10), With({wd: Mod(Value - 1, 5) + 1, pm: Value > 5}, {wd: wd, pm: pm, n: CountRows(Filter(StatBase, Weekday(VisitDate, StartOfWeek.Monday) = wd && '
    'With({s: Min(If(CFrom >= 0, CFrom, 9999), If(LFrom >= 0, LFrom, 9999), If(MFrom >= 0, MFrom, 9999))}, s < 9999 && (s >= 720) = pm)))}));',
    'HeatMax = Max(1, Max(HeatRows, n));',
]
edit('App', m_.group(0), m_.group(0) + ''.join(ind + l + '\n' for l in NEW_F), why='통계 인포그래픽 이름 붙인 수식')

T = 'scrStats'
put_prop(T, 'recTrBar', 'Fill', '=If(ThisItem.dim, cBarDim, If(ThisItem.m = TrendHi, cPrimary, RGBA(167, 43, 43, 0.45)))  // [PA 전용] 이번 달(지난해는 가장 많은 달)만 진하게 · 웹에는 없음',
         '추이: 이번 달 강조')
put_prop(T, 'lblTrVal', 'Color', '=If(ThisItem.dim, cInk3, If(ThisItem.m = TrendHi, cPrimary, cInk2))', '추이 값: 강조 달 색')
put_prop(T, 'lblTrVal', 'FontWeight', '=If(ThisItem.m = TrendHi, FontWeight.Bold, FontWeight.Semibold)', '추이 값: 강조 달 굵게')
AVG_Y = '50 + 290 - Round(TrendAvg / Max(1, TrendMax) * 230, 0)'
after(T, 'galTrend',
      rect('lineTrAvg', 12, X='=20', Y=f'={AVG_Y}', Width='=820', Height='=1', Fill='=cInk2', Visible='=TrendAvg > 0  // [PA 전용] 월 평균선 · 웹에는 없음')
      + lbl('lblTrAvg', 12, Text='="월 평균 " & Text(TrendAvg, "0.0") & "건"', X='=700', Y=f'={AVG_Y} - 18', Width='=140', Height='=16', Align='=Align.Right', Color='=cInk2',
            Size='=11', Visible='=TrendAvg > 0'), '추이: 월 평균선')
# 상태 비율 띠 (선택 기간 전체 신청)
seg, xs = [], '0'
for i, (k_, v_, c_) in enumerate((('승인 · 완료', 'MixOk', 'cGreen'), ('대기', 'MixWait', 'cYellow'), ('거절', 'MixRej', 'cPrimary'), ('취소', 'MixCan', 'cBarDim'))):
    seg.append(rect(f'recMix{i}', 12, X=f'=20 + Round(820 * ({xs}) / MixTotal, 0)', Y='=392', Width=f'=Round(820 * {v_} / MixTotal, 0)', Height='=10', Fill=f'={c_}',
                    Visible=f'={v_} > 0' + ('  // [PA 전용] 상태 비율 띠 · 웹에는 없음' if i == 0 else '')))
    seg.append(lbl(f'lblMix{i}', 12, Text=f'="■ {k_} " & {v_} & "건 (" & Round({v_} / MixTotal * 100, 0) & "%)"', X=f'={20 + i * 205}', Y='=408', Width='=200', Height='=18',
                   Color=f'={c_ if c_ != "cBarDim" else "cInk2"}', Size='=12'))
    xs += f' + {v_}'
after(T, 'lineTrAvg', ''.join(seg), '통계: 상태 비율 띠')
set_prop(T, 'lblTrendFoot', 'Text', '="막대 = 월별 신청 건수 (거절 · 취소 제외) · 아래 띠 = 선택 기간 전체 신청의 상태 비율"', '추이 설명 문구')
# 요일 × 오전/오후 분포 (통계 맨 아래 카드)
set_prop(T, 'galStatPage', 'TemplateSize', '=2156', '통계 길이 늘림 (분포 카드)')
HY = 1936
cells = [rect('recHeat', 18, X='=0', Y='=0', Width='=Parent.TemplateWidth - 6', Height='=44',
              Fill='=If(ThisItem.n = 0, cSoft, RGBA(31, 108, 159, 0.15 + 0.75 * ThisItem.n / HeatMax))',
              Tooltip='=Mid("월화수목금", ThisItem.wd, 1) & "요일 " & If(ThisItem.pm, "오후", "오전") & " · " & ThisItem.n & "건"'),
         lbl('lblHeatN', 18, Text='=If(ThisItem.n = 0, "", Text(ThisItem.n))', X='=0', Y='=0', Width='=Parent.TemplateWidth - 6', Height='=44', Align='=Align.Center',
             Color='=If(ThisItem.n / HeatMax > 0.5, cWhite, cInk)', Font='=FontNum', FontWeight='=FontWeight.Semibold', Size='=14')]
heads = [lbl('lblHeatWd', 18, Text='=ThisItem.Value', X='=0', Y='=0', Width='=Parent.TemplateWidth - 6', Height='=20', Align='=Align.Center', Color='=cInk2', Size='=12')]
rows_ = ''.join(lbl(f'lblHeatRow{i}', 12, Text=f'="{t_}"', X='=20', Y=f'={HY + 92 + i * 50}', Width='=80', Height='=44', Color='=cInk2', Size='=12') for i, t_ in enumerate(('오전', '오후')))
after(T, 'galPartner',
      rect('cardHeat', 12, X='=0', Y=f'={HY}', Width='=1318', Height='=200', BorderColor='=cLine', BorderThickness='=1', Fill='=cSurface')
      + lbl('lblHeatH', 12, Text='="요일 · 시간대별 방문"', X='=20', Y=f'={HY + 16}', Width='=400', Height='=24', Color='=cInk', FontWeight='=FontWeight.Semibold', Size='=15')
      + lbl('lblHeatSub', 12, Text='="선택 기간 · 거절 · 취소 제외 · 진할수록 많음"', X='=20', Y=f'={HY + 42}', Width='=600', Height='=18', Color='=cInk2', Size='=12')
      + gal('galHeatHead', 12, heads, Variant='Horizontal', Items='=["월", "화", "수", "목", "금"]', X='=100', Y=f'={HY + 68}', Width='=900', Height='=20', TemplateSize='=180',
            WrapCount='=1')
      + rows_
      + gal('galHeat', 12, cells, Items='=HeatRows  // [PA 전용] 요일 × 오전/오후 분포 · 웹은 기간 × 지표 히트맵', X='=100', Y=f'={HY + 92}', Width='=900', Height='=100',
            TemplateSize='=50', WrapCount='=5')
      + lbl('lblHeatTop', 12, Text='=With({t: First(SortByColumns(HeatRows, "n", SortOrder.Descending))}, If(t.n = 0, "", "가장 많은 때" & Char(10) & Mid("월화수목금", t.wd, 1) & "요일 " & If(t.pm, "오후", "오전") & " · " & t.n & "건"))',
            X='=1030', Y=f'={HY + 92}', Width='=270', Height='=60', Color='=cInk', FontWeight='=FontWeight.Semibold', Size='=14'),
      '통계: 요일 × 오전/오후 분포 카드')

# 11-8 예약 관리 목록: 대기 n일째 · 참석자 제출 막대
A = 'scrAdmin'
ATT = 'If(gAttCntOk, CountRows(Filter(colAttCnt, No = ThisItem.Title)), Coalesce(ThisItem.AttendeeCount, 0))'
after(A, 'recAdmDiv',
      rect('recAdmAttBg', 12, X='=90', Y='=104', Width='=200', Height='=4', Fill='=cLine',
           Visible='=ThisItem.Status in ["대기", "승인"] && Coalesce(ThisItem.ExpectedHeadcount, 0) > 0  // [PA 전용] 참석자 제출 진행 막대 · 웹에는 없음')
      + rect('recAdmAtt', 12, X='=90', Y='=104', Width=f'=Round(200 * Min(1, {ATT} / Max(1, Coalesce(ThisItem.ExpectedHeadcount, 0))), 0)', Height='=4',
             Fill=f'=If({ATT} >= Coalesce(ThisItem.ExpectedHeadcount, 0), cGreen, cBlue)', Visible='=ThisItem.Status in ["대기", "승인"] && Coalesce(ThisItem.ExpectedHeadcount, 0) > 0')
      + lbl('lblAdmAge', 12, Text='=With({d: DateDiff(DateValue(Text(ThisItem.Created, "yyyy-mm-dd")), Today(), TimeUnit.Days)}, If(d <= 0, "오늘 접수", "대기 " & d & "일째"))',
            X='=296', Y='=97', Width='=90', Height='=18', Align='=Align.Right', Size='=11', FontWeight='=FontWeight.Semibold',
            Color='=If(DateDiff(DateValue(Text(ThisItem.Created, "yyyy-mm-dd")), Today(), TimeUnit.Days) >= 3, cPrimary, cInk2)',
            Visible='=ThisItem.Status = "대기" && !IsBlank(ThisItem.Created)  // [PA 전용] 대기 n일째 (3일 넘으면 빨강) · 웹에는 없음'),
      '예약 관리 목록: 제출 막대 · 대기 일수')

# 11-9 내 신청 목록: D-day · 참석자 제출 막대
geo(M, 'lblMyCo', w=300)
geo(M, 'lblMySub', w=224)
MY_ON = 'ThisItem.Status in ["대기", "승인"]'
after(M, 'recMyDiv',
      lbl('lblMyDday', 12, Text='=With({d: DateDiff(Today(), ThisItem.VisitDate, TimeUnit.Days)}, If(d = 0, "오늘", "D-" & d))', X='=396', Y='=16', Width='=68', Height='=22',
          Align='=Align.Right', Font='=FontNum', FontWeight='=FontWeight.Bold', Size='=13',
          Color='=If(DateDiff(Today(), ThisItem.VisitDate, TimeUnit.Days) <= 3, cPrimary, cInk2)',
          Visible=f'={MY_ON} && ThisItem.VisitDate >= Today()  // [PA 전용] 방문까지 남은 날 · 웹은 관리자 상세에만 D-day')
      + rect('recMyAttBg', 12, X='=320', Y='=74', Width='=144', Height='=4', Fill='=cLine',
             Visible=f'={MY_ON} && Coalesce(ThisItem.ExpectedHeadcount, 0) > 0  // [PA 전용] 참석자 제출 진행 막대 · 웹에는 없음')
      + rect('recMyAtt', 12, X='=320', Y='=74', Width='=Round(144 * Min(1, Coalesce(ThisItem.AttendeeCount, 0) / Max(1, Coalesce(ThisItem.ExpectedHeadcount, 0))), 0)', Height='=4',
             Fill='=If(Coalesce(ThisItem.AttendeeCount, 0) >= Coalesce(ThisItem.ExpectedHeadcount, 0), cGreen, cBlue)',
             Visible=f'={MY_ON} && Coalesce(ThisItem.ExpectedHeadcount, 0) > 0'),
      '내 신청 목록: D-day · 제출 막대')

# 11-10 방명록: 별점 분포 (평균 옆)
dist = [lbl('lblGbDistS', 12, Text='=ThisItem.s & "점"', X='=0', Y='=0', Width='=30', Height='=16', Color='=cInk2', Size='=11'),
        rect('recGbDistBg', 12, X='=34', Y='=5', Width='=180', Height='=6', Fill='=cSoft'),
        rect('recGbDist', 12, X='=34', Y='=5', Width='=Round(180 * ThisItem.n / Max(1, CountRows(colGbPublic)), 0)', Height='=6', Fill='=cStar'),
        lbl('lblGbDistN', 12, Text='=ThisItem.n', X='=220', Y='=0', Width='=40', Height='=16', Color='=cInk2', Size='=11', Font='=FontNum')]
after('scrGuest', 'galGbAvgStars',
      gal('galGbDist', 6, dist, Items='=ForAll(Sequence(5), {s: 6 - Value, n: CountIf(colGbPublic, Rating = 6 - Value)})  // [PA 전용] 별점 분포 · 웹에는 없음',
          X='=1060', Y='=92', Width='=262', Height='=82', TemplateSize='=16', WrapCount='=1'),
      '방명록: 별점 분포')

# =====================================================================================================
# 12. 그림(Image) 부품: 로고 · KPI 추이선 · 신청 완료 체크 (SVG 자체 애니메이션, 타이머 없음)
#   그림 부품 정의(templates/image_2.2.3.json)는 Microsoft PowerApps-Language-Tooling 공개 시험 앱(MIT)에서 가져옴
# =====================================================================================================
import base64 as _b64
_TOOLS = os.path.dirname(os.path.abspath(__file__))
tpl_name = next(n for n in ms_order if n.replace('\\', '/') == 'References/Templates.json')
_raw = mfiles[tpl_name]
_bom = _raw.startswith(b'\xef\xbb\xbf')
_tj = json.loads(_raw.decode('utf-8-sig'))
if not any(t['Name'] == 'image' for t in _tj['UsedTemplates']):
    _tj['UsedTemplates'].append(json.load(open(os.path.join(_TOOLS, 'templates', 'image_2.2.3.json'), encoding='utf-8')))
    mfiles[tpl_name] = (b'\xef\xbb\xbf' if _bom else b'') + json.dumps(_tj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    log.append('References/Templates.json: 그림(Image 2.2.3) 부품 등록')

IMG = {'BorderThickness': '=0', 'ImagePosition': '=ImagePosition.Fit'}


def img(name, ind, **p):
    return ctl_yaml(name, 'Image@2.2.3', {**IMG, **p}, ind)


# 12-1 이름 붙인 수식: 로고 · 체크 그림 · KPI 추이선
# 12/14 로고는 LAB 줄을 뺀 TDL 글자만 (tools/templates/tdl-wordmark-light.png = public/tdl-logo-light.png 위 162 줄)
_logo = _b64.b64encode(open(os.path.join(_TOOLS, 'templates', 'tdl-wordmark-light.png'), 'rb').read()).decode()
ap = mfiles[yname('App')].decode('utf-8')
m_ = re.search(r'\n( *)HeatMax = [^\n]*\n', ap)
ind = m_.group(1)
SPN = 'If(StatYear = Year(Today()), Month(Today()), 12)'


def spark(name, val):
    """12개월 값으로 그린 추이선 SVG (선이 왼쪽부터 그려지고 면이 뒤따라 나타남)"""
    pts = (f'Concat(ForAll(Sequence({SPN}), With({{v: {val}}}, {{t: Text(4 + (Value - 1) * 96 / Max(1, {SPN} - 1), "0.0") & "," & Text(40 - v / Max(1, mx) * 34, "0.0")}})), t, " ")')
    last = f'With({{v: With({{Value: {SPN}}}, {val})}}, Text(40 - v / Max(1, mx) * 34, "0.0"))'
    return (f'{name} = With({{mx: Max(ForAll(Sequence({SPN}), {{v: {val}}}), v)}}, With({{p: {pts}}}, "data:image/svg+xml;utf8," & EncodeUrl('
            f'"<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 104 44\'>'
            f'<polygon points=\'4,40 " & p & " 100,40\' fill=\'rgba(167,43,43,0.10)\' opacity=\'0\'><animate attributeName=\'opacity\' from=\'0\' to=\'1\' begin=\'0.5s\' dur=\'0.5s\' fill=\'freeze\'/></polygon>'
            f'<polyline points=\'" & p & "\' fill=\'none\' stroke=\'rgb(167,43,43)\' stroke-width=\'2\' stroke-linejoin=\'round\' stroke-linecap=\'round\' pathLength=\'100\' stroke-dasharray=\'100\' stroke-dashoffset=\'100\'>'
            f'<animate attributeName=\'stroke-dashoffset\' from=\'100\' to=\'0\' dur=\'0.9s\' fill=\'freeze\'/></polyline>'
            f'<circle cx=\'100\' cy=\'" & {last} & "\' r=\'3\' fill=\'rgb(167,43,43)\' opacity=\'0\'><animate attributeName=\'opacity\' from=\'0\' to=\'1\' begin=\'0.8s\' dur=\'0.2s\' fill=\'freeze\'/></circle></svg>")));')


NEW_F2 = [
    '// [PA 전용] 그림 부품용: 머리말 로고(TDL 글자만, 웹 로고에서 LAB 줄을 뺌), 통계 KPI 12개월 추이선, 신청 완료 체크 그림 · 웹은 로고 그림만 같음',
    f'LogoLight = "data:image/png;base64,{_logo}";',
    spark('Spark0', 'CountIf(StatYearBase, Month(VisitDate) = Value)'),
    spark('Spark1', 'CountIf(StatYearBase, Month(VisitDate) = Value && (Status = "승인" || Status = "완료"))'),
    spark('Spark3', 'Sum(Filter(StatYearBase, Month(VisitDate) = Value), Coalesce(ActualHeadcount, ExpectedHeadcount))'),
    'DoneCheckSvg = "data:image/svg+xml;utf8," & EncodeUrl("<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 64 64\'>'
    '<circle cx=\'32\' cy=\'32\' r=\'30\' fill=\'rgb(235,251,238)\'/>'
    '<circle cx=\'32\' cy=\'32\' r=\'30\' fill=\'none\' stroke=\'rgb(43,138,62)\' stroke-width=\'3\' pathLength=\'100\' stroke-dasharray=\'100\' stroke-dashoffset=\'100\' transform=\'rotate(-90 32 32)\'>'
    '<animate attributeName=\'stroke-dashoffset\' from=\'100\' to=\'0\' dur=\'0.6s\' fill=\'freeze\'/></circle>'
    '<path d=\'M20 33 L28 41 L44 24\' fill=\'none\' stroke=\'rgb(43,138,62)\' stroke-width=\'4\' stroke-linecap=\'round\' stroke-linejoin=\'round\' pathLength=\'100\' stroke-dasharray=\'100\' stroke-dashoffset=\'100\'>'
    '<animate attributeName=\'stroke-dashoffset\' from=\'100\' to=\'0\' begin=\'0.5s\' dur=\'0.35s\' fill=\'freeze\'/></path></svg>");',
]
edit('App', m_.group(0), m_.group(0) + ''.join(ind + l + '\n' for l in NEW_F2), why='그림 부품용 이름 붙인 수식 (로고 · 추이선 · 체크)')

# 12-2 머리말 로고 (모든 화면, 'TDL LAB' 글자 대신)
for s_ in ALL_SCR:
    t_ = mfiles[yname(s_)].decode('utf-8')
    nm = re.search(r'- (hdrTitle\w+):\n', t_).group(1)
    after(s_, nm, img('imgLogo' + nm[len('hdrTitle'):], 6, Image='=LogoLight  // [PA 전용] 로고는 TDL 글자만(웹 로고에서 LAB 줄을 뺌, 3개 센터 예약이라서) · 웹은 TDL LAB 로고', X='=24', Y='=13', Width='=75', Height='=30',
                      Tooltip='="TDL · Tech Driven Logistics"'), f'{nm} → 로고 그림')
    delete(s_, nm, f'{nm} 글자 삭제')

# 12-3 통계 KPI 카드 오른쪽 위 12개월 추이선 (신청 건수 · 승인 · 방문 인원)
for i, x_ in ((0, 24), (1, 358), (3, 1026)):
    geo('scrStats', f'kpiK{i}', w=160)
    geo('scrStats', f'kpiV{i}', w=160)
    after('scrStats', f'kpiV{i}', img(f'imgSpark{i}', 6, Image=f'=Spark{i}  // [PA 전용] 올해 12개월 추이선 · 웹에는 없음', X=f'={x_ + 200}', Y='=146', Width='=104', Height='=44',
                                      Tooltip=f'=StatYear & "년 월별 추이"', Visible='=gStatPeriod <> "all"'), f'KPI {i} 추이선')

# 12-4 신청 완료: 체크 표시가 그려지며 나타남
put_prop('scrDone', 'tagOk', 'Visible', '=false', '체크 버튼 숨김 (그림으로 바꿈)')
after('scrDone', 'tagOk', img('imgDoneCheck', 6, Image='=DoneCheckSvg  // [PA 전용] 체크가 그려지며 나타남 · 웹은 정지 아이콘', X='=651', Y='=132', Width='=64', Height='=64'), '신청 완료 체크 그림')

# =====================================================================================================
# 13. 예약 한 화면: 위(스크롤 없이) = 작은 달력 + 그날 예약 · 예약 목록 · 선택 건 요약과 승인 버튼, 아래(스크롤) = 참석자 명단 · 메모
#   메뉴 '예약 관리' + '달력' → '예약' 하나. 큰 달력(scrCalendar)은 '큰 달력 ›' 링크로 남김 (막기 풀기 · 칩 보기)
#   스크롤 영역 부품 정의(templates/groupContainer_1.3.0.json)도 Microsoft 공개 시험 앱에서 가져옴
# =====================================================================================================
_tj = json.loads(mfiles[tpl_name].decode('utf-8-sig'))
if not any(t['Name'] == 'groupContainer' for t in _tj['UsedTemplates']):
    _tj['UsedTemplates'].append(json.load(open(os.path.join(_TOOLS, 'templates', 'groupContainer_1.3.0.json'), encoding='utf-8')))
    mfiles[tpl_name] = (b'\xef\xbb\xbf' if _bom else b'') + json.dumps(_tj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    log.append('References/Templates.json: 스크롤 영역(groupContainer 1.3.0) 부품 등록')


def btn(name, ind, text, fill='=cSurface', color='=cInk', border=None, **p):
    base = {'Text': text, 'BorderColor': border or '=Color.Transparent', 'BorderThickness': '=1' if border else '=0', 'Color': color, 'DisabledColor': '=cInk3',
            'DisabledFill': '=cSoft', 'Fill': fill, 'Font': "=Font.'Segoe UI'", 'FontWeight': '=FontWeight.Semibold', 'HoverColor': color,
            'HoverFill': '=cSoft' if fill in ('=cSurface', '=Color.Transparent') else fill, 'PaddingBottom': '=0', 'PaddingLeft': '=4', 'PaddingRight': '=4', 'PaddingTop': '=0',
            'PressedColor': color, 'PressedFill': '=cLine' if fill in ('=cSurface', '=Color.Transparent') else fill, 'RadiusBottomLeft': '=2', 'RadiusBottomRight': '=2',
            'RadiusTopLeft': '=2', 'RadiusTopRight': '=2', 'Size': '=13'}
    return ctl_yaml(name, 'Classic/Button@2.2.0', {**base, **p}, ind)


def pill(name, ind, st, **p):
    sty = f'LookUp(StatusStyle, S = {st})'
    return btn(name, ind, f'={st}', fill=f'={sty}.Bg', color=f'={sty}.Fg', DisplayMode='=DisplayMode.View', DisabledFill=f'={sty}.Bg', DisabledColor=f'={sty}.Fg',
               HoverFill=f'={sty}.Bg', PressedFill=f'={sty}.Bg', Size='=11', PaddingLeft='=0', PaddingRight='=0', **p)


A = 'scrAdmin'
SEL = '!IsBlank(gSel)'
# 선택 건 표시 조건: 목록 필터에 없어도(달력에서 고른 건) 보이게
_t = mfiles[yname(A)].decode('utf-8')
_old = '(!IsBlank(gSel) && CountRows(Filter(galAdm.AllItems, Title = gSel.Title)) > 0)'
edit(A, _old, f'({SEL})', count=_t.count(_old), why='선택 건 표시 조건: 달력에서 고른 건도')
delete(A, 'btnAdmToCal', '달력에서 보기 삭제 (같은 화면에 달력)')

# 이름 붙인 수식: 달력에 쓸 그 달 예약 · 막기
ap = mfiles[yname('App')].decode('utf-8')
m_ = re.search(r'\n( *)PendingCount = [^\n]*\n', ap)
ind = m_.group(1)
edit('App', m_.group(0), m_.group(0) + ind + '// [PA 전용] 예약 화면 작은 달력 (예약 관리 + 달력 한 화면) · 웹은 예약 관리와 달력이 탭으로 나뉨\n'
     + ind + 'AdmMonthReqs = Filter(SiteReqs, StartsWith(DateKey, Text(gAdmMonth, "yyyy-mm")) && !(Status in ["거절", "취소"]));\n'
     + ind + 'AdmMonthBlocks = Filter(TourBusy, MonthKey = Text(gAdmMonth, "yyyy-mm") && Kind = "막힘");\n'
     + ind + 'AdmDayReqs = Sort(Filter(SiteReqs, DateKey = gAdmDay && !(Status in ["거절", "취소"])), Slot, SortOrder.Ascending);\n', why='예약 화면 달력 수식')

# 화면 열 때: 달력 달 · 날짜 (고른 건이 있으면 그 날로)
_t = mfiles[yname(A)].decode('utf-8')
_m = re.search(r'(  scrAdmin:\n    Properties:\n(?:      .*\n)*?      OnVisible: \|-\n)((?:        .*\n)+)', _t)
_body = _m.group(2).rstrip('\n')
_add = ('\n        // [PA 전용] 작은 달력: 처음엔 이번 달 오늘, 고른 예약이 있으면 그 날로 · 웹은 달력 탭이 따로 있음\n'
        '        If(IsBlank(gAdmMonth), Set(gAdmMonth, Date(Year(Today()), Month(Today()), 1)); Set(gAdmDay, Text(Today(), "yyyy-mm-dd")));\n'
        '        If(!IsBlank(gSel), Set(gAdmDay, gSel.DateKey); Set(gAdmMonth, Date(Year(gSel.VisitDate), Month(gSel.VisitDate), 1)))\n')
edit(A, _m.group(0), _m.group(1) + _body + ';' + _add, why='화면 열 때 작은 달력 위치')

# ---------- 가운데: 예약 목록 (작게) ----------
geo(A, 'shCardAdmList', x=480, y=19, w=400, h=624)
geo(A, 'cardAdmList', x=480, y=16, w=400, h=624)
geo(A, 'lblAdmH', x=500, y=28, w=90, h=26)
set_prop(A, 'lblAdmH', 'Text', '="예약 목록"', '목록 제목')
geo(A, 'lblAdmSite', x=590, y=33, w=164, h=18)
put_prop(A, 'lblAdmSite', 'Size', '=11', '센터 표시 작게')
geo(A, 'btnManualOpen', x=760, y=26, w=100, h=30)
for nm, x_ in (('btnFltWait', 500), ('btnFltOk', 580), ('btnFltAll', 660)):
    geo(A, nm, x=x_, y=64, w=78, h=30)
    put_prop(A, nm, 'Size', '=12', f'{nm} 글자')
geo(A, 'txtAdmSearch', x=500, y=102, w=360, h=34)
geo(A, 'lblAdmRefAt', x=500, y=604, w=260, h=16)
geo(A, 'btnAdmRefresh', x=780, y=598, w=80, h=26)
geo(A, 'galAdm', x=500, y=146, w=360, h=446)
put_prop(A, 'galAdm', 'TemplateSize', '=88', '목록 항목 높이 줄임')
_gi = get_prop(A, 'galAdm', 'Items')
set_prop(A, 'galAdm', 'Items', _gi.replace('IsBlank(txtAdmSearch.Text) ||', '(!gAdmDayOnly || DateKey = gAdmDay) && (IsBlank(txtAdmSearch.Text) ||', 1).replace(
    'txtAdmSearch.Text in HostName', 'txtAdmSearch.Text in HostName)', 1), '목록: 그 날만 보기')
set_prop(A, 'galAdm', 'OnSelect', '=Set(gSel, ThisItem); Set(gAdmDay, ThisItem.DateKey); Set(gAdmMonth, Date(Year(ThisItem.VisitDate), Month(ThisItem.VisitDate), 1))',
         '목록에서 고르면 달력도 그 날로')
for nm, g_ in (('recAdm', dict(x=0, y=0, w=360, h=88)), ('recAdmBar', dict(h=88)), ('recAdmDate', dict(x=12, y=16, w=44, h=56)), ('lblAdmMon', dict(x=12, y=20, w=44, h=14)),
               ('lblAdmDay', dict(x=12, y=36, w=44, h=30)), ('recAdmDiv', dict(y=87, w=360)), ('lblAdmCo', dict(x=68, y=10, w=200, h=24)), ('lblAdmWhen', dict(x=68, y=34, w=200, h=20)),
               ('lblAdmSub', dict(x=184, y=60, w=100, h=16)), ('tagAdm', dict(x=290, y=10, w=58, h=22)), ('lblAdmAge', dict(x=258, y=36, w=90, h=18)),
               ('recAdmAttBg', dict(x=68, y=67, w=108, h=4)), ('recAdmAtt', dict(x=68, y=67, h=4))):
    geo(A, nm, **g_)
for nm, sz in (('lblAdmMon', 10), ('lblAdmDay', 20), ('lblAdmCo', 14), ('lblAdmWhen', 12), ('lblAdmSub', 11), ('tagAdm', 11)):
    put_prop(A, nm, 'Size', f'={sz}', f'{nm} 글자 크기')
set_prop(A, 'lblAdmSub', 'Text', f'="참석자 " & {ATT} & "/" & Coalesce(ThisItem.ExpectedHeadcount, 0)', '목록: 참석자 수만 (담당자는 오른쪽 요약에)')
set_prop(A, 'recAdmAtt', 'Width', f'=Round(108 * Min(1, {ATT} / Max(1, Coalesce(ThisItem.ExpectedHeadcount, 0))), 0)', '제출 막대 폭')
put_prop(A, 'lblAdmAge', 'Y', '=38', '대기 일수 위치')
after(A, 'btnFltAll', btn('btnAdmDayOnly', 6, '=Month(DateValue(gAdmDay)) & "/" & Day(DateValue(gAdmDay)) & If(gAdmDayOnly, "만 ×", "만 보기")',
                          fill='=If(gAdmDayOnly, cInk, cSurface)', color='=If(gAdmDayOnly, cWhite, cInk)', border='=cLine', X='=760', Y='=64', Width='=100', Height='=30', Size='=12',
                          HoverFill='=If(gAdmDayOnly, cInk, cSoft)', PressedFill='=If(gAdmDayOnly, cInk, cLine)',
                          OnSelect='=Set(gAdmDayOnly, !gAdmDayOnly)  // [PA 전용] 달력에서 고른 날만 목록에 · 웹에는 없음', Visible='=!IsBlank(gAdmDay)'), '목록: 그 날만 보기 버튼')

# ---------- 오른쪽: 선택 건 요약 + 승인 ----------
geo(A, 'shCardAdmDetail', x=896, y=19, w=446, h=624)
geo(A, 'cardAdmDetail', x=896, y=16, w=446, h=624)
geo(A, 'tagAdmDetail', x=920, y=36, w=84, h=26)
geo(A, 'lblAdmNo', x=1010, y=40, w=308, h=18)
put_prop(A, 'lblAdmNo', 'Align', '=Align.Right', '신청번호 오른쪽')
put_prop(A, 'lblAdmNo', 'Size', '=11', '신청번호 작게')
geo(A, 'lblAdmCoBig', x=920, y=74, w=300, h=36)
set_prop(A, 'lblAdmCoBig', 'Text', '=Month(gSel.VisitDate) & "월 " & Day(gSel.VisitDate) & "일 (" & ' + DOW.format(d='gSel.VisitDate') + ' & ")"', '요약: 날짜만 크게')
put_prop(A, 'lblAdmCoBig', 'Size', '=24', '날짜 크기')
geo(A, 'lblAdmTour', x=920, y=114, w=398, h=24)
set_prop(A, 'lblAdmTour', 'Text', '=gSel.Company', '요약: 업체')
put_prop(A, 'lblAdmTour', 'Size', '=16', '업체 크기')
put_prop(A, 'lblAdmTour', 'FontWeight', '=FontWeight.Semibold', '업체 굵게')
put_prop(A, 'lblAdmTour', 'Color', '=cInk', '업체 색')
geo(A, 'recAdmLine', x=920, y=172, w=398)
geo(A, 'ar3K', x=920, y=180, w=76, h=24)
geo(A, 'ar3V', x=1000, y=180, w=318, h=24)
geo(A, 'ar5K', x=920, y=232, w=76, h=24)
geo(A, 'ar5V', x=1000, y=232, w=318, h=48)
geo(A, 'ar8K', x=920, y=308, w=76, h=24)
geo(A, 'ar8V', x=1000, y=308, w=318, h=24)
BOTH = 'If(gSel.ForMain = "Y" && gSel.ForMtv = "Y", 26, 0)'
geo(A, 'arK9', x=920, y=f'=308 + {BOTH}', w=76, h=24)
geo(A, 'arV9', x=1000, y=f'=308 + {BOTH}', w=318, h=40)
for c_ in ('ar3K', 'ar3V', 'ar5K', 'ar5V', 'ar8K', 'ar8V', 'arK9', 'arV9'):
    put_prop(A, c_, 'Size', '=12', f'{c_} 글자')
set_prop(A, 'arK9', 'Text', '="사전 정보"', '사전 정보')
GATT = 'If(gAttCntOk, CountRows(Filter(colAttCnt, No = gSel.Title)), Coalesce(gSel.AttendeeCount, 0))'
GEXP = 'Coalesce(gSel.ExpectedHeadcount, 0)'
after(A, 'lblAdmTour',
      lbl('lblAdmSched', 6, Text='=gSel.ScheduleText & " · " & gSel.TourName', X='=920', Y='=142', Width='=398', Height='=20', Color='=cInk2', Size='=13', Visible=f'={SEL}')
      + lbl('lblAdmDday', 6, Text='=With({d: DateDiff(Today(), gSel.VisitDate, TimeUnit.Days)}, If(d = 0, "오늘", If(d > 0, "D-" & d, "")))', X='=1220', Y='=78', Width='=98', Height='=30',
            Align='=Align.Right', Font='=FontNum', FontWeight='=FontWeight.Bold', Size='=16', Color='=If(DateDiff(Today(), gSel.VisitDate, TimeUnit.Days) <= 3, cPrimary, cInk2)',
            Visible=f'={SEL} && gSel.VisitDate >= Today() && gSel.Status in ["대기", "승인"]  // [PA 전용] 방문까지 남은 날 · 웹은 관리자 상세 D-day'),
      '요약: 일정 · D-day')
after(A, 'ar3V',
      lbl('lblAdmAttK', 6, Text='="참석자"', X='=920', Y='=206', Width='=76', Height='=24', Color='=cInk2', Size='=12', Visible=f'={SEL}')
      + rect('recAdmAttBg2', 6, X='=1000', Y='=215', Width='=200', Height='=6', Fill='=cLine', Visible=f'={SEL} && {GEXP} > 0')
      + rect('recAdmAtt2', 6, X='=1000', Y='=215', Width=f'=Round(200 * Min(1, {GATT} / Max(1, {GEXP})), 0)', Height='=6',
             Fill=f'=If({GATT} >= {GEXP}, cGreen, cBlue)', Visible=f'={SEL} && {GEXP} > 0  // [PA 전용] 참석자 제출 진행 · 웹에는 없음')
      + lbl('lblAdmAttV', 6, Text=f'={GATT} & " / " & {GEXP} & "명 제출"', X='=1208', Y='=206', Width='=110', Height='=24', Align='=Align.Right', Color='=cInk', Size='=12',
            Visible=f'={SEL}'),
      '요약: 참석자 제출')
after(A, 'ar5V',
      lbl('lblAdmSameK', 6, Text='="같은 날"', X='=920', Y='=282', Width='=76', Height='=24', Color='=cInk2', Size='=12', Visible=f'={SEL}')
      + lbl('lblAdmSameV', 6, Text='=With({o: Filter(SiteReqs, DateKey = gSel.DateKey && Title <> gSel.Title && !(Status in ["거절", "취소"]))}, If(IsEmpty(o), "다른 예약 없음", '
            'Concat(o, Left(Slot, 5) & " " & Company & If(Status = "대기", "(대기)", ""), " · ")))', X='=1000', Y='=282', Width='=318', Height='=24', Color='=cInk', Size='=12',
            Visible=f'={SEL}  // [PA 전용] 같은 날 다른 예약 · 웹에는 없음'),
      '요약: 같은 날 다른 예약')
for nm, x_ in (('btnApprove', 920), ('btnComplete', 920), ('btnReject', 1056), ('btnCancelAdm', 1056), ('btnEdit', 1192)):
    geo(A, nm, x=x_, y=392, w=126 if nm == 'btnEdit' else 128, h=44)
    put_prop(A, nm, 'Size', '=14', f'{nm} 글자')
geo(A, 'btnClientEdit', x=1192, y=444, w=126, h=28)
put_prop(A, 'btnClientEdit', 'Size', '=12', '고객 구분 글자')
after(A, 'btnClientEdit',
      lbl('lblAdmMailHint', 6, Text='=If(gSel.Status = "대기", "승인 · 거절을 누르면 보낼 메일을 먼저 보여 줍니다", If(gSel.Status = "승인", "방문 뒤 [방문 완료], 일정이 바뀌면 [일정 취소]", ""))',
          X='=920', Y='=446', Width='=264', Height='=32', Color='=cInk2', Size='=11', Visible=f'={SEL}')
      + lbl('lblAdmMore', 6, Text='="참석자 명단 · 관리자 메모는 아래로 ↓"', X='=920', Y='=600', Width='=398', Height='=20', Color='=cPrimary', FontWeight='=FontWeight.Semibold',
            Size='=12', Visible=f'={SEL}'),
      '요약: 안내 · 아래 상세 안내')
geo(A, 'lblAdmNone', x=896, y=300, w=446, h=40)
set_prop(A, 'lblAdmNone', 'Text', '="달력이나 목록에서 예약을 고르세요"', '선택 없음 문구')

# ---------- 아래: 참석자 명단 · 메모 (스크롤) ----------
DY, DX = 708 - 396, 44 - 508
for c_ in ('recThBg', 'th0', 'th1', 'th2', 'th3', 'th4', 'galAtt'):
    geo(A, c_, x=get_int(A, c_, 'X') + DX, y=get_int(A, c_, 'Y') + DY)
geo(A, 'galAtt', h=380)
geo(A, 'lblAttAdmH', x=44, y=674, w=800, h=24)
put_prop(A, 'lblAttAdmH', 'Size', '=15', '참석자 제목')
geo(A, 'lblMemo', x=880, y=674, w=442, h=24)
geo(A, 'txtMemo', x=880, y=708, w=442, h=160)
geo(A, 'btnMemoSave', x=1222, y=878, w=100, h=36)
after(A, 'cardAdmDetail', rect('shCardAdmBottom', 6, X='=24', Y='=659', Width='=1318', Height='=500', Fill='=RGBA(30, 34, 41, 0.07)', Visible=f'={SEL}')
      + rect('cardAdmBottom', 6, X='=24', Y='=656', Width='=1318', Height='=500', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1', Visible=f'={SEL}')
      + rect('lineAdmBottom', 6, X='=860', Y='=674', Width='=1', Height='=460', Fill='=cLine', Visible=f'={SEL}'), '아래 상세 카드')

# ---------- 왼쪽: 작은 달력 + 그 날 예약 ----------
CAL_ITEMS = ('=ForAll(Sequence(42), With({D: DateAdd(gAdmMonth, Value - Weekday(gAdmMonth, StartOfWeek.Sunday), TimeUnit.Days)}, With({K: Text(D, "yyyy-mm-dd")}, '
             'With({E: Filter(AdmMonthReqs, DateKey = K)}, {D: D, Key: K, Out: Month(D) <> Month(gAdmMonth), N: CountRows(E), Wait: CountRows(Filter(E, Status = "대기")), '
             'Blk: CountRows(Filter(AdmMonthBlocks, DateKey = K))}))))')
CLOSED_D = '(ThisItem.Out || !(Weekday(ThisItem.D, StartOfWeek.Monday) in [1, 3, 5]) || ThisItem.Key in HolidayKeys.Value)'
cal_cells = [
    rect('recAc', 12, X='=0', Y='=0', Width='=55', Height='=48', BorderThickness='=1', BorderColor='=If(ThisItem.Key = gAdmDay, cBrand, cLine)',
         Fill=f'=If(ThisItem.Key = gAdmDay, cSel, If({CLOSED_D}, cBg, If(ThisItem.N = 0, cSurface, RGBA(31, 108, 159, Min(ThisItem.N, 4) * 0.05))))', OnSelect='=Select(Parent)',
         Tooltip='=If(ThisItem.N + ThisItem.Blk = 0, "", "예약 " & ThisItem.N & "건 · 대기 " & ThisItem.Wait & "건" & If(ThisItem.Blk > 0, " · 일정 막힘", ""))'),
    lbl('lblAcNo', 12, Text='=Day(ThisItem.D)', X='=4', Y='=3', Width='=20', Height='=16', Align='=Align.Center', Size='=11',
        Color='=If(ThisItem.D = Today(), cWhite, If(ThisItem.Out, cInk3, cInk))', Fill='=If(ThisItem.D = Today(), cBrand, Color.Transparent)',
        FontWeight='=If(ThisItem.Key = gAdmDay, FontWeight.Bold, FontWeight.Normal)', OnSelect='=Select(Parent)'),
    lbl('lblAcCnt', 12, Text='=ThisItem.N', X='=30', Y='=3', Width='=20', Height='=16', Align='=Align.Right', Size='=11', Font='=FontNum', FontWeight='=FontWeight.Semibold',
        Color='=cBlue', Visible='=ThisItem.N > 0 && !ThisItem.Out', OnSelect='=Select(Parent)'),
    lbl('lblAcBlk', 12, Text='="막힘"', X='=27', Y='=32', Width='=26', Height='=13', Align='=Align.Center', Size='=8', Color='=cGray', Fill='=cGrayBg',
        Visible='=ThisItem.Blk > 0 && !ThisItem.Out', OnSelect='=Select(Parent)'),
] + [rect(f'recAcDot{i}', 12, X=f'={5 + (i - 1) * 9}', Y='=36', Width='=6', Height='=6', Fill=f'=If({i} <= ThisItem.Wait, cYellow, cGreen)',
          Visible=f'=ThisItem.N >= {i} && !ThisItem.Out', OnSelect='=Select(Parent)') for i in (1, 2, 3)]
day_rows = [
    rect('recAd', 12, X='=0', Y='=0', Width='=400', Height='=33', Fill='=If(ThisItem.Title = gSel.Title, cSel, cSurface)', OnSelect='=Select(Parent)'),
    rect('recAdLine', 12, X='=0', Y='=33', Width='=400', Height='=1', Fill='=cLine', OnSelect='=Select(Parent)'),
    lbl('lblAdT', 12, Text='=Left(ThisItem.Slot, 5)', X='=6', Y='=7', Width='=46', Height='=20', Font='=FontNum', FontWeight='=FontWeight.Semibold', Color='=cInk0', Size='=12',
        OnSelect='=Select(Parent)'),
    lbl('lblAdTr', 12, Text='=Coalesce(LookUp(Tours, Id = ThisItem.Tour).Short, ThisItem.TourName)', X='=56', Y='=7', Width='=64', Height='=20', Color='=cInk2', Size='=12',
        OnSelect='=Select(Parent)'),
    lbl('lblAdCo', 12, Text='=ThisItem.Company', X='=124', Y='=7', Width='=200', Height='=20', Color='=cInk', FontWeight='=FontWeight.Semibold', Size='=12', OnSelect='=Select(Parent)'),
    pill('tagAd', 12, 'ThisItem.Status', X='=334', Y='=6', Width='=56', Height='=22'),
]
DAYD = 'DateValue(gAdmDay)'
cal_txt = (
    rect('shCardAdmCal', 6, X='=24', Y='=19', Width='=440', Height='=624', Fill='=RGBA(30, 34, 41, 0.07)')
    + rect('cardAdmCal', 6, X='=24', Y='=16', Width='=440', Height='=624', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1')
    + lbl('lblAdmCalMonth', 6, Text='=Year(gAdmMonth) & "년 " & Month(gAdmMonth) & "월"', X='=44', Y='=28', Width='=140', Height='=30', Font='=FontNum', FontWeight='=FontWeight.Semibold',
          Color='=cInk0', Size='=17')
    + btn('btnAdmCalPrev', 6, '="‹"', border='=cLine', X='=188', Y='=29', Width='=28', Height='=28', Size='=14',
          OnSelect='=Set(gAdmMonth, DateAdd(gAdmMonth, -1, TimeUnit.Months))')
    + btn('btnAdmCalNext', 6, '="›"', border='=cLine', X='=220', Y='=29', Width='=28', Height='=28', Size='=14',
          OnSelect='=Set(gAdmMonth, DateAdd(gAdmMonth, 1, TimeUnit.Months))')
    + btn('btnAdmBigCal', 6, '="큰 달력 ›"', fill='=Color.Transparent', color='=cInk2', X='=254', Y='=30', Width='=80', Height='=26', Size='=12', FontWeight='=FontWeight.Normal',
          Tooltip='="막기 풀기 · 칩으로 한 달 보기"',
          OnSelect='=Set(gCalMonth, gAdmMonth); Set(gCalDay, gAdmDay); Navigate(scrCalendar, ScreenTransition.Fade)')
    + btn('btnAdmBlock', 6, '="일정 막기"', color='=cPrimary', border='=cPrimary', X='=344', Y='=28', Width='=100', Height='=30', HoverFill='=cRedBg',
          Tooltip='="고른 날(지났으면 다음 운영일)의 시간을 막아 신청을 받지 않습니다"',
          OnSelect='=Set(gBlockDate, If(IsBlank(gAdmDay) || DateValue(gAdmDay) < Today(), NextOpDay, DateValue(gAdmDay))); Set(gBlockMonth, Date(Year(gBlockDate), Month(gBlockDate), 1)); '
                   'Set(gBlockTarget, "메가와이즈"); Set(gBlockTime, "종일"); Set(gBlockErr, ""); Reset(txtBlkReason); Set(gShowBlock, true)')
    + ''.join(lbl(f'lblAcWd{i}', 6, Text=f'="{w_}"', X=f'={44 + round(i * 400 / 7)}', Y='=64', Width='=55', Height='=16', Align='=Align.Center', Color='=cInk2', Size='=11')
              for i, w_ in enumerate('일월화수목금토'))
    + gal('galAdmCal', 6, cal_cells, Items=CAL_ITEMS + '  // [PA 전용] 예약 화면 작은 달력 · 웹은 달력 탭', X='=44', Y='=82', Width='=400', Height='=300', TemplateSize='=50',
          WrapCount='=7', OnSelect='=Set(gAdmDay, ThisItem.Key); If(ThisItem.Out, Set(gAdmMonth, Date(Year(ThisItem.D), Month(ThisItem.D), 1)))')
    + rect('lineAdmCal', 6, X='=44', Y='=388', Width='=400', Height='=1', Fill='=cLine')
    + lbl('lblAdmDayH', 6, Text=f'=Month({DAYD}) & "월 " & Day({DAYD}) & "일 (" & ' + DOW.format(d=DAYD) + ' & ") · " & If(IsEmpty(AdmDayReqs), "예약 없음", "예약 " & CountRows(AdmDayReqs) & "건" & '
          'With({w: CountRows(Filter(AdmDayReqs, Status = "대기"))}, If(w > 0, " · 대기 " & w & "건", "")))', X='=44', Y='=396', Width='=400', Height='=22', Color='=cInk0',
          FontWeight='=FontWeight.Semibold', Size='=13', Visible='=!IsBlank(gAdmDay)')
    + lbl('lblAdmDayBlk', 6, Text='="■ 일정 막힘 · " & Concat(Filter(TourBusy, DateKey = gAdmDay && Kind = "막힘"), Coalesce(Reason, "사유 없음"), ", ")', X='=44', Y='=418', Width='=400',
          Height='=18', Color='=cGray', Size='=11', Visible='=!IsEmpty(Filter(TourBusy, DateKey = gAdmDay && Kind = "막힘"))')
    + gal('galAdmDay', 6, day_rows, Items='=AdmDayReqs', X='=44', Y='=440', Width='=400', Height='=190', TemplateSize='=34', WrapCount='=1',
          OnSelect='=Set(gSel, ThisItem)')
)
edit(A, block(A, 'shCardAdmList'), cal_txt + block(A, 'shCardAdmList'), why='왼쪽 작은 달력 · 그 날 예약')

# ---------- 본문을 스크롤 영역으로 감싸기 (머리말 · 창(메일 · 수정 · 막기)은 밖에 고정) ----------
_t = mfiles[yname(A)].decode('utf-8')
_s = _t.index('      - shCardAdmCal:\n')
_e = _t.index('      - scrimMail:\n')
_body = _t[_s:_e]
_body_in = ''.join(('            ' + l if l.strip() else l) for l in _body.splitlines(True))
_wrap = ('      - conBodyAd:\n          Control: GroupContainer@1.3.0\n          Variant: AutoLayout\n          Properties:\n'
         '            BorderThickness: =0\n            DropShadow: =DropShadow.None\n            Fill: =Color.Transparent\n            Height: =712\n'
         '            LayoutAlignItems: =LayoutAlignItems.Start\n            LayoutDirection: =LayoutDirection.Vertical\n'
         '            LayoutOverflowY: =LayoutOverflow.Scroll  // [PA 전용] 위 = 달력 · 목록 · 승인, 아래 = 상세 (스크롤) · 웹은 페이지 스크롤\n'
         '            Width: =1366\n            X: =0\n            Y: =56\n          Children:\n'
         '            - conPageAd:\n                Control: GroupContainer@1.3.0\n                Variant: ManualLayout\n                Properties:\n'
         '                  BorderThickness: =0\n                  DropShadow: =DropShadow.None\n                  Fill: =Color.Transparent\n                  FillPortions: =0\n'
         '                  Height: =If(IsBlank(gSel), 656, 1180)\n                  LayoutMinHeight: =0\n                  LayoutMinWidth: =0\n                  Width: =1366\n'
         '                Children:\n')
edit(A, _body, _wrap + _body_in, why='본문 스크롤 영역')

# ---------- 메뉴: '예약 관리' + '달력' → '예약' ----------
SHIFT = {'navStats': 608, 'navGuides': 676, 'navGuestAdmin': 792, 'navData': 908}
for s_ in ALL_SCR:
    t_ = mfiles[yname(s_)].decode('utf-8')
    suf = re.search(r'- navCal(\w+):\n', t_).group(1)
    if s_ == 'scrCalendar':
        for k_ in ('Fill', 'Color', 'HoverFill', 'HoverColor', 'PressedFill', 'PressedColor', 'FontWeight'):
            put_prop(s_, f'navAdmin{suf}', k_, get_prop(s_, f'navCal{suf}', k_), f'큰 달력에서 예약 탭 선택 표시 {k_}')
    delete(s_, f'navCal{suf}', f'{s_}: 달력 탭 삭제 (예약 화면에 합침)')
    set_prop(s_, f'navAdmin{suf}', 'Text', '="예약"', f'{s_}: 예약 관리 → 예약')
    geo(s_, f'navAdmin{suf}', w=64)
    for base_, x_ in SHIFT.items():
        geo(s_, f'{base_}{suf}', x=x_)
    geo(s_, f'hdrAdmZone{suf}', w=544)

# =====================================================================================================
# 14. 관리자 3개 센터로 나눔: TourAdmins Site = center(메가와이즈) · lab(TDL Lab) · mtv(시화MTV) · hq(전체 보기) · data
#   - 예전 main(메가와이즈 + Lab 함께)도 그대로 동작 (두 센터 몫을 한 번에 승인)
#   - 두 센터 이상 들어간 투어는 각 센터가 모두 승인해야 확정 (메가+Lab 은 새 열 ApproveLab 사용)
#   - 시화MTV 는 신청 화면에는 계속 닫아 두고(MtvEnabled) 관리자 권한만 켬
#   - 옛 행(ApproveLab 비어 있음)은 ApproveMain 이 메가 · Lab 둘 다를 뜻함
# =====================================================================================================
def CEN(r):
    return f'({r}.Tour = "center" || {r}.Tour = "combined" || {r}.Tour = "center_mtv" || {r}.Tour = "all3")'


def LABT(r):
    return f'({r}.Tour = "lab" || {r}.Tour = "combined" || {r}.Tour = "all3" || {r}.Tour = "other")'


def EL(r):
    return f'If(IsBlank({r}.ApproveLab), {r}.ApproveMain, {r}.ApproveLab)'


def MYWAIT(r):
    return (f'((gAdminSite = "main" && (({r}.ForMain = "Y" && {r}.ApproveMain = "대기") || ({LABT(r)} && {EL(r)} = "대기"))) || '
            f'(gAdminSite = "center" && {CEN(r)} && {r}.ApproveMain = "대기") || (gAdminSite = "lab" && {LABT(r)} && {EL(r)} = "대기") || '
            f'(gAdminSite = "mtv" && {r}.ApproveMtv = "대기"))')


def DONE_AFTER(r):
    """내가 지금 승인하면 확정되는지"""
    m = f'If(gAdminSite in ["main", "center"], "승인", {r}.ApproveMain)'
    l_ = f'If(gAdminSite in ["main", "lab"], "승인", {EL(r)})'
    v = f'If(gAdminSite = "mtv", "승인", {r}.ApproveMtv)'
    return f'((!{CEN(r)} || {m} = "승인") && (!{LABT(r)} || {l_} = "승인") && ({r}.ForMtv <> "Y" || {v} = "승인"))'


ROLE = '// [PA 전용] 관리자 3개 센터(메가와이즈 · TDL Lab · 시화MTV) · 웹은 메가+Lab 한 키와 시화 키'
# 로그인 시 권한: 시화MTV 관리자도 들어옴
edit('App', 'If(MtvEnabled || site = "main", site, Blank())', 'site', why='시화MTV 관리자 권한 켬 (신청 화면은 MtvEnabled 그대로)')
ap = mfiles[yname('App')].decode('utf-8')
m_ = re.search(r'\n( *)PendingCount = [^\n]*\n', ap)
edit('App', m_.group(0), m_.group(0) + m_.group(1) + ROLE + '\n' + m_.group(1) + 'IsMainSide = gAdminSite in ["main", "center", "lab"];\n', why='메가 · Lab 쪽 관리자 판별')
# 볼 수 있는 예약 (목록 · 달력 · 통계)
OLD_F = '(gAdminSite = "main" && ForMain = "Y")'
NEW_F = ('(gAdminSite = "main" && ForMain = "Y") || (gAdminSite = "center" && (Tour = "center" || Tour = "combined" || Tour = "center_mtv" || Tour = "all3")) || '
         '(gAdminSite = "lab" && (Tour = "lab" || Tour = "combined" || Tour = "all3" || Tour = "other"))')
for s_ in ('App', 'scrCalendar', 'scrStats'):
    c_ = mfiles[yname(s_)].decode('utf-8').count(OLD_F)
    if c_:
        edit(s_, OLD_F, NEW_F, count=c_, why=f'{s_}: 센터별로 볼 수 있는 예약 {c_}곳')
# 가이드 배정 · 방명록 관리 메뉴는 메가 · Lab 쪽 관리자
for s_ in ALL_SCR:
    c_ = mfiles[yname(s_)].decode('utf-8').count('Visible: =gAdminSite = "main"\n')
    if c_:
        edit(s_, 'Visible: =gAdminSite = "main"\n', 'Visible: =IsMainSide\n', count=c_, why=f'{s_}: 메뉴 표시')
for s_ in ('scrGuides', 'scrGuestAdmin'):
    edit(s_, '    gAdminSite <> "main",\n', '    !IsMainSide,\n', why=f'{s_}: 메가 · Lab 쪽 관리자만')
A = 'scrAdmin'
edit(A, 'Switch(gAdminSite, "main", "메가와이즈 · TDL Lab", ', 'Switch(gAdminSite, "main", "메가와이즈 · TDL Lab", "center", "메가와이즈", "lab", "TDL Lab", ', why='목록 센터 이름')
# 승인 · 거절 버튼: 내 센터 승인이 남은 건만
OLD_V = '((gAdminSite = "main" && gSel.ApproveMain = "대기") || (gAdminSite = "mtv" && gSel.ApproveMtv = "대기"))'
edit(A, OLD_V, MYWAIT('gSel'), count=2, why='승인 · 거절 버튼: 내 센터 차례인 건만')
# '상대 센터 승인 대기' 안내 (메일 미리보기 · 버튼 글자)
OLD_O = 'If(gAdminSite = "main", gSel.ApproveMtv = "대기", gAdminSite = "mtv" && gSel.ApproveMain = "대기")'
edit(A, OLD_O, f'!{DONE_AFTER("gSel")}', count=3, why='다른 센터 승인 남음 안내')
# 승인 저장
edit(A, 'cur.Status <> "대기" || Switch(gAdminSite, "main", cur.ApproveMain, "mtv", cur.ApproveMtv, "") <> "대기",',
     f'cur.Status <> "대기" || !{MYWAIT("cur")},', why='승인: 내 차례 재확인')
edit(A, '''m: If(gAdminSite = "main", "승인", cur.ApproveMain),
                                      v: If(gAdminSite = "mtv", "승인", cur.ApproveMtv)''',
     f'''m: If(gAdminSite in ["main", "center"] || (gAdminSite = "lab" && !{CEN("cur")}), "승인", cur.ApproveMain),  {ROLE}
                                      l: If(gAdminSite in ["main", "lab"] && {LABT("cur")}, "승인", If({LABT("cur")}, {EL("cur")}, "-")),
                                      v: If(gAdminSite = "mtv", "승인", cur.ApproveMtv)''', why='승인: 센터별 값')
edit(A, '{done: (cur.ForMain = "N" || m = "승인") && (cur.ForMtv = "N" || v = "승인")}',
     f'{{done: (!{CEN("cur")} || m = "승인") && (!{LABT("cur")} || l = "승인") && (cur.ForMtv <> "Y" || v = "승인")}}', why='승인: 모든 센터 승인 시 확정')
edit(A, 'Patch(VisitRequests, cur, {ApproveMain: m, ApproveMtv: v,', 'Patch(VisitRequests, cur, {ApproveMain: m, ApproveLab: l, ApproveMtv: v,', why='승인: ApproveLab 저장')
edit(A, '''ApproveMain: If(gAdminSite = "main", "거절", cur.ApproveMain),
                                      ApproveMtv: If(gAdminSite = "mtv", "거절", cur.ApproveMtv),''',
     f'''ApproveMain: If(gAdminSite in ["main", "center"] || (gAdminSite = "lab" && !{CEN("cur")}), "거절", cur.ApproveMain),
                                      ApproveLab: If(gAdminSite in ["main", "lab"] && {LABT("cur")}, "거절", cur.ApproveLab),
                                      ApproveMtv: If(gAdminSite = "mtv", "거절", cur.ApproveMtv),''', why='거절: 센터별 값')
# 수기 등록 · 수정
edit(A, '''ApproveMain: If(gEditMode = "new", If(gEdTour = "other" || t.Main, If(st = "대기", "대기", "승인"), "-"), gSel.ApproveMain),''',
     '''ApproveMain: If(gEditMode = "new", If(gEdTour = "other" || t.Main, If(st = "대기", "대기", "승인"), "-"), gSel.ApproveMain),
                                          ApproveLab: If(gEditMode = "new", If(gEdTour in ["lab", "combined", "all3", "other"], If(st = "대기", "대기", "승인"), "-"), gSel.ApproveLab),  // [PA 전용] TDL Lab 승인 열 · 웹은 센터별승인 main''',
     why='수기 등록: ApproveLab')
# 신청
edit('scrBook', 'ApproveMain: If(gTour.Main, "대기", "-"),',
     'ApproveMain: If(gTour.Main, "대기", "-"),\n                                  ApproveLab: If(gTour.Id in ["lab", "combined", "all3"], "대기", "-"),  // [PA 전용] TDL Lab 승인 열 · 웹은 센터별승인 main',
     why='신청: ApproveLab')
# 센터별 승인 줄: 두 센터 이상 투어에서 각 센터 상태
MULTI = '(gSel.Tour = "combined" || gSel.Tour = "center_mtv" || gSel.Tour = "all3")'
for c_ in ('ar8K', 'ar8V'):
    put_prop(A, c_, 'Visible', f'=({SEL}) && {MULTI}', f'{c_}: 두 센터 이상')
set_prop(A, 'ar8V', 'Text', f'=Concat(Filter(Table({{n: "메가와이즈", s: gSel.ApproveMain, on: {CEN("gSel")}}}, {{n: "TDL Lab", s: {EL("gSel")}, on: {LABT("gSel")}}}, '
         '{n: "시화MTV", s: gSel.ApproveMtv, on: gSel.ForMtv = "Y"}), on), n & " " & s, " · ")', '센터별 승인 상태')
for c_ in ('arK9', 'arV9'):
    put_prop(A, c_, 'Y', f'=308 + If({MULTI}, 26, 0)', f'{c_} 위치')

# =====================================================================================================
# 15. 직무 수집 · 통계 제거 (12/2 웹과 맞춤, 다른 세션 커밋 f4567ce 를 개발자 버전에 반영)
#   통계 '참석자 직무' 카드 삭제 → 담당(실) · 투어 언어 카드를 넓힘, colStatJobs · JobOptions 삭제. 흐름 B 는 v3_mails.py 끝
# =====================================================================================================
T = 'scrStats'
for c_ in ('cardW3', 'lblW3H', 'lblW3Sub', 'galJob'):
    delete(T, c_, f'직무 카드 {c_} 삭제')
_t = mfiles[yname(T)].decode('utf-8')
_m = re.search(r';\n *ClearCollect\(colStatJobs, [^\n]*\)\n', _t)
edit(T, _m.group(0), '\n', why='통계 읽기: 참석자 직무 읽기 삭제')
_a = mfiles[yname('App')].decode('utf-8')
for pat in (r'\n *JobOptions = [^\n]*;', r'\n *ClearCollect\(colStatJobs, FirstN\(VisitAttendees, 0\)\);'):
    _m = re.search(pat, _a)
    edit('App', _m.group(0), '', why='App: 직무 정의 삭제')
for i, x0 in ((1, 0), (2, 665)):
    geo(T, f'cardW{i}', x=x0, w=653)
    geo(T, f'lblW{i}H', x=x0 + 20)
    geo(T, f'lblW{i}Sub', x=x0 + 20, w=613)
geo(T, 'lblInterp', x=685, w=613)
for g_, x0 in (('galDiv', 20), ('galLang', 685)):
    geo(T, g_, x=x0, w=613)
    b_ = get_prop(T, f'{g_}Bar', 'Width')
    set_prop(T, f'{g_}Bar', 'Width', b_.replace('* 181', '* 403'), f'{g_} 막대 길이')
    geo(T, f'{g_}Val', x=529)

# =====================================================================================================
# 16. 방문 신청 3단계 → 2단계 (12/3): ① 일정 선택 ② 정보 입력 · 신청. 확인 단계(요약 카드 · Forms 안내 카드) 삭제
#   요약은 아래 고정 줄(ftSummary)이 계속 보여 줌. 참석자 이메일 칸은 담당자 카드 아래로
#   담당자 칸 6개를 3열 2줄로 줄여 자리를 만듦
# =====================================================================================================
B = 'scrBook'
for c_ in (['shCardSum', 'cardSum', 'lblSumH', 'lblSumHint', 'shCardForms', 'cardForms', 'lblFormsH', 'lblAttWhy', 'lblAttNote', 'stepNo3', 'stepTx3', 'lineStep2']
           + [f'sum{k}{s}' for k in ('0', '1', '2', '2b', '3', '4', '5', '6', '7', '8', '9') for s in 'KV'] + [f'lineSum{k}' for k in ('0', '1', '2', '2b', '3', '4', '5', '6', '7', '8', '9')]
           + [f'numF{i}' for i in (1, 2, 3)] + [f'lblF{i}' for i in (1, 2, 3)]):
    delete(B, c_, f'신청 확인 단계 {c_} 삭제')
# 다음 / 신청하기
_t = get_prop(B, 'btnNext', 'OnSelect')
_old = re.search(r'If\(\n( *)gStep = 1,\n *Set\(gStep, 2\),\n *gStep = 2,\n( *Set\(gIndustryTxt.*\n *Set\(gPurposeTxt.*\n) *Set\(gStep, 3\),\n', _t)
assert _old, 'btnNext 단계 분기 못 찾음'
_new = f'If(\n{_old.group(1)}gStep = 1,\n{_old.group(1)}Set(gStep, 2),\n' + _old.group(2)
set_prop(B, 'btnNext', 'OnSelect', _t.replace(_old.group(0), _new, 1), '[신청하기] 2단계에서 바로 저장')
_d = get_prop(B, 'btnNext', 'DisplayMode')
assert _d.count(', 3, !gSaving, false)') == 1
set_prop(B, 'btnNext', 'DisplayMode', _d.replace(') && (!chkInterp.Value || Len(Trim(txtInterpLang.Text)) > 0), 3, !gSaving, false)',
                                                  ') && (!chkInterp.Value || Len(Trim(txtInterpLang.Text)) > 0) && !gSaving, false)'), '[신청하기] 활성 조건 2단계로')
set_prop(B, 'btnNext', 'Text', '=If(gStep = 2, If(gSaving, "신청 중…", "신청하기"), "다음")', '[다음] 글자')
set_prop(B, 'lblErr', 'Visible', '=gStep = 2 && (gSaveErr)', '저장 실패 안내 2단계')
# 단계 표시: 오른쪽 끝에 맞춘 두 칸
geo(B, 'stepNo1', x=1052); geo(B, 'stepTx1', x=1082, w=96)
set_prop(B, 'stepTx1', 'Text', '="일정 선택"', '단계 1 이름')
geo(B, 'lineStep1', x=1184, w=20)
geo(B, 'stepNo2', x=1214); geo(B, 'stepTx2', x=1244, w=98)
set_prop(B, 'stepTx2', 'Text', '="정보 입력"', '단계 2 이름')
geo(B, 'recWarn', w=880); geo(B, 'lblWarn', w=860)
# 담당자 6칸 → 3열 2줄 (X 44 · 252 · 460, 너비 196)
for (lab, inp, col, row) in (('lblHostName', 'txtHostName', 0, 0), ('lblHostTitle', 'txtHostTitle', 1, 0), ('lblHostPhone', 'txtHostPhone', 2, 0),
                             ('lblHostDivision', 'ddHostDivision', 0, 1), ('lblHostOrg', 'txtHostOrg', 1, 1), ('lblHostEmail', 'txtHostEmail', 2, 1)):
    x_ = 44 + col * 208
    ox = get_int(B, lab, 'X'); rx = get_int(B, lab + 'Req', 'X')
    geo(B, lab, x=x_, y=176 + row * 68, w=196)
    geo(B, lab + 'Req', x=x_ + rx - ox, y=176 + row * 68)
    geo(B, inp, x=x_, y=196 + row * 68, w=196 if inp != 'ddHostDivision' else '=If(Self.Selected.Value = "기타", 92, 196)')
geo(B, 'txtHostDivOther', x=140, y=264, w=100)
geo(B, 'lineHost', y=324); geo(B, 'lblOrgH', y=340)
for c_ in ('lblCategory', 'lblCategoryReq', 'lblClientType', 'lblClientTypeReq'):
    geo(B, c_, y=376)
for c_ in ('btnCatInternal', 'btnCatExternal', 'btnClientOld', 'btnClientNew', 'btnClientPartner'):
    geo(B, c_, y=398)
for c_ in ('lblCompany', 'lblCompanyReq', 'lblPartner', 'lblPartnerReq', 'lblPartnerRest'):
    geo(B, c_, y=450)
for c_ in ('txtCompany', 'txtPartner'):
    geo(B, c_, y=470)
for c_, a_, b_ in (('lblHeadcount', 524, 450), ('lblHeadcountReq', 524, 450), ('txtHeadcount', 544, 470), ('lblHeadHint', 554, 480), ('lblHeadErr', 554, 480)):
    geo(B, c_, y=f'=If(gCategory = "external", {a_}, {b_})')
for c_, t_ in (('btnClientOld', '기존'), ('btnClientNew', '신규'), ('btnClientPartner', '파트너 소개')):
    set_prop(B, c_, 'Text', f'="{t_}"', f'고객 유형 단추 짧게 ({t_}) · 위 제목이 고객 유형')
# 참석자 이메일: 담당자 카드 맨 아래
geo(B, 'lineConsent', x=44, y=604, w=612)
geo(B, 'lblAttMail', x=44, y=614, w=184, h=20)
geo(B, 'lblAttMailHint', x=236, y=616, w=420, h=18)
set_prop(B, 'lblAttMailHint', 'Text', '="적으면 참석자에게 입력 링크가 바로 갑니다 · 여러 명은 ; 로 구분"', '참석자 이메일 안내 한 줄')
geo(B, 'txtAttMail', x=44, y=638, w=612, h=36)
put_prop(B, 'txtAttMail', 'Mode', '=TextMode.SingleLine', '참석자 이메일 한 줄 입력')
for c_ in ('lineConsent', 'lblAttMail', 'lblAttMailHint', 'txtAttMail'):
    set_prop(B, c_, 'Visible', '=gStep = 2', f'{c_} 2단계에 표시')

# =====================================================================================================
# 17. 내 신청 [링크 복사] · 통계 월 평균 글자 강조 (12/3)
# =====================================================================================================
geo('scrMy', 'txtMyLink', w=436)
clone('scrMy', 'btnMyCopy', 'btnMyLinkCopy', 'txtMyLink',
      {'Text': '="링크 복사"', 'X': '=1058',
       'OnSelect': '=Copy(galMy.Selected.FormsLink); Notify("참석자 입력 링크를 복사했습니다. 메일이나 메신저에 붙여 넣어 전달하세요.", NotificationType.Success)  // [PA 전용] 링크 복사 단추 · 웹에는 없음'},
      '내 신청: [링크 복사] 단추')
for k_, v_ in (('Fill', '=cSurface'), ('BorderColor', '=cPrimary'), ('BorderThickness', '=1'), ('Color', '=cPrimary'), ('FontWeight', '=FontWeight.Bold'),
               ('Align', '=Align.Center'), ('Size', '=11'), ('X', '=716'), ('Width', '=124'), ('Height', '=20'), ('PaddingLeft', '=6'), ('PaddingRight', '=6')):
    put_prop('scrStats', 'lblTrAvg', k_, v_, f'통계 월 평균 글자 {k_}')
put_prop('scrStats', 'lblTrAvg', 'Y', f'={AVG_Y} - 10', '월 평균 글자를 선 가운데에')
put_prop('scrStats', 'lineTrAvg', 'Fill', '=cInk', '월 평균선 진하게 (빨간 막대 위에서도 보이게)')

# 예약 화면: 메일 안내를 [고객 구분] 옆이 아니라 단추 줄 아래 한 줄로 · 새로고침 단추 넓힘
geo('scrAdmin', 'lblAdmMailHint', y=480, w=398, h=20)
geo('scrAdmin', 'btnAdmRefresh', x=760, w=100)

# =====================================================================================================
# 19. 신청 필수 항목 안내 (12/3, 웹 missingFields 와 같은 동작)
#   숨은 글자 lblBookMissing 에 비어 있는 필수 항목 이름을 모아 둠 → 아래 줄에 'n개 남음 · 항목' 실시간 표시
#   [신청하기]는 늘 누를 수 있고, 빠진 게 있으면 gTried 를 켜 빠진 칸을 연한 빨강 + 빨간 테두리, 고르는 항목은 제목을 빨강으로
#   업종 · 방문 목적 단추가 칸 경계에 걸려 테두리가 잘리던 것: 단추를 칸 안쪽으로 2px 띄우고 폭을 칸 폭 - 8 로
# =====================================================================================================
B = 'scrBook'
MISS = ('Concat(Filter(Table('
        '{n: "성함", m: Len(Trim(txtHostName.Text)) = 0}, '
        '{n: "직책", m: Len(Trim(txtHostTitle.Text)) = 0}, '
        '{n: "담당(실)", m: ddHostDivision.Selected.Value = "선택하세요" || (ddHostDivision.Selected.Value = "기타" && Len(Trim(txtHostDivOther.Text)) = 0)}, '
        '{n: "조직명", m: Len(Trim(txtHostOrg.Text)) = 0}, '
        '{n: "연락처", m: Len(Trim(txtHostPhone.Text)) = 0}, '
        '{n: "이메일", m: Len(Trim(txtHostEmail.Text)) = 0}, '
        '{n: "고객 유형", m: gCategory = "external" && IsBlank(gClientType)}, '
        '{n: "업체명", m: gCategory = "external" && Len(Trim(txtCompany.Text)) = 0}, '
        '{n: "파트너사명", m: gCategory = "external" && gClientType = "파트너사 소개 고객" && Len(Trim(txtPartner.Text)) = 0}, '
        '{n: "예상 인원", m: !(IsNumeric(txtHeadcount.Text) && Value(txtHeadcount.Text) >= 1 && Value(txtHeadcount.Text) <= 50)}, '
        '{n: "업종", m: gCategory = "external" && IsBlank(gIndustry)}, '
        '{n: "방문 목적", m: IsBlank(gPurpose) || (gPurpose = "기타" && Len(Trim(txtPurOther.Text)) = 0)}, '
        '{n: "통역 언어", m: chkInterp.Value && Len(Trim(txtInterpLang.Text)) = 0}'
        '), m), n, " · ")')
after(B, 'ftSummary', lbl('lblBookMissing', 6, Text='=' + MISS, X='=24', Y='=716', Width='=10', Height='=10', Visible='=false'), '빠진 필수 항목 모음(숨김)')
edit(B, 'Set(gStep, 1); Set(gTour, First(OpenTours));', 'Set(gStep, 1); Set(gTried, false); Set(gTour, First(OpenTours));', why='새 신청 때 필수 표시 끔')
_d = get_prop(B, 'btnNext', 'DisplayMode')
_m = re.search(r', 2, (.*), false\), DisplayMode\.Edit', _d, re.S)
assert _m and _m.group(1).endswith('&& !gSaving'), _d[-200:]
set_prop(B, 'btnNext', 'DisplayMode', _d.replace(_m.group(1), '!gSaving', 1), '[신청하기] 2단계는 늘 누를 수 있게 (빠진 항목은 눌렀을 때 안내)')
_t = get_prop(B, 'btnNext', 'OnSelect')
_m = re.search(r'\n( *)Set\(gStep, 2\),\n', _t)
_t = _t.replace(_m.group(0), _m.group(0) + _m.group(1) + '!IsBlank(lblBookMissing.Text),\n' + _m.group(1)
                + 'Set(gTried, true); Notify("필수 항목을 채워 주세요: " & lblBookMissing.Text, NotificationType.Warning),\n', 1)
set_prop(B, 'btnNext', 'OnSelect', _t, '[신청하기] 빠진 항목이 있으면 표시만 켜고 안내')
MISSED = 'gTried && "{}" in lblBookMissing.Text'
for c_, k_ in (('txtHostName', '성함'), ('txtHostTitle', '직책'), ('ddHostDivision', '담당(실)'), ('txtHostDivOther', '담당(실)'), ('txtHostOrg', '조직명'),
               ('txtHostPhone', '연락처'), ('txtHostEmail', '이메일'), ('txtCompany', '업체명'), ('txtPartner', '파트너사명'), ('txtHeadcount', '예상 인원'),
               ('txtPurOther', '방문 목적'), ('txtInterpLang', '통역 언어')):
    put_prop(B, c_, 'Fill', f'=If({MISSED.format(k_)}, cRedBg, cSurface)', f'{c_} 빠지면 연한 빨강')
    put_prop(B, c_, 'BorderColor', f'=If({MISSED.format(k_)}, cPrimary, cLine)', f'{c_} 빠지면 빨간 테두리')
for c_, k_ in (('lblClientType', '고객 유형'), ('lblIndustry', '업종'), ('lblPurpose', '방문 목적'), ('lblHeadcount', '예상 인원')):
    put_prop(B, c_, 'Color', f'=If({MISSED.format(k_)}, cPrimary, cInk2)', f'{c_} 빠지면 빨강')
    put_prop(B, c_, 'FontWeight', f'=If({MISSED.format(k_)}, FontWeight.Semibold, FontWeight.Normal)', f'{c_} 빠지면 굵게')


def before(screen, control, text, why):
    b = block(screen, control)
    edit(screen, b, text + b, why=why)


before(B, 'galIndustry', rect('recIndMiss', 6, X='=704', Y='=190', Width='=627', Height='=84', Fill='=cRedBg',
                              Visible=f'=gStep = 2 && gCategory = "external" && {MISSED.format("업종")}'), '업종 빠지면 바탕 연한 빨강')
before(B, 'galPurpose', rect('recPurMiss', 6, X='=704', Y='=If(gCategory = "external", 370, 190)', Width='=624', Height='=76', Fill='=cRedBg',
                             Visible=f'=gStep = 2 && {MISSED.format("방문 목적")}'), '방문 목적 빠지면 바탕 연한 빨강')
geo(B, 'galIndustry', h=80)
for b_ in ('btnInd', 'btnPur'):
    geo(B, b_, x=2, y=2, w='=Parent.TemplateWidth - 8', h=30)
_f = get_prop(B, 'ftSummary', 'Text')
assert _f.startswith('=')
set_prop(B, 'ftSummary', 'Text', '=If(gStep = 2 && !IsBlank(lblBookMissing.Text), "필수 " & CountRows(Split(lblBookMissing.Text, " · ")) & "개 남음 · " & lblBookMissing.Text, '
         + _f[1:] + ')', '아래 줄: 2단계에서 남은 필수 항목')
put_prop(B, 'ftSummary', 'Color', '=If(gStep = 2 && !IsBlank(lblBookMissing.Text), If(gTried, cPrimary, cInk), cInk2)', '아래 줄 색')
put_prop(B, 'ftSummary', 'FontWeight', '=If(gStep = 2 && !IsBlank(lblBookMissing.Text) && gTried, FontWeight.Semibold, FontWeight.Normal)', '아래 줄 굵기')

# =====================================================================================================
# 20. 신청 완료 문구 (12/3, 신청자 입장 검수)
#   참석자 이메일을 적었으면: 'N명에게 정보 입력 메일(Forms)을 보냈습니다' + 방문 전까지 입력했는지 챙겨 달라는 부탁 + 현황은 내 신청에서
#   안 적었으면: 아직 참석자에게 요청이 가지 않았다는 사실을 먼저, 그다음 [메일로 전달하기]
# =====================================================================================================
D = 'scrDone'
set_prop(D, 'lblDoneLinkCap', 'Text', '=If(Coalesce(gDoneMailN, 0) > 0, "참석자 " & gDoneMailN & "명에게 정보 입력 메일(Forms)을 보냈습니다", '
         '"아직 참석자에게 정보 입력 요청이 가지 않았습니다")', '완료: 참석자 메일 발송 여부를 먼저')
set_prop(D, 'lblDoneHint', 'Text', '=If(Coalesce(gDoneMailN, 0) > 0, "참석자가 메일의 링크로 직접 정보를 입력하고 동의해야 합니다. 방문 전까지 모두 입력했는지 챙겨 주세요." & Char(10) & '
         '"입력 현황은 [내 신청]에서 볼 수 있고, 같은 링크가 내 메일로도 갑니다.", "버튼을 누르면 링크가 든 메일 작성 창이 열립니다. 참석자가 방문 전까지 입력하도록 챙겨 주세요." & Char(10) & '
         '"링크는 접수 메일에도 들어 있고, 입력 현황은 [내 신청]에서 볼 수 있습니다.")', '완료: 참석자 입력을 챙겨 달라는 부탁')
geo(D, 'lblDoneHint', h=44)
put_prop(D, 'lblDoneHint', 'VerticalAlign', '=VerticalAlign.Top', '완료 안내 위 맞춤')

# =====================================================================================================
# 21. 승인 · 거절 · 취소 메일 미리보기를 실제 메일 모양으로 (12/3)
#   흐름 C 메일 틀(v3_mails.py shell)과 같은 순서: 빨간 머리띠 → 상태 칩 → 제목 → 일정 블록 → 사유 상자(+ 다시 신청 단추) → 푸터
#   보내는 본문은 그대로 txtMailPreview.Text (상자 안 글). 제목 줄도 실제 보내는 제목과 같게
# =====================================================================================================
A = 'scrAdmin'
MM = 'gMailMode'
geo(A, 'cardMail', h=530)
geo(A, 'btnMailCancel', y=627); geo(A, 'btnMailSend', y=627)
set_prop(A, 'lblMailSubject', 'Text', '="제목  [TDL] " & Switch(gMailMode, "승인", "방문 확정", "거절", "방문 거절", "일정 취소") & " · " & gSel.Company & " " & Month(gSel.VisitDate) & "/" & Day(gSel.VisitDate) & "(" & '
         'Mid("일월화수목금토", Max(1, Weekday(gSel.VisitDate, StartOfWeek.Sunday)), 1) & ") " & Left(gSel.Slot, 5)', '미리보기 제목 = 실제 보내는 제목')
V = '=gMailMode <> ""'
OKM = 'gMailMode = "승인"'
mock = (rect('recMvBg', 6, X='=601', Y='=265', Width='=518', Height='=350', Fill='=ColorValue("#F3F2F1")', Visible=V)
        + rect('recMvSheet', 6, X='=617', Y='=277', Width='=486', Height='=326', Fill='=cSurface', BorderColor='=ColorValue("#E3E0DE")', BorderThickness='=1', Visible=V)
        + rect('recMvTop', 6, X='=617', Y='=277', Width='=486', Height='=30', Fill='=cPrimary', Visible=V)
        + lbl('lblMvBrand', 6, Text='="TDL LAB"', X='=633', Y='=277', Width='=120', Height='=30', Color='=cWhite', FontWeight='=FontWeight.Bold', Size='=10', Visible=V)
        + lbl('lblMvTag', 6, Text='=Switch(gMailMode, "승인", "방문 확정", "거절", "방문 요청 결과", "일정 취소")', X='=903', Y='=277', Width='=184', Height='=30', Align='=Align.Right',
              Color='=ColorValue("#F2CFCF")', Size='=10', Visible=V)
        + lbl('lblMvChip', 6, Text='=Switch(gMailMode, "승인", "방문 확정", "거절", "거절", "일정 취소")', X='=633', Y='=317', Width='=72', Height='=20', Align='=Align.Center',
              Fill=f'=If({OKM}, cGreenBg, cGrayBg)', Color=f'=If({OKM}, cGreen, cGray)', FontWeight='=FontWeight.Bold', Size='=10', Visible=V)
        + lbl('lblMvTitle', 6, Text='=Switch(gMailMode, "승인", "방문이 확정되었습니다", "거절", "요청하신 일정으로는 방문이 어렵습니다", "방문 일정이 취소되었습니다")',
              X='=633', Y='=341', Width='=454', Height='=26', Color='=cInk0', FontWeight='=FontWeight.Bold', Size='=15', Visible=V)
        + rect('recMvSched', 6, X='=633', Y='=373', Width='=454', Height='=44', Fill='=ColorValue("#FAF9F8")', Visible=V)
        + rect('recMvSchedBar', 6, X='=633', Y='=373', Width='=4', Height='=44', Fill='=cPrimary', Visible=V)
        + lbl('lblMvDate', 6, Text='=Month(gSel.VisitDate) & "월 " & Day(gSel.VisitDate) & "일 (" & Mid("일월화수목금토", Max(1, Weekday(gSel.VisitDate, StartOfWeek.Sunday)), 1) & ")  " & gSel.ScheduleText',
              X='=649', Y='=376', Width='=430', Height='=22', Color='=cInk0', FontWeight='=FontWeight.Bold', Size='=13', Visible=V)
        + lbl('lblMvTour', 6, Text='=gSel.TourName & " · " & gSel.Company', X='=649', Y='=398', Width='=430', Height='=16', Color='=cInk2', Size='=10', Visible=V)
        + rect('recMvBody', 6, X='=633', Y='=423', Width='=454', Height=f'=If({OKM}, 152, 120)', Fill=f'=If({OKM}, ColorValue("#FAF9F8"), cRedBg)', Visible=V)
        + rect('recMvBodyBar', 6, X='=633', Y='=423', Width='=4', Height='=120', Fill='=cPrimary', Visible=f'=gMailMode <> "" && !({OKM})')
        + lbl('lblMvWhy', 6, Text='=If(gMailMode = "거절", "거절 사유", "취소 사유")', X='=649', Y='=429', Width='=200', Height='=16', Color='=cPrimary', FontWeight='=FontWeight.Bold',
              Size='=10', Visible=f'=gMailMode <> "" && !({OKM})'))
after(A, 'lblMailSubject', mock, '메일 미리보기: 실제 메일 틀(머리띠 · 칩 · 제목 · 일정)')
geo(A, 'txtMailPreview', x=643, y=f'=If({OKM}, 427, 445)', w=440, h=f'=If({OKM}, 144, 96)')
for k_, v_ in (('Fill', '=Color.Transparent'), ('BorderThickness', '=0'), ('BorderColor', '=Color.Transparent'), ('Size', '=11'), ('Color', '=cInk0'),
               ('DisabledFill', '=Color.Transparent'), ('DisabledBorderColor', '=Color.Transparent'), ('DisabledColor', '=cInk0'), ('PaddingLeft', '=4')):
    put_prop(A, 'txtMailPreview', k_, v_, f'미리보기 본문 {k_}')
after(A, 'txtMailPreview',
      lbl('lblMvCta', 6, Text='=If(gMailMode = "거절", "다른 날짜로 다시 신청", "새로 신청하기")', X='=633', Y='=551', Width='=170', Height='=28', Align='=Align.Center',
          Fill='=cPrimary', Color='=cWhite', FontWeight='=FontWeight.Bold', Size='=10', Visible=f'=gMailMode <> "" && !({OKM})')
      + lbl('lblMvFoot', 6, Text='="신청번호 " & gSel.Title & " · 문의는 센터 담당자에게 직접 연락해 주세요."', X='=633', Y='=583', Width='=454', Height='=16', Color='=cInk2', Size='=9', Visible=V),
      '메일 미리보기: 다시 신청 단추 · 푸터')

# =====================================================================================================
# 22. 예약 화면 달력 달 넘김 고침 (12/3)
#   달을 날짜 변수(gAdmMonth) 대신 숫자(gAdmMI = 연 x 12 + 월 - 1)로 들고, 달 · 날 필터를 이름 붙인 수식(AdmMonthReqs 등)에서 빼서
#   달력 · 목록 안에 바로 넣음 → ‹ › 와 목록의 다른 달 예약을 누르면 그 달 달력으로 바로 바뀜
# =====================================================================================================
A = 'scrAdmin'
AM = 'Date(RoundDown(gAdmMI / 12, 0), Mod(gAdmMI, 12) + 1, 1)'
_n = yname(A)
_s = mfiles[_n].decode('utf-8')
_s0 = _s
_s = _s.replace('If(IsBlank(gAdmMonth), Set(gAdmMonth, Date(Year(Today()), Month(Today()), 1));', 'If(IsBlank(gAdmMI), Set(gAdmMI, Year(Today()) * 12 + Month(Today()) - 1);')
_s = re.sub(r'Set\(gAdmMonth, Date\(Year\(([\w.]+)\), Month\(\1\), 1\)\)', r'Set(gAdmMI, Year(\1) * 12 + Month(\1) - 1)', _s)
_s = _s.replace('Set(gAdmMonth, DateAdd(gAdmMonth, -1, TimeUnit.Months))', 'Set(gAdmMI, gAdmMI - 1)').replace('Set(gAdmMonth, DateAdd(gAdmMonth, 1, TimeUnit.Months))', 'Set(gAdmMI, gAdmMI + 1)')
_m = re.search(r'=ForAll\(Sequence\(42\), .*?\)\)\)\)(?=  // \[PA 전용\] 예약 화면 작은 달력)', _s)
assert _m, '작은 달력 Items 못 찾음'
_ci = _m.group(0)[1:].replace('gAdmMonth', 'M0').replace('AdmMonthReqs', 'MR').replace('AdmMonthBlocks', 'MB')
_s = _s.replace(_m.group(0), '=With({M0: ' + AM + ', MR: Filter(SiteReqs, StartsWith(DateKey, Text(' + AM + ', "yyyy-mm")) && !(Status in ["거절", "취소"])), MB: Filter(TourBusy, MonthKey = Text('
                + AM + ', "yyyy-mm") && Kind = "막힘")}, ' + _ci + ')', 1)
_s = _s.replace('AdmDayReqs', 'Sort(Filter(SiteReqs, DateKey = gAdmDay && !(Status in ["거절", "취소"])), Slot, SortOrder.Ascending)')
_s = _s.replace('gAdmMonth', AM)
assert 'gAdmMonth' not in _s and 'AdmMonthReqs' not in _s and 'AdmMonthBlocks' not in _s
mfiles[_n] = _s.encode('utf-8')
log.append('scrAdmin: 작은 달력 달을 숫자(gAdmMI)로, 달 · 날 필터를 달력 · 목록 안에 바로')
_a = mfiles[yname('App')].decode('utf-8')
for k_ in ('AdmMonthReqs', 'AdmMonthBlocks', 'AdmDayReqs'):
    _m = re.search(r'\n *' + k_ + r' = [^\n]*;', _a)
    _a = _a.replace(_m.group(0), '', 1)
mfiles[yname('App')] = _a.encode('utf-8')
log.append('App: AdmMonthReqs · AdmMonthBlocks · AdmDayReqs 삭제 (화면 안으로 옮김)')

# =====================================================================================================
# 23. 방문일이 지나도록 승인 안 된 대기 신청 자동 거절 (12/3)
#   예약 화면을 열 때: Status 대기 · 방문일 < 오늘 → 거절, AdminMemo 에 자동 거절 사유, MailedStatus 도 거절로(흐름 C 거절 메일 안 나감)
#   그 신청의 대기 자리(TourBusy Kind 대기) 삭제. 예약 목록에서는 자동 거절 건과 지난 대기 건을 아예 숨김
# =====================================================================================================
AUTO = '방문일이 지나도록 승인되지 않아 자동으로 마감되었습니다.'
_s = mfiles[_n].decode('utf-8')
_k = '        // [PA 전용] 작은 달력: 처음엔 이번 달 오늘'
assert _s.count(_k) == 1
_s = _s.replace(_k, '        // [PA 전용] 방문일이 지난 대기 신청 자동 거절(메일 없음) · 웹에는 없음\n'
                '        ForAll(Filter(VisitRequests, Status = "대기" && VisitDate < Today()) As o, Patch(VisitRequests, o, {Status: "거절", MailedStatus: "거절", AdminMemo: "' + AUTO + '"}); '
                'RemoveIf(TourBusy, Title = o.Title && Kind = "대기"));\n'
                '        If(!IsBlank(gSel) && gSel.Status = "대기" && gSel.VisitDate < Today(), Set(gSel, Blank()));\n' + _k, 1)
_old = '{base: FirstN(SiteReqs, 2000)}'
assert _s.count(_old) == 1
_s = _s.replace(_old, '{base: Filter(FirstN(SiteReqs, 2000), AdminMemo <> "' + AUTO + '" && !(Status = "대기" && VisitDate < Today()))}', 1)
mfiles[_n] = _s.encode('utf-8')
log.append('scrAdmin: 방문일 지난 대기 신청 자동 거절 · 예약 목록에서 숨김')

# =====================================================================================================
# 24. 공휴일 20년치 자동 · 일정 막기 기간 지정 (12/3)
#   공휴일: 웹 src/lib/holidays.ts 규칙(양력 고정일 · 음력 설 · 추석 · 부처님오신날 · 대체공휴일 · 선거일)으로 2026~2045 를 미리 계산해
#     templates/holidays_kr_2026_2045.json → App.Formulas Holidays(Value 날짜 · Name 이름), HolidayKeys = Holidays. 신청 달력 · 관리자 달력 · 막기 창에서 자동으로 닫힘
#     임시공휴일 · 새 선거일처럼 규칙으로 알 수 없는 날은 일정 막기(기간)로 막음
#   일정 막기: 시작일 → 끝날 순서로 눌러 기간 지정(최대 92일). 그 안의 운영일(월 · 수 · 금, 공휴일 · 지난 날 제외)마다 막힘 한 줄씩 저장
# =====================================================================================================
_hol = json.load(open(os.path.join(_TOOLS, 'templates', 'holidays_kr_2026_2045.json'), encoding='utf-8'))
_a = mfiles[yname('App')].decode('utf-8')
_m = re.search(r'\n( *)HolidayKeys = \[[^\]]*\];', _a)
assert _m, 'HolidayKeys 못 찾음'
_i = _m.group(1)
_rows = (',\n' + _i + '    ').join('{Value: "%s", Name: "%s"}' % (k, n) for k, n in _hol)
_a = _a.replace(_m.group(0), '\n' + _i + '// 2026~2045 공휴일 (웹 holidays.ts 규칙으로 미리 계산 · tools/templates/holidays_kr_2026_2045.json). 임시공휴일 · 새 선거일은 일정 막기로\n'
                + _i + 'Holidays = Table(\n' + _i + '    ' + _rows + '\n' + _i + ');\n' + _i + 'HolidayKeys = Holidays;', 1)
_a = _a.replace('BlockDays = ForAll(', 'BlockDays = ForAll(', 1)
_old = '{D: D, InMonth: Month(D) = Month(gBlockMonth), Ok: D >= Today() && Weekday(D, StartOfWeek.Monday) in [1, 3, 5]}'
assert _a.count(_old) == 1
_a = _a.replace(_old, '{D: D, InMonth: Month(D) = Month(gBlockMonth), Hol: Text(D, "yyyy-mm-dd") in HolidayKeys.Value, '
                'Ok: D >= Today() && Weekday(D, StartOfWeek.Monday) in [1, 3, 5] && !(Text(D, "yyyy-mm-dd") in HolidayKeys.Value)}', 1)
mfiles[yname('App')] = _a.encode('utf-8')
log.append(f'App: 공휴일 {len(_hol)}일(2026~2045) Holidays 표 · 막기 달력에서 공휴일 닫음')

# 예약 화면 작은 달력: 공휴일 칸에 '휴일' 표시 + 마우스 올리면 이름
_s = mfiles[yname('scrAdmin')].decode('utf-8')
assert _s.count('{D: D, Key: K, Out:') == 1
_s = _s.replace('{D: D, Key: K, Out:', '{D: D, Key: K, Hol: LookUp(Holidays, Value = K).Name, Out:', 1)
mfiles[yname('scrAdmin')] = _s.encode('utf-8')
set_prop('scrAdmin', 'lblAcBlk', 'Text', '=If(!IsBlank(ThisItem.Hol), "휴일", "막힘")', '작은 달력: 공휴일 표시')
set_prop('scrAdmin', 'lblAcBlk', 'Visible', '=(ThisItem.Blk > 0 || !IsBlank(ThisItem.Hol)) && !ThisItem.Out', '작은 달력: 공휴일 표시')
put_prop('scrAdmin', 'lblAcBlk', 'Color', '=If(!IsBlank(ThisItem.Hol), cRed, cGray)', '휴일 글자 빨강')
put_prop('scrAdmin', 'lblAcBlk', 'Fill', '=If(!IsBlank(ThisItem.Hol), cRedBg, cGrayBg)', '휴일 바탕')
set_prop('scrAdmin', 'recAc', 'Tooltip', '=If(!IsBlank(ThisItem.Hol), ThisItem.Hol & " (공휴일)", If(ThisItem.N + ThisItem.Blk = 0, "", "예약 " & ThisItem.N & "건 · 대기 " & ThisItem.Wait & "건" & If(ThisItem.Blk > 0, " · 일정 막힘", "")))',
         '작은 달력: 공휴일 이름')

# 일정 막기: 기간
RANGE_PICK = '=If(ThisItem.Ok, If(IsBlank(gBlockEnd) && ThisItem.D > gBlockDate, Set(gBlockEnd, ThisItem.D), Set(gBlockDate, ThisItem.D); Set(gBlockEnd, Blank())); Set(gBlockErr, ""))'
SELD = '(ThisItem.D = gBlockDate || ThisItem.D = gBlockEnd)'
INR = '(!IsBlank(gBlockEnd) && ThisItem.D > gBlockDate && ThisItem.D < gBlockEnd)'
DW = 'Mid("일월화수목금토", Max(1, Weekday({d}, StartOfWeek.Sunday)), 1)'
for scr_, sf in (('scrAdmin', ''), ('scrCalendar', 'C')):
    set_prop(scr_, 'galBlkCal' + sf, 'OnSelect', RANGE_PICK, '막기 달력: 기간 고르기')
    set_prop(scr_, 'recBlkCell' + sf, 'Fill', f'=If({SELD}, cPrimary, If({INR}, If(ThisItem.Ok, cRedBg, cSoft), If(ThisItem.Ok, cSurface, Color.Transparent)))', '막기 달력: 기간 칠하기')
    set_prop(scr_, 'recBlkCell' + sf, 'BorderColor', f'=If({SELD} || {INR}, cPrimary, If(ThisItem.Ok, cLine, Color.Transparent))', '막기 달력: 기간 테두리')
    set_prop(scr_, 'lblBlkCellDay' + sf, 'Color', f'=If({SELD}, cWhite, If(ThisItem.Hol && ThisItem.InMonth, cRed, If(ThisItem.Ok, cInk, If(ThisItem.InMonth, cInk3, cBarDim))))', '막기 달력: 공휴일 빨강')
    set_prop(scr_, 'lblBlkCellDay' + sf, 'FontWeight', f'=If({SELD}, FontWeight.Semibold, FontWeight.Normal)', '막기 달력: 고른 날 굵게')
    set_prop(scr_, 'lblBlkPicked' + sf, 'Text',
             '=If(IsBlank(gBlockEnd), "선택한 날짜  " & Text(gBlockDate, "mm/dd") & " (" & ' + DW.format(d='gBlockDate') + ' & ")  · 끝날을 누르면 기간", '
             '"기간  " & Text(gBlockDate, "mm/dd") & " (" & ' + DW.format(d='gBlockDate') + ' & ") ~ " & Text(gBlockEnd, "mm/dd") & " (" & ' + DW.format(d='gBlockEnd') + ' & ")  · 운영일 " & '
             'CountRows(Filter(ForAll(Sequence(DateDiff(gBlockDate, gBlockEnd, TimeUnit.Days) + 1, 0) As i, {D: DateAdd(gBlockDate, i.Value, TimeUnit.Days)}), D >= Today() && Weekday(D, StartOfWeek.Monday) in [1, 3, 5] && !(Text(D, "yyyy-mm-dd") in HolidayKeys.Value))) & "일")',
             '막기: 고른 기간 · 운영일 수')
    set_prop(scr_, 'lblBlkHint' + sf, 'Text', '="휴무 · 행사로 투어를 못 받는 날을 막습니다. 시작일과 끝날을 차례로 누르면 기간으로 막힙니다."', '막기 안내')
    put_prop(scr_, 'lblBlkRule' + sf, 'Text', '="월 · 수 · 금 운영일만 막힘 · 공휴일은 자동으로 닫혀 있음"', '막기 규칙 안내')
    # 저장
    _o = get_prop(scr_, 'btnBlkSave' + sf, 'OnSelect')
    _ok = re.search(r'IsEmpty\(Errors\(TourBusy\)\),\n(.*?)\n *Notify\("일정을 막았습니다\.", NotificationType\.Success\),', _o, re.S)
    assert _ok, scr_
    okl = '; '.join(l.strip().rstrip(';') for l in _ok.group(1).split('\n') if l.strip())
    rsn = f'txtBlkReason{sf}'
    new = ('=With(\n'
           '    {\n'
           '        days: Filter(ForAll(Sequence(Max(0, DateDiff(gBlockDate, Coalesce(gBlockEnd, gBlockDate), TimeUnit.Days)) + 1, 0) As i, {D: DateAdd(gBlockDate, i.Value, TimeUnit.Days)}), D >= Today() && Weekday(D, StartOfWeek.Monday) in [1, 3, 5] && !(Text(D, "yyyy-mm-dd") in HolidayKeys.Value)),\n'
           '        span: DateDiff(gBlockDate, Coalesce(gBlockEnd, gBlockDate), TimeUnit.Days),\n'
           '        f: Switch(gBlockTime, "오전", 0, "오후", 720, 0),\n'
           '        t: Switch(gBlockTime, "오전", 720, 1440),\n'
           '        c: gBlockTarget = "메가와이즈" || gBlockTarget = "센터 · Lab",\n'
           '        l: gBlockTarget = "TDL Lab" || gBlockTarget = "센터 · Lab",\n'
           '        m: gBlockTarget = "시화MTV"\n'
           '    },\n'
           '    If(\n'
           '        span > 92,\n'
           '        Set(gBlockErr, "기간은 92일까지 한 번에 막을 수 있습니다."),\n'
           '        IsEmpty(days),\n'
           '        Set(gBlockErr, "고른 기간에 막을 운영일(월 · 수 · 금, 공휴일 제외, 오늘 이후)이 없습니다."),\n'
           '        With(\n'
           '            {hit: Filter(ForAll(days As x, {k: Text(x.D, "yyyy-mm-dd"), n: CountRows(Filter(Filter(TourBusy, DateKey = Text(x.D, "yyyy-mm-dd"), Kind = "예약"), (c && CFrom < t && f < CTo) || (l && LFrom < t && f < LTo) || (m && MFrom < t && f < MTo)))}), n > 0)},\n'
           '            If(\n'
           '                !IsEmpty(hit),\n'
           '                Set(gBlockErr, "승인된 예약과 겹치는 날이 있습니다: " & Concat(hit, Mid(k, 6, 5), ", ") & ". 예약을 먼저 처리해 주세요."),\n'
           '                ForAll(\n'
           '                    days As x,\n'
           '                    Patch(TourBusy, Defaults(TourBusy), {Title: "BLK-" & Text(Now(), "yymmddhhmmss") & "-" & Text(x.D, "mmdd"), DateKey: Text(x.D, "yyyy-mm-dd"), MonthKey: Text(x.D, "yyyy-mm"), '
           'CFrom: If(c, f, -1), CTo: If(c, t, -1), LFrom: If(l, f, -1), LTo: If(l, t, -1), MFrom: If(m, f, -1), MTo: If(m, t, -1), Kind: "막힘", '
           f'Reason: If(IsBlank(Trim({rsn}.Text)), "-", Trim({rsn}.Text))}})\n'
           '                );\n'
           '                If(\n'
           '                    IsEmpty(Errors(TourBusy)),\n'
           f'                    {okl};\n'
           '                    Notify(If(CountRows(days) > 1, CountRows(days) & "일을 막았습니다.", "일정을 막았습니다."), NotificationType.Success),\n'
           '                    Set(gBlockErr, "저장하지 못했습니다. TourBusy 목록 편집 권한을 확인해 주세요.")\n'
           '                )\n'
           '            )\n'
           '        )\n'
           '    )\n'
           ')')
    set_prop(scr_, 'btnBlkSave' + sf, 'OnSelect', new, '막기 저장: 기간 안 운영일마다')
    # 창을 열 때 끝날 비움
    _s = mfiles[yname(scr_)].decode('utf-8')
    _n0 = _s.count('Set(gBlockDate, If(') + _s.count('=Set(gBlockDate, DateValue(gCalDay));')
    _s = _s.replace('Set(gBlockDate, If(', 'Set(gBlockEnd, Blank()); Set(gBlockDate, If(').replace('=Set(gBlockDate, DateValue(gCalDay));', '=Set(gBlockEnd, Blank()); Set(gBlockDate, DateValue(gCalDay));')
    assert _n0 >= 1, scr_
    mfiles[yname(scr_)] = _s.encode('utf-8')
    log.append(f'{scr_}: 일정 막기 창을 열 때 끝날 비움 ({_n0}곳)')

# 25~. 목업 재설계 (12/3): v3_redesign.py
exec(compile(open(os.path.join(_TOOLS, 'v3_redesign.py'), encoding='utf-8').read(), 'v3_redesign.py', 'exec'))

# =====================================================================================================
# 18. 글자 두 줄 잘림 정리 (12/3, 맨 마지막에 전 화면 한 번에)
#   한 줄 높이 칸(높이 < 두 줄)인 글자는 Wrap 끔 → 반쪽 두 줄 대신 한 줄로 보임
#   고정 문구는 웹 실행기 글꼴(Segoe UI + 맑은 고딕, 크기 x 4/3 px) 기준 폭을 어림해
#   ① 오른쪽 이웃과 안 겹치면 넓힘 ② 아니면 글자 크기를 1씩 줄임(10까지) ③ 두 줄 칸은 줄 수가 들어가게 크기 · 높이 맞춤
# =====================================================================================================
import unicodedata as _ud
import math


def _tw(s, size):
    px = size * 4 / 3
    w = 0
    for ch in s:
        if '가' <= ch <= '힣' or _ud.east_asian_width(ch) in 'WF':
            w += px * 0.98
        elif ch == ' ':
            w += px * 0.28
        elif ch in '·.,:;|/()[]-*~':
            w += px * 0.34
        elif ch.isupper() or ch.isdigit():
            w += px * 0.62
        else:
            w += px * 0.54
    return w


def _num(p, k, d):
    v = str(p.get(k, f'={d}')).strip()
    m = re.fullmatch(r'=\s*(-?\d+(?:\.\d+)?)', v)
    return float(m.group(1)) if m else None


WRAP_N = [0, 0, 0, 0]
for _scr in [n for n in ALL_SCR]:
    _y = yaml.safe_load(mfiles[yname(_scr)].decode('utf-8'))['Screens'][_scr]

    def _walk(ch):
        sib = []
        for d in ch or []:
            (n_, v_), = d.items()
            sib.append((n_, v_))
        boxes = []
        for n_, v_ in sib:
            p = v_.get('Properties', {})
            k = v_['Control'].split('@')[0].split('/')[-1]
            x, y, w, h = (_num(p, a, None) for a in ('X', 'Y', 'Width', 'Height'))
            if None not in (x, y, w, h) and k not in ('Rectangle', 'GroupContainer', 'Gallery', 'Image') and 'false' not in str(p.get('Visible', '')):
                boxes.append((n_, x, y, w, h))
        for n_, v_ in sib:
            p = v_.get('Properties', {})
            k = v_['Control'].split('@')[0].split('/')[-1]
            if k == 'Label':
                _fix(n_, p, boxes)
            elif k == 'Button':
                _fixb(n_, p, boxes)
            _walk(v_.get('Children'))

    def _fix(n_, p, boxes):
        size = _num(p, 'Size', 13)
        x, y, w, h = (_num(p, a, None) for a in ('X', 'Y', 'Width', 'Height'))
        if size is None or h is None:
            return
        ph = (_num(p, 'PaddingLeft', 5) or 0) + (_num(p, 'PaddingRight', 5) or 0)
        pv = (_num(p, 'PaddingTop', 5) or 0) + (_num(p, 'PaddingBottom', 5) or 0)
        lh = lambda s: s * 4 / 3 * 1.3
        single = (h - pv) < 2 * lh(size) * 0.95
        m = re.fullmatch(r'="([^"]*)"', str(p.get('Text', '')).strip())
        txt = m.group(1) if m else None
        if 'false' in str(p.get('Wrap', '')):
            single = True
        if single:
            if 'false' not in str(p.get('Wrap', '')):
                put_prop(_scr, n_, 'Wrap', '=false', f'{n_} 한 줄 고정')
                WRAP_N[0] += 1
            if txt and w and x is not None and y is not None and _tw(txt, size) + ph > w - 1:
                need = math.ceil(_tw(txt, size) + ph + 4)
                right = min([bx for (bn, bx, by, bw, bh) in boxes if bn != n_ and bx >= x + 4 and by < y + h and y < by + bh] + [1366])
                if x + need <= right - 4:
                    put_prop(_scr, n_, 'Width', f'={need}', f'{n_} 글자 폭만큼 넓힘')
                    WRAP_N[1] += 1
                else:
                    s2 = size
                    while s2 > 10 and _tw(txt, s2) + ph > min(w, right - 4 - x) - 1:
                        s2 -= 1
                    put_prop(_scr, n_, 'Size', f'={int(s2)}', f'{n_} 글자 크기 {int(size)}→{int(s2)}')
                    if x + _tw(txt, s2) + ph + 4 > x + w and x + _tw(txt, s2) + ph + 4 <= right - 4:
                        put_prop(_scr, n_, 'Width', f'={math.ceil(_tw(txt, s2) + ph + 4)}', f'{n_} 폭')
                    WRAP_N[2] += 1
        elif txt and w:
            s2 = size
            while True:
                lines = math.ceil((_tw(txt, s2) + 1) / max(1, w - ph))
                if lines * lh(s2) <= h - pv + 2 or s2 <= 10:
                    break
                s2 -= 1
            if s2 != size:
                put_prop(_scr, n_, 'Size', f'={int(s2)}', f'{n_} 여러 줄 글자 크기 {int(size)}→{int(s2)}')
                WRAP_N[3] += 1
            lines = math.ceil((_tw(txt, s2) + 1) / max(1, w - ph))
            if lines * lh(s2) > h - pv + 2:
                put_prop(_scr, n_, 'Height', f'={math.ceil(lines * lh(s2) + pv)}', f'{n_} 높이를 줄 수만큼')
                WRAP_N[3] += 1
            if s2 != size or lines * lh(s2) > h - pv + 2:
                put_prop(_scr, n_, 'VerticalAlign', '=VerticalAlign.Top', f'{n_} 위 맞춤')

    def _fixb(n_, p, boxes):
        size = _num(p, 'Size', 15)
        x, y, w, h = (_num(p, a, None) for a in ('X', 'Y', 'Width', 'Height'))
        m = re.fullmatch(r'="([^"]*)"', str(p.get('Text', '')).strip())
        if size is None or None in (x, w) or not m or not m.group(1):
            return
        txt = m.group(1)
        ph = (_num(p, 'PaddingLeft', 5) or 0) + (_num(p, 'PaddingRight', 5) or 0) + 8
        if _tw(txt, size) + ph <= w:
            return
        need = math.ceil(_tw(txt, size) + ph)
        right = min([bx for (bn, bx, by, bw, bh) in boxes if bn != n_ and bx >= x + 4 and by < y + h and y < by + bh] + [1366])
        if x + need <= right - 4:
            put_prop(_scr, n_, 'Width', f'={need}', f'{n_} 단추 글자 폭만큼 넓힘')
            WRAP_N[1] += 1
            return
        s2 = size
        while s2 > 11 and _tw(txt, s2) + ph > min(w, right - 4 - x):
            s2 -= 1
        put_prop(_scr, n_, 'Size', f'={int(s2)}', f'{n_} 단추 글자 크기 {int(size)}→{int(s2)}')
        WRAP_N[2] += 1

    _walk(_y['Children'])
log.append(f'글자 잘림 정리: 한 줄 고정 {WRAP_N[0]} · 넓힘 {WRAP_N[1]} · 크기 줄임 {WRAP_N[2]} · 여러 줄 맞춤 {WRAP_N[3]}')
for _scr in ALL_SCR:
    _z = re.search(r'^ *- (hdrAdmZone\w*):$', mfiles[yname(_scr)].decode('utf-8'), re.M)
    if _z:
        geo(_scr, _z.group(1), w=556)
