# 휴대폰 세로 화면 5개의 소스(Src/scrM*.pa.yaml)를 만듦 (12/14)
#
#   python3 v3_mobile_src.py <Src 폴더>        → Src/scrMTour · scrMDate · scrMInfo · scrMDone · scrMMy .pa.yaml 을 새로 씀
#
# 화면 배치는 폭 mW(= App.Width) 기준이라 360 ~ 430 폭 휴대폰에서 같은 모양. 고정 문구는 폭 360 에서 칸 안에 다 들어가는지
# 이 파일이 스스로 점검하고(check_src.py 와 같은 글자 폭 어림), 넘치면 파일을 쓰지 않고 멈춤.
# 만든 화면은 빌드 때 v3_mobile.py 가 앱에 넣음. 신청 저장 수식 · 빠진 필수 항목 · 업종 / 방문 목적 목록은
# 빌드 때 PC 신청 화면(scrBook)의 최종 수식을 옮겨 채우므로 여기서는 자리표시만 둠.
import os, re, sys, unicodedata

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Src')
CHECK_W = 360          # 글자 폭 점검 기준 화면 폭
PAD = 16               # 좌우 여백
TOP = 56               # 위 머리띠 높이
TAB = 64               # 아래 메뉴 높이
problems = []


# ---------------------------------------------------------------- 글자 폭 (check_src.py 와 같은 어림)
def tw(t, size):
    px = size * 4 / 3
    w = 0
    for ch in t:
        if '가' <= ch <= '힣' or unicodedata.east_asian_width(ch) in 'WF':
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


def at360(expr):
    """폭 수식(mW 만 쓰는 사칙연산)을 폭 360 에서 계산"""
    e = str(expr).lstrip('=')
    e = re.sub(r'//.*', '', e)
    if not re.fullmatch(r'[\d\s+\-*/().mW]+', e):
        return None
    return eval(e.replace('mW', str(CHECK_W)))


# ---------------------------------------------------------------- YAML 쓰기
def val(v):
    v = str(v)
    return v if v.startswith('=') else '=' + v


def props(p, ind):
    out = ''
    for k, v in p.items():
        if v is None:
            continue
        v = val(v)
        if '\n' in v or ': ' in v or ' #' in v or v.endswith(':'):
            out += ' ' * ind + k + ': |-\n' + ''.join(' ' * (ind + 2) + ln + '\n' for ln in v.split('\n'))
        else:
            out += ' ' * ind + k + ': ' + v + '\n'
    return out


class C:
    def __init__(self, name, control, p, children=None, variant=None):
        self.name, self.control, self.p, self.children, self.variant = name, control, p, children or [], variant

    def y(self, ind):
        s = ' ' * ind + f'- {self.name}:\n' + ' ' * (ind + 4) + f'Control: {self.control}\n'
        if self.variant:
            s += ' ' * (ind + 4) + f'Variant: {self.variant}\n'
        s += ' ' * (ind + 4) + 'Properties:\n' + props(self.p, ind + 6)
        if self.children:
            s += ' ' * (ind + 4) + 'Children:\n' + ''.join(c.y(ind + 6) for c in self.children)
        return s


def check_text(name, text, size, width, one_line, pad=0):
    m = re.fullmatch(r'="((?:[^"]|"")*)"(\s*//.*)?', str(text).strip())
    if not m:
        return
    t = m.group(1)
    if '…' in t or '...' in t or '·' in t or '●' in t:
        problems.append(f'{name}: 말줄임 또는 점 글자 {t!r}')
    w = at360(width)
    if one_line and w is not None and tw(t, size) + pad > w + 1:
        problems.append(f'{name}: 폭 360 에서 글자가 칸보다 김 {t!r} 필요 {round(tw(t, size) + pad)} 칸 {round(w)}')


def lbl(name, text, x, y, w, h, size=14, color='cInk', weight=None, align=None, wrap=False, valign=None, visible=None, fill=None, onselect=None, font=None):
    check_text(name, text, size, w, not wrap)
    p = {'Font': font or "=Font.'Segoe UI'", 'PaddingBottom': '=0', 'PaddingLeft': '=0', 'PaddingRight': '=0', 'PaddingTop': '=0',
         'Text': text, 'X': x, 'Y': y, 'Width': w, 'Height': h, 'Size': f'={size}', 'Color': color if color.startswith('=') else '=' + color,
         'Wrap': '=true' if wrap else '=false'}
    if weight:
        p['FontWeight'] = '=FontWeight.' + weight
    if align:
        p['Align'] = '=Align.' + align
    if valign:
        p['VerticalAlign'] = '=VerticalAlign.' + valign
    if fill:
        p['Fill'] = fill
    if visible:
        p['Visible'] = visible
    if onselect:
        p['OnSelect'] = onselect
    return C(name, 'Label@2.5.1', p)


def rect(name, x, y, w, h, fill='cSurface', border=None, bw=1, visible=None, onselect=None):
    p = {'BorderColor': border or '=Color.Transparent', 'BorderThickness': f'={bw if border else 0}', 'Fill': fill if fill.startswith('=') else '=' + fill,
         'X': x, 'Y': y, 'Width': w, 'Height': h}
    if visible:
        p['Visible'] = visible
    if onselect:
        p['OnSelect'] = onselect
    return C(name, 'Rectangle@2.3.0', p)


def btn(name, text, x, y, w, h, onselect, size=15, fill='cPrimary', color='cWhite', border=None, hover=None, pressed=None,
        visible=None, mode=None, weight='Semibold', radius=2, align=None, padl=4):
    check_text(name, text, size, w, True, pad=padl + 4)
    p = {'BorderColor': border or '=Color.Transparent', 'BorderThickness': '=1' if border else '=0',
         'Color': color if color.startswith('=') else '=' + color,
         'DisabledColor': '=cWhite', 'DisabledFill': '=cInk3',
         'Fill': fill if fill.startswith('=') else '=' + fill, 'Font': "=Font.'Segoe UI'", 'FontWeight': '=FontWeight.' + weight,
         'HoverColor': color if color.startswith('=') else '=' + color,
         'HoverFill': hover or (fill if fill.startswith('=') else '=' + fill),
         'PressedColor': color if color.startswith('=') else '=' + color,
         'PressedFill': pressed or hover or (fill if fill.startswith('=') else '=' + fill),
         'OnSelect': onselect,
         'PaddingBottom': '=0', 'PaddingLeft': f'={padl}', 'PaddingRight': '=4', 'PaddingTop': '=0',
         'RadiusBottomLeft': f'={radius}', 'RadiusBottomRight': f'={radius}', 'RadiusTopLeft': f'={radius}', 'RadiusTopRight': f'={radius}',
         'Size': f'={size}', 'Text': text, 'X': x, 'Y': y, 'Width': w, 'Height': h}
    if align:
        p['Align'] = '=Align.' + align
    if visible:
        p['Visible'] = visible
    if mode:
        p['DisplayMode'] = mode
    return C(name, 'Classic/Button@2.2.0', p)


def inp(name, x, y, w, miss_key, default='=""', hint=None, h=44, multi=False, number=False, maxlen=None, visible=None):
    fill = f'=If(gTried && "{miss_key}" in lblBookMissingM.Text, cRedBg, cSurface)' if miss_key else '=cSurface'
    bc = f'=If(gTried && "{miss_key}" in lblBookMissingM.Text, cPrimary, cLine)' if miss_key else '=cLine'
    p = {'BorderColor': bc, 'BorderThickness': '=1', 'Color': '=cInk', 'Default': default, 'Fill': fill, 'FocusedBorderColor': '=cInk',
         'Font': "=Font.'Segoe UI'", 'Height': f'={h}', 'HoverBorderColor': '=cInk3', 'PaddingLeft': '=12', 'PaddingRight': '=12',
         'RadiusBottomLeft': '=2', 'RadiusBottomRight': '=2', 'RadiusTopLeft': '=2', 'RadiusTopRight': '=2', 'Size': '=15',
         'Width': w, 'X': x, 'Y': y}
    if hint:
        p['HintText'] = hint
    if multi:
        p['Mode'] = '=TextMode.MultiLine'
    if number:
        p['Format'] = '=TextFormat.Number'
    if maxlen:
        p['MaxLength'] = f'={maxlen}'
    if visible:
        p['Visible'] = visible
    return C(name, 'Classic/TextInput@2.3.2', p)


def gal(name, items, x, y, w, h, tsize, children, wrap=1, onselect=None, visible=None, scrollbar=False):
    p = {'Fill': '=Color.Transparent', 'Height': h, 'Items': items, 'ShowScrollbar': '=true' if scrollbar else '=false',
         'TemplateFill': '=Color.Transparent', 'TemplatePadding': '=0', 'TemplateSize': f'={tsize}', 'Width': w, 'WrapCount': f'={wrap}',
         'X': x, 'Y': y}
    if onselect:
        p['OnSelect'] = onselect
    if visible:
        p['Visible'] = visible
    return C(name, 'Gallery@2.15.0', p, children, variant='Vertical')


def img(name, image, x, y, w, h, onselect=None, visible=None):
    p = {'BorderThickness': '=0', 'ImagePosition': '=ImagePosition.Fit', 'Image': image, 'X': x, 'Y': y, 'Width': w, 'Height': h}
    if onselect:
        p['OnSelect'] = onselect
    if visible:
        p['Visible'] = visible
    return C(name, 'Image@2.2.3', p)


FULL = f'=mW - {2 * PAD}'


# ---------------------------------------------------------------- 공통: 위 머리띠 · 아래 메뉴
def topbar(s, title, back=None, step=None):
    out = [rect(f'recTop{s}', '=0', '=0', '=mW', f'={TOP}', fill='cHeader'),
           rect(f'recTopRed{s}', '=0', f'={TOP - 2}', '=mW', '=2', fill='cBrand')]
    tx = PAD
    if back:
        out.append(btn(f'btnBack{s}', '="‹"', '=4', '=6', '=44', '=44', back, size=24, fill='=Color.Transparent', color='cWhite',
                       hover='=RGBA(42, 47, 56, 1)', weight='Normal', padl=0))
        tx = 48
    out.append(lbl(f'lblTop{s}', f'="{title}"', f'={tx}', '=14', f'=mW - {tx + 80}', '=28', size=17, color='cWhite', weight='Semibold'))
    if step:
        out.append(lbl(f'lblStep{s}', f'="{step}"', '=mW - 72', '=18', '=56', '=20', size=13, color='RGBA(154, 161, 170, 1)', align='Right'))
    return out


TABS = [('Book', '방문 신청', 'IcCalplus', 'Navigate(scrMTour, ScreenTransition.None)'),
        ('My', '내 신청', 'IcList', 'Set(gMyPick, ""); Navigate(scrMMy, ScreenTransition.None)'),
        ('Pc', 'PC 화면', 'IcMonitor', 'Navigate(scrBook, ScreenTransition.None)  // [PA 전용] 휴대폰에서 PC 화면 열기(관리자 화면 포함) · 웹은 같은 주소가 폭에 맞춰 바뀜')]


def tabbar(s, active):
    out = [rect(f'recTab{s}', '=0', f'=mH - {TAB}', '=mW', f'={TAB}', fill='cHeader')]
    for i, (k, t, ic, go) in enumerate(TABS):
        on = k == active
        x = f'=mW * {i} / 3'
        out.append(btn(f'btnTab{k}{s}', '=""', x, f'=mH - {TAB}', '=mW / 3', f'={TAB}', '=' + go, fill='=Color.Transparent',
                       color='cWhite', hover='=RGBA(42, 47, 56, 1)', pressed='=RGBA(42, 47, 56, 1)', padl=0))
        out.append(img(f'imgTab{k}{s}', f'={ic}{1 if on else 0}', f'=mW * {i} / 3 + mW / 6 - 11', f'=mH - {TAB} + 10', '=22', '=22',
                       onselect=f'=Select(btnTab{k}{s})'))
        out.append(lbl(f'lblTab{k}{s}', f'="{t}"', x, f'=mH - {TAB} + 36', '=mW / 3', '=18', size=12,
                       color='cWhite' if on else 'RGBA(154, 161, 170, 1)', weight='Semibold' if on else None, align='Center',
                       onselect=f'=Select(btnTab{k}{s})'))
        if on:
            out.append(rect(f'recTabOn{k}{s}', f'=mW * {i} / 3 + mW / 6 - 16', f'=mH - {TAB}', '=32', '=3', fill='cBrand'))
    return out


def screen(name, head, fill, children, onvisible=None, height=None):
    p = {'Fill': '=' + fill}
    if onvisible:
        p['OnVisible'] = onvisible
    if height:
        p['Height'] = height
    s = ('# ' + '*' * 96 + '\n'
         '# Warning: YAML source code for Canvas Apps should only be used to review changes made within Power Apps Studio and for minor edits (Preview).\n'
         '# Use the maker portal to create and edit your Power Apps.\n#\n'
         '# The schema file for Canvas Apps is available at https://go.microsoft.com/fwlink/?linkid=2304907\n#\n'
         '# For more information, visit https://go.microsoft.com/fwlink/?linkid=2292623\n'
         '# ' + '*' * 96 + '\n'
         + ''.join('# ' + ln + '\n' if ln else '#\n' for ln in head.strip('\n').split('\n'))
         + f'Screens:\n  {name}:\n    Properties:\n' + props(p, 6) + '    Children:\n' + ''.join(c.y(6) for c in children))
    return s


COMMON_HEAD = '''이 파일은 tools/v3_mobile_src.py 가 만듦 (직접 고치지 말고 생성기를 고친 뒤 다시 실행)
빌드 때 tools/v3_mobile.py 가 앱에 넣음. 폭 mW = App.Width, 높이 mH (App.Formulas, v3_mobile.py 가 추가)
시작 화면(scrIntro)에서 IsPhone(창 폭 700 미만)이면 이 휴대폰 화면으로, 아니면 PC 신청 화면으로 감
웹은 같은 페이지가 화면 폭에 맞춰 바뀜(반응형). Power Apps 는 휴대폰용 화면을 따로 둠'''

# ================================================================ 1. scrMTour 투어 고르기
S = 'MT'
TOUR_ITEMS = [
    rect('recMtCard', f'={PAD}', '=6', FULL, '=Parent.TemplateHeight - 12', fill='cSurface',
         border='=If(ThisItem.Id = gTour.Id && !IsBlank(gDate), cPrimary, cLine)', onselect='=Select(Parent)'),
    rect('recMtBar', f'={PAD}', '=6', '=4', '=Parent.TemplateHeight - 12', fill='=ThisItem.Color', onselect='=Select(Parent)'),
    lbl('lblMtName', '=ThisItem.Name', f'={PAD + 18}', '=18', f'=mW - {2 * PAD + 18 + 96}', '=24', size=16, weight='Semibold',
        onselect='=Select(Parent)'),
    lbl('lblMtDesc', '=Substitute(ThisItem.Desc, ", " & ThisItem.Hours, "")', f'={PAD + 18}', '=46', f'=mW - {2 * PAD + 18 + 40}', '=40', size=13, color='cInk2', wrap=True,
        valign='Top', onselect='=Select(Parent)'),
    lbl('lblMtHours', '=ThisItem.Hours', f'=mW - {PAD + 96}', '=18', '=80', '=24', size=13, color='cInk2', align='Right',
        onselect='=Select(Parent)'),
    lbl('lblMtGo', '="›"', f'=mW - {PAD + 32}', '=44', '=20', '=28', size=22, color='cInk3', align='Center', onselect='=Select(Parent)'),
]
mt = topbar(S, '방문 신청', step='1 / 3') + [
    lbl('lblMtH', '="어떤 투어를 신청할까요?"', f'={PAD}', f'={TOP + 16}', FULL, '=28', size=18, weight='Semibold'),
    lbl('lblMtSoon', '="시화MTV 투어는 오픈 준비 중입니다"', f'={PAD}', f'={TOP + 46}', FULL, '=20', size=13, color='cInk2',
        visible='=!MtvEnabled'),
    gal('galMtTour', '=OpenTours', '=0', f'=If(MtvEnabled, {TOP + 52}, {TOP + 74})', '=mW',
        f'=mH - {TAB} - If(MtvEnabled, {TOP + 52}, {TOP + 74})', 104, TOUR_ITEMS,
        onselect='=Set(gTour, ThisItem); Set(gDate, Blank()); Set(gDateKey, ""); Set(gSlot, NoSlot); Navigate(scrMDate, ScreenTransition.Cover)',
        scrollbar=True),
] + tabbar(S, 'Book')
MT_VIS = ('=If(\n'
          '    gNeedReset,\n'
          '    // 신청을 마친 뒤 새 신청: 고른 값을 처음으로 (PC 신청 화면 OnVisible 과 같은 값)\n'
          '    Set(gStep, 1); Set(gTried, false); Set(gDate, Blank()); Set(gDateKey, ""); Set(gSlot, NoSlot);\n'
          '    Set(gCategory, "external"); Set(gClientType, "신규 고객사"); Set(gIndustry, ""); Set(gPurpose, ""); Set(gLang, "ko");\n'
          '    Set(gMonth, Date(Year(EarliestBase), Month(EarliestBase), 1));\n'
          '    Set(gMReset, true); Set(gNeedReset, false)\n'
          ')')

# ================================================================ 2. scrMDate 날짜 · 시간
S = 'MD'
CW = f'(mW - {2 * PAD}) / 7'     # 달력 한 칸 폭
CAL_Y = TOP + 156
CELL_H = 46
SLOT_Y = CAL_Y + 6 * CELL_H + 44
CAL_ITEMS = [
    rect('recMdCell', '=2', '=2', '=Parent.TemplateWidth - 4', f'={CELL_H - 4}',
         fill='=If(ThisItem.Key = gDateKey, cPrimary, If(ThisItem.Open && !ThisItem.Full, cSel, Color.Transparent))',
         border='=If(ThisItem.Key = gDateKey, cPrimary, If(ThisItem.Open && !ThisItem.Full, RGBA(167, 43, 43, 0.45), Color.Transparent))',
         onselect='=Select(Parent)'),
    lbl('lblMdDay', '=Day(ThisItem.D)', '=2', '=6', '=Parent.TemplateWidth - 4', '=20', size=15, align='Center',
        color='=If(ThisItem.Key = gDateKey, cWhite, If(ThisItem.Open && !ThisItem.Full, cInk, If(ThisItem.InMonth, cInk3, cBarDim)))',
        weight=None, onselect='=Select(Parent)'),
    lbl('lblMdSub', '=If(ThisItem.Key = gDateKey, "선택", If(ThisItem.Full, "마감", If(ThisItem.Open, "가능", "")))', '=2', '=26',
        '=Parent.TemplateWidth - 4', '=14', size=10, align='Center',
        color='=If(ThisItem.Key = gDateKey, cWhite, If(ThisItem.Full, cRed, cGreen))', onselect='=Select(Parent)'),
]
SLOT_ITEMS = [
    rect('recMdSlot', f'={PAD}', '=4', FULL, '=Parent.TemplateHeight - 8',
         fill='=If(ThisItem.Slot = gSlot.Slot, cSel, If(ThisItem.Busy, cSoft, cSurface))',
         border='=If(ThisItem.Slot = gSlot.Slot, cPrimary, cLine)', onselect='=Select(Parent)'),
    lbl('lblMdSlotShow', '=ThisItem.Show', f'={PAD + 14}', '=12', f'=mW - {2 * PAD + 14 + 64}', '=22', size=15,
        color='=If(ThisItem.Busy, cInk3, cInk)', weight='Semibold', onselect='=Select(Parent)'),
    lbl('lblMdSlotDetail', '=If(ThisItem.Busy, ThisItem.Why, ThisItem.Detail)', f'={PAD + 14}', '=36', f'=mW - {2 * PAD + 14 + 64}', '=18',
        size=12, color='cInk2', onselect='=Select(Parent)'),
    lbl('lblMdSlotTag', '=If(ThisItem.Busy, "마감", If(ThisItem.Slot = gSlot.Slot, "선택됨", ""))', f'=mW - {PAD + 72}', '=22', '=60', '=20',
        size=12, align='Right', weight='Semibold', color='=If(ThisItem.Busy, cRed, cGreen)', onselect='=Select(Parent)'),
]
MONTH_GO = ('Set(gMonth, DateAdd(gMonth, {d}, TimeUnit.Months)); Set(gDate, Blank()); Set(gDateKey, ""); Set(gSlot, NoSlot); '
            'ClearCollect(colBusy, Filter(TourBusy, MonthKey = Text(gMonth, "yyyy-mm")))')
NEXT_OK = '!IsBlank(gDate) && !IsBlank(gSlot.Slot) && !LookUp(SlotRows, Slot = gSlot.Slot).Busy'
md = topbar(S, '날짜와 시간', back='=Navigate(scrMTour, ScreenTransition.UnCover)', step='2 / 3') + [
    rect('recMdTour', f'={PAD}', f'={TOP + 12}', FULL, '=52', fill='cSurface', border='=cLine'),
    rect('recMdTourBar', f'={PAD}', f'={TOP + 12}', '=4', '=52', fill='=gTour.Color'),
    lbl('lblMdTour', '=gTour.Name', f'={PAD + 16}', f'={TOP + 18}', f'=mW - {2 * PAD + 16 + 72}', '=22', size=15, weight='Semibold'),
    lbl('lblMdTourH', '=gTour.Hours', f'={PAD + 16}', f'={TOP + 40}', f'=mW - {2 * PAD + 16 + 72}', '=18', size=12, color='cInk2'),
    btn('btnMdTourChg', '="바꾸기"', f'=mW - {PAD + 72}', f'={TOP + 22}', '=64', '=32', '=Navigate(scrMTour, ScreenTransition.UnCover)',
        size=13, fill='cSurface', color='cInk', border='=cLine', hover='=cSoft', weight='Normal'),
    btn('btnMdPrev', '="‹"', f'={PAD}', f'={TOP + 76}', '=44', '=40', '=' + MONTH_GO.format(d=-1), size=20, fill='cSurface', color='cInk',
        border='=cLine', hover='=cSoft', weight='Normal', padl=0,
        mode='=If(gMonth > Date(Year(EarliestBase), Month(EarliestBase), 1), DisplayMode.Edit, DisplayMode.Disabled)'),
    lbl('lblMdMonth', '=Year(gMonth) & "년 " & Month(gMonth) & "월"', f'={PAD + 52}', f'={TOP + 76}', f'=mW - {2 * PAD + 104}', '=40', size=17,
        weight='Semibold', align='Center'),
    btn('btnMdNext', '="›"', f'=mW - {PAD + 44}', f'={TOP + 76}', '=44', '=40', '=' + MONTH_GO.format(d=1), size=20, fill='cSurface',
        color='cInk', border='=cLine', hover='=cSoft', weight='Normal', padl=0),
] + [lbl(f'lblMdWd{i}', f'="{d}"', f'={PAD} + {CW} * {i}', f'={TOP + 128}', f'={CW}', '=20', size=12, align='Center',
         color='cInk2' if 0 < i < 6 else 'cInk3') for i, d in enumerate('일월화수목금토')] + [
    gal('galMdCal', '=CalDays', f'={PAD}', f'={CAL_Y}', FULL, f'={6 * CELL_H}', CELL_H, CAL_ITEMS, wrap=7,
        onselect='=If(ThisItem.Open && !ThisItem.Full, Set(gDate, ThisItem.D); Set(gDateKey, ThisItem.Key); Set(gSlot, NoSlot))'),
    lbl('lblMdAvail', '=With({n: CountRows(Filter(CalDays, InMonth && Open && !Full))}, If(n > 0, Month(gMonth) & "월 예약 가능 " & n & "일", '
        '"이 달은 예약 가능한 날이 없습니다. 다음 달을 확인해 주세요"))',
        f'={PAD}', f'={CAL_Y + 6 * CELL_H + 6}', FULL, '=32', size=12, wrap=True, valign='Top',
        color='=If(CountRows(Filter(CalDays, InMonth && Open && !Full)) > 0, cBrand, cInk2)'),
    lbl('lblMdSlotH', '=If(IsBlank(gDate), "날짜를 먼저 고르세요", Month(gDate) & "월 " & Day(gDate) & "일 시간 선택")', f'={PAD}', f'={SLOT_Y}',
        FULL, '=24', size=15, weight='Semibold'),
    gal('galMdSlot', '=SlotRows', '=0', f'={SLOT_Y + 30}', '=mW', '=3 * 72', 72, SLOT_ITEMS,
        onselect='=If(!ThisItem.Busy, Set(gSlot, ThisItem))'),
    btn('btnMdGo', '="다음"', f'={PAD}', f'={SLOT_Y + 30 + 3 * 72 + 12}', FULL, '=52', '=Navigate(scrMInfo, ScreenTransition.Cover)', size=16,
        hover='=cPrimaryHover', pressed='=cInk', mode=f'=If({NEXT_OK}, DisplayMode.Edit, DisplayMode.Disabled)'),
]
MD_H = SLOT_Y + 30 + 3 * 72 + 12 + 52 + 24
MD_VIS = '=ClearCollect(colBusy, Filter(TourBusy, MonthKey = Text(gMonth, "yyyy-mm")))  // 들어올 때마다 마감 정보를 새로 읽음'

# ================================================================ 3. scrMInfo 방문 정보 · 신청
S = 'MI'
ext = 'gCategory = "external"'
partner = 'gCategory = "external" && gClientType = "파트너사 소개 고객"'
blocks = []        # (조건, 높이, [컨트롤 만들기(y 수식)])
cond_list = []     # 앞쪽 조건부 블록들 (조건, 높이)


def yexpr(base):
    extra = ' + '.join(f'If({c}, {h}, 0)' for c, h in cond_list)
    return f'={base}' + (f' + {extra}' if extra else '')


y = TOP + 16
mi = topbar(S, '방문 정보', back='=Navigate(scrMDate, ScreenTransition.UnCover)', step='3 / 3')


def add(controls_fn, h, cond=None):
    """controls_fn(y수식, visible) → 컨트롤 목록. cond 가 있으면 그 블록이 보일 때만 높이를 차지"""
    global y
    vis = f'={cond}' if cond else None
    mi.extend(controls_fn(yexpr(y), vis))
    if cond:
        cond_list.append((cond, h))
    else:
        y += h


def plus(ye, n):
    return f'{ye} + {n}'


def section(title, name):
    return lambda ye, v: [lbl(f'lblMi{name}H', f'="{title}"', f'={PAD}', ye, FULL, '=24', size=16, weight='Semibold', visible=v),
                          rect(f'recMi{name}L', f'={PAD}', plus(ye, 28), FULL, '=1', fill='cLine', visible=v)]


def field(key, name, ctl, req=True, hint=None, default='=""', multi=False, number=False, maxlen=None, h=44, label=None):
    def f(ye, v):
        out = []
        lx = PAD
        if req:
            out.append(lbl(f'lblMi{name}Req', '="*"', f'={PAD}', ye, '=10', '=20', size=13, color='cRed', weight='Semibold', visible=v))
            lx = PAD + 12
        out.append(lbl(f'lblMi{name}', f'="{label or key}"', f'={lx}', ye, f'=mW - {PAD + lx}', '=20', size=13, color='cInk2', visible=v,
                       weight='Semibold' if req else None))
        out.append(inp(ctl, f'={PAD}', plus(ye, 24), FULL, key if req else None, default=default, hint=hint, h=h, multi=multi,
                       number=number, maxlen=maxlen, visible=v))
        return out
    return f


def choice(name, title, key, opts, var, req=True, extra_set=''):
    """누르는 단추 줄 (2 ~ 4개)"""
    def f(ye, v):
        out = []
        lx = PAD
        if req:
            out.append(lbl(f'lblMi{name}Req', '="*"', f'={PAD}', ye, '=10', '=20', size=13, color='cRed', weight='Semibold', visible=v))
            lx = PAD + 12
        out.append(lbl(f'lblMi{name}', f'="{title}"', f'={lx}', ye, f'=mW - {PAD + lx}', '=20', size=13, weight='Semibold',
                       color=f'=If(gTried && "{key}" in lblBookMissingM.Text, cPrimary, cInk2)' if key else 'cInk2', visible=v))
        n = len(opts)
        for i, (val_, text) in enumerate(opts):
            on = f'{var} = "{val_}"'
            out.append(btn(f'btnMi{name}{i}', f'="{text}"', f'={PAD} + (mW - {2 * PAD} + 8) / {n} * {i}', plus(ye, 24),
                           f'=(mW - {2 * PAD} + 8) / {n} - 8', '=44', f'=Set({var}, "{val_}"){extra_set}', size=14,
                           fill=f'=If({on}, cSel, cSurface)', color=f'=If({on}, cPrimary, cInk)', border=f'=If({on}, cPrimary, cLine)',
                           hover='=cSoft', weight='Normal', visible=v))
        return out
    return f


def chips(name, title, key, gname, var, rows, cols=3):
    """목록에서 하나 고르는 칩 (3열). 목록(Items)은 빌드 때 PC 신청 화면 것을 옮김"""
    def f(ye, v):
        out = [lbl(f'lblMi{name}Req', '="*"', f'={PAD}', ye, '=10', '=20', size=13, color='cRed', weight='Semibold', visible=v),
               lbl(f'lblMi{name}', f'="{title}"', f'={PAD + 12}', ye, f'=mW - {2 * PAD + 12}', '=20', size=13, weight='Semibold',
                   color=f'=If(gTried && "{key}" in lblBookMissingM.Text, cPrimary, cInk2)', visible=v)]
        items = [
            rect(f'rec{gname}', '=2', '=2', '=Parent.TemplateWidth - 8', '=40',
                 fill=f'=If({var} = ThisItem.Value, cSel, cSurface)', border=f'=If({var} = ThisItem.Value, cPrimary, cLine)',
                 onselect='=Select(Parent)'),
            lbl(f'lbl{gname}V', '=ThisItem.Value', '=6', '=2', '=Parent.TemplateWidth - 16', '=40', size=13, align='Center', wrap=True,
                color=f'=If({var} = ThisItem.Value, cPrimary, cInk)', onselect='=Select(Parent)'),
        ]
        out.append(gal(f'gal{gname}', '=[]  // 빌드 때 PC 신청 화면의 목록을 옮김', f'={PAD}', plus(ye, 24), f'=mW - {2 * PAD} + 6',
                       f'={rows} * 46', 46, items, wrap=cols,
                       onselect=f'=Set({var}, ThisItem.Value)', visible=v, scrollbar=True))  # 목록이 늘면 칸 안에서 스크롤
        return out
    return f


add(section('담당자', 'Host'), 40)
add(field('성함', 'Name', 'txtHostNameM', default='=gMeName'), 82)
add(field('직책', 'Title', 'txtHostTitleM', default='=gMe.jobTitle'), 82)
add(field('담당(실)', 'Div', 'txtHostDivisionM', hint='="CL운영담당 등"', maxlen=40), 82)
add(field('조직명', 'Org', 'txtHostOrgM', default='=gMe.department'), 82)
add(field('연락처', 'Phone', 'txtHostPhoneM', default='=Coalesce(gMe.mobilePhone, "")'), 82)
add(field('이메일', 'Mail', 'txtHostEmailM', default='=gMe.mail'), 82)
add(section('방문 업체', 'Org2'), 48)
add(choice('Cat', '방문 유형', None, [('external', '고객 방문'), ('internal', '내부 방문')], 'gCategory'), 82)
add(choice('Client', '고객 유형', '고객 유형', [('기존 고객사', '기존'), ('신규 고객사', '신규'), ('파트너사 소개 고객', '파트너 소개')],
           'gClientType', extra_set='; Reset(txtPartnerM)'), 82, cond=ext)
add(field('업체명', 'Co', 'txtCompanyM'), 82, cond=ext)
add(field('파트너사명', 'Partner', 'txtPartnerM', hint='="소개한 파트너사 이름"', maxlen=40), 82, cond=partner)
add(field('예상 인원', 'Head', 'txtHeadcountM', hint='="1 ~ 50"', number=True), 82)
add(chips('Ind', '업종', '업종', 'MiInd', 'gIndustry', 4), 24 + 4 * 46 + 12, cond=ext)
add(chips('Pur', '방문 목적', '방문 목적', 'MiPur', 'gPurpose', 3, cols=2), 24 + 3 * 46 + 12)
add(lambda ye, v: [inp('txtPurOtherM', f'={PAD}', ye, FULL, '방문 목적', hint='="방문 목적 직접 입력"', visible='=gPurpose = "기타"')], 56,
    cond='gPurpose = "기타"')
add(section('투어 언어', 'Lang'), 40)
add(choice('Lang', '가이드 안내 언어', '투어 언어', [('ko', '한국어'), ('en', '영어'), ('zh', '중국어'), ('etc', '기타')], 'gLang'), 82)
add(lambda ye, v: [inp('txtLangEtcM', f'={PAD}', ye, FULL, '투어 언어', hint='="언어 이름 (일본어 등)"', visible='=gLang = "etc"')], 56,
    cond='gLang = "etc"')
add(lambda ye, v: [C('chkInterpM', 'Classic/CheckBox@2.1.0', {
    'CheckboxBackgroundFill': '=If(Self.Value, cPrimary, cWhite)', 'CheckboxBorderColor': '=cInk3', 'CheckmarkFill': '=cWhite', 'Color': '=cInk',
    'Font': "=Font.'Segoe UI'", 'Height': '=40', 'HoverColor': '=cInk', 'PressedColor': '=cInk', 'Size': '=14',
    'Text': '="고객사가 통역을 준비해 옵니다"', 'Width': FULL, 'X': f'={PAD}', 'Y': ye})], 60)
check_text('chkInterpM', '="고객사가 통역을 준비해 옵니다"', 14, f'=mW - {2 * PAD + 40}', True)
add(lambda ye, v: [inp('txtInterpLangM', f'={PAD}', ye, FULL, '통역 언어', hint='="통역 언어"', visible='=chkInterpM.Value')], 56,
    cond='chkInterpM.Value')
add(section('참석자와 사전 정보', 'Etc'), 40)
add(field('참석자 이메일', 'Att', 'txtAttMailM', req=False, hint='="여러 명은 ; 로 구분"'), 82)
add(lambda ye, v: [lbl('lblMiAttHint', '="적으면 참석자에게 정보 입력 링크가 바로 갑니다"', f'={PAD}', ye, FULL, '=36', size=12,
                       color='cInk2', wrap=True, valign='Top')], 40)
add(field('사전 정보', 'Cmt', 'txtCommentM', req=False, hint='="취급 품목, 관심 설비 등"', multi=True, h=88), 126)
add(lambda ye, v: [
    rect('recMiMiss', f'={PAD}', ye, FULL, '=64', fill='=If(IsBlank(lblBookMissingM.Text), cGreenBg, cRedBg)',
         border='=If(IsBlank(lblBookMissingM.Text), cGreen, cPrimary)'),
    lbl('lblMiMiss', '=If(IsBlank(lblBookMissingM.Text), "필수 항목을 모두 채웠습니다", "남은 필수 항목: " & lblBookMissingM.Text)',
        f'={PAD + 12}', plus(ye, 6), f'=mW - {2 * PAD + 24}', '=52', size=13, wrap=True, valign='Middle',
        color='=If(IsBlank(lblBookMissingM.Text), cGreen, cPrimary)'),
    lbl('lblBookMissingM', '=""  // 빌드 때 PC 신청 화면 lblBookMissing 의 수식을 옮김 (휴대폰 칸 이름으로)', '=0', '=0', '=10', '=10',
        size=6, visible='=false'),
], 76)
add(lambda ye, v: [
    btn('btnMiSubmit', '=If(gSaving, "신청 중", "신청하기")', f'={PAD}', ye, FULL, '=52',
        '=Set(gMAttMail, Trim(txtAttMailM.Text));\n'
        'Notify("휴대폰 신청은 빌드 도구로 만든 앱에서 동작합니다", NotificationType.Warning)  // 빌드 때 PC 신청 화면 btnNext 의 신청 수식으로 바뀜',
        size=16, hover='=cPrimaryHover', pressed='=cInk', mode='=If(gSaving, DisplayMode.Disabled, DisplayMode.Edit)'),
    lbl('lblMiErr', '="신청 저장에 실패했습니다. 잠시 뒤 다시 시도해 주세요."', f'={PAD}', plus(ye, 58), FULL, '=36', size=13, color='cRed',
        wrap=True, valign='Top', visible='=gSaveErr'),
], 100)
MI_H = yexpr(y)[1:]
MI_VIS = ('=If(\n'
          '    gMReset,\n'
          '    Reset(txtHostNameM); Reset(txtHostTitleM); Reset(txtHostDivisionM); Reset(txtHostOrgM); Reset(txtHostPhoneM); Reset(txtHostEmailM);\n'
          '    Reset(txtCompanyM); Reset(txtPartnerM); Reset(txtHeadcountM); Reset(txtPurOtherM); Reset(txtLangEtcM); Reset(chkInterpM);\n'
          '    Reset(txtInterpLangM); Reset(txtAttMailM); Reset(txtCommentM);\n'
          '    Set(gMReset, false)\n'
          ');\n'
          'Set(gSaveErr, false)')

# ================================================================ 4. scrMDone 신청 완료
S = 'MN'
att_n = 'CountRows(Filter(Split(gMAttMail, ";"), !IsBlank(Trim(Value))))'
MAIL = ('Launch("mailto:?subject=" & EncodeUrl("[TDL] 방문 참석자 정보 입력 요청") & "&body=" & EncodeUrl("아래 링크에서 방문 참석자 정보를 입력해 주세요." '
        '& Char(10) & Char(10) & gDoneLink))  // [PA 전용] 메일 앱으로 링크 전달 · 웹은 링크 복사')
mn = topbar(S, '신청 완료') + [
    rect('recMnTop', '=0', f'={TOP}', '=mW', '=184', fill='cSurface'),
    lbl('lblMnCheck', '="✓"', '=(mW - 56) / 2', f'={TOP + 20}', '=56', '=56', size=26, color='cWhite', align='Center', fill='=cGreen',
        weight='Semibold'),
    lbl('lblMnH', '="신청이 접수되었습니다"', f'={PAD}', f'={TOP + 88}', FULL, '=30', size=19, weight='Semibold', align='Center'),
    lbl('lblMnInfo', '=gDoneInfo', f'={PAD}', f'={TOP + 120}', FULL, '=40', size=13, color='cInk2', align='Center', wrap=True, valign='Top'),
    lbl('lblMnNo', '="신청번호 " & gNo', f'={PAD}', f'={TOP + 192}', FULL, '=20', size=12, color='cInk3', align='Center', font="=FontNum"),
    rect('recMnNext', f'={PAD}', f'={TOP + 228}', FULL, '=196', fill='cSurface', border='=cLine'),
    lbl('lblMnNextH', '="다음 할 일"', f'={PAD + 16}', f'={TOP + 242}', f'=mW - {2 * PAD + 32}', '=22', size=15, weight='Semibold'),
    lbl('lblMnStep1', '=If(IsBlank(gMAttMail), "1. 참석자에게 아래 링크를 전달해 주세요. 참석자가 직접 정보를 입력합니다.", '
        '"1. 참석자 " & ' + att_n + ' & "명에게 정보 입력 메일을 보냈습니다. 방문 전까지 입력했는지 챙겨 주세요.")',
        f'={PAD + 16}', f'={TOP + 270}', f'=mW - {2 * PAD + 32}', '=56', size=13, color='cInk', wrap=True, valign='Top'),
    lbl('lblMnStep2', '="2. 센터가 승인하면 메일로 알려 드립니다."', f'={PAD + 16}', f'={TOP + 328}', f'=mW - {2 * PAD + 32}', '=40', size=13,
        color='cInk', wrap=True, valign='Top'),
    btn('btnMnCopy', '="링크 복사"', f'={PAD + 16}', f'={TOP + 368}', f'=(mW - {2 * PAD + 32} - 8) / 2', '=44',
        '=Copy(gDoneLink); Notify("참석자 입력 링크를 복사했습니다", NotificationType.Success)  // [PA 전용] 링크 복사 · 웹에는 없음',
        size=14, fill='cSurface', color='cPrimary', border='=cPrimary', hover='=cSel', weight='Semibold'),
    btn('btnMnMail', '="메일로 보내기"', f'={PAD + 16} + (mW - {2 * PAD + 32} - 8) / 2 + 8', f'={TOP + 368}',
        f'=(mW - {2 * PAD + 32} - 8) / 2', '=44', '=' + MAIL, size=14, fill='cSurface', color='cPrimary', border='=cPrimary', hover='=cSel'),
    btn('btnMnMy', '="내 신청 보기"', f'={PAD}', f'={TOP + 444}', FULL, '=48',
        '=Set(gMyPick, gNo); Navigate(scrMMy, ScreenTransition.None)', size=15, hover='=cPrimaryHover', pressed='=cInk'),
    btn('btnMnNew', '="새로 신청하기"', f'={PAD}', f'={TOP + 500}', FULL, '=48', '=Set(gNeedReset, true); Navigate(scrMTour, ScreenTransition.None)',
        size=15, fill='cSurface', color='cInk', border='=cLine', hover='=cSoft', weight='Normal'),
]

# ================================================================ 5. scrMMy 내 신청
S = 'MY'
OPEN_C = 'Status in ["대기", "승인"] && VisitDate >= Today()'
MY_ITEMS_F = (f'=If(gMMyTab = "past", Sort(Filter(MyReqs, !({OPEN_C})), DateKey & Slot, SortOrder.Descending), '
              f'Sort(Filter(MyReqs, {OPEN_C}), DateKey & Slot, SortOrder.Ascending))')
st = 'LookUp(StatusStyle, S = ThisItem.Status)'
MY_ITEMS = [
    rect('recMyCardM', f'={PAD}', '=6', FULL, '=Parent.TemplateHeight - 12', fill='cSurface',
         border='=If(ThisItem.Title = gMyPick, cPrimary, cLine)', onselect='=Select(Parent)'),
    rect('recMyBarM', f'={PAD}', '=6', '=4', '=Parent.TemplateHeight - 12', fill='=LookUp(Tours, Id = ThisItem.Tour).Color',
         onselect='=Select(Parent)'),
    lbl('lblMyMonM', '=Month(ThisItem.VisitDate) & "월"', f'={PAD + 12}', '=18', '=52', '=18', size=12, color='cInk2', align='Center'),
    lbl('lblMyDayM', '=Day(ThisItem.VisitDate)', f'={PAD + 12}', '=36', '=52', '=34', size=26, weight='Semibold', align='Center',
        font='=FontNum'),
    lbl('lblMyWdM', '=Mid("일월화수목금토", Weekday(ThisItem.VisitDate, StartOfWeek.Sunday), 1) & "요일"', f'={PAD + 12}', '=72', '=52', '=18',
        size=12, color='cInk2', align='Center'),
    lbl('lblMyStM', '=ThisItem.Status', f'={PAD + 76}', '=16', '=44', '=22', size=12, align='Center', weight='Semibold',
        color=f'={st}.Fg', fill=f'={st}.Bg'),
    lbl('lblMyDdM', '=With({d: DateDiff(Today(), ThisItem.VisitDate, TimeUnit.Days)}, If(d = 0, "오늘", If(d > 0, "D-" & d, "")))',
        f'={PAD + 126}', '=16', '=60', '=22', size=12, color='cInk2', font='=FontNum'),
    lbl('lblMyTourM', '=ThisItem.TourName', f'={PAD + 76}', '=44', f'=mW - {2 * PAD + 76 + 12}', '=22', size=15, weight='Semibold'),
    lbl('lblMyTimeM', '=ThisItem.ScheduleText & "  " & ThisItem.Company', f'={PAD + 76}', '=68', f'=mW - {2 * PAD + 76 + 12}', '=20',
        size=13, color='cInk2'),
    rect('recMyAttBgM', f'={PAD + 76}', '=100', f'=mW - {2 * PAD + 76 + 12 + 92}', '=6', fill='cSoft'),
    rect('recMyAttM', f'={PAD + 76}', '=100',
         f'=(mW - {2 * PAD + 76 + 12 + 92}) * Min(1, Coalesce(ThisItem.AttendeeCount, 0) / Max(1, Coalesce(ThisItem.ExpectedHeadcount, 1)))',
         '=6', fill='=If(Coalesce(ThisItem.AttendeeCount, 0) >= Coalesce(ThisItem.ExpectedHeadcount, 1), cGreen, cBrand)'),
    lbl('lblMyAttM', '="참석자 " & Coalesce(ThisItem.AttendeeCount, 0) & " / " & Coalesce(ThisItem.ExpectedHeadcount, 0)',
        f'=mW - {PAD + 12 + 84}', '=92', '=84', '=20', size=12, color='cInk2', align='Right'),
    btn('btnMyCopyM', '="참석자 링크 복사"', f'={PAD + 76}', '=118', '=136', '=32',
        '=Copy(ThisItem.FormsLink); Notify("참석자 입력 링크를 복사했습니다", NotificationType.Success)  // [PA 전용] 링크 복사 · 웹에는 없음',
        size=12, fill='cSurface', color='cPrimary', border='=cPrimary', hover='=cSel', weight='Semibold',
        visible=f'={OPEN_C.replace("Status", "ThisItem.Status").replace("VisitDate", "ThisItem.VisitDate")}'),
]
my = topbar(S, '내 신청') + [
    btn('btnMyOpenM', '="진행 중"', f'={PAD}', f'={TOP + 12}', f'=(mW - {2 * PAD}) / 2', '=40', '=Set(gMMyTab, "open")', size=14,
        fill='=If(gMMyTab <> "past", cInk, cSurface)', color='=If(gMMyTab <> "past", cWhite, cInk)', border='=cInk', hover='=cSoft',
        weight='Semibold'),
    btn('btnMyPastM', '="지난 신청"', f'={PAD} + (mW - {2 * PAD}) / 2', f'={TOP + 12}', f'=(mW - {2 * PAD}) / 2', '=40',
        '=Set(gMMyTab, "past")', size=14, fill='=If(gMMyTab = "past", cInk, cSurface)', color='=If(gMMyTab = "past", cWhite, cInk)',
        border='=cInk', hover='=cSoft', weight='Semibold'),
    lbl('lblMyEmptyM', '=If(gMMyTab = "past", "지난 신청이 없습니다", "진행 중인 신청이 없습니다")', f'={PAD}', f'={TOP + 80}', FULL, '=24',
        size=14, color='cInk2', align='Center', visible='=IsEmpty(galMyM.AllItems)'),
    gal('galMyM', MY_ITEMS_F, '=0', f'={TOP + 60}', '=mW', f'=mH - {TAB} - {TOP + 60} - 36', 166, MY_ITEMS,
        onselect='=Set(gMyPick, ThisItem.Title)', scrollbar=True),
    lbl('lblMyNoteM', '="취소와 수정은 PC 화면에서 합니다"', f'={PAD}', f'=mH - {TAB} - 30', FULL, '=22', size=12, color='cInk3',
        align='Center'),
] + tabbar(S, 'My')
MY_VIS = '=Refresh(VisitRequests); Set(gMMyTab, If(IsBlank(gMyPick), "open", gMMyTab))'

# ================================================================ 쓰기
HEADS = {
    'scrMTour': ('scrMTour — 휴대폰 1단계: 투어 고르기', mt, 'cBg', MT_VIS, None),
    'scrMDate': ('scrMDate — 휴대폰 2단계: 날짜와 시간 (PC 와 같은 CalDays, SlotRows)', md, 'cBg', MD_VIS, f'=Max(mH, {MD_H})'),
    'scrMInfo': ('scrMInfo — 휴대폰 3단계: 방문 정보와 신청하기. 신청 수식은 빌드 때 PC 신청 화면에서 옮김', mi, 'cBg', MI_VIS, f'=Max(mH, {MI_H} + 24)'),
    'scrMDone': ('scrMDone — 휴대폰 신청 완료', mn, 'cBg', None, None),
    'scrMMy': ('scrMMy — 휴대폰 내 신청 (진행 중 / 지난 신청)', my, 'cBg', MY_VIS, None),
}
PA_ONLY = {
    'scrMTour': ['아래 메뉴의 PC 화면 단추 (btnTabPcMT) · 웹은 같은 주소가 폭에 맞춰 바뀜'],
    'scrMDate': [],
    'scrMInfo': [],
    'scrMDone': ['링크 복사 (btnMnCopy) · 웹에는 없음', '메일로 보내기 (btnMnMail) · 웹은 링크 복사', '아래 메뉴 없음, 내 신청 보기 단추'],
    'scrMMy': ['참석자 링크 복사 (btnMyCopyM) · 웹에는 없음', '아래 메뉴의 PC 화면 단추 (btnTabPcMY) · 웹은 같은 주소가 폭에 맞춰 바뀜'],
}
if problems:
    print('문제 있음, 파일을 쓰지 않음:')
    for p_ in problems:
        print('  ', p_)
    sys.exit(1)
for scr, (title, ch, fill, vis, h) in HEADS.items():
    head = title + '\n' + COMMON_HEAD + '\n── [PA 전용] ──\n  휴대폰 전용 화면 배치 자체 (Power Apps 에서는 PC 화면과 따로 만듦)\n' + ''.join(f'  {x}\n' for x in PA_ONLY[scr])
    open(os.path.join(OUT, f'{scr}.pa.yaml'), 'w', encoding='utf-8').write(screen(scr, head, fill, ch, vis, h))
    print('썼음', scr, '컨트롤', sum(1 for _ in re.finditer(r'(?m)^ *- \w+:$', screen(scr, head, fill, ch, vis, h))))
