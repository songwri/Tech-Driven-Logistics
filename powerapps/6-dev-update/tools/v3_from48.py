# 3.0.2.48 가져오기 zip(이미 v3_patch.py 를 거친 결과) 위에 48 이후 바뀐 것만 얹어 다시 묶음 (12/14, 개발자 원본 zip 이 없을 때)
#
#   python3 v3_from48.py <tools 폴더> <TDL_VISITOR_3_0_2_48.zip> <출력 zip> <새 버전> <우리 Src 폴더>
#
# v3_patch.py 는 개발자 원본에 모든 단계를 처음부터 얹으므로 이미 고친 zip 에는 쓸 수 없음. 이 파일은 v3_patch.py 의 도구 함수와
# 마지막 묶기 부분을 그대로 쓰고, 48 이후 단계만 실행함:
#   - R28 투어 고르기 화면(3.0.2.49, 50): v3_redesign.py 의 R28 절 그대로 + 뒤 단계(글자 크기 한 단계 줄임, 왼쪽 메뉴 X +216)를 새 덩어리에만
#   - 장소 색(3.0.2.51 시화MTV, 12/14 메가와이즈 노랑과 TDL Lab 보라 보색, 시화MTV 청록)
#   - 시작 화면(12/14): 로고 TDL 글자만, 제목 TDL 방문 예약 + 센터 이름
#   - R29 신청하기 단추: 다 채우기 전 회색, 다 채우면 빨강 (12/14)
#   - R30 내 신청 신청 취소: 확인 팝업 (12/14)
#   - 휴대폰 앱(v3_mobile.py)
# 개발자 원본 zip 이 있으면 이 파일 대신 v3_patch.py 를 씀.
import ast, os, re, sys
T = sys.argv[1]  # tools dir
sys.argv = ['x', sys.argv[2], sys.argv[3], sys.argv[4], 'unused@example.invalid', sys.argv[5]]
def src(n): return open(os.path.join(T, n), encoding='utf-8').read()
P = src('v3_patch.py')
head = P[:P.index('# ============================================================ 앱\n')]
tail = P[P.index('# ============================================================ 앱 파일 · 버전 · 묶기'):]
G = {'__file__': os.path.join(T, 'v3_patch.py'), '__name__': 'inc'}
exec(compile(head, 'v3_patch.py', 'exec'), G)
for fn in ('v3_design.py', 'v3_redesign.py'):
    tree = ast.parse(src(fn))
    def _const(n):
        return (isinstance(n, ast.Assign) and all(isinstance(t, ast.Name) and t.id.isupper() for t in n.targets)
                and not any(isinstance(x, ast.Call) for x in ast.walk(n.value)))
    defs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom)) or _const(n)]
    exec(compile(ast.Module(body=defs, type_ignores=[]), fn, 'exec'), G)
G['B'] = 'scrBook'
G['_TOOLS'] = T
# --- R28 (v3_redesign 의 R28 절 그대로)
R = src('v3_redesign.py')
a = R.index('# R28. ')
a = R.rindex('\n# ====', 0, a) + 1
b = R.rindex('\n# ====', 0, R.index('# R29. ')) + 1   # R29 머리 앞까지
before = G['mfiles'][G['yname']('scrBook')].decode('utf-8')
exec(compile(R[a:b], 'v3_redesign.py(R28)', 'exec'), G)
s = G['mfiles'][G['yname']('scrBook')].decode('utf-8')
i = s.index('      - recTpBg:\n')
j = s.index(G['block']('scrBook', 'galTpMulti')) + len(G['block']('scrBook', 'galTpMulti'))
blk = s[i:j]
# 뒤 단계(글자 크기 한 단계 줄임, 왼쪽 메뉴 X +216)를 새 덩어리에만
FS = {13: 12, 14: 13, 15: 13, 16: 14, 17: 15, 18: 15, 20: 17, 24: 20, 26: 22, 28: 24, 30: 26, 34: 28, 36: 30, 38: 32}
blk = re.sub(r'(?m)^( *Size: =)(\d+)[ \t]*$', lambda m: m.group(1) + str(FS.get(int(m.group(2)), int(m.group(2)))), blk)
starts = [m.start() for m in re.finditer(r'(?m)^      - \w+:$', blk)] + [len(blk)]
out = []
for p, q in zip(starts, starts[1:]):
    c = blk[p:q]
    m = re.search(r'(?m)^(            X: =)(-?\d+)$', c)
    assert m, c[:400]
    out.append(c[:m.start()] + m.group(1) + str(int(m.group(2)) + 216) + c[m.end():])
G['mfiles'][G['yname']('scrBook')] = (s[:i] + ''.join(out) + s[j:]).encode('utf-8')
G['log'].append('R28 뒤 단계: 글자 크기, X +216')
# --- R29 (신청하기 다 채우기 전 회색): 글자 크기 · 위치를 안 바꾸므로 그대로
_c = R.index('# R29. ')
_c = R.rindex('\n# ====', 0, _c) + 1
exec(compile(R[_c:R.index('# (개발용) V3_DUMP')], 'v3_redesign.py(R29)', 'exec'), G)
# --- 장소 색: 48 의 값 → v3_redesign.py 의 지금 값 (51 시화MTV, 12/14 메가와이즈 노랑과 TDL Lab 보라 보색)
_ap = G['mfiles'][G['yname']('App')].decode('utf-8')
_new = {m.group(1): m.group(0)[1:-1] for m in re.finditer(r"'(cSite[CLM](?:Ink)?) = ColorValue\(\"#[0-9A-F]{6}\"\);[^'\n]*'", src('v3_redesign.py'))}
assert len(_new) == 6, _new
for _k, _line in _new.items():
    _m = re.search(r'(?m)^( *)' + _k + r' = ColorValue\("#[0-9A-F]{6}"\);[^\n]*$', _ap)
    assert _m, _k
    _ap = _ap.replace(_m.group(0), _m.group(1) + _line, 1)
G['mfiles'][G['yname']('App')] = _ap.encode('utf-8')
G['log'].append('장소 색: ' + ', '.join(re.search(r'#\w+', v).group(0) for v in _new.values()))
# --- 시작 화면 (12/14): 로고 TDL 글자만, 제목과 센터 이름 글자는 우리 Src 에서
R = src('v3_redesign.py')
_a = R.index('import base64 as _b64r')
_b = R.index("_ap = mfiles[yname('App')].decode('utf-8')", _a)
exec(compile(R[_a:_b], 'v3_redesign.py(R26 그림)', 'exec'), G)
_ap = G['mfiles'][G['yname']('App')].decode('utf-8')
_m = re.search(r'(?m)^( *)IntroSvg = "[^"]*";$', _ap)
assert _m, 'IntroSvg 없음'
_ap = _ap.replace(_m.group(0), _m.group(1) + 'IntroSvg = "' + G['_svg_uri'](G['_intro']) + '";', 1)
G['mfiles'][G['yname']('App')] = _ap.encode('utf-8')
for _c in ('lblIntroTitle', 'lblIntroSub'):
    G['set_prop']('scrIntro', _c, 'Text', G['ours']('scrIntro', _c, 'Text'), f'시작 화면 {_c} 글자')
for _k, _v in (('PassBand', G['_svg_uri'](G['_bandA'])),):
    _m = re.search(r'(?m)^( *)' + _k + r' = "[^"]*";$', _ap)
    assert _m, _k
    _ap = _ap.replace(_m.group(0), _m.group(1) + f'{_k} = "{_v}";', 1)
import base64 as _b64x
_m = re.search(r'(?m)^( *)LogoLight = "[^"]*";$', _ap)
assert _m, 'LogoLight 없음'
_ap = _ap.replace(_m.group(0), _m.group(1) + 'LogoLight = "data:image/png;base64,'
                  + _b64x.b64encode(open(os.path.join(T, 'templates', 'tdl-wordmark-light.png'), 'rb').read()).decode() + '";', 1)
G['mfiles'][G['yname']('App')] = _ap.encode('utf-8')
# 왼쪽 메뉴 로고 칸: v3_sidebar.py 의 지금 값, 주석
_sbg = dict(re.findall(r"\('(X|Y|Width|Height)', '=(\d+)'\)", re.search(r"if _n.startswith\('imgLogo'\):\n\s*for k, v in \(([^\n]*)\):", src('v3_sidebar.py')).group(1)))
_dc = re.search(r"Image='=LogoLight  (//[^']*)'", src('v3_design.py')).group(1)
_nl = 0
for _nm in G['ms_order']:
    _p = _nm.replace('\\', '/')
    if not (_p.startswith('Src/') and _p.endswith('.pa.yaml')):
        continue
    _t = G['mfiles'][_nm].decode('utf-8')
    for _mm in list(re.finditer(r'(?m)^      - imgLogo\w*:\n(?:(?!      - ).*\n)*', _t)):
        _b = _mm.group(0)
        _b2 = _b
        for _kk, _vv in _sbg.items():
            _b2 = re.sub(r'(?m)^(            ' + _kk + r': =)\d+$', r'\g<1>' + _vv, _b2)
        _b2 = re.sub(r'(?m)^(            Image: =LogoLight)  //.*$', lambda m: m.group(1) + '  ' + _dc, _b2)
        _t = _t.replace(_b, _b2, 1)
        _nl += 1
    G['mfiles'][_nm] = _t.encode('utf-8')
assert _nl >= 10, _nl
G['log'].append(f'시작 화면, 요약 카드 머리, 왼쪽 메뉴 로고({_nl}곳): TDL 글자만')
# --- 가운데 점 정리 (같은 결과면 그대로)
exec(compile(src('v3_nodots.py'), 'v3_nodots.py', 'exec'), G)
# --- 사이드바 아이콘 정의만
tree = ast.parse(src('v3_sidebar.py'))
keep = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.FunctionDef) and n.name == '_icon_uri')
        or (isinstance(n, ast.Assign) and any(getattr(t, 'id', '') == '_ICON' for t in n.targets))]
exec(compile(ast.Module(body=keep, type_ignores=[]), 'v3_sidebar.py(defs)', 'exec'), G)
# --- 휴대폰
exec(compile(src('v3_mobile.py'), 'v3_mobile.py', 'exec'), G)
exec(compile(tail, 'v3_patch.py(tail)', 'exec'), G)
