# 12/14: 휴대폰 세로 화면 5개를 앱에 넣음 (v3_sidebar.py 뒤, 맨 마지막에 실행)
#   화면 소스: Src/scrMTour · scrMDate · scrMInfo · scrMDone · scrMMy (tools/v3_mobile_src.py 가 만듦)
#   - App.Formulas 에 mW · mH · IsPhone 추가. 시작 화면(scrIntro)이 IsPhone 이면 휴대폰 투어 고르기로, 아니면 PC 신청 화면으로
#   - 휴대폰 신청하기 수식 = PC 신청 화면 btnNext 의 최종 수식을 그대로 옮기고 칸 이름만 휴대폰 칸(이름 끝 M)으로 바꿈.
#     빠진 필수 항목(lblBookMissing) · 업종 / 방문 목적 목록도 같은 방식. 그래서 저장 열 · 대기 자리 · 번호 규칙이 PC 와 늘 같음
#     PC 수식이 휴대폰에 없는 칸을 쓰게 바뀌면 그 이름을 알려 주고 멈춤 (조용히 넘어가지 않음)
#   - '화면에 맞게 크기 조정'(ScaleToFit)이 켜진 앱은 창 폭(App.Width)이 늘 캔버스 폭이라 휴대폰을 알아볼 수 없음
#     → 휴대폰 화면을 넣지 않고 알림만 남김 (PC 화면은 그대로)
import re as _mre
import json as _mjson
import yaml as _myaml

_M_SCREENS = ['scrMTour', 'scrMDate', 'scrMInfo', 'scrMDone', 'scrMMy']


def _m_walk(ch, parent=None):
    for d in ch or []:
        (k, v), = d.items()
        yield k, v, parent
        yield from _m_walk(v.get('Children'), k)


def _m_controls(text):
    (_s, body), = _myaml.safe_load(text)['Screens'].items()
    return {k: (v, p) for k, v, p in _m_walk(body.get('Children'))}, body


def _m_code(v):
    """문자열 · // 주석을 뺀 수식 (이름 찾기용)"""
    return _mre.sub(r'//[^\n]*', '', _mre.sub(r'"(?:[^"]|"")*"', '""', v))


_m_pj_name = next(n for n in ms_order if n.replace('\\', '/').rsplit('/', 1)[-1] == 'Properties.json')
_m_pj = _mjson.loads(mfiles[_m_pj_name].decode('utf-8-sig'))
if _m_pj.get('DocumentLayoutScaleToFit'):
    log.append('휴대폰 화면: 앱 설정 화면에 맞게 크기 조정이 켜져 있어 넣지 않음 (켜져 있으면 휴대폰을 알아볼 수 없음). PC 화면은 그대로')
else:
    # ---- 1) 방향 잠금 끔 (휴대폰 세로) ----
    if _m_pj.get('DocumentLayoutLockOrientation'):
        _m_pj['DocumentLayoutLockOrientation'] = False
        mfiles[_m_pj_name] = _mjson.dumps(_m_pj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        log.append('Properties.json: 방향 잠금 끔 (휴대폰 세로 화면)')

    # ---- 2) App.Formulas: 휴대폰 크기 ----
    _ap = mfiles[yname('App')].decode('utf-8')
    for _need in ('IcCalplus0 =', 'IcList1 =', 'FontNum =', 'OpenTours =', 'CalDays =', 'SlotRows =', 'MyReqs =', 'NoSlot =', 'EarliestBase ='):
        assert _need in _ap, f'휴대폰 화면: App.Formulas 에 {_need} 없음'
    _m = _mre.search(r'\n( *)TpRows = [^\n]*\n', _ap)
    _ind = _m.group(1)
    _add = (_ind + '// [PA 전용] 휴대폰 화면 크기 · 웹은 같은 페이지가 폭에 맞춰 바뀜(반응형)\n'
            + _ind + 'mW = App.Width;                    // 휴대폰 화면 폭\n'
            + _ind + 'mH = Max(App.Height, 560);         // 휴대폰 화면 높이 (아주 낮은 창만 최소 560)\n'
            + _ind + 'IsPhone = App.Width < 700;         // 창 폭이 700 미만이면 휴대폰 화면을 씀\n')
    # 아래 메뉴 'PC 화면' 아이콘 (모니터 모양, 왼쪽 메뉴 아이콘과 같은 선 굵기 · 만드는 함수는 v3_sidebar.py)
    _ICON['monitor'] = "<rect x='2' y='3' width='20' height='14' rx='2'/><path d='M8 21h8M12 17v4'/>"
    _add += (_ind + f'IcMonitor0 = "{_icon_uri("monitor", "#C9CED6")}";\n' + _ind + f'IcMonitor1 = "{_icon_uri("monitor", "#FFFFFF")}";\n')
    mfiles[yname('App')] = _ap.replace(_m.group(0), '\n' + _add + _m.group(0)[1:], 1).encode('utf-8')

    # ---- 3) 화면 파일 넣기 (화면 순서 맨 끝) ----
    _book = yname('scrBook')
    _en = next(n for n in ms_order if n.replace('\\', '/') == 'Src/_EditorState.pa.yaml')
    _es = mfiles[_en].decode('utf-8')
    _last = [ln for ln in _es.split('\n') if _mre.fullmatch(r'    - scr\w+', ln)][-1]
    for _s in _M_SCREENS:
        _nm = _book.replace('scrBook', _s)
        assert _nm not in mfiles, f'{_s} 가 이미 있음'
        ms_order.insert(ms_order.index(_book), _nm)
        mfiles[_nm] = open(os.path.join(OUR_SRC, f'{_s}.pa.yaml'), 'rb').read()
    _es = _es.replace(_last + '\n', _last + '\n' + ''.join(f'    - {_s}\n' for _s in _M_SCREENS), 1)
    mfiles[_en] = _es.encode('utf-8')

    # ---- 4) PC 신청 화면 수식 옮기기 ----
    _pc, _ = _m_controls(mfiles[_book].decode('utf-8'))
    _mob, _ = _m_controls(mfiles[yname('scrMInfo')].decode('utf-8'))
    _missing = set()

    def _m_map(f, where):
        c = _m_code(f)
        for n in sorted(_pc, key=len, reverse=True):
            if _mre.search(r'\b' + n + r'\b', c):
                if n + 'M' not in _mob:
                    _missing.add(f'{n} ({where})')
                    continue
                f = _mre.sub(r'\b' + n + r'\b', n + 'M', f)
        bad = [x for x in _mre.findall(r'\b(scr[A-Z]\w*|loc[A-Z]\w*)', _m_code(f)) if x not in ('scrDone', 'scrMDone')]
        assert not bad, f'휴대폰 화면: PC {where} 수식이 휴대폰에서 쓸 수 없는 이름을 씀: {sorted(set(bad))}'
        return f

    _sub = _m_map(_pc['btnNext'][0]['Properties']['OnSelect'], '신청하기')
    assert _sub.startswith('='), _sub[:40]
    assert _sub.count('Navigate(scrDone,') == 1, '휴대폰 화면: PC 신청 수식에서 신청 완료 화면 이동을 찾지 못함'
    _sub = _sub.replace('Navigate(scrDone,', 'Navigate(scrMDone,')
    _sub = _sub.replace('Set(gStep, 1)', 'Set(gStep, 1); Navigate(scrMDate, ScreenTransition.None)')  # 그 사이 마감되면 시간 고르기로
    _miss = _m_map(_pc['lblBookMissing'][0]['Properties']['Text'], '빠진 필수 항목')

    def _m_items(var):
        hit = [(k, p) for k, (v, p) in _pc.items() if f'Set({var}, ThisItem.Value)' in str((v.get('Properties') or {}).get('OnSelect', ''))]
        assert hit, f'휴대폰 화면: PC 신청 화면에서 {var} 를 고르는 목록을 찾지 못함'
        k, p = hit[0]
        g = k if 'Gallery' in _pc[k][0]['Control'] else p
        assert g and 'Gallery' in _pc[g][0]['Control'], f'휴대폰 화면: {var} 목록 갤러리 없음'
        return _m_map(_pc[g][0]['Properties']['Items'], f'{var} 목록')

    _ind_items, _pur_items = _m_items('gIndustry'), _m_items('gPurpose')
    assert not _missing, ('휴대폰 화면: PC 신청 화면 수식이 쓰는 칸이 휴대폰 신청 화면(scrMInfo)에 없음 → '
                          'tools/v3_mobile_src.py 에 이름 끝 M 인 칸을 추가: ' + ', '.join(sorted(_missing)))
    set_prop('scrMInfo', 'btnMiSubmit', 'OnSelect',
             '=Set(gMAttMail, Trim(txtAttMailM.Text));  // 신청 완료 화면 안내용 참석자 이메일\n'
             '// 아래는 PC 신청 화면 btnNext 의 신청 수식을 옮긴 것 (빌드 때 tools/v3_mobile.py)\n' + _sub[1:], '휴대폰 신청하기: PC 신청 수식')
    set_prop('scrMInfo', 'lblBookMissingM', 'Text', _miss, '휴대폰 빠진 필수 항목: PC 수식')
    set_prop('scrMInfo', 'galMiInd', 'Items', _ind_items, '휴대폰 업종 목록: PC 와 같음')
    set_prop('scrMInfo', 'galMiPur', 'Items', _pur_items, '휴대폰 방문 목적 목록: PC 와 같음')

    # ---- 5) 시작 화면: 휴대폰이면 휴대폰 화면으로, 배치도 창 폭에 맞춤 ----
    _it = mfiles[yname('scrIntro')].decode('utf-8')
    _n0 = _it.count('Navigate(scrBook, ScreenTransition.Fade)')
    assert _n0 == 2, f'시작 화면 이동 {_n0}곳 (기대 2)'
    _it = _it.replace('Navigate(scrBook, ScreenTransition.Fade)',
                      'If(IsPhone, Navigate(scrMTour, ScreenTransition.Fade), Navigate(scrBook, ScreenTransition.Fade))')
    for _a, _b in (('Max(App.Width, 1366)', 'If(IsPhone, App.Width, Max(App.Width, 1366))'),
                   ('Max(App.Height, 768)', 'If(IsPhone, App.Height, Max(App.Height, 768))'),
                   (' - 600) / 2', ' - If(IsPhone, App.Width - 32, 600)) / 2'), ('Width: =600\n', 'Width: =If(IsPhone, App.Width - 32, 600)\n'),
                   (' - 480) / 2', ' - If(IsPhone, App.Width - 32, 480)) / 2'), ('Width: =480\n', 'Width: =If(IsPhone, App.Width - 32, 480)\n')):
        assert _a in _it, f'시작 화면: {_a} 없음'
        _it = _it.replace(_a, _b)
    mfiles[yname('scrIntro')] = _it.encode('utf-8')
    _sz = get_prop('scrIntro', 'lblIntroTitle', 'Size')
    assert _mre.fullmatch(r'=\d+', _sz), _sz
    set_prop('scrIntro', 'lblIntroTitle', 'Size', f'=If(IsPhone, 14, {_sz[1:]})  // [PA 전용] 휴대폰은 글자를 줄여 한 줄에', '시작 화면 제목 휴대폰 크기')
    log.append('휴대폰 화면 5개 추가 (투어 고르기, 날짜와 시간, 방문 정보, 신청 완료, 내 신청), 시작 화면에서 IsPhone 이면 휴대폰 화면으로')
