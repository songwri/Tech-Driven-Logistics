# 화면 소스(Src/*.pa.yaml) 점검: 개발자 zip 없이 돌아감 (GitHub 자동 점검용)
#   python3 check_src.py <Src 폴더>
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
print(f'화면 {len(screens)}개 · 컨트롤 {sum(names.values())}개 · 문제 {len(problems)}건')
for x in problems[:60]:
    print('  ', x)
sys.exit(1 if problems else 0)
