# 12/10: 위 머리말 메뉴 → 왼쪽 메뉴(사이드바)
#   v3_fontscale.py 뒤, 맨 마지막에 실행 (여기 적는 글자 크기는 줄이기 뒤 최종 크기)
#   - 캔버스 폭 1366 → 1582 (왼쪽 메뉴 216 + 본문 1366). 높이 768 그대로.
#     화면 맞춤(ScaleToFit)이라 큰 모니터(가로가 넓은 창)에서는 글자 크기가 그대로이고, 양옆 빈 띠 대신 메뉴가 들어감
#   - 각 화면 맨 위 줄의 컨트롤을 모두 오른쪽으로 216 옮김 (컨테이너 안 컨트롤은 상대 위치라 그대로)
#     창 뒤 어둡게(scrim*)는 메뉴까지 덮도록 폭만 1582
#   - 위 머리말(검은 띠 · 빨간 줄 · 관리자 묶음) 지우고, 메뉴 버튼 · 로고 · 사용자 이름을 왼쪽 메뉴로 옮김
#   - 메뉴 줄: 선 아이콘 18 (한 열) + 이름, 고른 메뉴는 밝은 바탕 + 왼쪽 빨간 줄
#   - 비게 된 맨 위 56 칸에는 화면 이름(제목)
#   - 신청 화면 왼쪽 '신청 요약' 카드는 메뉴와 같은 짙은 색이 붙어 무거워 보여 흰 카드 + 짙은 머리띠로 바꿈
import re as _re
import json as _json
import base64 as _b64s

_SB = 216                 # 왼쪽 메뉴 폭
_CW = 1366 + _SB          # 새 캔버스 폭
_TITLE = {'scrBook': '방문 신청', 'scrDone': '신청 완료', 'scrMy': '내 신청', 'scrGuest': '방명록',
          'scrAdmin': '예약 관리', 'scrCalendar': '예약 달력', 'scrStats': '방문 통계', 'scrGuides': '가이드 배정',
          'scrGuestAdmin': '방명록 관리', 'scrData': '데이터 관리'}
_NAV_TEXT = {'Admin': '예약 관리', 'Stats': '방문 통계'}
_VIS_ORDER = ['Book', 'My', 'Guest']
_ADM_ORDER = ['Admin', 'Stats', 'Guides', 'GuestAdmin', 'Data']
_SIDE_INK = 'RGBA(201, 206, 214, 1)'      # 메뉴 글자
_SIDE_MUTED = 'RGBA(125, 133, 144, 1)'    # 묶음 이름 · 버전
_SIDE_ON = 'RGBA(42, 47, 56, 1)'          # 고른 메뉴 · 마우스 올림 바탕
_SIDE_LINE = 'RGBA(47, 53, 64, 1)'        # 메뉴 안 구분선


def _sb_setp(b, prop, val):
    pat = _re.compile(r'(?m)^ {12}' + prop + r': .*(?:\n {14,}.*)*$')
    line = f'            {prop}: {val}'
    if pat.search(b):
        return pat.sub(lambda m: line, b, count=1)
    return b.replace('          Properties:\n', '          Properties:\n' + line + '\n', 1)


def _sb_getp(b, prop):
    m = _re.search(r'(?m)^ {12}' + prop + r': (.*)$', b)
    return m.group(1) if m else None


def _sb_lbl(name, props):
    base = {'Font': "=Font.'Segoe UI'", 'PaddingBottom': '=0', 'PaddingLeft': '=0', 'PaddingRight': '=0', 'PaddingTop': '=0', 'Wrap': '=false'}
    base.update(props)
    return f'      - {name}:\n          Control: Label@2.5.1\n          Properties:\n' + ''.join(f'            {k}: {v}\n' for k, v in base.items())


def _sb_rect(name, props):
    base = {'BorderColor': '=Color.Transparent', 'BorderThickness': '=0'}
    base.update(props)
    return f'      - {name}:\n          Control: Rectangle@2.3.0\n          Properties:\n' + ''.join(f'            {k}: {v}\n' for k, v in base.items())


_PASS_MAP = [('RGBA(255, 255, 255, 1)', 'cInk'), ('RGBA(154, 161, 170, 1)', 'cInk2'), ('RGBA(255, 138, 128, 1)', 'cRed'),
             ('RGBA(58, 65, 75, 1)', 'cLine'), ('RGBA(120, 128, 138, 1)', 'cInk3'), ('RGBA(44, 51, 61, 1)', 'cSoft'),
             ('RGBA(201, 205, 211, 1)', 'cInk2'), ('RGBA(140, 233, 154, 1)', 'cGreen')]

# 선 아이콘 (24 칸, 선 굵기 1.5, 모양은 lucide 아이콘 참고 · ISC)
_ICON = {
    'calplus': "<rect x='3' y='4' width='18' height='17' rx='2'/><path d='M8 2v4M16 2v4M3 10h18M12 13v5M9.5 15.5h5'/>",
    'list': "<rect x='8' y='2' width='8' height='4' rx='1'/><path d='M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2M9 12h6M9 16h6'/>",
    'book': "<path d='M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2zM22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z'/>",
    'calcheck': "<rect x='3' y='4' width='18' height='17' rx='2'/><path d='M8 2v4M16 2v4M3 10h18M9 15.5l2 2 4-4'/>",
    'chart': "<path d='M3 3v18h18M8 17v-5M13 17V8M18 17v-8'/>",
    'users': "<path d='M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75'/><circle cx='9' cy='7' r='4'/>",
    'msg': "<path d='M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2z'/>",
    'db': "<ellipse cx='12' cy='5' rx='9' ry='3'/><path d='M3 5v14a9 3 0 0 0 18 0V5M3 12a9 3 0 0 0 18 0'/>",
}


def _icon_uri(key, color):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='{color}' stroke-width='1.5' "
           f"stroke-linecap='round' stroke-linejoin='round'>{_ICON[key]}</svg>")
    return 'data:image/svg+xml;base64,' + _b64s.b64encode(svg.encode('utf-8')).decode()


# ---- 아이콘 그림 (App.Formulas) ----
_ap = mfiles[yname('App')].decode('utf-8')
_m = _re.search(r'\n( *)TpRows = [^\n]*\n', _ap)
_ind = _m.group(1)
_icf = _ind + '// [PA 전용] 왼쪽 메뉴 아이콘 (선 아이콘, 0 = 기본 1 = 고른 메뉴) · 웹은 위쪽 머리말 메뉴(아이콘 없음)\n'
for _k in _ICON:
    _nmk = 'Ic' + _k[0].upper() + _k[1:]
    _icf += _ind + f'{_nmk}0 = "{_icon_uri(_k, "#C9CED6")}";\n' + _ind + f'{_nmk}1 = "{_icon_uri(_k, "#FFFFFF")}";\n'
mfiles[yname('App')] = _ap.replace(_m.group(0), '\n' + _icf + _m.group(0)[1:], 1).encode('utf-8')

_IC = {'Book': 'calplus', 'My': 'list', 'Guest': 'book', 'Admin': 'calcheck', 'Stats': 'chart', 'Guides': 'users', 'GuestAdmin': 'msg', 'Data': 'db'}

_sb_n = 0
for _nm in ms_order:
    _p = _nm.replace('\\', '/')
    if not (_p.endswith('.pa.yaml') and '/Src/' in '/' + _p):
        continue
    _scr = _p.rsplit('/', 1)[1][:-8]
    if _scr not in _TITLE:
        continue
    _s = mfiles[_nm].decode('utf-8')
    _i = _s.index('\n    Children:\n') + len('\n    Children:\n')
    _head, _body = _s[:_i], _s[_i:]
    _starts = [m.start() for m in _re.finditer(r'(?m)^      - \w+:$', _body)]
    _blocks = [_body[a:b] for a, b in zip(_starts, _starts[1:] + [len(_body)])]
    assert _body[:_starts[0]].strip() == '', _scr
    _suf = None
    for _b in _blocks:
        _m = _re.match(r'      - hdrBar(\w+):', _b)
        if _m:
            _suf = _m.group(1)
    assert _suf, _scr

    _out, _side, _ins = [], [], None
    _nav = {}
    for _b in _blocks:
        _n = _re.match(r'      - (\w+):', _b).group(1)
        if _re.match(r'(hdrBar|hdrRed|hdrAdmZone|hdrAdmLabel)', _n):
            _ins = len(_out) if _ins is None else _ins
            continue
        _m = _re.fullmatch(r'nav(\w+?)' + _suf, _n)
        if _m or _n.startswith(('imgLogo', 'hdrUser')):
            _ins = len(_out) if _ins is None else _ins
            if _m:
                _nav[_m.group(1)] = _b
            else:
                _side.append((_n, _b))
            continue
        if _n.startswith('lblVer'):
            _b = _sb_setp(_b, 'X', '=24')
            _b = _sb_setp(_b, 'Y', '=748')
            _b = _sb_setp(_b, 'Width', '=176')
            _b = _sb_setp(_b, 'Color', '=' + _SIDE_MUTED)
            _out.append(_b)
            continue
        if _n.startswith('scrim'):
            assert _sb_getp(_b, 'Width') == '=1366', (_scr, _n)
            _out.append(_sb_setp(_b, 'Width', f'={_CW}'))
            continue
        _x = _sb_getp(_b, 'X')
        if _x is None:
            _b = _sb_setp(_b, 'X', f'={_SB}')
        elif _re.fullmatch(r'=-?\d+', _x.strip()):
            _b = _sb_setp(_b, 'X', f'={int(_x.strip()[1:]) + _SB}')
        else:
            assert not _x.strip().startswith('|'), (_scr, _n, _x)
            _e, _c = (_x.split('//', 1) + [''])[:2]
            _b = _sb_setp(_b, 'X', f'={_SB} + ({_e.strip()[1:].strip()})' + (f'  //{_c}' if _c else ''))
        # 신청 요약 카드: 흰 카드 + 짙은 머리띠 (머리띠 위 '신청 요약' 글자만 흰색 유지)
        if _scr == 'scrBook' and (_n.startswith(('recPass', 'lblPass')) or _n == 'lblErr') and _n != 'lblPassTitle':
            for _a, _z in _PASS_MAP:
                _b = _b.replace(_a, _z)
            if _n == 'recPass':
                _b = _sb_setp(_b, 'Fill', '=cSurface')
                _b = _sb_setp(_b, 'BorderColor', '=cLine')
                _b = _sb_setp(_b, 'BorderThickness', '=1')
        if _scr == 'scrBook' and _n == 'imgPassBand':
            # 머리 그림(PassBand)은 바탕이 비어 있어 흰 카드 위에서는 짙은 머리띠를 깔아 줌
            _out.append(_sb_rect('recPassHead', {'X': f'={24 + _SB}', 'Y': '=72', 'Width': '=300', 'Height': '=64', 'Fill': '=cHeader'}))
        _out.append(_b)

    # ---- 왼쪽 메뉴 ----
    _S = _suf
    _act = [k for k, b in _nav.items() if _sb_getp(b, 'Fill') == '=cBg']
    assert len(_act) == 1 or _scr == 'scrCalendar', (_scr, _act)
    if _scr == 'scrCalendar':
        _act = ['Admin']
    _act = _act[0]
    _sb = [_sb_rect(f'recSide{_S}', {'X': '=0', 'Y': '=0', 'Width': f'={_SB}', 'Height': '=768',
                                     'Fill': '=cHeader  // [PA 전용] 왼쪽 메뉴(사이드바) · 웹은 위쪽 머리말 메뉴'})]
    for _n, _b in _side:
        if _n.startswith('imgLogo'):
            for k, v in (('X', '=24'), ('Y', '=28'), ('Width', '=80'), ('Height', '=22')):   # 로고 TDL 글자만 (가로 3.7 : 1)
                _b = _sb_setp(_b, k, v)
            _sb.append(_b)
    _sb.append(_sb_lbl(f'lblSideApp{_S}', {'Text': '="방문 예약"', 'X': '=24', 'Y': '=60', 'Width': '=168', 'Height': '=18', 'Size': '=12',
                                            'Color': '=RGBA(154, 161, 170, 1)'}))
    _sb.append(_sb_rect(f'recSideLine{_S}', {'X': '=16', 'Y': '=92', 'Width': '=184', 'Height': '=1', 'Fill': '=' + _SIDE_LINE}))
    _sb.append(_sb_lbl(f'lblSideGrp1{_S}', {'Text': '="방문자"', 'X': '=24', 'Y': '=108', 'Width': '=168', 'Height': '=16', 'Size': '=11',
                                             'Color': '=' + _SIDE_MUTED}))
    _adm_vis = '!IsBlank(gAdminSite) || varIsDataAdmin'
    _sb.append(_sb_lbl(f'lblSideGrp2{_S}', {'Text': '="관리자"', 'X': '=24', 'Y': '=272', 'Width': '=168', 'Height': '=16', 'Size': '=11',
                                             'Color': '=' + _SIDE_MUTED, 'Visible': '=' + _adm_vis}))

    def _row(key, y):
        b = _nav[key]
        on = key == _act
        if key in _NAV_TEXT:
            b = _sb_setp(b, 'Text', f'="{_NAV_TEXT[key]}"')
        for k, v in (('X', '=12'), ('Y', y), ('Width', '=192'), ('Height', '=36'), ('Align', '=Align.Left'),
                     ('PaddingLeft', '=40'), ('PaddingRight', '=8'), ('Size', '=13'), ('BorderThickness', '=0'),
                     ('RadiusTopLeft', '=6'), ('RadiusTopRight', '=6'), ('RadiusBottomLeft', '=6'), ('RadiusBottomRight', '=6'),
                     ('Fill', '=' + (_SIDE_ON if on else 'Color.Transparent')),
                     ('Color', '=' + ('cWhite' if on else _SIDE_INK)),
                     ('FontWeight', '=FontWeight.' + ('Semibold' if on else 'Normal')),
                     ('HoverFill', '=' + _SIDE_ON), ('HoverColor', '=cWhite'),
                     ('PressedFill', '=' + _SIDE_ON), ('PressedColor', '=cWhite')):
            b = _sb_setp(b, k, v)
        nm = f'nav{key}{_S}'
        ic = 'Ic' + _IC[key][0].upper() + _IC[key][1:] + ('1' if on else '0')
        pr = {'BorderThickness': '=0', 'ImagePosition': '=ImagePosition.Fit', 'Image': '=' + ic, 'X': '=24', 'Y': f'={nm}.Y + 9',
              'Width': '=18', 'Height': '=18', 'OnSelect': f'=Select({nm})'}
        vis = _sb_getp(b, 'Visible')
        if vis:
            pr['Visible'] = vis
        img = f'      - imgNav{key}{_S}:\n          Control: Image@2.2.3\n          Properties:\n' + ''.join(f'            {k}: {v}\n' for k, v in pr.items())
        return b + img

    for _k, _key in enumerate(_VIS_ORDER):
        _sb.append(_row(_key, f'={132 + 40 * _k}'))
    for _k, _key in enumerate(_ADM_ORDER):
        _prev = ' + '.join(f'If(nav{p}{_S}.Visible, 40, 0)' for p in _ADM_ORDER[:_k])
        _sb.append(_row(_key, '=296' + (f' + {_prev}' if _prev else '')))
    assert set(_nav) == set(_VIS_ORDER + _ADM_ORDER), (_scr, set(_nav))
    _sb.append(_sb_rect(f'recSideAct{_S}', {'X': '=0', 'Y': f'=nav{_act}{_S}.Y + 8', 'Width': '=3', 'Height': '=20', 'Fill': '=cBrand',
                                             'Visible': f'=nav{_act}{_S}.Visible'}))
    _sb.append(_sb_rect(f'recSideLineB{_S}', {'X': '=16', 'Y': '=684', 'Width': '=184', 'Height': '=1', 'Fill': '=' + _SIDE_LINE}))
    for _n, _b in _side:
        if _n.startswith('hdrUser'):
            _t = _sb_getp(_b, 'Text')
            _b, _k = _re.subn(r'If\(Len\(t\) > 22, Left\(t, 21\) & "…?", t\)', 'Substitute(t, ", ", Char(10))', _b)
            assert _k == 1, _scr
            assert '…' not in _b, _scr
            for k, v in (('X', '=24'), ('Y', '=700'), ('Width', '=176'), ('Height', '=40'), ('Align', '=Align.Left'),
                         ('VerticalAlign', '=VerticalAlign.Top'), ('Wrap', '=true'), ('Size', '=12'), ('Color', '=RGBA(230, 232, 235, 1)')):
                _b = _sb_setp(_b, k, v)
            _sb.append(_b)
    _sb.append(_sb_lbl(f'lblPageTitle{_S}', {'Text': f'="{_TITLE[_scr]}"', 'X': f'={_SB + 24}', 'Y': '=14', 'Width': '=640', 'Height': '=28',
                                              'Size': '=15', 'FontWeight': '=FontWeight.Semibold', 'Color': '=cInk'}))
    _out[_ins:_ins] = _sb
    mfiles[_nm] = (_head + ''.join(_out)).encode('utf-8')
    _sb_n += 1

for _nm in ms_order:
    if _nm.replace('\\', '/').rsplit('/', 1)[-1] == 'Properties.json':
        _raw = mfiles[_nm].decode('utf-8-sig')
        _pj = _json.loads(_raw)
        assert _pj['DocumentLayoutWidth'] == 1366
        _pj['DocumentLayoutWidth'] = _CW
        mfiles[_nm] = _json.dumps(_pj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
log.append(f'왼쪽 메뉴: {_sb_n}개 화면, 캔버스 폭 {_CW}')
