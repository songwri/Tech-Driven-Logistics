# 12/4: PC 화면에서 글자가 크게 느껴진다는 의견 → 13 이상 글자 크기를 한 단계 줄임 (12 이하는 읽기 어려워 그대로)
#   v3_nodots.py 뒤, 맨 마지막에 실행. Src/*.pa.yaml 의 'Size: =숫자' 줄만 바꿈 (If(IsBlank(gDate), 17, 24) 한 곳은 따로)
import re as _re

# 2560x1600 같은 큰 화면에서는 캔버스가 2배 가까이 확대되므로 제목 · 큰 숫자일수록 더 줄여 본문과 차이(위계)를 좁힘
_FS = {13: 12, 14: 13, 15: 13, 16: 14, 17: 15, 18: 15, 20: 17, 24: 20, 26: 22, 28: 24, 30: 26, 34: 28, 36: 30, 38: 32}
_fs_n = 0


def _fs_sub(m):
    global _fs_n
    v = int(m.group(2))
    if v in _FS:
        _fs_n += 1
        return f'{m.group(1)}{_FS[v]}'
    return m.group(0)


for _nm in ms_order:
    _p = _nm.replace('\\', '/')
    if not (_p.endswith('.pa.yaml') and '/Src/' in '/' + _p):
        continue
    _s = mfiles[_nm].decode('utf-8')
    _t = _re.sub(r'(?m)^( *Size: =)(\d+)[ \t]*$', _fs_sub, _s)
    _t = _t.replace('Size: =If(IsBlank(gDate), 17, 24)', 'Size: =If(IsBlank(gDate), 15, 20)')
    if _t != _s:
        mfiles[_nm] = _t.encode('utf-8')
log.append(f'글자 크기 한 단계 줄임: {_fs_n}곳')
