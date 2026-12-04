# 12/4 규칙: '고르세요 · 골라 주세요' 는 '선택하세요 · 선택해 주세요' 로 통일. 운영 화면 글자에 가운데 점(·) · 점 불릿(●) · 말줄임(…)을 쓰지 않음
#   v3_patch.py 가 디자인 · 메일 흐름 뒤에 실행(앞 단계의 edit() 확인이 깨지지 않게 맨 마지막에)
#   Src/*.pa.yaml 의 Power Fx 글자("...")만 바꿈. // 주석과 YAML # 줄은 그대로
#   " · " → ", " / 글 맨 앞 "· " → 지움 / 붙은 "·" → "/" / "● " → 지움 (■ 범례 색 칸은 그대로)
#   비교에 쓰는 글자("센터 · Lab" 등)도 모든 곳이 같은 규칙으로 바뀌어 짝이 맞음
#   흐름(메일) 본문은 이 규칙 밖
import re as _re

_WORDS = (('골라 주세요', '선택해 주세요'), ('고르세요', '선택하세요'), ('골라 둡니다', '선택해 둡니다'), ('고르면', '선택하면'), ('고른', '선택한'), ('고르기', '선택하기'), ('골라 ', '선택해 '))
_SPECIAL = (('TDL · Tech', 'TDL Tech'), ('LAB · GUESTBOOK', 'LAB GUESTBOOK'))


def _nodot(t):
    for a, b in _WORDS:
        t = t.replace(a, b)
    for a, b in _SPECIAL:
        t = t.replace(a, b)
    t = t.replace('● ', '').replace('●', '').replace('…', '')
    t = _re.sub(r'(^|\n)· ', r'\1', t)
    t = t.replace(' · ', ', ').replace(' ·', ',').replace('· ', ', ').replace('·', '/')
    return t


def _lit_spans(f):
    out, i, n = [], 0, len(f)
    while i < n:
        c = f[i]
        if c == '"':
            j = i + 1
            while j < n:
                if f[j] == '"':
                    if j + 1 < n and f[j + 1] == '"':
                        j += 2
                        continue
                    break
                j += 1
            out.append((i + 1, j))
            i = j + 1
            continue
        if f.startswith('//', i):
            k = f.find('\n', i)
            i = n if k < 0 else k
            continue
        i += 1
    return out


_nd_n = 0
for _nm in ms_order:
    _p = _nm.replace('\\', '/')
    if not (_p.startswith('Src/') and _p.endswith('.pa.yaml')):
        continue
    _s = mfiles[_nm].decode('utf-8')
    # YAML # 줄은 같은 길이 공백으로 가려서 위치를 그대로 둠
    _mask = ''.join((' ' * (len(l) - 1) + '\n' if l.endswith('\n') else ' ' * len(l)) if l.lstrip().startswith('#') else l
                    for l in _s.splitlines(True))
    _out, _last, _c = [], 0, 0
    for a, b in _lit_spans(_mask):
        t = _s[a:b]
        if '·' in t or '●' in t or '…' in t or '골라' in t or '고르' in t or '고른' in t:
            u = _nodot(t)
            if u != t:
                _out.append(_s[_last:a] + u)
                _last = b
                _c += 1
    if _c:
        _out.append(_s[_last:])
        mfiles[_nm] = ''.join(_out).encode('utf-8')
        _nd_n += _c
log.append(f'가운데 점 · 점 불릿 없앰: 글자 {_nd_n}곳')
