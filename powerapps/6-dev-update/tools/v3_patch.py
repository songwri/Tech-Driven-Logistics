# 개발자 v3 솔루션(TDL_VISITOR 3.x, Studio 내보내기 또는 개발자 전달 zip)에 결정 사항을 얹어 같은 파일 · 같은 개수로 다시 묶음
#
#   python3 v3_patch.py <개발자 솔루션 zip> <출력 zip> <새 버전 예: 3.0.2.4> <흐름 B 알림 받을 메일> <우리 Src 폴더(6-dev-update/Src)>
#
# 개발자 앱은 pac 으로 묶여 Studio 가 화면 YAML(Src/*.pa.yaml)을 원본으로 읽음(packed.json LoadFromYaml). 그래서 YAML 만 고치고
# 나머지 파일(Controls · DataSources · packed.json 등)은 그대로 둠 — 개발자 patch-export.py 와 같은 방식.
# 이 파일에는 회사 값이 없음 (메일은 실행할 때 인자로 받음).
import datetime, io, json, re, sys, zipfile
import yaml

SRC_ZIP, OUT_ZIP, VERSION, ALERT_MAIL, OUR_SRC = sys.argv[1:6]
src = zipfile.ZipFile(SRC_ZIP)
order = [i.filename for i in src.infolist()]
files = {n: src.read(n) for n in order}
APP = next(n for n in order if n.endswith('_DocumentUri.msapp'))
ms = zipfile.ZipFile(io.BytesIO(files[APP]))
ms_order = [i.filename for i in ms.infolist()]
mfiles = {n: ms.read(n) for n in ms_order}
log = []


def yname(screen):
    return next(n for n in ms_order if n.replace('\\', '/') == f'Src/{screen}.pa.yaml')


def edit(screen, old, new, count=1, why=''):
    n = yname(screen)
    s = mfiles[n].decode('utf-8')
    c = s.count(old)
    assert c == count, f'{screen}: {why or old[:60]!r} 찾은 수 {c} (기대 {count})'
    mfiles[n] = s.replace(old, new).encode('utf-8')
    log.append(f'{screen}: {why}')


def block(screen, control):
    """YAML 에서 컨트롤 하나의 '      - 이름:' 부터 다음 같은 깊이 항목 앞까지"""
    s = mfiles[yname(screen)].decode('utf-8')
    m = re.search(r'^( *)- ' + re.escape(control) + r':\n', s, re.M)
    assert m, f'{screen}.{control} 없음'
    ind = len(m.group(1))
    nxt = re.compile(r'^ {0,%d}\S' % ind, re.M).search(s, m.end())
    return s[m.start():nxt.start() if nxt else len(s)]


def prop_block(screen, control, prop):
    b = block(screen, control)
    m = re.search(r'^( *)' + prop + r': (\|-\n(?:\1  .*\n|\n)*|.*\n)', b, re.M)
    assert m, f'{screen}.{control}.{prop} 없음'
    return m.group(0), len(m.group(1))


def fmt_prop(prop, value, ind):
    """YAML 한 줄로 쓸 수 없는 값(': ' · ' #' 포함, 여러 줄)은 블록(|-)으로"""
    if '\n' in value or ': ' in value or ' #' in value or value.endswith(':'):
        return ' ' * ind + prop + ': |-\n' + ''.join(' ' * (ind + 2) + ln + '\n' for ln in value.split('\n'))
    return ' ' * ind + prop + ': ' + value + '\n'


def set_prop(screen, control, prop, value, why):
    old, ind = prop_block(screen, control, prop)
    new = fmt_prop(prop, value, ind)
    b = block(screen, control)
    edit(screen, b, b.replace(old, new, 1), why=why)


def put_prop(screen, control, prop, value, why):
    """속성이 있으면 바꾸고 없으면 추가"""
    b = block(screen, control)
    if re.search(r'^ *' + prop + r': ', b, re.M):
        return set_prop(screen, control, prop, value, why)
    m = re.search(r'^( *)Properties:\n( *)', b, re.M)
    assert m, f'{screen}.{control}: Properties 없음'
    ind = m.group(2)
    line = fmt_prop(prop, value, len(ind))
    pos = b.index('Properties:\n') + len('Properties:\n')
    edit(screen, b, b[:pos] + line + b[pos:], why=why)


def clone(screen, src_control, new_name, after_control, props, why):
    """같은 화면의 컨트롤을 본떠 새 컨트롤을 after_control 뒤에 넣음"""
    b = block(screen, src_control).replace(f'- {src_control}:', f'- {new_name}:', 1)
    edit(screen, block(screen, after_control), block(screen, after_control) + b, why=why)
    for k, v in props.items():
        put_prop(screen, new_name, k, v, f'{new_name}.{k}')


def ours(screen, control, prop):
    y = yaml.safe_load(open(f'{OUR_SRC}/{screen}.pa.yaml', encoding='utf-8'))['Screens'][screen]

    def w(ch):
        for d in ch or []:
            (k, v), = d.items()
            if k == control:
                return v
            r = w(v.get('Children'))
            if r:
                return r
    return w(y['Children'])['Properties'][prop]


# ============================================================ 앱
# 1) 보안팀(11/23): 신청 담당자 본인 개인정보 동의 체크 삭제 · ConsentAt 저장 안 함
edit('scrBook', 'Reset(txtComment); Reset(txtAttMail); Reset(chkConsent);', 'Reset(txtComment); Reset(txtAttMail);', why='동의 체크 초기화 삭제')
edit('scrBook', '3, chkConsent.Value && !gSaving,', '3, !gSaving,', why='[신청하기] 동의 조건 삭제')
for c in ('chkConsent', 'recConsent'):
    edit('scrBook', block('scrBook', c), '', why=f'{c} 삭제')
b = block('scrBook', 'lblConsent')
nb = re.sub(r'( *Text: )\|-\n *=.*\n', r'\1="참석자 개인정보는 참석자 본인이 Forms 에서 동의하고 입력합니다."\n', b, count=1)
nb = nb.replace('- lblConsent:', '- lblAttNote:').replace('Y: =524', 'Y: =476').replace('Height: =126', 'Height: =40')
assert nb != b
edit('scrBook', b, nb, why='동의 안내 상자 → 참석자 Forms 동의 안내 한 줄')

# 1-2) 신청 3단계 화면 정리 (12/3): 담당자 이름 칸 기본값 정리 · 요약 줄 분리 · 참석자 안내 문구 짧게
NAME = 'Trim(Left(Trim(Left(gMe.displayName, Find("/", gMe.displayName & "/") - 1)), Find("(", Trim(Left(gMe.displayName, Find("/", gMe.displayName & "/") - 1)) & "(") - 1))'
set_prop('scrBook', 'txtHostName', 'Default', '=' + NAME, '담당자 이름 기본값: 괄호 영문명 · /부서 뗌 (한 줄로 나옴)')


def get_int(screen, control, prop):
    old, _ = prop_block(screen, control, prop)
    return int(re.search(r'=(-?\d+)', old).group(1))


# 요약: 신청 담당자(이름 직책) / 연락처 를 두 줄(행)로 나눔 → 아래 행은 38 씩 내림
SHIFT = ['sum3K', 'sum3V', 'lineSum3', 'sum4K', 'sum4V', 'lineSum4', 'sum5K', 'sum5V', 'lineSum5', 'sum6K', 'sum6V', 'lineSum6',
         'sum7K', 'sum7V', 'lineSum7', 'sum8K', 'sum8V', 'lineSum8', 'sum9K', 'sum9V', 'lineSum9', 'lblSumHint']
for c in SHIFT:
    set_prop('scrBook', c, 'Y', '=%d' % (get_int('scrBook', c, 'Y') + 38), f'요약 {c} 아래로')
rows = ''
for nm, new_nm, y, text in [('sum2K', 'sum2bK', 286, '="연락처"'), ('sum2V', 'sum2bV', 286, '=Trim(txtHostPhone.Text)'), ('lineSum2', 'lineSum2b', 316, None)]:
    b = block('scrBook', nm)
    b = b.replace(f'- {nm}:', f'- {new_nm}:', 1)
    b = re.sub(r'Y: =\d+', f'Y: ={y}', b, count=1)
    if text:
        b = re.sub(r'( *Text: ).*\n', lambda m: m.group(1) + text + '\n', b, count=1)
    rows += b
b = block('scrBook', 'lineSum2')
edit('scrBook', b, b + rows, why='요약: 연락처 줄 추가')
set_prop('scrBook', 'sum2V', 'Text', '=Trim(txtHostName.Text) & " " & Trim(txtHostTitle.Text)', '요약: 신청 담당자는 이름 · 직책만')

# 참석자 Forms 카드: 글자를 줄이고 '이메일을 적으면 무엇이 가고 왜 쓰는지' 를 중심으로
set_prop('scrBook', 'lblF1', 'Text', '="신청하면 입력 링크가 내 메일로 옵니다"', 'Forms 안내 1')
set_prop('scrBook', 'lblF2', 'Text', '="참석자가 직접 입력하고 동의합니다"', 'Forms 안내 2')
set_prop('scrBook', 'lblF3', 'Text', '="승인되면 확정 메일이 갑니다"', 'Forms 안내 3')
set_prop('scrBook', 'lblAttMail', 'Text', '="참석자 이메일 (선택)"', '참석자 이메일 제목')
set_prop('scrBook', 'lblAttMail', 'FontWeight', '=FontWeight.Semibold', '참석자 이메일 제목 굵게')
set_prop('scrBook', 'lblAttMail', 'Size', '=14', '참석자 이메일 제목 크기')
set_prop('scrBook', 'lblAttMail', 'Color', '=cInk', '참석자 이메일 제목 색')
set_prop('scrBook', 'lblAttMailHint', 'Text', '="세미콜론(;)으로 구분 · 링크 발송에만 쓰고 발송 뒤 지웁니다"', '참석자 이메일 안내')
WHY = block('scrBook', 'lblAttMailHint').replace('- lblAttMailHint:', '- lblAttWhy:', 1)
WHY = re.sub(r'Y: =\d+', 'Y: =350', WHY, count=1)
WHY = re.sub(r'( *Text: ).*\n', lambda m: m.group(1) + '="적으면 참석자에게 입력 링크가 바로 갑니다." & Char(10) & "비우면 내 메일로 온 링크를 직접 전달하세요."\n', WHY, count=1)
WHY = re.sub(r'Height: =\d+', 'Height: =40', WHY, count=1)
WHY = re.sub(r'Color: =\w+', 'Color: =cInk', WHY, count=1)
WHY = re.sub(r'Size: =\d+', 'Size: =13', WHY, count=1)
edit('scrBook', block('scrBook', 'txtAttMail'), WHY + block('scrBook', 'txtAttMail'), why='이메일 적는 이유 안내')
for c, y in [('txtAttMail', 396), ('lblAttMailHint', 472), ('lineConsent', 508), ('lblAttNote', 524)]:
    set_prop('scrBook', c, 'Y', f'={y}', f'{c} 위치')
set_prop('scrBook', 'lblAttNote', 'X', '=710', 'lblAttNote 왼쪽 맞춤')
set_prop('scrBook', 'lblAttNote', 'Width', '=612', 'lblAttNote 폭')

# 1-3) 신청 완료 화면 정리 (12/3): 글자를 줄이고 '무엇을 하면 되는지' 한 가지만 크게 + 진행 단계 표시
D = 'scrDone'
set_prop(D, 'cardDone', 'Height', '=560', '완료 카드 높이')
set_prop(D, 'lblDoneTitle', 'Size', '=24', '완료 제목 크기')
set_prop(D, 'lblDoneInfo', 'Y', '=256', '일정 줄 위치')
set_prop(D, 'lblDoneInfo', 'Height', '=26', '일정 줄 높이')
set_prop(D, 'lblDoneInfo', 'Size', '=16', '일정 줄 크기')
set_prop(D, 'lblDoneInfo', 'FontWeight', '=FontWeight.Semibold', '일정 줄 굵게')
set_prop(D, 'lblDoneInfo', 'Color', '=cInk', '일정 줄 색')
set_prop(D, 'lblDoneNo', 'Y', '=288', '신청번호 위치')
set_prop(D, 'lblDoneNo', 'Height', '=20', '신청번호 높이')
set_prop(D, 'lblDoneNo', 'Size', '=12', '신청번호 크기')
set_prop(D, 'lblDoneNo', 'FontWeight', '=FontWeight.Normal', '신청번호 굵기')
set_prop(D, 'lblDoneNo', 'Color', '=cInk3', '신청번호 색 (보조 정보)')
set_prop(D, 'lblDoneNo', 'Text', '="신청번호 " & gNo', '신청번호 문구')
set_prop(D, 'lineDone', 'Y', '=326', '구분선 위치')
# '참석자 정보 입력 링크 (Forms)' 자리를 이 화면의 핵심 안내로
set_prop(D, 'lblDoneLinkCap', 'Text', '=If(gDoneMailN > 0, "참석자 " & gDoneMailN & "명에게 입력 링크를 보냈습니다", "참석자에게 입력 링크를 전달해 주세요")', '핵심 안내: 참석자 메일 여부에 따라')
set_prop(D, 'lblDoneLinkCap', 'Y', '=346', '핵심 안내 위치')
set_prop(D, 'lblDoneLinkCap', 'Width', '=640', '핵심 안내 폭')
set_prop(D, 'lblDoneLinkCap', 'Height', '=26', '핵심 안내 높이')
set_prop(D, 'lblDoneLinkCap', 'Size', '=16', '핵심 안내 크기')
set_prop(D, 'lblDoneLinkCap', 'FontWeight', '=FontWeight.Semibold', '핵심 안내 굵게')
set_prop(D, 'lblDoneLinkCap', 'Color', '=If(gDoneMailN > 0, cGreen, cInk)', '핵심 안내 색')
set_prop(D, 'txtDoneLink', 'Y', '=384', '링크 칸 위치')
set_prop(D, 'btnCopy', 'Y', '=382', '링크 열기 버튼 위치')
set_prop(D, 'lblDoneHint', 'Y', '=428', '힌트 위치')
set_prop(D, 'lblDoneHint', 'Width', '=640', '힌트 폭')
set_prop(D, 'lblDoneHint', 'Text', '="같은 링크가 내 메일로도 갑니다"', '힌트 짧게')
edit(D, block(D, 'lblNextH'), '', why="'다음 단계' 제목 삭제")
# 3줄 설명 → 가로 진행 단계 (접수 완료 · 참석자 입력 · 센터 승인)
for nm, lb, x, text, done in [('numD1', 'lblD1', 363, '접수 완료', True), ('numD2', 'lblD2', 576, '참석자 입력', False), ('numD3', 'lblD3', 789, '센터 승인', False)]:
    set_prop(D, nm, 'X', f'={x}', f'{nm} 가로 배치')
    set_prop(D, nm, 'Y', '=490', f'{nm} 위치')
    set_prop(D, lb, 'X', f'={x + 34}', f'{lb} 가로 배치')
    set_prop(D, lb, 'Y', '=488', f'{lb} 위치')
    set_prop(D, lb, 'Width', '=170', f'{lb} 폭')
    set_prop(D, lb, 'Text', f'="{text}"', f'{lb} 짧게')
    if done:
        set_prop(D, nm, 'Text', '="✓"', 'numD1 완료 표시')
        set_prop(D, nm, 'Fill', '=cGreenBg', 'numD1 초록 바탕')
        set_prop(D, nm, 'Color', '=cGreen', 'numD1 초록 글자')
        set_prop(D, lb, 'Color', '=cGreen', 'lblD1 초록')
        set_prop(D, lb, 'FontWeight', '=FontWeight.Semibold', 'lblD1 굵게')
    else:
        set_prop(D, lb, 'Color', '=cInk2', f'{lb} 보조 색')
set_prop(D, 'btnNew', 'Y', '=580', '새 신청 버튼 위치')
set_prop(D, 'btnGoMy', 'Y', '=580', '내 신청 보기 버튼 위치')

# 1-4) 내 신청 화면 정리 (12/3): 받는 사람(신청자)이 알아야 할 것만 — 언제 · 어디 · 참석자 입력 현황 · 해야 할 일
M = 'scrMy'
S = 'galMy.Selected'
OPEN = f'=!({S}.Status in ["취소", "거절"])'
CLOSED = f'={S}.Status in ["취소", "거절"]'
OV = f'Coalesce({S}.AttendeeCount, 0) > Coalesce({S}.ExpectedHeadcount, 0)'
# 목록 줄: 참석자 현황만 짧게
set_prop(M, 'lblMySub', 'Text', '=If(ThisItem.Status in ["취소", "거절"], "", "참석자 " & Coalesce(ThisItem.AttendeeCount, 0) & "/" & Coalesce(ThisItem.ExpectedHeadcount, 0) & "명")', '목록: 참석자 현황 짧게')
# 오른쪽 상세: 맨 위 = 상태 + 방문 일정(크게), 신청번호는 작은 보조 정보
put_prop(M, 'lblMyNo', 'X', '=900', '신청번호 오른쪽으로')
put_prop(M, 'lblMyNo', 'Width', '=414', '신청번호 폭')
put_prop(M, 'lblMyNo', 'Align', '=Align.Right', '신청번호 오른쪽 정렬')
put_prop(M, 'lblMyNo', 'Color', '=cInk3', '신청번호 연하게')
put_prop(M, 'lblMyNo', 'Text', f'={S}.Title', '신청번호만')
put_prop(M, 'lblMyCoBig', 'Y', '=126', '일정 위치')
put_prop(M, 'lblMyCoBig', 'Height', '=38', '일정 높이')
put_prop(M, 'lblMyCoBig', 'Size', '=26', '일정 크게')
put_prop(M, 'lblMyCoBig', 'Text', f'=Month({S}.VisitDate) & "월 " & Day({S}.VisitDate) & "일 (" & Mid("일월화수목금토", Max(1, Weekday({S}.VisitDate, StartOfWeek.Sunday)), 1) & ")  " & {S}.ScheduleText', '맨 위: 방문 일정')
put_prop(M, 'lblMyTour', 'Y', '=170', '투어 줄 위치')
put_prop(M, 'lblMyTour', 'Color', '=cInk2', '투어 줄 보조 색')
put_prop(M, 'lblMyTour', 'Text', f'={S}.TourName & " · " & {S}.Company', '투어 · 업체 한 줄')
put_prop(M, 'lineMy1', 'Y', '=208', '구분선')
# 참석자 입력 현황 (진행 중인 신청만)
put_prop(M, 'lblAttH', 'Text', '="참석자 입력 현황"', '참석자 제목')
put_prop(M, 'lblAttH', 'Y', '=224', '참석자 제목 위치')
put_prop(M, 'lblAttH', 'Height', '=20', '참석자 제목 높이')
put_prop(M, 'lblAttH', 'Size', '=13', '참석자 제목 크기')
put_prop(M, 'lblAttH', 'Color', '=cInk2', '참석자 제목 보조 색')
put_prop(M, 'lblAttH', 'Visible', OPEN, '참석자 영역: 진행 중일 때만')
put_prop(M, 'lblAttCount', 'Y', '=248', '제출 수 위치')
put_prop(M, 'lblAttCount', 'Size', '=22', '제출 수 크기')
put_prop(M, 'lblAttCount', 'Text', f'=Coalesce({S}.AttendeeCount, 0) & " / " & Coalesce({S}.ExpectedHeadcount, 0) & "명 제출" & If({OV}, "  (+" & (Coalesce({S}.AttendeeCount, 0) - Coalesce({S}.ExpectedHeadcount, 0)) & ")", "")', '제출 수 짧게')
put_prop(M, 'lblAttCount', 'Visible', OPEN, '제출 수: 진행 중일 때만')
for c in ('recBarBg', 'recBarFill'):
    put_prop(M, c, 'Y', '=292', f'{c} 위치')
    put_prop(M, c, 'Visible', OPEN, f'{c}: 진행 중일 때만')
edit(M, block(M, 'lblAttHint'), '', why='개인정보 안내 문장 삭제')
put_prop(M, 'lblMyLinkCap', 'Y', '=316', '링크 제목 위치')
put_prop(M, 'lblMyLinkCap', 'Size', '=13', '링크 제목 크기')
put_prop(M, 'txtMyLink', 'Y', '=338', '링크 칸 위치')
put_prop(M, 'btnMyCopy', 'Y', '=336', '링크 열기 위치')
UP = f'If({S}.Status in ["취소", "거절"], -56, 0)'   # 거절 · 취소는 참석자 영역이 없어 아래 내용을 위로
put_prop(M, 'lineMy2', 'Y', f'=396 + {UP}', '구분선 2')
# 거절 · 취소: 같은 자리에 사유를 크게 (참석자 영역과 동시에 보이지 않음)
clone(M, 'lineMy2', 'recMyReason', 'lineMy2', {'X': '=588', 'Y': '=224', 'Width': '=726', 'Height': '=96', 'Fill': '=cRedBg', 'Visible': CLOSED}, '사유 상자')
put_prop(M, 'myr6K', 'X', '=608', '사유 제목 위치')
put_prop(M, 'myr6K', 'Y', '=238', '사유 제목 위치')
put_prop(M, 'myr6K', 'Width', '=300', '사유 제목 폭')
put_prop(M, 'myr6K', 'Height', '=20', '사유 제목 높이')
put_prop(M, 'myr6K', 'Size', '=12', '사유 제목 크기')
put_prop(M, 'myr6K', 'Color', '=cRed', '사유 제목 빨강')
put_prop(M, 'myr6K', 'Text', f'=If({S}.Status = "취소", "취소 사유", "거절 사유")', '사유 제목 문구')
put_prop(M, 'myr6K', 'Visible', CLOSED, '사유 제목: 거절 · 취소')
put_prop(M, 'myr6V', 'X', '=608', '사유 위치')
put_prop(M, 'myr6V', 'Y', '=262', '사유 위치')
put_prop(M, 'myr6V', 'Width', '=686', '사유 폭')
put_prop(M, 'myr6V', 'Height', '=46', '사유 높이')
put_prop(M, 'myr6V', 'Size', '=15', '사유 크기')
put_prop(M, 'myr6V', 'Text', f'=If({S}.Status = "취소", Coalesce({S}.CancelReason, "-"), Coalesce({S}.AdminMemo, "-"))', '사유 문구')
put_prop(M, 'myr6V', 'Visible', CLOSED, '사유: 거절 · 취소')
# 신청 정보: 5줄 → 3줄 (담당자 · 방문 정보 한 줄 · 사전 정보는 있을 때만)
put_prop(M, 'lblMyInfoH', 'Text', '="신청 정보"', '신청 정보 제목')
put_prop(M, 'lblMyInfoH', 'Y', f'=412 + {UP}', '신청 정보 제목 위치')
put_prop(M, 'lblMyInfoH', 'Height', '=20', '신청 정보 제목 높이')
put_prop(M, 'lblMyInfoH', 'Size', '=13', '신청 정보 제목 크기')
put_prop(M, 'lblMyInfoH', 'Color', '=cInk2', '신청 정보 제목 보조 색')
for c, y in [('myr1K', 444), ('myr1V', 444), ('myr2K', 482), ('myr2V', 482), ('myr5K', 542), ('myr5V', 542)]:
    put_prop(M, c, 'Y', f'={y} + {UP}', f'{c} 위치')
put_prop(M, 'myr2K', 'Text', '="방문 정보"', '방문 정보 제목')
put_prop(M, 'myr2V', 'Height', '=50', '방문 정보 높이 (두 줄)')
put_prop(M, 'myr2V', 'VerticalAlign', '=VerticalAlign.Top', '방문 정보 위쪽 정렬')
put_prop(M, 'myr2V', 'Text', f'=With({{s: {S}}}, s.Category & If(s.ClientType = "-", "", " · " & s.ClientType) & If(s.Industry = "-", "", " · " & s.Industry) & " · " & s.Purpose & " · " & s.Language & If(s.Interpreter = "Y", " · 통역 동반(" & s.InterpreterLanguage & ")", ""))', '방문 유형 · 업종 · 목적 · 언어를 한 줄로')
for c in ('myr3K', 'myr3V', 'myr4K', 'myr4V'):
    edit(M, block(M, c), '', why=f'{c} 삭제 (방문 정보에 합침)')
put_prop(M, 'myr5K', 'Text', '="사전 정보"', '사전 정보 제목')
put_prop(M, 'myr5V', 'Height', '=60', '사전 정보 높이')
put_prop(M, 'myr5V', 'VerticalAlign', '=VerticalAlign.Top', '사전 정보 위쪽 정렬')
for c in ('myr5K', 'myr5V'):
    put_prop(M, c, 'Visible', f'=!IsBlank(Trim({S}.HostComment)) && Trim({S}.HostComment) <> "-"', f'{c}: 입력했을 때만')

# 1-5) 통계 화면 (12/3): 기간 칸 넓히기 · 관리자에게 필요 없는 설명 줄이기
ST = 'scrStats'
set_prop(ST, 'dpFrom', 'Width', '=200', '시작일 칸 넓힘 (연 · 월 · 일이 다 보이게)')
set_prop(ST, 'lblTilde', 'X', '=612', '~ 위치')
set_prop(ST, 'dpTo', 'X', '=636', '종료일 위치')
set_prop(ST, 'dpTo', 'Width', '=200', '종료일 칸 넓힘')
set_prop(ST, 'lblPartSub', 'Text', '="파트너사 소개 고객 " & PartnerTotal & "건 · 파트너사 " & CountRows(PartnerRows) & "곳"', '파트너사: 묶는 규칙 설명 삭제')
set_prop(ST, 'lblW1Sub', 'Text', '="신청 건수"', '담당(실) 설명 짧게')
set_prop(ST, 'lblW2Sub', 'Text', '=""', '투어 언어: 고정 숫자(3건) 설명 삭제 (아래에 실제 건수 표시)')
set_prop(ST, 'lblW3Sub', 'Text', '="참석자 수 기준"', '참석자 직무 설명 짧게')
set_prop(ST, 'lblTrendSub', 'Text', '=StatYear & "년 · 선택 기간 밖의 달은 흐리게"', '추이 설명 짧게')

# 2) 대기 신청도 시간 차지(웹과 같음, 11/11) + 신청번호 무작위 4자리 — 우리 완성본 수식을 옮기고 개발자 파트너사명 규칙은 유지
f = ours('scrBook', 'btnNext', 'OnSelect')
f = f.replace('PartnerName: If(gCategory = "external" && gClientType = "파트너사 소개 고객", Trim(txtPartner.Text), "-"),',
              'PartnerName: If(gCategory = "external" && gClientType = "파트너사 소개 고객", Substitute(Trim(txtPartner.Text), ",", " "), "-"),')
old_set = 'Set(gDoneLink, Substitute(FormsPrefillUrl, "REQNO", no));'
assert f.count(old_set) == 1
f = f.replace(old_set, old_set + '\n                Set(gDoneMailN, CountRows(Filter(Split(Substitute(Trim(txtAttMail.Text), ",", ";"), ";"), Len(Trim(Value)) > 0)));')
assert 'Substitute(Trim(txtPartner.Text)' in f and 'gClaim' in f and 'ConsentAt' not in f
set_prop('scrBook', 'btnNext', 'OnSelect', f, '신청: 대기 자리 먼저 잡기 · 무작위 신청번호 · 동의 시각 저장 안 함')

# 3) 담당자 의견 → 고객사 물성 및 관심 설비 사전 정보 (웹 PR #102)
set_prop('scrBook', 'lblComment', 'Text', '="고객사 물성 및 관심 설비 사전 정보 (선택)"', '사전 정보 칸 이름')
b = block('scrBook', 'txtComment')
edit('scrBook', b, b.replace('            Default: =""\n', '            Default: =""\n            HintText: ="취급 물성(품목·포장 형태·보관 온도 등)과 관심 있는 설비를 미리 적어 주시면 투어 가이드 시 참고하겠습니다."\n', 1), why='사전 정보 입력 예시')

# 4) 공휴일 목록이 끝난 해 뒤 날짜 닫기 + 관리자 알림
s = mfiles[yname('App')].decode('utf-8')
m = re.search(r'(\n( *)HolidayKeys = \[.*?\];\n)', s, re.S)
edit('App', m.group(1), m.group(1) + m.group(2) + '// [PA 전용] 공휴일 목록의 마지막 해. 그 뒤 날짜는 신청 달력에서 닫고 관리자 화면에서 알림 · 웹은 공휴일을 해마다 계산\n'
     + m.group(2) + 'HolidayLastYear = Max(ForAll(HolidayKeys As h, {Y: Value(Left(h.Value, 4))}), Y);\n', why='HolidayLastYear')
edit('App', '&& D >= If(gTour.Mtv, EarliestMtv, EarliestBase) && !(K in HolidayKeys.Value)}',
     '&& D >= If(gTour.Mtv, EarliestMtv, EarliestBase) && !(K in HolidayKeys.Value) && Year(D) <= HolidayLastYear}', why='신청 달력 공휴일 목록 끝 뒤 닫기')
edit('scrAdmin', '        ClearCollect(colBusy, Filter(TourBusy, MonthKey = Text(gMonth, "yyyy-mm")))\n    Children:',
     '        ClearCollect(colBusy, Filter(TourBusy, MonthKey = Text(gMonth, "yyyy-mm")));\n'
     '        // [PA 전용] 공휴일 목록이 끝나 가면 알림 · 웹은 공휴일 자동 계산\n'
     '        If(Year(Today()) + 1 > HolidayLastYear, Notify("공휴일 목록(App.Formulas 의 HolidayKeys)이 " & HolidayLastYear & "년까지만 있습니다. 그 뒤 날짜는 신청 달력에서 닫혀 있으니 다음 해 공휴일을 추가해 주세요.", NotificationType.Warning))\n    Children:',
     why='관리자 화면 공휴일 알림')

# 5) 실제 방문 인원 (ActualHeadcount 숫자 열) — 통계 인원은 실제 → 신청 인원 순 (웹 headcountOf)
HC = 'Coalesce(ActualHeadcount, ExpectedHeadcount)'
edit('App', 'KpiCur3 = Coalesce(Sum(StatBase, ExpectedHeadcount), 0);', f'KpiCur3 = Coalesce(Sum(StatBase, {HC}), 0);', why='KPI 방문 인원')
edit('App', 'KpiPrev3 = Coalesce(Sum(StatBasePrev, ExpectedHeadcount), 0);', f'KpiPrev3 = Coalesce(Sum(StatBasePrev, {HC}), 0);', why='KPI 방문 인원(전년)')
edit('App', 'Heads: Sum(Rows, ExpectedHeadcount),', f'Heads: Sum(Rows, {HC}),', why='파트너사별 인원')
EDIT_VIS = '=gShowEdit && gEditMode = "edit" && Left(gSel.Title, 1) <> "M"'
NEWCTL = f'''      - lblEdActual:
          Control: Label@2.5.1
          Properties:
            Text: ="실제 방문 인원"
            X: =1023
            Y: =504
            Width: =136
            Height: =18
            Color: =cInk2
            Font: =Font.'Segoe UI'
            FontWeight: =FontWeight.Normal
            PaddingBottom: =0
            PaddingLeft: =0
            PaddingRight: =0
            PaddingTop: =0
            Size: =12
            Visible: {EDIT_VIS}
      - txtEdActual:
          Control: Classic/TextInput@2.3.2
          Properties:
            Default: =If(gEditMode = "edit" && !IsBlank(gSel.ActualHeadcount), Text(gSel.ActualHeadcount), "")
            HintText: ="비우면 신청 인원"
            X: =1023
            Y: =524
            Width: =136
            Height: =34
            BorderColor: =cLine
            BorderThickness: =1
            Color: =cInk
            Fill: =cSurface
            FocusedBorderColor: =cInk
            Font: =Font.'Segoe UI'
            Format: =TextFormat.Number
            HoverBorderColor: =cInk3
            PaddingLeft: =10
            PaddingRight: =10
            RadiusBottomLeft: =2
            RadiusBottomRight: =2
            RadiusTopLeft: =2
            RadiusTopRight: =2
            Size: =12
            Visible: {EDIT_VIS}
      - chkEdMail:
          Control: Classic/CheckBox@2.1.0
          Properties:
            Text: ="방문 완료 시 참석자에게 방명록 메일 보내기"
            Default: =If(gEditMode = "edit", gSel.FeedbackMailOn = "Y", false)
            X: =891
            Y: =568
            Width: =268
            Height: =28
            CheckboxBackgroundFill: =If(Self.Value, cPrimary, cWhite)
            CheckboxBorderColor: =cInk3
            CheckmarkFill: =cWhite
            Color: =cInk
            Font: =Font.'Segoe UI'
            Size: =11
            Visible: =gShowEdit && (gEditMode = "new" || Left(gSel.Title, 1) = "M")
'''
b = block('scrAdmin', 'txtEdHeads')
edit('scrAdmin', b, b + NEWCTL, why='정보 수정 창: 실제 방문 인원 · 수기 건 방명록 메일 선택')
edit('scrAdmin', 'Reset(txtEdHeads)', 'Reset(txtEdHeads); Reset(txtEdActual); Reset(chkEdMail)', count=2, why='창 열 때 초기화')
edit('scrAdmin', '!IsNumeric(txtEdHeads.Text) || Value(txtEdHeads.Text) <= 0, Notify("방문 인원을 입력하세요.", NotificationType.Warning),',
     '!IsNumeric(txtEdHeads.Text) || Value(txtEdHeads.Text) <= 0, Notify("방문 인원을 입력하세요.", NotificationType.Warning),\n'
     '                  !IsBlank(Trim(txtEdActual.Text)) && (!IsNumeric(txtEdActual.Text) || Value(txtEdActual.Text) < 0), Notify("실제 방문 인원은 숫자로 입력하세요.", NotificationType.Warning),',
     why='실제 방문 인원 숫자 확인')
s = mfiles[yname('scrAdmin')].decode('utf-8')
m = re.search(r'\n( *)ExpectedHeadcount: Value\(txtEdHeads\.Text\),\n', s)
edit('scrAdmin', m.group(0), m.group(0) + m.group(1) + 'ActualHeadcount: If(gEditMode = "edit" && Left(no, 1) <> "M" && !IsBlank(Trim(txtEdActual.Text)), Value(txtEdActual.Text), Blank()),\n'
     + m.group(1) + 'FeedbackMailOn: If(Left(no, 1) = "M" && chkEdMail.Value, "Y", "N"),  // [PA 전용] 수기 건 방문 완료 방명록 메일 여부 (흐름 TDLVisitDecision) · 웹은 수기 등록 창 체크\n',
     why='저장: ActualHeadcount · FeedbackMailOn')
s = mfiles[yname('scrAdmin')].decode('utf-8')
i = s.index('=With({n: CountRows(galAtt.AllItems)}, "제출 " & Coalesce(n, 0) & "명 (신청 시 예상 "')
j = s.index('\n', i)
line = s[i:j]
assert line.endswith(')')
edit('scrAdmin', line, line[:-1] + ' & If(IsBlank(gSel.ActualHeadcount), "", " · 실제 방문 " & gSel.ActualHeadcount & "명"))', why='상세: 실제 방문 인원 표시')

# 6) 대기 자리 처리: 승인(자기 대기 자리는 겹침에서 빼고 → 예약 자리로), 거절(대기 자리 삭제), 정보 수정 · 데이터 관리 동기화
edit('scrAdmin', 'done && CountRows(Filter(Filter(TourBusy, DateKey = cur.DateKey), ', 'done && CountRows(Filter(Filter(TourBusy, DateKey = cur.DateKey, Title <> cur.Title), ', why='승인 겹침에서 자기 대기 자리 제외')
s = mfiles[yname('scrAdmin')].decode('utf-8')
m = re.search(r'\n( *)done,\n( *)Patch\(\n( *)TourBusy,\n', s)
assert m and s.count(m.group(0)) == 1
edit('scrAdmin', m.group(0), f'\n{m.group(1)}done,\n{m.group(2)}RemoveIf(TourBusy, Title = cur.Title, Kind = "대기");\n{m.group(2)}Patch(\n{m.group(3)}TourBusy,\n', why='승인 확정: 대기 자리 → 예약 자리')
edit('scrAdmin', 'Notify("거절했습니다. 거절 메일이 발송됩니다.", NotificationType.Success),',
     'RemoveIf(TourBusy, Title = cur.Title, Kind = "대기"); Notify("거절했습니다. 거절 메일이 발송됩니다.", NotificationType.Success),', why='거절: 대기 자리 삭제')
edit('scrAdmin', '{occ: gEdTour <> "other" && st = "승인"}', '{occ: gEdTour <> "other" && st in ["대기", "승인"]}', why='정보 수정: 대기도 자리 차지')
s = mfiles[yname('scrAdmin')].decode('utf-8')
m = re.search(r'\n( *)occ,\n( *)Patch\(\n *TourBusy,\n *Defaults\(TourBusy\),\n(?: *.*\n){2,3}? *Kind: "예약", Reason: "-"\n', s)
assert m
edit('scrAdmin', m.group(0), m.group(0).replace('Kind: "예약", Reason: "-"', 'Kind: If(st = "대기", "대기", "예약"), Reason: "-"'), why='정보 수정: 대기는 대기 자리')
edit('scrData', 'RemoveIf(TourBusy, Title = old.Title, Kind = "예약");', 'RemoveIf(TourBusy, Title = old.Title, Kind <> "막힘");', why='데이터 관리 동기화')
edit('scrData', 'If(no <> old.Title, RemoveIf(TourBusy, Title = no, Kind = "예약"));', 'If(no <> old.Title, RemoveIf(TourBusy, Title = no, Kind <> "막힘"));', why='데이터 관리 동기화')
edit('scrData', 'st in ["승인", "완료"],', 'st in ["대기", "승인", "완료"],', why='데이터 관리 동기화: 대기 포함')
s = mfiles[yname('scrData')].decode('utf-8')
i = s.index('{Title: no, DateKey: Trim(txtEfVDateKey.Text)')
j = s.index('\n', i)
line = s[i:j]
assert line.count('Kind: "예약"') == 1
edit('scrData', line, line.replace('Kind: "예약"', 'Kind: If(st = "대기", "대기", "예약")'), why='데이터 관리 동기화: 대기 자리')

files[APP] = None


# ============================================================ 흐름
def flow(prefix):
    n = next(x for x in order if x.startswith('Workflows/' + prefix))
    return n, json.loads(files[n])


def save(n, d):
    files[n] = json.dumps(d, ensure_ascii=False).encode('utf-8')


# C 결정: 후기 메일 — 미래 방문일 발송 막기(테스트 해제 되돌림) · 수기 건은 FeedbackMailOn = Y 일 때만 · 외국인 이름은 영문 메일
n, d = flow('TDLVisitDecision')
cs = d['properties']['definition']['actions']['Switch']['cases']['완료']['actions']['후기조건']
conds = cs['expression']['and']
conds.append({'lessOrEquals': ["@formatDateTime(triggerOutputs()?['body/field_3'], 'yyyy-MM-dd')",
                               "@formatDateTime(convertFromUtc(utcNow(), 'Korea Standard Time'), 'yyyy-MM-dd')"]})
conds.append({'or': [{'not': {'startsWith': ["@triggerOutputs()?['body/Title']", 'M']}},
                     {'equals': ["@coalesce(triggerOutputs()?['body/FeedbackMailOn'], 'N')", 'Y']}]})
acts = cs['actions']
src_list = acts['후기메일']['inputs']['from']
acts['외국인이름'] = {'type': 'Query', 'runAfter': {'후기링크': ['Succeeded']},
                  'inputs': {'from': src_list, 'where': "@and(not(empty(trim(coalesce(item()?['Title'], '')))), "
                             + ", ".join("not(contains(toUpper(uriComponent(trim(coalesce(item()?['Title'], '')))), '%%%s'))" % h for h in ['EA', 'EB', 'EC', 'ED']) + ")"}}
acts['영문주소'] = {'type': 'Select', 'runAfter': {'외국인이름': ['Succeeded']},
                 'inputs': {'from': "@body('외국인이름')", 'select': acts['후기메일']['inputs']['select']}}
acts['후기발송']['runAfter'] = {'영문주소': ['Succeeded']}
lang = acts['후기발송']['actions']['주소있나']['actions']['후기메일발송']
assert lang['expression'] == {'equals': ["@equals(triggerOutputs()?['body/field_23'], '한국어')", True]}
lang['expression'] = {'equals': ["@and(equals(triggerOutputs()?['body/field_23'], '한국어'), not(contains(body('영문주소'), items('후기발송'))))", True]}
save(n, d)
log.append('흐름 C: 후기 메일 미래 방문일 막기 · 수기 건 FeedbackMailOn · 외국인 이름 영문')

# A 접수: 참석자에게 가는 안내 메일의 보유기간 문구를 보안팀 기준(방문 종료일로부터 3개월 후 파기)으로
n, d = flow('TDLVisitSubmitted')
txt = json.dumps(d, ensure_ascii=False)
OLD_RET = '입력하신 정보는 출입 등록과 방문 안내에만 쓰이며 방문일로부터 1년 뒤 삭제됩니다.'
assert txt.count(OLD_RET) == 1, '참석자 안내 메일의 보유기간 문구를 찾지 못함'
txt = txt.replace(OLD_RET, '입력하신 정보는 참석자 확인 · 출입 등록 · 방문 안내 · 방문 후 만족도 조사 안내에만 쓰이며 <b><u>방문 종료일로부터 3개월 후 파기</u></b>됩니다.')
save(n, json.loads(txt))
log.append('흐름 A: 참석자 안내 메일 보유기간 3개월')

# D 보관: 매일, 참석자 정보 방문 종료일로부터 3개월 (보안팀 11/23). 방명록 1년은 그대로
n, d = flow('TDLRetention')
df = d['properties']['definition']
for t in df['triggers'].values():
    t['recurrence'] = {'frequency': 'Day', 'interval': 1, 'schedule': {'hours': ['3'], 'minutes': [0]}, 'timeZone': 'Korea Standard Time'}
p = df['actions']['만료']['inputs']['parameters']
assert p['$filter'].startswith('field_9 lt ')
p['$filter'] = "field_9 lt '@{addToTime(utcNow(), -3, 'Month', 'yyyy-MM-dd')}'"
save(n, d)
log.append('흐름 D: 매일 · 참석자 3개월')

# B 참석자 수집: 동의하지 않은 응답(Forms 분기로 성함 없이 끝남) 저장 안 함 · 알림 메일 받는 사람
n, d = flow('TDLAttendeeCollect')
acts = d['properties']['definition']['actions']
if '동의확인' not in acts:
    name_expr = acts['Create_item']['inputs']['parameters']['item/Title']
    assert name_expr.startswith("@outputs('응답')")
    first = [k for k, v in acts.items() if v.get('runAfter') == {'응답': ['Succeeded']}]
    acts['동의확인'] = {'type': 'If', 'runAfter': {'응답': ['Succeeded']},
                     'expression': {'and': [{'equals': ['@empty(trim(coalesce(' + name_expr[1:] + ", '')))", True]}]},
                     'actions': {'동의안함_종료': {'type': 'Terminate', 'runAfter': {}, 'inputs': {'runStatus': 'Succeeded'}}},
                     'else': {'actions': {}}}
    for k in first:
        acts[k]['runAfter'] = {'동의확인': ['Succeeded']}
txt = json.dumps(d, ensure_ascii=False)
mails = set(re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', txt))
for m_ in mails:
    if m_.lower() != ALERT_MAIL.lower():
        txt = txt.replace(m_, ALERT_MAIL)
files[n] = txt.encode('utf-8')
log.append(f'흐름 B: 동의 안 한 응답 저장 안 함 · 알림 메일 {len(mails)}곳 → 지정 메일')

# ============================================================ 앱 파일 · 버전 · 묶기
# 고친 화면 YAML 이 읽히는지 먼저 확인 (깨진 파일이 zip 에 들어가지 않게)
for nm in ms_order:
    if nm.replace('\\', '/').startswith('Src/') and nm.endswith('.pa.yaml'):
        try:
            yaml.safe_load(mfiles[nm].decode('utf-8'))
        except Exception as e:
            sys.exit(f'YAML 읽기 실패: {nm}: {e}')

buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    for nm in ms_order:
        z.writestr(nm, mfiles[nm])
files[APP] = buf.getvalue()
sx = files['solution.xml'].decode('utf-8')
sx = re.sub(r'<Version>[^<]+</Version>', f'<Version>{VERSION}</Version>', sx, count=1)
files['solution.xml'] = sx.encode('utf-8')
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
files['customizations.xml'] = re.sub(r'<AppVersion>[^<]*</AppVersion>', f'<AppVersion>{now}</AppVersion>', files['customizations.xml'].decode('utf-8'), count=1).encode('utf-8')
with zipfile.ZipFile(OUT_ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
    for nm in order:
        z.writestr(nm, files[nm])
for x in log:
    print(' ·', x)
print('ok', VERSION, OUT_ZIP)
