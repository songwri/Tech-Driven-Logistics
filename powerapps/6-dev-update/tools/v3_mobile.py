# 12/14: 휴대폰 세로 화면 8개로 휴대폰 앱을 따로 만들어 같은 솔루션에 넣음 (v3_sidebar.py 뒤, 맨 마지막에 실행)
#   화면 소스: Src/scrMTour · scrMDate · scrMInfo · scrMDone · scrMMy · scrMAdm · scrMAdmDetail · scrMAdmMail (tools/v3_mobile_src.py 가 만듦)
#   - 개발자 앱은 '화면에 맞게 크기 조정'(ScaleToFit)이 켜져 있어 창 폭(App.Width)이 늘 캔버스 폭(1582)이라 한 앱 안에서는 휴대폰을 알아볼 수 없음
#     → PC 앱은 그대로 두고, 같은 데이터 · 연결 · 앱 수식을 쓰는 휴대폰 앱(crebc_tdlmobile_7c1e2, 크기 조정 끔, 세로)을 하나 더 만듦
#   - 휴대폰 앱 = 빌드가 끝난 PC 앱을 복사해 휴대폰 화면 8개를 넣고 PC 화면은 뺀 것 (시작 화면 scrIntro 는 남김)
#   - 휴대폰 신청하기 수식 = PC 신청 화면 btnNext 의 최종 수식을 그대로 옮기고 칸 이름만 휴대폰 칸(이름 끝 M)으로 바꿈.
#     빠진 필수 항목(lblBookMissing) · 업종 / 방문 목적 목록도 같은 방식. 그래서 저장 열 · 대기 자리 · 번호 규칙이 PC 와 늘 같음
#     PC 수식이 휴대폰에 없는 칸을 쓰게 바뀌면 그 이름을 알려 주고 멈춤 (조용히 넘어가지 않음)
#   - 휴대폰 예약 관리도 같은 방식: 승인 / 거절 / 일정 취소 / 방문 완료 단추의 보이는 조건, 메일 창 [보내기] 수식(btnMailSend),
#     사유 칸 기본값, 메일 제목, 자주 쓰는 문구 목록을 PC 예약 화면(scrAdmin)에서 옮김 → 3개 센터 승인 규칙 · 메일 발송이 PC 와 같음
#     PC 수식이 화면 변수(loc...)를 쓰면 PC 화면에서 그 처음 값을 찾아 휴대폰 화면 OnVisible 의 UpdateContext 에 더함
#   - 환경 변수 MOBILE_APP_URL 에 휴대폰 앱 링크를 주고 빌드하면, PC 앱을 휴대폰(Android, iOS)에서 열 때 휴대폰 앱으로 넘겨 줌
#     (관리자 메일의 ?requestNo= 도 넘김). 링크는 휴대폰 앱을 처음 가져온 뒤에야 생기므로 처음 빌드에는 없음
#   - 솔루션에 넣는 일(customizations.xml · solution.xml · [Content_Types].xml)은 _m_app_pack() — v3_patch.py 가 묶기 직전에 부름
import re as _mre
import json as _mjson
import yaml as _myaml
import uuid as _muuid
import io as _mio
import zipfile as _mzip

_M_APP = 'crebc_tdlmobile_7c1e2'          # 휴대폰 앱 이름(솔루션 안, 바꾸면 업그레이드 때 새 앱이 됨)
_M_TITLE = 'TDL 방문 예약 휴대폰'
_M_SCREENS = ['scrMTour', 'scrMDate', 'scrMInfo', 'scrMDone', 'scrMMy', 'scrMAdm', 'scrMAdmDetail', 'scrMAdmMail']


def _m_walk(ch, parent=None):
    for d in ch or []:
        (k, v), = d.items()
        yield k, v, parent
        yield from _m_walk(v.get('Children'), k)


def _m_controls(text):
    (_s, body), = _myaml.safe_load(text)['Screens'].items()
    return {k: (v, p) for k, v, p in _m_walk(body.get('Children'))}, body


def _m_in_gallery(ctl, k):
    """k 또는 그 위 컨트롤 중 갤러리가 있으면 그 갤러리 이름"""
    while k:
        if 'Gallery' in ctl[k][0]['Control']:
            return k
        k = ctl[k][1]
    return None


def _m_code(v):
    """문자열 · // 주석을 뺀 수식 (이름 찾기용)"""
    return _mre.sub(r'//[^\n]*', '', _mre.sub(r'"(?:[^"]|"")*"', '""', v))


_m_pj_name = next(n for n in ms_order if n.replace('\\', '/').rsplit('/', 1)[-1] == 'Properties.json')
# PC 앱 상태를 떠 둠 → 아래에서 휴대폰 앱을 만든 뒤 되돌림
_m_pc_order, _m_pc_files = list(ms_order), dict(mfiles)
if True:
    # ---- 2) App.Formulas: 휴대폰 크기 ----
    _ap = mfiles[yname('App')].decode('utf-8')
    for _need in ('IcCalplus0 =', 'IcList1 =', 'IcCalcheck1 =', 'StartScreen:', 'SiteReqs =', 'FontNum =', 'OpenTours =', 'CalDays =', 'SlotRows =', 'MyReqs =', 'NoSlot =', 'EarliestBase ='):
        assert _need in _ap, f'휴대폰 화면: App.Formulas 에 {_need} 없음'
    _m = _mre.search(r'\n( *)TpRows = [^\n]*\n', _ap)
    _ind = _m.group(1)
    _add = (_ind + '// [PA 전용] 휴대폰 화면 크기 · 웹은 같은 페이지가 폭에 맞춰 바뀜(반응형)\n'
            + _ind + 'mW = App.Width;                    // 휴대폰 화면 폭\n'
            + _ind + 'mH = Max(App.Height, 560);         // 휴대폰 화면 높이 (아주 낮은 창만 최소 560)\n'
            + _ind + 'mTabN = If(IsBlank(gAdminSite), 2, 3);   // 휴대폰 아래 메뉴 칸 수 (관리자는 예약 관리 칸이 더 있음)\n')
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

    # ---- 4) PC 화면 수식 옮기기 (칸 이름 → 끝에 M 붙인 휴대폰 칸) ----
    _missing = set()
    _locs = {}       # 휴대폰 화면 → 옮긴 수식이 쓰는 화면 변수(loc...)

    def _m_map(f, where, pc, mob, mscr, ok_scr=(), this=None):
        """pc: PC 화면 컨트롤, mob: 휴대폰 화면 컨트롤 이름들, mscr: 이 수식이 들어갈 휴대폰 화면, this: gSel 을 바꿀 이름"""
        c = _m_code(f)
        for n in sorted(pc, key=len, reverse=True):
            if _mre.search(r'\b' + n + r'\b', c):
                if n + 'M' not in mob:
                    _missing.add(f'{n} ({where})')
                    continue
                f = _mre.sub(r'\b' + n + r'\b', n + 'M', f)
        if this:
            f = _mre.sub(r'\bgSel\b', this, f)
        bad = [x for x in _mre.findall(r'\b(scr[A-Z]\w*)', _m_code(f)) if x not in ok_scr]
        assert not bad, f'휴대폰 화면: PC {where} 수식이 휴대폰에서 쓸 수 없는 화면 이름을 씀: {sorted(set(bad))}'
        for lv in _mre.findall(r'\b(loc[A-Z]\w*)', _m_code(f)):
            _locs.setdefault(mscr, set()).add(lv)
        return f

    _pc, _ = _m_controls(mfiles[_book].decode('utf-8'))
    _mob = set(_m_controls(mfiles[yname('scrMInfo')].decode('utf-8'))[0])

    def _mi(f, where):
        return _m_map(f, where, _pc, _mob, 'scrMInfo', ok_scr=('scrDone',))

    _sub = _mi(_pc['btnNext'][0]['Properties']['OnSelect'], '신청하기')
    assert _sub.startswith('='), _sub[:40]
    assert _sub.count('Navigate(scrDone,') == 1, '휴대폰 화면: PC 신청 수식에서 신청 완료 화면 이동을 찾지 못함'
    _sub = _sub.replace('Navigate(scrDone,', 'Navigate(scrMDone,')
    _sub = _sub.replace('Set(gStep, 1)', 'Set(gStep, 1); Navigate(scrMDate, ScreenTransition.None)')  # 그 사이 마감되면 시간 고르기로
    _miss = _mi(_pc['lblBookMissing'][0]['Properties']['Text'], '빠진 필수 항목')

    def _m_items(var):
        hit = [(k, p) for k, (v, p) in _pc.items() if f'Set({var}, ThisItem.Value)' in str((v.get('Properties') or {}).get('OnSelect', ''))]
        assert hit, f'휴대폰 화면: PC 신청 화면에서 {var} 를 고르는 목록을 찾지 못함'
        k, p = hit[0]
        g = k if 'Gallery' in _pc[k][0]['Control'] else p
        assert g and 'Gallery' in _pc[g][0]['Control'], f'휴대폰 화면: {var} 목록 갤러리 없음'
        return _mi(_pc[g][0]['Properties']['Items'], f'{var} 목록')

    _ind_items, _pur_items = _m_items('gIndustry'), _m_items('gPurpose')
    assert not _missing, ('휴대폰 화면: PC 신청 화면 수식이 쓰는 칸이 휴대폰 신청 화면(scrMInfo)에 없음 → '
                          'tools/v3_mobile_src.py 에 이름 끝 M 인 칸을 추가: ' + ', '.join(sorted(_missing)))
    set_prop('scrMInfo', 'btnMiSubmit', 'OnSelect',
             '=Set(gMAttMail, Trim(txtAttMailM.Text));  // 신청 완료 화면 안내용 참석자 이메일\n'
             '// 아래는 PC 신청 화면 btnNext 의 신청 수식을 옮긴 것 (빌드 때 tools/v3_mobile.py)\n' + _sub[1:], '휴대폰 신청하기: PC 신청 수식')
    set_prop('scrMInfo', 'lblBookMissingM', 'Text', _miss, '휴대폰 빠진 필수 항목: PC 수식')
    set_prop('scrMInfo', 'galMiInd', 'Items', _ind_items, '휴대폰 업종 목록: PC 와 같음')
    set_prop('scrMInfo', 'galMiPur', 'Items', _pur_items, '휴대폰 방문 목적 목록: PC 와 같음')
    # 신청 담당자 칸 처음 값(내 이름 · 직책 · 부서 · 연락처 · 메일)은 PC 신청 화면과 같은 수식 (앱마다 내 정보 변수가 달라서)
    for _k in sorted(_mob):
        if _k.startswith('txtHost') and _k.endswith('M') and 'Default' in ((_pc.get(_k[:-1]) or [{}])[0].get('Properties') or {}):
            set_prop('scrMInfo', _k, 'Default', _mi(_pc[_k[:-1]][0]['Properties']['Default'], f'{_k[:-1]} 처음 값'), f'휴대폰 {_k} 처음 값: PC 와 같음')
    assert 'scrMInfo' not in _locs, f'휴대폰 신청: PC 신청 수식이 화면 변수를 씀 {_locs.get("scrMInfo")}'

    # ---- 4-1) PC 예약 화면(scrAdmin) → 휴대폰 예약 관리 ----
    _adm_txt = mfiles[yname('scrAdmin')].decode('utf-8')
    _pa, _ = _m_controls(_adm_txt)
    _mobA = set(_m_controls(mfiles[yname('scrMAdmDetail')].decode('utf-8'))[0]) | set(_m_controls(mfiles[yname('scrMAdmMail')].decode('utf-8'))[0])

    def _ma(f, where, mscr, this=None):
        return _m_map(f, where, _pa, _mobA, mscr, this=this)

    def _pa_btn(mode):
        """메일 창을 '모드' 로 여는 PC 단추 (갤러리 밖, 상세 서랍의 것)"""
        hit = [k for k, (v, p) in _pa.items() if f'Set(gMailMode, "{mode}")' in str((v.get('Properties') or {}).get('OnSelect', ''))
               and 'Button' in v['Control'] and not _m_in_gallery(_pa, k)]
        if not hit and mode == '완료':
            return None
        assert len(hit) == 1, f'휴대폰 예약 관리: PC 예약 화면에서 {mode} 단추를 하나로 찾지 못함 {hit}'
        return _pa[hit[0]][0]['Properties']

    for _mode, _mb in (('승인', 'btnMadApprove'), ('완료', 'btnMadComplete'), ('거절', 'btnMadReject'), ('취소', 'btnMadCancel')):
        _bp = _pa_btn(_mode)
        if _bp is None:
            # PC '방문 완료' 가 메일 창 없이 바로 처리하는 단추면 그 처리 수식을 그대로 옮김
            hit = [k for k, (v, p) in _pa.items() if 'Button' in v['Control'] and not _m_in_gallery(_pa, k)
                   and str((v.get('Properties') or {}).get('Text', '')).strip() == '="방문 완료"']
            assert len(hit) == 1, f'휴대폰 예약 관리: PC 예약 화면에서 방문 완료 단추를 하나로 찾지 못함 {hit}'
            _bp = _pa[hit[0]][0]['Properties']
            set_prop('scrMAdmDetail', _mb, 'OnSelect',
                     '=// 아래는 PC 예약 화면 ' + hit[0] + ' 의 처리 수식을 옮긴 것 (빌드 때 tools/v3_mobile.py)\n'
                     + _ma(_bp['OnSelect'], '방문 완료 처리', 'scrMAdmDetail')[1:], '휴대폰 방문 완료: PC 수식')
            if 'DisplayMode' in _bp:
                put_prop('scrMAdmDetail', _mb, 'DisplayMode', _ma(_bp['DisplayMode'], '방문 완료 누름 조건', 'scrMAdmDetail'), '휴대폰 방문 완료 누름 조건')
        _v = _bp.get('Visible', '=true')
        set_prop('scrMAdmDetail', _mb, 'Visible', _ma(_v, f'{_mode} 단추 보이는 조건', 'scrMAdmDetail'), f'휴대폰 {_mode} 단추: PC 조건')
        if _mode == '승인':
            set_prop('scrMAdm', 'lblMaMine', 'Visible', _ma(_v, '내 승인 차례 표시', 'scrMAdm', this='ThisItem'), '휴대폰 목록 내 승인 차례: PC 조건')
    _ms = _pa['btnMailSend'][0]['Properties']
    _send = _ma(_ms['OnSelect'], '메일 보내기', 'scrMAdmMail')
    set_prop('scrMAdmMail', 'btnMamSend', 'OnSelect',
             '=// 아래는 PC 예약 화면 메일 창 btnMailSend 의 처리 수식을 옮긴 것 (빌드 때 tools/v3_mobile.py)\n' + _send[1:]
             + ';\nIf(IsBlank(gMailMode), Navigate(scrMAdmDetail, ScreenTransition.UnCover))  // 처리가 끝나면(메일 창 닫힘) 상세로', '휴대폰 보내기: PC 수식')
    if 'DisplayMode' in _ms:
        put_prop('scrMAdmMail', 'btnMamSend', 'DisplayMode', _ma(_ms['DisplayMode'], '보내기 단추 누름 조건', 'scrMAdmMail'), '휴대폰 보내기 누름 조건: PC 와 같음')
    if 'txtMailPreview' in _pa:   # PC 가 메일 본문을 미리보기 칸(txtMailPreview.Text)에서 읽으면 휴대폰 미리보기 칸도 같은 수식
        set_prop('scrMAdmMail', 'txtMailPreviewM', 'Default', _ma(_pa['txtMailPreview'][0]['Properties']['Default'], '메일 본문 미리보기', 'scrMAdmMail'),
                 '휴대폰 메일 본문: PC 미리보기와 같음')
    set_prop('scrMAdmMail', 'txtMailMsgM', 'Default', _ma(_pa['txtMailMsg'][0]['Properties']['Default'], '사유 칸 기본값', 'scrMAdmMail'), '휴대폰 사유 칸 기본값')
    set_prop('scrMAdmMail', 'lblMamSubj', 'Text',
             '="제목  " & ' + _ma(_pa['lblMailSubject'][0]['Properties']['Text'], '메일 제목', 'scrMAdmMail')[1:], '휴대폰 메일 제목: PC 와 같음')
    _pk = [k for k, (v, p) in _pa.items() if 'Set(gMailPick, ThisItem.t)' in str((v.get('Properties') or {}).get('OnSelect', ''))]
    assert _pk, '휴대폰 예약 관리: PC 자주 쓰는 문구 목록을 찾지 못함'
    _pg = _m_in_gallery(_pa, _pk[0])
    assert _pg, '휴대폰 예약 관리: 자주 쓰는 문구 갤러리 없음'
    set_prop('scrMAdmMail', 'galMamPick', 'Items', _ma(_pa[_pg][0]['Properties']['Items'], '자주 쓰는 문구', 'scrMAdmMail'), '휴대폰 자주 쓰는 문구: PC 와 같음')
    assert not _missing, ('휴대폰 예약 관리: PC 예약 화면 수식이 쓰는 칸이 휴대폰 화면에 없음 → '
                          'tools/v3_mobile_src.py 에 이름 끝 M 인 칸을 추가: ' + ', '.join(sorted(_missing)))
    # 화면 변수(loc...)의 처음 값: PC 예약 화면에서 'locX: 값' 을 찾아 휴대폰 화면 OnVisible 에
    for _scr_, _lv in _locs.items():
        assert _scr_ in ('scrMAdmDetail', 'scrMAdmMail', 'scrMAdm'), (_scr_, _lv)
        _init = []
        for lv in sorted(_lv):
            _mm = _mre.search(r'\b' + lv + r'\s*:\s*(true|false|"[^"]*"|-?\d+)', _adm_txt)
            assert _mm, f'휴대폰 예약 관리: 화면 변수 {lv} 의 처음 값을 PC 예약 화면에서 찾지 못함'
            _init.append(f'{lv}: {_mm.group(1)}')
        _t = mfiles[yname(_scr_)].decode('utf-8')
        assert _t.count('UpdateContext({locMInit: true})') == 1, _scr_
        mfiles[yname(_scr_)] = _t.replace('UpdateContext({locMInit: true})', 'UpdateContext({locMInit: true, ' + ', '.join(_init) + '})').encode('utf-8')
        log.append(f'{_scr_}: 화면 변수 처음 값 ' + ', '.join(_init))

    # ---- 4-2) 관리자 메일 예약 링크(?requestNo=)로 열면 휴대폰 예약 관리로 ----
    _ap = mfiles[yname('App')].decode('utf-8')
    _ss = _ap[_ap.index('StartScreen:'):]
    assert _ss.count(', scrAdmin,') == 1, '시작 화면 수식에서 예약 화면을 찾지 못함'
    mfiles[yname('App')] = _ap.replace(_ss, _ss.replace(', scrAdmin,', ', scrMAdm,', 1), 1).encode('utf-8')

    # ---- 5) 시작 화면: 휴대폰 투어 고르기로, 배치는 창 폭에 맞춤 ----
    _it = mfiles[yname('scrIntro')].decode('utf-8')
    _n0 = _it.count('Navigate(scrBook, ScreenTransition.Fade)')
    assert _n0 == 2, f'시작 화면 이동 {_n0}곳 (기대 2)'
    _it = _it.replace('Navigate(scrBook, ScreenTransition.Fade)', 'Navigate(scrMTour, ScreenTransition.Fade)')
    for _a, _b in (('Max(App.Width, 1366)', 'App.Width'), ('Max(App.Height, 768)', 'App.Height'),
                   (' - 600) / 2', ' - (App.Width - 32)) / 2'), ('Width: =600\n', 'Width: =App.Width - 32\n'),
                   (' - 480) / 2', ' - (App.Width - 32)) / 2'), ('Width: =480\n', 'Width: =App.Width - 32\n')):
        assert _a in _it, f'시작 화면: {_a} 없음'
        _it = _it.replace(_a, _b)
    # 휴대폰은 로고 그림(480 x 200)이 폭에 맞춰 줄어(비율 s) 준비 막대가 위로 올라감 → 제목, 센터 이름도 같이 올려 PC 와 같은 간격
    #   막대 높이 = 그림 칸 위 + (200 - 200 s) / 2 + 132 s, 제목은 그 아래 80 s (PC 는 s = 1 이라 + 172 그대로)
    _s = 'Min(1, (App.Width - 32) / 480)'
    for _a, _b in (('Y: =(App.Height - 200) / 2 + 172\n', f'Y: =(App.Height - 200) / 2 + 60 + 112 * {_s}\n'),
                   ('Y: =(App.Height - 200) / 2 + 208\n', f'Y: =(App.Height - 200) / 2 + 96 + 112 * {_s}\n')):
        assert _it.count(_a) == 1, f'시작 화면: {_a.strip()} 없음'
        _it = _it.replace(_a, _b)
    mfiles[yname('scrIntro')] = _it.encode('utf-8')

    # ---- 6) PC 화면 빼기 (Src 화면 YAML 과 Controls/*.json) ----
    _en = next(n for n in ms_order if n.replace('\\', '/') == 'Src/_EditorState.pa.yaml')
    _es = mfiles[_en].decode('utf-8')
    _pc_scr = [x for x in _mre.findall(r'(?m)^    - (scr\w+)$', _es) if x != 'scrIntro' and x not in _M_SCREENS]
    assert 'scrBook' in _pc_scr and 'scrAdmin' in _pc_scr, _pc_scr
    for _x in _pc_scr:
        _es = _es.replace(f'    - {_x}\n', '', 1)
        _nm = yname(_x)
        ms_order.remove(_nm)
        del mfiles[_nm]
    mfiles[_en] = _es.encode('utf-8')
    for _nm in [n for n in ms_order if n.replace('\\', '/').startswith('Controls/')]:
        _top = _mjson.loads(mfiles[_nm].decode('utf-8-sig'))['TopParent']['Name']
        if _top in _pc_scr:
            ms_order.remove(_nm)
            del mfiles[_nm]
    # 남은 화면 · 앱 수식이 뺀 화면을 부르면 멈춤
    for _nm in ms_order:
        if _nm.replace('\\', '/').startswith('Src/') and _nm.endswith('.pa.yaml'):
            _left = sorted(set(_mre.findall(r'\b(' + '|'.join(_pc_scr) + r')\b', _m_code(mfiles[_nm].decode('utf-8')))))
            assert not _left, f'휴대폰 앱: {_nm} 이 뺀 PC 화면을 부름 {_left}'

    # ---- 7) 앱 설정: 크기 조정 끔(창 폭 = 휴대폰 폭), 세로, 이름 ----
    _pj = _mjson.loads(mfiles[_m_pj_name].decode('utf-8-sig'))
    _pj.update({'Name': _M_TITLE, 'Id': str(_muuid.uuid5(_muuid.NAMESPACE_URL, 'tdl-visitor/' + _M_APP + '/id')),
                'FileID': str(_muuid.uuid5(_muuid.NAMESPACE_URL, 'tdl-visitor/' + _M_APP + '/file')),
                'DocumentLayoutWidth': 390, 'DocumentLayoutHeight': 844, 'DocumentLayoutOrientation': 'portrait',
                'DocumentLayoutScaleToFit': False, 'DocumentLayoutMaintainAspectRatio': False, 'DocumentLayoutLockOrientation': True})
    if isinstance(_pj.get('ControlCount'), dict):
        _pj['ControlCount']['screen'] = 1 + len(_M_SCREENS)
    mfiles[_m_pj_name] = _mjson.dumps(_pj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    _pi = next((n for n in ms_order if n.replace('\\', '/') == 'Resources/PublishInfo.json'), None)
    if _pi:
        _pij = _mjson.loads(mfiles[_pi].decode('utf-8-sig'))
        _pij['AppName'] = _M_TITLE
        mfiles[_pi] = _mjson.dumps(_pij, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    for _nm in ms_order:
        if _nm.replace('\\', '/').startswith('Src/') and _nm.endswith('.pa.yaml'):
            _myaml.safe_load(mfiles[_nm].decode('utf-8'))
    _m_buf = _mio.BytesIO()
    with _mzip.ZipFile(_m_buf, 'w', _mzip.ZIP_DEFLATED) as _z:
        for _nm in ms_order:
            _z.writestr(_nm, mfiles[_nm])
    _m_msapp = _m_buf.getvalue()
    _m_src = {n.replace('\\', '/')[4:]: mfiles[n] for n in ms_order if n.replace('\\', '/').startswith('Src/')}   # 점검용 (V3_MOBILE_SRC)
    log.append(f'휴대폰 앱 {_M_TITLE}: 화면 {1 + len(_M_SCREENS)}개 (시작, 투어 고르기, 날짜와 시간, 방문 정보, 신청 완료, 내 신청, 예약 관리, 예약 상세, 메일 확인), PC 화면 {len(_pc_scr)}개 뺌')

# ---- 8) PC 앱은 원래대로 + (링크가 있으면) 휴대폰에서 열면 휴대폰 앱으로 ----
ms_order[:] = _m_pc_order
mfiles.clear()
mfiles.update(_m_pc_files)
_m_url = os.environ.get('MOBILE_APP_URL', '').strip()
if _m_url:
    assert '"' not in _m_url and _m_url.startswith('https://'), 'MOBILE_APP_URL 은 https:// 로 시작하는 링크'
    _ap = mfiles[yname('App')].decode('utf-8')
    _m = _mre.search(r'\n( *)TpRows = [^\n]*\n', _ap)
    _ind = _m.group(1)
    _ap = _ap.replace(_m.group(0), '\n' + _ind + f'MobileAppUrl = "{_m_url}";   // [PA 전용] 휴대폰 앱 링크 · 웹은 같은 주소가 폭에 맞춰 바뀜\n' + _m.group(0)[1:], 1)
    _os = _ap.index('    OnStart: |-\n      =') + len('    OnStart: |-\n      =')
    _ap = (_ap[:_os] + '// [PA 전용] 휴대폰에서 열면 휴대폰 앱으로 (관리자 메일 예약 링크도) · 웹은 같은 주소가 폭에 맞춰 바뀜\n'
           '      If(Host.OSType in ["Android", "iOS"], If(IsBlank(Param("requestNo")), Launch(MobileAppUrl, {}, LaunchTarget.Replace), '
           'Launch(MobileAppUrl, {requestNo: Param("requestNo")}, LaunchTarget.Replace)));\n      ' + _ap[_os:])
    mfiles[yname('App')] = _ap.encode('utf-8')
    log.append('PC 앱: 휴대폰에서 열면 휴대폰 앱으로')
else:
    log.append('PC 앱: 휴대폰 앱 링크(MOBILE_APP_URL)가 없어 휴대폰에서 넘겨 주기는 넣지 않음')


def _m_app_pack():
    """휴대폰 앱을 솔루션에 넣음 (v3_patch.py 가 PC 앱 파일 · 버전을 고친 뒤, 묶기 직전에 부름)"""
    pc = APP[len('CanvasApps/'):-len('_DocumentUri.msapp')]
    new = {}
    for n in [x for x in order if x.startswith(f'CanvasApps/{pc}_')]:
        m = 'CanvasApps/' + _M_APP + n[len(f'CanvasApps/{pc}'):]
        assert m not in files, f'{m} 가 이미 있음'
        new[m] = _m_msapp if n == APP else files[n]
    last = max(order.index(n) for n in order if n.startswith('CanvasApps/'))
    for k, m in enumerate(new):
        order.insert(last + 1 + k, m)
        files[m] = new[m]
    cx = files['customizations.xml'].decode('utf-8')
    a = cx.index('<CanvasApp>')
    b = cx.index('</CanvasApp>', a) + len('</CanvasApp>')
    blk = cx[a:b]
    assert blk.count(f'<Name>{pc}</Name>') == 1
    nb = blk.replace(f'<Name>{pc}</Name>', f'<Name>{_M_APP}</Name>').replace(f'/CanvasApps/{pc}_', f'/CanvasApps/{_M_APP}_')
    nb = _mre.sub(r'<DisplayName>[^<]*</DisplayName>', f'<DisplayName>{_M_TITLE}</DisplayName>', nb, count=1)
    nb = _mre.sub(r'<Description>[^<]*</Description>|<Description\s*/>', '<Description>TDL 방문 예약 휴대폰용 (방문 신청, 내 신청, 예약 관리)</Description>', nb, count=1)
    tg = _mre.search(r'<Tags>([^<]*)</Tags>', nb)
    t = _mjson.loads(tg.group(1).replace('&quot;', '"'))
    t.update({'primaryDeviceWidth': '390', 'primaryDeviceHeight': '844', 'supportsLandscape': 'false', 'supportsPortrait': 'true', 'primaryFormFactor': 'Phone'})
    tj = _mjson.dumps(t, ensure_ascii=False, separators=(',', ':'))
    nb = nb.replace(tg.group(0), '<Tags>' + (tj.replace('"', '&quot;') if '&quot;' in tg.group(1) else tj) + '</Tags>')
    files['customizations.xml'] = (cx[:b] + '\n    ' + nb + cx[b:]).encode('utf-8')
    sx = files['solution.xml'].decode('utf-8')
    rc = f'<RootComponent type="300" schemaName="{pc}" behavior="0" />'
    assert sx.count(rc) == 1, '솔루션 XML 에서 앱 항목을 찾지 못함'
    files['solution.xml'] = sx.replace(rc, rc + f'\n      <RootComponent type="300" schemaName="{_M_APP}" behavior="0" />').encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8-sig')
    ov = f'<Override PartName="/CanvasApps/{pc}_BackgroundImageUri" ContentType="application/octet-stream" />'
    if ov in ct:
        ct = ct.replace(ov, ov + ov.replace(pc, _M_APP))
        files['[Content_Types].xml'] = ('\ufeff' + ct).encode('utf-8') if files['[Content_Types].xml'].startswith(b'\xef\xbb\xbf') else ct.encode('utf-8')
    log.append(f'솔루션에 휴대폰 앱 {_M_APP} 추가 ({len(new)}개 파일)')
