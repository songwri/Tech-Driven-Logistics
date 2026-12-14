# 화면 소스(Src/*.pa.yaml) 점검: 개발자 zip 없이 돌아감 (GitHub 자동 점검용)
#   python3 check_src.py <Src 폴더> [--text]   (--text: 빌드한 zip 안 Src 의 글자 잘림 · 말줄임 점검)
# 점검: YAML 읽기 · 쓸 수 있는 컨트롤 종류 · 이름 중복 · 수식 괄호 · 없는 컨트롤 참조 · 없는 화면 이동
import collections, glob, os, re, sys
import yaml

SRC = sys.argv[1]
ALLOWED = {'Label@2.5.1', 'Classic/Button@2.2.0', 'Rectangle@2.3.0', 'Classic/TextInput@2.3.2', 'Classic/CheckBox@2.1.0',
           'Classic/DatePicker@2.6.0', 'Classic/DropDown@2.3.1', 'Classic/DropDown@2.4.0', 'Gallery@2.15.0', 'GroupContainer@1.3.0', 'Timer@2.1.0', 'Image@2.2.3'}
PREFIX = r'(?:lbl|btn|txt|gal|rec|con|chk|dd|dp|tmr|hdr|nav|line|tag|err|th)'
problems, screens, names = [], {}, collections.Counter()


def walk(ch):
    for d in ch or []:
        (k, v), = d.items()
        yield k, v
        yield from walk(v.get('Children'))


for f in sorted(glob.glob(os.path.join(SRC, 'scr*.pa.yaml'))):
    try:
        (s, body), = yaml.safe_load(open(f, encoding='utf-8'))['Screens'].items()
    except Exception as e:
        problems.append(f'YAML 읽기 실패: {os.path.basename(f)}: {e}')
        continue
    screens[s] = body
    names[s] += 1
    for k, v in walk(body.get('Children')):
        names[k] += 1
        if v.get('Control') not in ALLOWED:
            problems.append(f'쓸 수 없는 컨트롤 종류: {s}.{k} {v.get("Control")}')
try:
    yaml.safe_load(open(os.path.join(SRC, 'App.pa.yaml'), encoding='utf-8'))['App']['Properties']
except Exception as e:
    problems.append(f'App.pa.yaml 읽기 실패: {e}')
problems += [f'이름 중복: {n}' for n, c in names.items() if c > 1]


def code(v):
    return re.sub(r'//[^\n]*', '', re.sub(r'"(?:[^"]|"")*"', '""', str(v)))


for s, body in screens.items():
    items = [(s, body)] + list(walk(body.get('Children')))
    for k, v in items:
        for p, val in (v.get('Properties') or {}).items():
            c = code(val)
            if not str(val).startswith('='):
                problems.append(f'= 로 시작하지 않음: {s}.{k}.{p}')
            if c.count('(') != c.count(')') or c.count('{') != c.count('}') or c.count('[') != c.count(']'):
                problems.append(f'괄호: {s}.{k}.{p}')
            for ref in re.findall(r'\b(' + PREFIX + r'[A-Z]\w*)\.', c):
                if ref not in names:
                    problems.append(f'없는 컨트롤: {s}.{k}.{p} → {ref}')
            for nav in re.findall(r'Navigate\(\s*(\w+)', c):
                if nav not in screens:
                    problems.append(f'없는 화면: {s}.{k}.{p} → {nav}')

# ---- 글자 잘림 점검 (12/4 규칙: 화면에 ... 말줄임이 보이면 안 됨) ----
#   ① 글자에 ... · … 를 직접 쓰지 않음  ② 고정 문구(="...")가 한 줄 칸(Wrap 끔 · 단추)보다 길면 말줄임으로 잘리므로 실패
import unicodedata


def _tw(t, size):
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


def _n(p, k, d):
    m = re.fullmatch(r'=\s*(-?\d+(?:\.\d+)?)', str(p.get(k, f'={d}')).strip())
    return float(m.group(1)) if m else None


for s_, body_ in (screens.items() if '--text' in sys.argv else []):  # 빌드가 끝난 Src 에만(--text). 개발자 원본 Src 는 건너뜀
    for k_, v_ in walk(body_.get('Children')):
        kind = v_['Control'].split('@')[0].split('/')[-1]
        pr = v_.get('Properties', {})
        for p_, val_ in pr.items():
            if p_ in ('Text', 'HintText', 'Tooltip', 'Default') and '…' in re.sub(r'//.*', '', str(val_)) or '...' in re.sub(r'//.*', '', str(val_)):
                problems.append(f'말줄임 글자: {s_}.{k_}.{p_}')
        m_ = re.fullmatch(r'="((?:[^"]|"")*)"(\s*//.*)?', str(pr.get('Text', '')).strip())
        if m_ and kind in ('Label', 'Button') and 'false' not in str(pr.get('Visible', '')):
            t_ = m_.group(1).replace('""', '"')
            size, W = _n(pr, 'Size', 13), _n(pr, 'Width', None)
            one = kind == 'Button' or 'false' in str(pr.get('Wrap', ''))
            pad = (_n(pr, 'PaddingLeft', 5 if kind == 'Label' else 4) or 0) + (_n(pr, 'PaddingRight', 5 if kind == 'Label' else 4) or 0)
            if one and t_ and size and W and W > 4 and _tw(t_, size) + pad > W + 1:
                problems.append(f'글자가 칸보다 김(말줄임으로 보임): {s_}.{k_} "{t_[:24]}" 필요 {round(_tw(t_, size) + pad)} 칸 {int(W)}')
# 목록 열 점검 (경고): 빌드한 앱의 References/DataSources.json 에 저장된 SharePoint 목록 열에 없는 열을 Patch 하면
# 그 수식 전체가 오류가 되어 단추가 아무 반응을 안 함. 목록에 열을 만들고 Studio 에서 데이터 원본을 새로 고쳐야 함
warnings = []
_ds = os.path.join(SRC, '..', 'References', 'DataSources.json')
if os.path.exists(_ds):
    import json
    _cols = {}
    for d in json.load(open(_ds, encoding='utf-8')).get('DataSources', []):
        m = d.get('ConnectedDataSourceInfoNameMapping')
        if m:
            _cols[d['Name']] = set(m) | set(m.values())
    _miss = collections.defaultdict(set)
    for f in glob.glob(os.path.join(SRC, '*.pa.yaml')):
        t = re.sub(r'//[^\n]*', '', open(f, encoding='utf-8').read())
        for mm in re.finditer(r'Patch\(\s*(\w+)\s*,[^{]*?\{', t):
            if mm.group(1) not in _cols:
                continue
            k = e = mm.end(); depth = 1
            while depth and e < len(t):
                depth += (t[e] == '{') - (t[e] == '}'); e += 1
            body = re.sub(r'\{[^{}]*\}', '', re.sub(r'"[^"]*"', '""', t[k:e - 1]))
            for x in re.findall(r'(?:^|[,{\s])([A-Za-z]\w*)\s*:', body):
                if x not in _cols[mm.group(1)]:
                    _miss[(mm.group(1), x)].add(os.path.basename(f).split('.')[0])
    for (tb, c), fs in sorted(_miss.items()):
        warnings.append(f'목록 {tb} 에 열 {c} 없음 (앱에 저장된 목록 정보 기준, 쓰는 화면: {", ".join(sorted(fs))})')
print(f'화면 {len(screens)}개 · 컨트롤 {sum(names.values())}개 · 문제 {len(problems)}건')
for x in warnings:
    print('   경고:', x)
for x in problems[:60]:
    print('  ', x)
sys.exit(1 if problems else 0)
