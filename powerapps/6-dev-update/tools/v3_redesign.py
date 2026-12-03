# v3_design.py 에서 불러 쓰는 화면 재설계 (12/3 목업 'TDL 방문 앱 재설계안' 반영). 단독 실행하지 않음.
# 18절(글자 두 줄 잘림 정리) 앞에서 실행 → 새로 만든 글자도 그 정리를 거침.

# =====================================================================================================
# R1. 예약 화면 = 큰 달력(칸마다 시간 · 투어 · 업체 칩) + 예약 요청 목록(달 · 오늘 이후 · 전체 기간) + 오른쪽 서랍(상세 · 승인)
#   - 작은 달력 · 그날 예약 · 아래 상세 카드 · '큰 달력 ›' 링크 삭제 (큰 달력 화면 scrCalendar 는 남겨 둠)
#   - 서랍은 화면 위에 고정(스크롤 영역 밖), 고른 건이 있을 때만
# =====================================================================================================
A = 'scrAdmin'
P = 18          # conPageAd 안 컨트롤 들여쓰기
MI0 = 'Date(RoundDown(gAdmMI / 12, 0), Mod(gAdmMI, 12) + 1, 1)'
_ap = mfiles[yname('App')].decode('utf-8')
SITE = re.search(r'SiteReqs = Filter\(FirstN\(Filter\(VisitRequests, VisitDate >= DateAdd\(Today\(\), -180, TimeUnit.Days\)\), 2000\), (.*)\);\n', _ap).group(1)
SCOPED = ('With({M0: ' + MI0 + '}, Filter(If(gAdmScope = "all", colAdmAll, SiteReqs), AdminMemo <> "' + AUTO + '" && !(Status = "대기" && VisitDate < Today()) && '
          'Switch(gAdmScope, "up", VisitDate >= Today(), "all", true, Year(VisitDate) = Year(M0) && Month(VisitDate) = Month(M0)) && (!gAdmDayOnly || DateKey = gAdmDay)))')
ST_F = {'대기': 'Status = "대기"', '승인': 'Status in ["승인", "완료"]', '닫힘': 'Status in ["거절", "취소"]', '전체': 'true'}

_age = get_prop(A, 'lblAdmAge', 'Text')
_agec = get_prop(A, 'lblAdmAge', 'Color')
_appr = get_prop(A, 'ar8V', 'Text').replace('gSel.', 'ThisItem.')
_k9y = get_prop(A, 'arK9', 'Y')
assert _k9y.startswith('=308 + '), _k9y

# 1) 지울 것
for c_ in ('btnAdmBigCal', 'galAdmDay', 'lblAdmDayH', 'lblAdmDayBlk', 'lineAdmCal', 'lblAdmMore', 'recThBg', 'th0', 'th1', 'th2', 'th3', 'th4', 'lblAdmNone',
           'shCardAdmDetail', 'cardAdmDetail', 'shCardAdmBottom', 'cardAdmBottom', 'lineAdmBottom'):
    delete(A, c_, f'예약 재설계: {c_} 삭제')
set_prop(A, 'conPageAd', 'Height', '=1272', '예약 화면 높이: 달력 + 목록 (스크롤)')


def seg_btn(name, x, y, w, text, on, onsel, size=12):
    return btn(name, P, text, fill=f'=If({on}, cInk, cSurface)', color=f'=If({on}, cWhite, cInk)', border='=If(' + on + ', cInk, cLine)', X=f'={x}', Y=f'={y}', Width=f'={w}',
               Height='=30', Size=f'={size}', FontWeight=f'=If({on}, FontWeight.Semibold, FontWeight.Normal)', HoverFill=f'=If({on}, cInk, cSoft)',
               PressedFill=f'=If({on}, cInk, cLine)', OnSelect=onsel)


# 2) 큰 달력 카드
geo(A, 'shCardAdmCal', 24, 19, 1318, 668)
geo(A, 'cardAdmCal', 24, 16, 1318, 668)
geo(A, 'btnAdmCalPrev', 44, 30, 32, 30)
geo(A, 'lblAdmCalMonth', 80, 28, 150, 32)
put_prop(A, 'lblAdmCalMonth', 'Size', '=18', '달력 제목 크기')
put_prop(A, 'lblAdmCalMonth', 'Align', '=Align.Center', '달력 제목 가운데')
put_prop(A, 'lblAdmCalMonth', 'FontWeight', '=FontWeight.Bold', '달력 제목 굵게')
geo(A, 'btnAdmCalNext', 234, 30, 32, 30)
geo(A, 'btnAdmBlock', 1102, 30, 104, 30)
geo(A, 'btnManualOpen', 1214, 30, 112, 30)
btn_style(A, 'btnManualOpen', '=cInk', '=cWhite')
_cal = 'galAdmCal.AllItems'
after(A, 'btnAdmCalNext',
      btn('btnAdmToday', P, '="오늘"', border='=cLine', X='=274', Y='=30', Width='=56', Height='=30', Size='=12',
          OnSelect='=Set(gAdmMI, Year(Today()) * 12 + Month(Today()) - 1); Set(gAdmDay, Text(Today(), "yyyy-mm-dd"))')
      + lbl('lblAdmCalSum', P, Text=f'="예약 " & Sum(Filter({_cal}, !Out), N) & "건 · 대기 " & Sum(Filter({_cal}, !Out), Wait) & "건 · 막힘 " & CountRows(Filter({_cal}, !Out && Blk > 0)) & "일"',
            X='=348', Y='=35', Width='=330', Height='=20', Size='=12', Color='=cInk2', Wrap='=false')
      + lbl('lblAdmCalLegend', P, Text='="칸 왼쪽 색 띠 = 투어 · 바탕 = 상태(초록 확정 · 노랑 대기)"', X='=690', Y='=35', Width='=400', Height='=20', Size='=11', Color='=cInk3',
            Wrap='=false'),
      '달력 머리: 오늘 · 이번 달 건수 · 범례')
for i in range(7):
    geo(A, f'lblAcWd{i}', round(30 + i * 1318 / 7), 70, 180, 20)
    put_prop(A, f'lblAcWd{i}', 'Align', '=Align.Left', '요일 왼쪽 맞춤')

_items = ('=With({M0: ' + MI0 + '}, With({MR: Filter(SiteReqs, StartsWith(DateKey, Text(M0, "yyyy-mm")) && !(Status in ["거절", "취소"])), '
          'MB: Filter(TourBusy, MonthKey = Text(M0, "yyyy-mm") && Kind = "막힘")}, ForAll(Sequence(42), With({D: DateAdd(M0, Value - Weekday(M0, StartOfWeek.Sunday), TimeUnit.Days)}, '
          'With({K: Text(D, "yyyy-mm-dd")}, With({E: Sort(Filter(MR, DateKey = K), Slot), B: Filter(MB, DateKey = K)}, '
          '{D: D, Key: K, Hol: LookUp(Holidays, Value = K).Name, Out: Month(D) <> Month(M0), Ev: E, N: CountRows(E), Wait: CountRows(Filter(E, Status = "대기")), '
          'Blk: CountRows(B), BlkTx: First(B).Reason}))))))')
_chip = [
    rect('recAcChip', P + 12, X='=0', Y='=0', Width='=Parent.TemplateWidth', Height='=18', Fill='=LookUp(StatusStyle, S = ThisItem.Status).Bg', OnSelect='=Select(Parent)'),
    rect('recAcChipBar', P + 12, X='=0', Y='=0', Width='=3', Height='=18', Fill='=Coalesce(LookUp(Tours, Id = ThisItem.Tour).Color, cInk3)', OnSelect='=Select(Parent)'),
    lbl('lblAcChip', P + 12, Text='=Left(ThisItem.Slot, 5) & " " & Coalesce(LookUp(Tours, Id = ThisItem.Tour).Short, "") & " " & ThisItem.Company',
        X='=6', Y='=0', Width='=Parent.TemplateWidth - 8', Height='=18', Size='=10', Color='=LookUp(StatusStyle, S = ThisItem.Status).Fg', Wrap='=false',
        Tooltip='=ThisItem.ScheduleText & " · " & ThisItem.TourName & " · " & ThisItem.Company & " (" & ThisItem.Status & ")"', OnSelect='=Select(Parent)'),
]
_cell = [
    rect('recAc', P + 6, X='=0', Y='=0', Width='=Parent.TemplateWidth', Height='=96', BorderColor='=If(ThisItem.Key = gAdmDay, cBrand, cLine)', BorderThickness='=1',
         Fill='=If(ThisItem.Key = gAdmDay, cSel, If(ThisItem.Out || !(Weekday(ThisItem.D, StartOfWeek.Monday) in [1, 3, 5]) || !IsBlank(ThisItem.Hol), cBg, cSurface))',
         Tooltip='=If(!IsBlank(ThisItem.Hol), ThisItem.Hol, If(ThisItem.Blk > 0, "막힘 · " & ThisItem.BlkTx, ""))', OnSelect='=Select(Parent)'),
    lbl('lblAcNo', P + 6, Text='=Day(ThisItem.D)', X='=6', Y='=4', Width='=22', Height='=20', Align='=Align.Center', Size='=12',
        Color='=If(ThisItem.D = Today(), cWhite, If(ThisItem.Out, cInk3, If(Weekday(ThisItem.D) = 1 || !IsBlank(ThisItem.Hol), cPrimary, cInk)))',
        Fill='=If(ThisItem.D = Today(), cBrand, Color.Transparent)', FontWeight='=FontWeight.Semibold', Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblAcHol', P + 6, Text='=If(!IsBlank(ThisItem.Hol), ThisItem.Hol, If(ThisItem.Blk > 0, "막힘 · " & ThisItem.BlkTx, ""))', X='=32', Y='=5',
        Width='=Parent.TemplateWidth - 90', Height='=18', Size='=10', Color='=If(!IsBlank(ThisItem.Hol), cPrimary, cInk2)', Wrap='=false',
        Visible='=!ThisItem.Out', OnSelect='=Select(Parent)'),
    lbl('lblAcCnt', P + 6, Text='="대기 " & ThisItem.Wait', X='=Parent.TemplateWidth - 54', Y='=5', Width='=48', Height='=16', Align='=Align.Center', Size='=10',
        Color='=cYellow', Fill='=cYellowBg', FontWeight='=FontWeight.Semibold', Wrap='=false', Visible='=ThisItem.Wait > 0 && !ThisItem.Out', OnSelect='=Select(Parent)'),
    gal('galAcChip', P + 6, _chip, Items='=FirstN(ThisItem.Ev, 3)', X='=4', Y='=26', Width='=Parent.TemplateWidth - 8', Height='=Min(3, ThisItem.N) * 19',
        TemplateSize='=19', WrapCount='=1', Visible='=ThisItem.N > 0 && !ThisItem.Out',
        OnSelect='=Set(gSel, ThisItem); Set(gAdmDay, ThisItem.DateKey)'),
    lbl('lblAcMore', P + 6, Text='="+" & (ThisItem.N - 3) & "건 더보기"', X='=6', Y='=82', Width='=Parent.TemplateWidth - 12', Height='=14', Size='=10', Color='=cInk2',
        Wrap='=false', Visible='=ThisItem.N > 3 && !ThisItem.Out', OnSelect='=Select(Parent)'),
]
edit(A, block(A, 'galAdmCal'),
     gal('galAdmCal', P, _cell, Items=_items, X='=24', Y='=92', Width='=1318', Height='=576', TemplateSize='=96', WrapCount='=7',
         OnSelect='=Set(gAdmDay, ThisItem.Key); Set(gAdmDayOnly, true); If(ThisItem.Out, Set(gAdmMI, Year(ThisItem.D) * 12 + Month(ThisItem.D) - 1))'),
     why='큰 달력: 칸마다 시간 · 투어 · 업체 칩 3개 + 더보기 · 공휴일 · 막힘 · 대기 수')

# 3) 예약 요청 목록 카드
geo(A, 'shCardAdmList', 24, 703, 1318, 556)
geo(A, 'cardAdmList', 24, 700, 1318, 556)
geo(A, 'lblAdmH', 44, 716, 100, 28)
put_prop(A, 'lblAdmH', 'Text', '="예약 요청"', '목록 제목')
geo(A, 'lblAdmSite', 140, 722, 150, 18)
_sc = [('btnScMonth', 300, 64, '""', f'=Month({MI0}) & "월"', '=Set(gAdmScope, ""); Set(gAdmDayOnly, false)'),
       ('btnScUp', 366, 84, '"up"', '="오늘 이후"', '=Set(gAdmScope, "up"); Set(gAdmDayOnly, false)'),
       ('btnScAll', 452, 84, '"all"', '="전체 기간"',
        f'=ClearCollect(colAdmAll, Filter(FirstN(Sort(VisitRequests, VisitDate, SortOrder.Descending), 2000), {SITE})); Set(gAdmScope, "all"); Set(gAdmDayOnly, false)')]
_t = ''
for nm, x, w, key, txt, onsel in _sc:
    _t += seg_btn(nm, x, 715, w, txt, f'Coalesce(gAdmScope, "") = {key} && !gAdmDayOnly', onsel)
before(A, 'btnFltWait', _t, '목록 범위: 달력 달 · 오늘 이후 · 전체 기간')
geo(A, 'btnAdmDayOnly', 542, 715, 96, 30)
_x = 664
for nm, key, w, txt in (('btnFltWait', '대기', 84, '대기'), ('btnFltOk', '승인', 84, '확정'), ('btnFltNo', '닫힘', 104, '거절 · 취소'), ('btnFltAll', '전체', 84, '전체')):
    if nm == 'btnFltNo':
        clone(A, 'btnFltOk', nm, 'btnFltOk', {}, '상태: 거절 · 취소')
        _b = block(A, nm)
        edit(A, _b, _b.replace('"승인"', '"닫힘"'), why='거절 · 취소 단추 값')
    geo(A, nm, _x, 715, w, 30)
    put_prop(A, nm, 'Text', f'="{txt} " & CountRows(Filter({SCOPED}, {ST_F[key]}))', f'{nm} 건수')
    _x += w + 2
geo(A, 'txtAdmSearch', 1046, 714, 192, 32)
put_prop(A, 'txtAdmSearch', 'Size', '=12', '검색 글자')
put_prop(A, 'txtAdmSearch', 'HintText', '="업체 · 신청번호 · 신청자"', '검색 안내')
geo(A, 'btnAdmRefresh', 1244, 715, 82, 30)
geo(A, 'lblAdmRefAt', 44, 1232, 500, 16)
_cols = [('방문일', 44), ('시간', 154), ('투어', 250), ('업체', 364), ('신청자', 584), ('참석자 제출', 714), ('센터 승인', 884), ('상태', 1034), ('대기', 1124)]
_t = rect('recAdmTh', P, X='=24', Y='=754', Width='=1318', Height='=30', Fill='=cBg')
for i, (tx, x) in enumerate(_cols):
    _t += lbl(f'lblAdmTh{i}', P, Text=f'="{tx}"', X=f'={x}', Y='=760', Width='=110', Height='=18', Size='=11', Color='=cInk2', Wrap='=false')
before(A, 'galAdm', _t, '목록 머리 줄')
_n = 'If(gAttCntOk, CountRows(Filter(colAttCnt, No = ThisItem.Title)), Coalesce(ThisItem.AttendeeCount, 0))'
_row = [
    rect('recAdm', P + 6, X='=0', Y='=0', Width='=1318', Height='=40', Fill='=If(ThisItem.Title = gSel.Title, cSel, cSurface)', OnSelect='=Select(Parent)'),
    rect('recAdmBar', P + 6, X='=0', Y='=0', Width='=3', Height='=40', Fill='=If(ThisItem.Status = "대기", cPrimary, Color.Transparent)', OnSelect='=Select(Parent)'),
    rect('recAdmDiv', P + 6, X='=0', Y='=39', Width='=1318', Height='=1', Fill='=cLine'),
    lbl('lblAdmDate', P + 6, Text='=Text(ThisItem.VisitDate, "mm.dd") & " (" & ' + DOW.format(d='ThisItem.VisitDate') + ' & ")"', X='=20', Y='=10', Width='=104', Height='=20',
        Size='=12', FontWeight='=FontWeight.Semibold', Color='=If(ThisItem.VisitDate < Today(), cInk2, cInk)', Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblAdmTime', P + 6, Text='=ThisItem.ScheduleText', X='=130', Y='=10', Width='=92', Height='=20', Size='=12', Color='=cInk', Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblAdmTr', P + 6, Text='=Coalesce(LookUp(Tours, Id = ThisItem.Tour).Short, ThisItem.TourName)', X='=226', Y='=10', Width='=110', Height='=20', Size='=12',
        Color='=cInk', Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblAdmCo', P + 6, Text='=ThisItem.Company', X='=340', Y='=10', Width='=214', Height='=20', Size='=12', FontWeight='=FontWeight.Semibold', Color='=cInk',
        Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblAdmHost', P + 6, Text='=ThisItem.HostName', X='=560', Y='=10', Width='=124', Height='=20', Size='=12', Color='=cInk', Wrap='=false', OnSelect='=Select(Parent)'),
    rect('recAdmAttBg', P + 6, X='=690', Y='=17', Width='=80', Height='=6', Fill='=cLine', Visible='=Coalesce(ThisItem.ExpectedHeadcount, 0) > 0'),
    rect('recAdmAtt', P + 6, X='=690', Y='=17', Width=f'=Round(80 * Min(1, {_n} / Max(1, Coalesce(ThisItem.ExpectedHeadcount, 0))), 0)', Height='=6',
         Fill=f'=If({_n} >= Coalesce(ThisItem.ExpectedHeadcount, 0), cGreen, cBlue)', Visible='=Coalesce(ThisItem.ExpectedHeadcount, 0) > 0'),
    lbl('lblAdmSub', P + 6, Text=f'={_n} & " / " & Coalesce(ThisItem.ExpectedHeadcount, 0)', X='=778', Y='=10', Width='=80', Height='=20', Size='=12', Color='=cInk2',
        Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblAdmAppr', P + 6, Text=_appr, X='=860', Y='=10', Width='=164', Height='=20', Size='=11', Color='=cInk2', Wrap='=false', Tooltip=_appr, OnSelect='=Select(Parent)'),
    pill('tagAdm', P + 6, 'ThisItem.Status', X='=1010', Y='=9', Width='=64', Height='=22'),
    lbl('lblAdmAge', P + 6, Text=_age, X='=1100', Y='=10', Width='=110', Height='=20', Size='=11', Color=_agec, Wrap='=false',
        Visible='=ThisItem.Status = "대기" && !IsBlank(ThisItem.Created)', OnSelect='=Select(Parent)'),
]
_flt = ('=Sort(Filter(' + SCOPED + ', Switch(gAdminFilter, "전체", true, "승인", Status in ["승인", "완료"], "닫힘", Status in ["거절", "취소"], Status = gAdminFilter) && '
        '(IsBlank(txtAdmSearch.Text) || txtAdmSearch.Text in Company || txtAdmSearch.Text in Title || txtAdmSearch.Text in HostName)), VisitDate, '
        'If(gAdmScope = "all", SortOrder.Descending, SortOrder.Ascending))')
edit(A, block(A, 'galAdm'),
     gal('galAdm', P, _row, Items=_flt, X='=24', Y='=784', Width='=1318', Height='=440', TemplateSize='=40', WrapCount='=1', ShowScrollbar='=true',
         OnSelect='=Set(gSel, ThisItem); Set(gAdmDay, ThisItem.DateKey); Set(gAdmMI, Year(ThisItem.VisitDate) * 12 + Month(ThisItem.VisitDate) - 1)'),
     why='예약 요청 목록: 표 한 줄 (방문일 · 시간 · 투어 · 업체 · 신청자 · 참석자 제출 · 센터 승인 · 상태 · 대기)')

# 4) 오른쪽 서랍: 상세 · 승인 · 참석자 · 메모를 스크롤 영역 밖(화면 위)으로 옮김
_t = (rect('recDrawerSh', 6, X='=922', Y='=56', Width='=14', Height='=712', Fill='=RGBA(0, 0, 0, 0.04)', Visible=f'={SEL}')
      + rect('recDrawer', 6, X='=936', Y='=56', Width='=430', Height='=712', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1', Visible=f'={SEL}'))
before(A, 'scrimMail', _t, '서랍 바탕')
_mv = {'tagAdmDetail': (956, 72, 84, 24), 'lblAdmNo': (1048, 75, 240, 18), 'lblAdmCoBig': (956, 104, 280, 36), 'lblAdmDday': (1236, 108, 110, 30),
       'lblAdmTour': (956, 142, 390, 26), 'lblAdmSched': (956, 168, 390, 20), 'recAdmLine': (956, 198, 390, 1),
       'ar3K': (956, 208, 76, 24), 'ar3V': (1036, 208, 310, 24), 'lblAdmAttK': (956, 234, 76, 24), 'recAdmAttBg2': (1036, 243, 180, 6), 'recAdmAtt2': (1036, 243, None, 6),
       'lblAdmAttV': (1224, 234, 122, 24), 'ar5K': (956, 260, 76, 24), 'ar5V': (1036, 260, 310, 48), 'lblAdmSameK': (956, 310, 76, 24), 'lblAdmSameV': (1036, 310, 310, 24),
       'ar8K': (956, 336, 76, 24), 'ar8V': (1036, 336, 310, 24), 'arK9': (956, None, 76, 24), 'arV9': (1036, None, 310, 40),
       'btnApprove': (956, 412, 124, 40), 'btnComplete': (956, 412, 124, 40), 'btnReject': (1086, 412, 124, 40), 'btnCancelAdm': (1086, 412, 124, 40),
       'btnEdit': (1216, 412, 130, 40), 'btnClientEdit': (1216, 458, 130, 26), 'lblAdmMailHint': (956, 458, 252, 36),
       'lblAttAdmH': (956, 508, 390, 22), 'galAtt': (956, 532, 390, 134), 'lblMemo': (956, 676, 200, 20), 'txtMemo': (956, 698, 296, 58), 'btnMemoSave': (1258, 698, 88, 58)}
for c_, (x, y, w, h) in _mv.items():
    b = block(A, c_)
    edit(A, b, '', why=f'서랍으로 옮김: {c_}')
    before(A, 'scrimMail', '\n'.join(l[12:] if l.startswith(' ' * 12) else l for l in b.split('\n')), f'서랍: {c_}')
    geo(A, c_, x, y, w, h)
for c_ in ('arK9', 'arV9'):
    put_prop(A, c_, 'Y', '=334 + ' + _k9y[len('=308 + '):], f'{c_} 서랍 위치')
put_prop(A, 'recAdmAtt2', 'Width', get_prop(A, 'recAdmAtt2', 'Width').replace('200 *', '180 *'), '참석자 막대 폭')
put_prop(A, 'lblAdmMailHint', 'Size', '=11', '메일 안내 글자')
# 참석자 명단: 서랍 폭에 맞게 이름 · 직책 · 소속만 (메일 · 차량은 이름 위에 올리면 보임)
put_prop(A, 'galAtt', 'TemplateSize', '=33', '참석자 줄 높이')
for c_, x, w in (('recAttOver', 0, 390), ('lblAtta', 8, 110), ('lblAttb', 120, 64), ('lblAttc', 188, 150), ('lineAtt', 0, 390)):
    geo(A, c_, x, None, w)
for c_ in ('recAttOver', 'lblAtta', 'lblAttb', 'lblAttc'):
    geo(A, c_, h=33 if c_ == 'recAttOver' else 30)
geo(A, 'lblAtta', y=2)
geo(A, 'lblAttb', y=2)
geo(A, 'lblAttc', y=2)
geo(A, 'lineAtt', y=32)
geo(A, 'tagAttOver', 344, 6, 44, 20)
put_prop(A, 'lblAtta', 'Tooltip', '=ThisItem.Email & If(IsBlank(ThisItem.CarNo), "", " · 차량 " & ThisItem.CarNo)', '참석자 메일 · 차량은 이름 위에')
for c_ in ('lblAttd', 'lblAtte'):
    put_prop(A, c_, 'Visible', '=false', f'{c_} 서랍에선 숨김')
after(A, 'btnMemoSave',
      btn('btnDrawerClose', 6, '="✕"', fill='=Color.Transparent', X='=1316', Y='=68', Width='=34', Height='=30', Size='=14', Visible=f'={SEL}',
          OnSelect='=Set(gSel, Blank())', Tooltip='="닫기"'),
      '서랍 닫기')
geo(A, 'lblAdmMailHint', h=40)
put_prop(A, 'lblAdmMailHint', 'Wrap', '=true', '메일 안내 두 줄')
put_prop(A, 'lblAdmMailHint', 'VerticalAlign', '=VerticalAlign.Top', '메일 안내 위 맞춤')
geo(A, 'txtAdmSearch', 1036, 714, 180, 32)
geo(A, 'btnAdmRefresh', 1222, 715, 104, 30)
put_prop(A, 'lblAdmRefAt', 'Align', '=Align.Left', '갱신 시각 왼쪽')
log.append('R1 예약 화면 재설계: 큰 달력 + 기간별 요청 목록 + 오른쪽 서랍')

# =====================================================================================================
# R2. 방문 신청 = 단계 없는 한 장: 왼쪽 방문증(고른 내용 · 빠진 필수 · 신청하기) + 오른쪽 스크롤(투어 → 날짜 · 시간 → 담당자 · 기관 → 업종 · 목적)
#   - 단계 표시 · 아래 띠(요약 · 이전 · 다음) · 선택 요약 상자 삭제. 신청 · 저장 수식은 그대로(2단계 분기만 뺌)
# =====================================================================================================
B = 'scrBook'
WH = 'RGBA(255, 255, 255, 1)'
PINK = 'RGBA(255, 138, 128, 1)'
GREY = 'RGBA(154, 161, 170, 1)'
_m = get_prop(B, 'lblBookMissing', 'Text')
assert _m.startswith('=Concat(Filter(Table({n: "성함"')
put_prop(B, 'lblBookMissing', 'Text', _m.replace('Table({n: "성함"', 'Table({n: "날짜 · 시간", m: IsBlank(gSlot.Slot)}, {n: "성함"', 1), '필수: 날짜 · 시간 추가')
_o = get_prop(B, 'btnNext', 'OnSelect')
_o2 = re.sub(r'^=If\(\n( *)gStep = 1,\n *Set\(gStep, 2\),\n', r'=If(\n', _o)
assert _o2 != _o
put_prop(B, 'btnNext', 'OnSelect', _o2, '신청하기: 단계 분기 없앰')
put_prop(B, 'btnNext', 'Text', '=If(gSaving, "신청 중…", "신청하기")', '신청하기 글자')
put_prop(B, 'btnNext', 'DisplayMode', '=If(gSaving, DisplayMode.Disabled, DisplayMode.Edit)', '신청하기 누를 수 있음')
for c_ in ('lblBookTitle', 'stepNo1', 'stepTx1', 'lineStep1', 'stepNo2', 'stepTx2', 'ftBar', 'ftLine', 'ftSummary', 'btnPrev', 'recPick', 'lblPickCap', 'lblPickVal',
           'lblPickSub', 'shCardTour', 'cardTour'):
    delete(B, c_, f'방문 신청 한 장: {c_} 삭제')
# 단계 조건 지움 (보이기 조건만)
_t = mfiles[yname(B)].decode('utf-8')
_n0 = _t.count('gStep')


def _vis(m):
    v = m.group(2).replace('gStep = 2 && ', '').replace('gStep = 1 && ', '')
    v = re.sub(r'^=gStep = [12]$', '=true', v)
    return m.group(1) + v


_t = re.sub(r'^( *Visible: )(.*)$', _vis, _t, flags=re.M)
mfiles[yname(B)] = _t.encode('utf-8')
log.append(f'scrBook: 보이기 조건에서 단계 조건 지움 ({_n0 - _t.count("gStep")}곳)')

# 오른쪽 스크롤 영역으로 옮김
TOUR = {'lblTourH': (16, 18), 'lblTourHint': (110, 20), 'galTour': (8, 50)}
DT = {'shCardDate', 'cardDate', 'lblDateH', 'recMonthBox', 'lblMonth', 'btnMonthPrev', 'btnMonthNext', 'tagLegOk', 'lblLegOk', 'tagLegFull', 'lblLegFull', 'lblLegOff',
      'lblAvail', 'lblRule', 'lblRuleMtv', 'galCal', 'shCardTime', 'cardTime', 'lblTimeH', 'lblTimeDate', 'galSlot'} | {f'lblWd{i}' for i in range(7)}


def _shift(v, d):
    if re.fullmatch(r'=-?\d+', v):
        return f'={int(v[1:]) + d}'
    m = re.fullmatch(r'=If\(gCategory = "external", (\d+), (\d+)\)', v)
    assert m, v
    return f'=If(gCategory = "external", {int(m.group(1)) + d}, {int(m.group(2)) + d})'


_t = mfiles[yname(B)].decode('utf-8')
_s = _t.index('      - lblTourH:\n')
_e = _t.index('      - lblErr:\n')
_names = re.findall(r'^      - (\w+):$', _t[_s:_e], re.M)
for c_ in _names:
    x_, y_ = get_prop(B, c_, 'X'), get_prop(B, c_, 'Y')
    if c_ in TOUR:
        nx, ny = f'={TOUR[c_][0]}', f'={TOUR[c_][1]}'
    elif c_ in DT:
        nx, ny = _shift(x_, -440), _shift(y_, 36)
    elif int(re.search(r'\d+', x_).group()) >= 690:
        nx, ny = _shift(x_, -690), _shift(y_, 1204)
    else:
        nx, ny = _shift(x_, -24), _shift(y_, 620)
    put_prop(B, c_, 'X', nx, f'{c_} 한 장 위치 X')
    put_prop(B, c_, 'Y', ny, f'{c_} 한 장 위치 Y')
geo(B, 'recWarn', 396, 12, 606, 36)
geo(B, 'lblWarn', 404, 12, 592, 36)
put_prop(B, 'lblWarn', 'Size', '=10', '주의 문구 크기')
put_prop(B, 'lblWarn', 'Wrap', '=true', '주의 문구 두 줄')
geo(B, 'lblHostHint', x=276)
_t = mfiles[yname(B)].decode('utf-8')
_s = _t.index('      - lblTourH:\n')
_e = _t.index('      - lblErr:\n')
_body = block(B, 'recWarn') + block(B, 'lblWarn') + _t[_s:_e]
edit(B, _t[_s:_e], '', why='본문 꺼냄')
delete(B, 'recWarn')
delete(B, 'lblWarn')
_body_in = ''.join(('            ' + l if l.strip() else l) for l in _body.splitlines(True))
_wrapB = ('      - conBookBody:\n          Control: GroupContainer@1.3.0\n          Variant: AutoLayout\n          Properties:\n'
          '            BorderThickness: =0\n            DropShadow: =DropShadow.None\n            Fill: =Color.Transparent\n            Height: =712\n'
          '            LayoutAlignItems: =LayoutAlignItems.Start\n            LayoutDirection: =LayoutDirection.Vertical\n'
          '            LayoutOverflowY: =LayoutOverflow.Scroll\n            Width: =1026\n            X: =340\n            Y: =56\n          Children:\n'
          '            - conBookPage:\n                Control: GroupContainer@1.3.0\n                Variant: ManualLayout\n                Properties:\n'
          '                  BorderThickness: =0\n                  DropShadow: =DropShadow.None\n                  Fill: =Color.Transparent\n                  FillPortions: =0\n'
          '                  Height: =1916\n                  LayoutMinHeight: =0\n                  LayoutMinWidth: =0\n                  Width: =1010\n'
          '                Children:\n')
before(B, 'lblErr', _wrapB + _body_in, '오른쪽 본문 스크롤 영역 (투어 → 날짜 · 시간 → 담당자 · 기관 → 업종 · 목적)')
# 투어: 가로 4칸
geo(B, 'galTour', w=1002, h=92)
put_prop(B, 'galTour', 'WrapCount', '=4', '투어 가로 4칸')
put_prop(B, 'galTour', 'TemplateSize', '=92', '투어 칸 높이')
geo(B, 'recTour', w='=Parent.TemplateWidth - 12', h=80)
geo(B, 'recTourBar', h=80)
geo(B, 'lblTourName', w='=Parent.TemplateWidth - 110')
geo(B, 'lblTourDesc', w='=Parent.TemplateWidth - 36')
geo(B, 'tagMulti', x='=Parent.TemplateWidth - 96')
# 시간 카드 넓힘 · 담당자 · 업무 카드는 오른쪽 끝까지
for c_ in ('shCardTime', 'cardTime'):
    geo(B, c_, w=466)
geo(B, 'lblTimeDate', w=426)
geo(B, 'galSlot', w=442)
geo(B, 'recSlot', w=442)
geo(B, 'lblSlotDetail', w=410)
geo(B, 'tagSlot', x=354)
for c_ in ('shCardHost', 'cardHost', 'shCardBiz', 'cardBiz'):
    geo(B, c_, w=1002)
for c_, t_ in (('lblHostH', '="④ 담당자 · 방문 기관"'), ('lblBizH', '="⑤ 업종 · 방문 목적 · 언어"'), ('lblTourH', '="① 투어"'), ('lblDateH', '="② 날짜"'), ('lblTimeH', '="③ 시간"')):
    put_prop(B, c_, 'Text', t_, f'{c_} 번호 제목')
    put_prop(B, c_, 'Width', '=240', f'{c_} 폭')

# 왼쪽 방문증
_rows = [('기관', 'If(gCategory = "external", If(Len(Trim(txtCompany.Text)) = 0, "입력 전", Trim(txtCompany.Text)), "내부 방문")',
          'gCategory = "external" && Len(Trim(txtCompany.Text)) = 0'),
         ('예상 인원', 'If(IsNumeric(txtHeadcount.Text), txtHeadcount.Text & "명", "입력 전")', '!IsNumeric(txtHeadcount.Text)'),
         ('목적', 'If(IsBlank(gPurpose), "선택 전", gPurpose)', 'IsBlank(gPurpose)'),
         ('언어', 'LookUp(Languages, Id = gLang).Name & If(chkInterp.Value, " · 통역", "")', 'false'),
         ('담당자', 'If(Len(Trim(txtHostName.Text)) = 0, "입력 전", Trim(txtHostName.Text) & " " & Trim(txtHostTitle.Text))', 'Len(Trim(txtHostName.Text)) = 0')]
_t = (rect('recPass', 6, X='=24', Y='=72', Width='=300', Height='=680', Fill='=cHeader')
      + lbl('lblPassCap', 6, Text='="VISIT PASS"', X='=46', Y='=92', Width='=200', Height='=16', Size='=9', Color=f'={PINK}', FontWeight='=FontWeight.Bold', Wrap='=false')
      + lbl('lblPassTour', 6, Text='=Coalesce(gTour.Name, "투어 선택 전")', X='=46', Y='=110', Width='=256', Height='=30', Size='=17', Color=f'={WH}', FontWeight='=FontWeight.Bold',
            Wrap='=false')
      + lbl('lblPassTourSub', 6, Text='=gTour.Hours', X='=46', Y='=140', Width='=256', Height='=18', Size='=10', Color=f'={GREY}', Wrap='=false')
      + lbl('lblPassDate', 6, Text='=If(IsBlank(gDate), "날짜 선택 전", Text(gDate, "mm.dd") & " " & ' + DOW.format(d='gDate') + ')', X='=46', Y='=172', Width='=256', Height='=40',
            Size='=24', Color=f'=If(IsBlank(gDate), {PINK}, {WH})', FontWeight='=FontWeight.Bold', Wrap='=false')
      + lbl('lblPassTime', 6, Text='=If(IsBlank(gSlot.Slot), "시간 선택 전", gSlot.Show)', X='=46', Y='=212', Width='=256', Height='=24', Size='=13',
            Color=f'=If(IsBlank(gSlot.Slot), {PINK}, {WH})', FontWeight='=FontWeight.Semibold', Wrap='=false'))
for i, (k_, v_, miss) in enumerate(_rows):
    y_ = 252 + i * 34
    _t += (lbl(f'lblPassK{i}', 6, Text=f'="{k_}"', X='=46', Y=f'={y_}', Width='=80', Height='=24', Size='=10', Color=f'={GREY}', Wrap='=false')
           + lbl(f'lblPassV{i}', 6, Text='=' + v_, X='=126', Y=f'={y_}', Width='=176', Height='=24', Size='=11', Align='=Align.Right', Wrap='=false',
                 Color=f'=If({miss}, {PINK}, {WH})', FontWeight='=FontWeight.Semibold')
           + rect(f'recPassL{i}', 6, X='=46', Y=f'={y_ + 29}', Width='=256', Height='=1', Fill='=RGBA(58, 65, 75, 1)'))
_t += (rect('recPassMiss', 6, X='=38', Y='=436', Width='=272', Height='=96', Fill='=RGBA(44, 51, 61, 1)')
       + lbl('lblPassMissH', 6, Text='=If(IsBlank(lblBookMissing.Text), "필수 항목을 모두 채웠습니다", "필수 " & CountRows(Split(lblBookMissing.Text, " · ")) & "개 남음")',
             X='=50', Y='=446', Width='=250', Height='=20', Size='=11', Color=f'=If(IsBlank(lblBookMissing.Text), RGBA(140, 233, 154, 1), {PINK})',
             FontWeight='=FontWeight.Bold', Wrap='=false')
       + lbl('lblPassMiss', 6, Text='=If(IsBlank(lblBookMissing.Text), "아래 [신청하기]를 누르면 접수됩니다.", lblBookMissing.Text)', X='=50', Y='=468', Width='=250', Height='=56',
             Size='=10', Color='=RGBA(201, 205, 211, 1)', VerticalAlign='=VerticalAlign.Top'))
before(B, 'lblBookMissing', _t, '왼쪽 방문증: 투어 · 날짜 · 시간 · 기관 · 인원 · 목적 · 언어 · 담당자 · 빠진 필수')
geo(B, 'btnNext', 46, 684, 256, 48)
put_prop(B, 'btnNext', 'Size', '=15', '신청하기 크게')
geo(B, 'lblErr', 46, 544, 256, 60)
put_prop(B, 'lblErr', 'Color', f'={PINK}', '저장 실패 글자색 (어두운 바탕)')
put_prop(B, 'lblErr', 'Wrap', '=true', '저장 실패 두 줄')
put_prop(B, 'lblErr', 'Size', '=11', '저장 실패 크기')
log.append('R2 방문 신청 한 장 + 왼쪽 방문증')

# =====================================================================================================
# R3. 신청 완료 = 왼쪽 방문증('접수됨' 도장) + 오른쪽 '다음 할 일' 두 카드(① 참석자 정보 입력 ② 센터 승인)
# =====================================================================================================
D = 'scrDone'
for c_ in ('shCardDone', 'cardDone', 'tagOk', 'lineDone', 'numD1', 'lblD1', 'numD2', 'lblD2', 'numD3', 'lblD3', 'imgDoneCheck', 'lblDoneInfo'):
    delete(D, c_, f'신청 완료 재설계: {c_} 삭제')
_rows = [('방문 기관', 'If(gCategory = "external", Trim(txtCompany.Text), "내부 방문")'), ('예상 인원', 'txtHeadcount.Text & "명"'), ('신청번호', 'gNo')]
_t = (rect('recDp', 6, X='=180', Y='=110', Width='=340', Height='=560', Fill='=cHeader')
      + lbl('lblDpCap', 6, Text='="VISIT PASS"', X='=202', Y='=132', Width='=200', Height='=16', Size='=9', Color=f'={PINK}', FontWeight='=FontWeight.Bold', Wrap='=false')
      + lbl('lblDpTour', 6, Text='=gTour.Name', X='=202', Y='=152', Width='=296', Height='=32', Size='=18', Color=f'={WH}', FontWeight='=FontWeight.Bold', Wrap='=false')
      + lbl('lblDpDate', 6, Text='=Text(gDate, "mm.dd") & " " & ' + DOW.format(d='gDate'), X='=202', Y='=200', Width='=296', Height='=42', Size='=24', Color=f'={WH}',
            FontWeight='=FontWeight.Bold', Wrap='=false')
      + lbl('lblDpTime', 6, Text='=gSlot.Show', X='=202', Y='=242', Width='=296', Height='=24', Size='=13', Color=f'={WH}', FontWeight='=FontWeight.Semibold', Wrap='=false'))
for i, (k_, v_) in enumerate(_rows):
    y_ = 290 + i * 36
    _t += (lbl(f'lblDpK{i}', 6, Text=f'="{k_}"', X='=202', Y=f'={y_}', Width='=90', Height='=26', Size='=10', Color=f'={GREY}', Wrap='=false')
           + lbl(f'lblDpV{i}', 6, Text='=' + v_, X='=292', Y=f'={y_}', Width='=206', Height='=26', Size='=11', Align='=Align.Right', Color=f'={WH}', Wrap='=false')
           + rect(f'recDpL{i}', 6, X='=202', Y=f'={y_ + 31}', Width='=296', Height='=1', Fill='=RGBA(58, 65, 75, 1)'))
_t += lbl('lblDpStamp', 6, Text='="접수됨"', X='=362', Y='=588', Width='=132', Height='=46', Size='=18', Align='=Align.Center', Color=f'={PINK}', BorderColor=f'={PINK}',
          BorderThickness='=3', FontWeight='=FontWeight.Bold', Wrap='=false')
_t += (lbl('lblDoneSub', 6, Text='="확정되면 메일로 알려 드립니다. 아래 두 가지만 챙겨 주세요."', X='=560', Y='=158', Width='=626', Height='=22', Size='=12', Color='=cInk2', Wrap='=false')
       + rect('recDc1', 6, X='=560', Y='=198', Width='=626', Height='=170', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1')
       + rect('recDc1Bar', 6, X='=560', Y='=198', Width='=4', Height='=170', Fill='=If(Coalesce(gDoneMailN, 0) > 0, cPrimary, cPrimary)')
       + lbl('lblDc1H', 6, Text='="① 참석자 정보 입력"', X='=584', Y='=214', Width='=400', Height='=24', Size='=14', Color='=cInk', FontWeight='=FontWeight.Bold', Wrap='=false')
       + rect('recDc2', 6, X='=560', Y='=384', Width='=626', Height='=100', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1')
       + lbl('lblDc2H', 6, Text='="② 센터 승인 기다리기"', X='=584', Y='=400', Width='=400', Height='=24', Size='=14', Color='=cInk', FontWeight='=FontWeight.Bold', Wrap='=false')
       + lbl('lblDc2', 6, Text='="센터 관리자가 확인하면 메일로 알려 드립니다. 진행 상황은 [내 신청]에서 볼 수 있습니다."', X='=584', Y='=428', Width='=580', Height='=40', Size='=12',
             Color='=cInk2', VerticalAlign='=VerticalAlign.Top'))
before(D, 'lblDoneTitle', _t, '신청 완료: 방문증 · 다음 할 일 카드')
geo(D, 'lblDoneTitle', 560, 108, 626, 46)
put_prop(D, 'lblDoneTitle', 'Align', '=Align.Left', '완료 제목 왼쪽')
put_prop(D, 'lblDoneTitle', 'Size', '=24', '완료 제목 크기')
geo(D, 'lblDoneNo', 1000, 120, 186, 20)
put_prop(D, 'lblDoneNo', 'Visible', '=false', '신청번호는 방문증에')
geo(D, 'lblDoneLinkCap', 584, 244, 580, 22)
put_prop(D, 'lblDoneLinkCap', 'Size', '=12', '참석자 안내 크기')
put_prop(D, 'lblDoneHint', 'Y', '=268', '참석자 안내 위치')
geo(D, 'lblDoneHint', 584, None, 580, 44)
geo(D, 'btnCopy', 584, 318, 246, 34)
geo(D, 'btnGoMy', 560, 508, 160, 44)
geo(D, 'btnNew', 728, 508, 120, 44)
log.append('R3 신청 완료: 방문증 + 다음 할 일')

# =====================================================================================================
# R4. 내 신청 = 위 큰 카드(고른 신청: 날짜 · D-day · 진행 단계 · 참석자 링크 · 신청 정보) + 오른쪽 참석자 입력 카드 + 아래 신청 목록(3열)
# =====================================================================================================
M = 'scrMy'
SM = 'galMy.Selected'
OPEN_ = f'!({SM}.Status in ["취소", "거절"])'
for c_ in ('shCardMyDetail', 'cardMyDetail'):
    geo(M, c_, 24, 75 if c_.startswith('sh') else 72, 880, 416)
for c_ in ('shCardMyList', 'cardMyList'):
    geo(M, c_, 24, 507 if c_.startswith('sh') else 504, 1318, 248)
_t = (rect('shCardMyAtt', 6, X='=920', Y='=75', Width='=422', Height='=416', Fill='=cLine')
      + rect('cardMyAtt', 6, X='=920', Y='=72', Width='=422', Height='=416', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1')
      + lbl('lblMyAttCardH', 6, Text='="참석자 입력"', X='=944', Y='=92', Width='=300', Height='=24', Size='=14', Color='=cInk', FontWeight='=FontWeight.Bold', Wrap='=false',
            Visible=f'={OPEN_}')
      + lbl('lblMyDdayBig', 6, Text='=With({d: DateDiff(Today(), ' + SM + '.VisitDate, TimeUnit.Days)}, If(d = 0, "오늘", "D-" & d))', X='=716', Y='=122', Width='=164',
            Height='=52', Size='=30', Align='=Align.Right', Color='=cPrimary', FontWeight='=FontWeight.Bold', Wrap='=false',
            Visible=f'={SM}.Status in ["대기", "승인"] && {SM}.VisitDate >= Today()')
      + lbl('lblMyLinkCap', 6, Text='="참석자 입력 링크"', X='=68', Y='=312', Width='=128', Height='=22', Size='=12', Color='=cInk', FontWeight='=FontWeight.Semibold',
            Wrap='=false', Visible=f'={OPEN_}'))
before(M, 'tagMyDetail', _t, '내 신청: 참석자 카드 · 큰 D-day · 링크 제목')
geo(M, 'tagMyDetail', 52, 92, 100, 26)
geo(M, 'lblMyNo', 520, 96, 356, 20)
put_prop(M, 'lblMyNo', 'Align', '=Align.Right', '신청번호 오른쪽')
geo(M, 'lblMyCoBig', 52, 124, 640, 50)
put_prop(M, 'lblMyCoBig', 'Size', '=28', '큰 날짜')
geo(M, 'lblMyTour', 52, 176, 640, 24)
geo(M, 'lineMy1', 52, 210, 824, 1)
for c_ in ('numMy1', 'numMy2', 'numMy3', 'numMy4', 'lblMyStep1', 'lblMyStep2', 'lblMyStep3', 'lblMyStep4', 'lineMyStep1', 'lineMyStep2', 'lineMyStep3'):
    geo(M, c_, x=get_int(M, c_, 'X') - 536, y=get_int(M, c_, 'Y') - 10)
geo(M, 'recMyAct', 52, 296, 824, 60)
put_prop(M, 'recMyAct', 'Fill', '=cBg', '링크 줄 바탕')
put_prop(M, 'recMyActBar', 'Visible', '=false', '링크 줄 띠 숨김')
geo(M, 'txtMyLink', 200, 308, 300, 36)
geo(M, 'btnMyLinkCopy', 510, 306, 112, 40)
geo(M, 'btnMyCopy', 630, 306, 112, 40)
geo(M, 'recMyReason', 52, 214, 824, 140)
geo(M, 'recMyReasonBar', 52, 214, 4, 140)
geo(M, 'myr6K', 76, 228, 300, 20)
geo(M, 'myr6V', 76, 252, 780, 46)
geo(M, 'btnMyRetry', 76, 306, 200, 36)
put_prop(M, 'lineMy2', 'Visible', '=false', '정보 구분선 숨김')
put_prop(M, 'lblMyInfoH', 'Visible', '=false', '신청 정보 제목 숨김')
for c_, y_, h_ in (('myr1K', 370, 26), ('myr1V', 370, 26), ('myr2K', 398, 26), ('myr2V', 398, 44), ('myr5K', 444, 26), ('myr5V', 444, 36)):
    geo(M, c_, 52 if c_.endswith('K') else 152, y_, 100 if c_.endswith('K') else 724, h_)
    put_prop(M, c_, 'Size', '=12', f'{c_} 크기')
# 오른쪽 참석자 카드
geo(M, 'lblAttCount', 944, 150, 374, 60)
put_prop(M, 'lblAttCount', 'Align', '=Align.Center', '참석자 수 가운데')
put_prop(M, 'lblAttCount', 'Size', '=28', '참석자 수 크게')
geo(M, 'recBarBg', 964, 226, 334, 8)
geo(M, 'recBarFill', 964, 226, None, 8)
put_prop(M, 'recBarFill', 'Width', get_prop(M, 'recBarFill', 'Width').replace('678', '334'), '참석자 막대 폭')
geo(M, 'lblAttH', 944, 248, 374, 24)
put_prop(M, 'lblAttH', 'Align', '=Align.Center', '참석자 안내 가운데')
put_prop(M, 'lblAttH', 'Text', f'=If(Coalesce({SM}.AttendeeCount, 0) >= Coalesce({SM}.ExpectedHeadcount, 0), "참석자 입력이 모두 끝났습니다", '
         f'(Coalesce({SM}.ExpectedHeadcount, 0) - Coalesce({SM}.AttendeeCount, 0)) & "명이 아직 입력하지 않았습니다. 방문 전까지 챙겨 주세요.")', '참석자 안내 문구')
put_prop(M, 'lblAttH', 'Wrap', '=true', '참석자 안내 두 줄')
geo(M, 'lblAttH', h=48)
put_prop(M, 'lblAttH', 'Size', '=12', '참석자 안내 크기')
geo(M, 'btnMyCancel', 1196, 436, 130, 36)
# 아래 목록: 3열 카드
geo(M, 'lblMyH', 44, 520, 120, 26)
geo(M, 'btnMyTabOpen', 170, 516, 100, 30)
geo(M, 'btnMyTabPast', 272, 516, 120, 30)
geo(M, 'recMyTabBase', 170, 548, 222, 1)
put_prop(M, 'recMyTabLine', 'X', '=If(gMyTab = "past", 272, 170)', '탭 밑줄 위치')
put_prop(M, 'recMyTabLine', 'Y', '=546', '탭 밑줄 Y')
geo(M, 'btnMyNew', 1182, 516, 140, 32)
btn_style(M, 'btnMyNew', '=cPrimary', '=cWhite')
geo(M, 'lblMyEmpty', 44, 600, 1278, 40)
geo(M, 'galMy', 44, 556, 1290, 192)
put_prop(M, 'galMy', 'WrapCount', '=3', '목록 3열')
geo(M, 'recMy', w='=Parent.TemplateWidth - 12', h=88)
put_prop(M, 'recMy', 'BorderColor', '=If(ThisItem.Title = galMy.Selected.Title, cBrand, cLine)', '목록 카드 테두리')
put_prop(M, 'recMy', 'BorderThickness', '=1', '목록 카드 테두리 두께')
geo(M, 'recMySel', h=88)
put_prop(M, 'recMyDiv', 'Visible', '=false', '목록 구분선 숨김')
geo(M, 'lblMyDday', x='=Parent.TemplateWidth - 96')
for c_ in ('recMyAttBg', 'recMyAtt'):
    geo(M, c_, x='=Parent.TemplateWidth - 172', y=66)
geo(M, 'lblMyWhen', w='=Parent.TemplateWidth - 120')
geo(M, 'lblMyCo', w='=Parent.TemplateWidth - 200')
geo(M, 'lblMySub', y=62)
log.append('R4 내 신청: 위 큰 카드 + 참석자 카드 + 아래 3열 목록')
_sent = 'Coalesce(gDoneMailN, 0) > 0'
for c_, a_, b_ in (('recDc1', 'Height', (128, 170)), ('recDc1Bar', 'Height', (128, 170)), ('recDc2', 'Y', (342, 384)), ('lblDc2H', 'Y', (358, 400)), ('lblDc2', 'Y', (386, 428)),
                   ('btnGoMy', 'Y', (466, 508)), ('btnNew', 'Y', (466, 508))):
    put_prop(D, c_, a_, f'=If({_sent}, {b_[0]}, {b_[1]})', f'{c_} 메일 보낸 경우 카드 줄임')

# =====================================================================================================
# R5. 방명록 = 위 요약 띠(평균 · 별점 분포 · 안내 · 남기기) + 아래 소감 카드 3열 벽
# =====================================================================================================
G = 'scrGuest'
_b = block(G, 'cardGbSummary')
delete(G, 'cardGbSummary')
before(G, 'lblGbEyebrow', _b, '요약 띠 바탕을 맨 뒤로')
geo(G, 'cardGbSummary', 24, 72, 1318, 132)
for c_ in ('lblGbEyebrow', 'lblGbPseudo', 'rctGbSumLine', 'lblGbHow'):
    put_prop(G, c_, 'Visible', '=false', f'{c_} 요약 띠에선 숨김')
geo(G, 'lblGbAvgTitle', 50, 88, 300, 20)
geo(G, 'lblGbAvg', 50, 108, 110, 52)
geo(G, 'galGbAvgStars', 164, 126, 110, 24)
geo(G, 'lblGbAvgCount', 50, 166, 330, 20)
put_prop(G, 'lblGbAvgCount', 'Size', '=10', '평균 아래 글자')
geo(G, 'galGbDist', 400, 92, 262, 82)
geo(G, 'lblGbTitle', 700, 86, 400, 32)
put_prop(G, 'lblGbTitle', 'Size', '=18', '방명록 제목 크기')
geo(G, 'lblGbDesc', 700, 118, 400, 42)
put_prop(G, 'lblGbDesc', 'Size', '=11', '방명록 설명 크기')
put_prop(G, 'lblGbDesc', 'Wrap', '=true', '방명록 설명 두 줄')
geo(G, 'lblGbHowTitle', 700, 162, 400, 18)
put_prop(G, 'lblGbHowTitle', 'Size', '=10', '안내 크기')
geo(G, 'btnGbWritePill', 1128, 110, 190, 48)
geo(G, 'lblGbLaneTitle', 24, 222, 300, 24)
_b = block(G, 'galGbLane')
edit(G, _b, _b.replace('Variant: Horizontal', 'Variant: Vertical', 1), why='소감 목록 세로(벽)')
geo(G, 'galGbLane', 24, 254, 1318, 450)
for k_, v_ in (('WrapCount', '=3'), ('TemplateSize', '=150'), ('ShowNavigation', '=false'), ('ShowScrollbar', '=true')):
    put_prop(G, 'galGbLane', k_, v_, f'소감 벽 {k_}')
geo(G, 'recGbParcel', w='=Parent.TemplateWidth - 14', h=136)
geo(G, 'galGbParcelStars', x='=Parent.TemplateWidth - 130')
geo(G, 'lblGbParcelRating', x='=Parent.TemplateWidth - 62')
geo(G, 'rctGbParcelDash', w='=Parent.TemplateWidth - 46')
geo(G, 'lblGbMessage', y=44, w='=Parent.TemplateWidth - 46', h=52)
geo(G, 'lblGbWho', y=102, w='=Parent.TemplateWidth - 150', h=26)
geo(G, 'tagGbFresh', x='=Parent.TemplateWidth - 124', y=106)
geo(G, 'lblGbEmpty', y=300)
log.append('R5 방명록: 요약 띠 + 소감 3열 벽')

# =====================================================================================================
# R6. 승인 · 거절 · 취소 창: 제목에 업체 · 날짜, 자주 쓰는 문구 단추(누르면 사유 칸에 문장이 들어감)
# =====================================================================================================
_t = mfiles[yname(A)].decode('utf-8')
_n = _t.count('Set(gMailMode, "')
edit(A, 'Set(gMailMode, "', 'Set(gMailPick, ""); Set(gMailMode, "', count=_n, why='메일 창 열고 닫을 때 고른 문구 비움')
put_prop(A, 'lblMailTitle', 'Text', '=gMailMode & " 메일 보내기 · " & gSel.Company & " " & Month(gSel.VisitDate) & "/" & Day(gSel.VisitDate) & " " & Left(gSel.Slot, 5)',
         '메일 창 제목: 업체 · 날짜')
put_prop(A, 'lblMailTitle', 'Width', '=820', '메일 창 제목 폭')
_d = get_prop(A, 'txtMailMsg', 'Default')
put_prop(A, 'txtMailMsg', 'Default', '=If(!IsBlank(gMailPick), gMailPick, ' + _d[1:] + ')', '고른 문구를 사유 칸에')
geo(A, 'txtMailMsg', h=170)
PICKS = ('=Switch(gMailMode, "거절", Table({k: "설비 점검", t: "요청하신 날짜에 설비 점검이 잡혀 있어 투어가 어렵습니다. 다른 날짜로 다시 신청해 주세요."}, '
         '{k: "같은 시간 다른 투어", t: "같은 시간에 다른 투어가 먼저 잡혀 있습니다. 다른 시간으로 다시 신청해 주세요."}, '
         '{k: "인원 초과", t: "요청하신 인원이 한 번에 안내할 수 있는 인원을 넘습니다. 인원을 나누어 다시 신청해 주세요."}, '
         '{k: "내부 행사", t: "요청하신 날짜에 센터 내부 행사가 있어 투어가 어렵습니다. 다른 날짜로 다시 신청해 주세요."}), '
         '"취소", Table({k: "설비 점검", t: "센터 설비 점검 일정이 잡혀 부득이 방문을 취소합니다. 다른 날짜로 다시 신청해 주세요."}, '
         '{k: "내부 행사", t: "센터 내부 행사로 부득이 방문을 취소합니다. 다른 날짜로 다시 신청해 주세요."}, '
         '{k: "요청에 따라", t: "신청자 요청에 따라 방문을 취소합니다."}), '
         'Table({k: "게이트 안내", t: "방문 당일 1번 게이트에서 담당자를 찾아 주세요."}, {k: "주차 안내", t: "주차는 방문자 주차장을 이용해 주세요."}, '
         '{k: "신분증 지참", t: "출입 등록을 위해 신분증을 지참해 주세요."}))  // [PA 전용] 자주 쓰는 문구 단추 · 웹에는 없음')
before(A, 'lblMailWarn',
       lbl('lblMailPickCap', 6, Text='="자주 쓰는 문구 · 누르면 위 칸에 들어갑니다"', X='=247', Y='=419', Width='=330', Height='=18', Size='=11', Color='=cInk2', Wrap='=false',
           Visible='=gMailMode <> ""')
       + gal('galMailPick', 6, [btn('btnMailPick', 12, '=ThisItem.k', border='=cLine', X='=0', Y='=0', Width='=Parent.TemplateWidth - 6', Height='=28', Size='=11',
                                    FontWeight='=FontWeight.Normal', OnSelect='=Set(gMailPick, ThisItem.t); Reset(txtMailMsg)')],
             Items=PICKS, X='=247', Y='=439', Width='=330', Height='=66', TemplateSize='=33', WrapCount='=2', Visible='=gMailMode <> ""'),
       '메일 창: 자주 쓰는 문구')
geo(A, 'lblMailWarn', y=511, h=44)
log.append('R6 메일 창: 제목에 업체 · 날짜, 자주 쓰는 문구')

# =====================================================================================================
# R7. 일정 막기 창: 고른 기간 요약 상자 · 이 기간에 이미 막힌 일정(하나씩 · 모두 해제) · [n일 막기]
# =====================================================================================================
OPN = ('CountRows(Filter(ForAll(Sequence(Max(0, DateDiff(gBlockDate, Coalesce(gBlockEnd, gBlockDate), TimeUnit.Days)) + 1, 0) As i, {D: DateAdd(gBlockDate, i.Value, TimeUnit.Days)}), '
       'D >= Today() && Weekday(D, StartOfWeek.Monday) in [1, 3, 5] && !(Text(D, "yyyy-mm-dd") in HolidayKeys.Value)))')
EXIST = 'Filter(TourBusy, Kind = "막힘" && DateValue(DateKey) >= gBlockDate && DateValue(DateKey) <= Coalesce(gBlockEnd, gBlockDate))'
geo(A, 'cardBlock', 283, 84, 800, 600)
for c_ in ('lblBlkH', 'lblBlkHint', 'lblBlkMonth', 'btnBlkPrev', 'btnBlkNext', 'galBlkCal', 'lblBlkRule', 'lblBlkTarget', 'btnBlkMain', 'btnBlkLab', 'btnBlkBoth', 'btnBlkMtv',
           'lblBlkTime', 'btnBlkAll', 'btnBlkAm', 'btnBlkPm', 'lblBlkReason', 'txtBlkReason', 'lblBlkErr', 'btnBlkClose', 'btnBlkSave') + tuple(f'lblBlkWd{i}' for i in range(7)):
    geo(A, c_, y=get_int(A, c_, 'Y') - 30 + (72 if get_int(A, c_, 'X') >= 655 and c_ not in ('btnBlkClose', 'btnBlkSave') else 0) + (120 if c_ in ('btnBlkClose', 'btnBlkSave') else 0))
geo(A, 'lblBlkRule', y=470)
geo(A, 'lblBlkPicked', 667, 174, 380, 52)
put_prop(A, 'lblBlkPicked', 'Wrap', '=true', '기간 요약 두 줄')
put_prop(A, 'lblBlkPicked', 'Size', '=13', '기간 요약 크기')
put_prop(A, 'lblBlkPicked', 'VerticalAlign', '=VerticalAlign.Middle', '기간 요약 가운데')
before(A, 'lblBlkPicked', rect('recBlkSum', 6, X='=655', Y='=168', Width='=396', Height='=64', Fill='=cBg', Visible='=gShowBlock')
       + rect('recBlkSumBar', 6, X='=655', Y='=168', Width='=4', Height='=64', Fill='=cPrimary', Visible='=gShowBlock'), '막기 창: 기간 요약 상자')
_row = [lbl('lblBlkExT', 12, Text='=Text(DateValue(ThisItem.DateKey), "mm/dd") & " (" & ' + DOW.format(d='DateValue(ThisItem.DateKey)') + ' & ") " & Coalesce(ThisItem.Reason, "사유 없음")',
            X='=0', Y='=0', Width='=Parent.TemplateWidth - 60', Height='=22', Size='=11', Color='=cInk', Wrap='=false'),
        btn('btnBlkExDel', 12, '="해제"', fill='=Color.Transparent', color='=cInk2', X='=Parent.TemplateWidth - 56', Y='=0', Width='=52', Height='=22', Size='=11',
            FontWeight='=FontWeight.Normal', OnSelect='=Remove(TourBusy, ThisItem); ClearCollect(colBusy, Filter(TourBusy, MonthKey = Text(gMonth, "yyyy-mm")))')]
after(A, 'lblBlkErr',
      lbl('lblBlkExH', 6, Text=f'="이 기간에 이미 막힌 일정 " & CountRows({EXIST}) & "건"', X='=655', Y='=496', Width='=396', Height='=20', Size='=12', Color='=cInk',
          FontWeight='=FontWeight.Semibold', Wrap='=false', Visible='=gShowBlock')
      + gal('galBlkExist', 6, _row, Items=f'={EXIST}', X='=655', Y='=518', Width='=396', Height='=66', TemplateSize='=22', WrapCount='=1', ShowScrollbar='=true',
            Visible='=gShowBlock')
      + btn('btnBlkClearAll', 6, '="이 기간 막힘 모두 해제"', fill='=Color.Transparent', color='=cPrimary', X='=655', Y='=588', Width='=170', Height='=24', Size='=11',
            PaddingLeft='=0', Align='=Align.Left', Visible=f'=gShowBlock && CountRows({EXIST}) > 0',
            OnSelect=f'=RemoveIf(TourBusy, Kind = "막힘" && DateValue(DateKey) >= gBlockDate && DateValue(DateKey) <= Coalesce(gBlockEnd, gBlockDate)); '
                     'ClearCollect(colBusy, Filter(TourBusy, MonthKey = Text(gMonth, "yyyy-mm"))); Notify("이 기간의 막힘을 모두 풀었습니다.", NotificationType.Success)'),
      '막기 창: 이 기간 막힌 일정 · 모두 해제')
put_prop(A, 'btnBlkSave', 'Text', f'=If(IsBlank(gBlockEnd), "막기", {OPN} & "일 막기")', '막기 단추에 날 수')
geo(A, 'btnBlkSave', x=931, w=120)
geo(A, 'btnBlkClose', x=819)
log.append('R7 일정 막기 창: 기간 요약 · 이미 막힌 일정 · 모두 해제 · n일 막기')

# =====================================================================================================
# R8. 방명록 관리 = 왼쪽 목록(좁힘) + 오른쪽 '방명록 벽에서 이렇게 보입니다' 미리보기
# =====================================================================================================
Q = 'scrGuestAdmin'
PK = 'LookUp(colGb, ID = gGbAdmPick.ID)'
geo(Q, 'cardGbAdm', w=880)
geo(Q, 'txtGbAdmSearch', w=300)
geo(Q, 'btnGbAdmView', x=628, w=100)
geo(Q, 'btnGbAdmReload', x=732, w=80)
geo(Q, 'btnGbAdmExcel', x=816, w=80)
geo(Q, 'rctGbAdmHead', w=880)
for i, (x_, w_) in enumerate(((40, 92), (150, 110), (264, 90), (368, 160), (532, 180), (720, 50), (770, 130))):
    geo(Q, f'lblGbAdmHead{i}', x=x_, w=w_)
geo(Q, 'galGbAdm', w=880)
put_prop(Q, 'galGbAdm', 'OnSelect', '=Set(gGbAdmPick, ThisItem)', '목록 고르면 미리보기')
put_prop(Q, 'recGbAdmRow', 'Fill', '=If(ThisItem.ID = gGbAdmPick.ID, cSel, If(ThisItem.Hidden = "Y", cBg, cSurface))', '고른 줄 표시')
for c_, x_, w_ in (('recGbAdmRow', 0, 880), ('lblGbAdmTour', 126, 110), ('galGbAdmStars', 240, None), ('lblGbAdmRating', 306, 34), ('lblGbAdmName', 344, 160),
                   ('lblGbAdmAff', 344, 160), ('lblGbAdmPublicName', 344, 160), ('lblGbAdmMsg', 508, 180), ('tagGbAdmState', 696, 46), ('btnGbAdmToggle', 746, 78),
                   ('btnGbAdmDelete', 828, 48), ('btnGbAdmDelYes', 746, 78), ('btnGbAdmDelNo', 828, 48), ('rctGbAdmRowLine', 0, 880)):
    geo(Q, c_, x=x_, w=w_)
_pub = get_prop(Q, 'lblGbAdmPublicName', 'Text').replace('ThisItem.', PK + '.').replace('="공개: " & ', '=')
_t = (lbl('lblGbPvCap', 6, Text='="방명록 벽에서 이렇게 보입니다"', X='=920', Y='=262', Width='=422', Height='=20', Size='=11', Color='=cInk2', Wrap='=false')
      + lbl('lblGbPvEmpty', 6, Text='="왼쪽 목록에서 글을 고르면 미리 보입니다."', X='=920', Y='=300', Width='=422', Height='=40', Size='=12', Color='=cInk3',
            Visible='=IsBlank(gGbAdmPick)')
      + rect('recGbPv', 6, X='=920', Y='=286', Width='=422', Height='=180', Fill='=cSurface', BorderColor=f'=If({PK}.Hidden = "Y", cLine, cBrand)', BorderThickness='=1',
             Visible='=!IsBlank(gGbAdmPick)  // [PA 전용] 고른 글의 공개 모습 미리보기 · 웹에는 없음')
      + lbl('lblGbPvStars', 6, Text=f'=Left("★★★★★", RoundDown({PK}.Rating, 0))', X='=940', Y='=300', Width='=120', Height='=20', Size='=12', Color='=RGBA(242, 169, 0, 1)',
            Wrap='=false', Visible='=!IsBlank(gGbAdmPick)')
      + lbl('lblGbPvTour', 6, Text=f'=If(IsBlank({PK}.Tour), "미분류", Coalesce(LookUp(GuestTours, Id = {PK}.Tour).Title, {PK}.Tour)) & " · " & Text({PK}.Created, "mm.dd")',
            X='=1080', Y='=300', Width='=246', Height='=20', Size='=11', Align='=Align.Right', Color='=cInk2', Wrap='=false', Visible='=!IsBlank(gGbAdmPick)')
      + lbl('lblGbPvMsg', 6, Text=f'={PK}.Message', X='=940', Y='=326', Width='=386', Height='=96', Size='=13', Color='=cInk', VerticalAlign='=VerticalAlign.Top',
            Visible='=!IsBlank(gGbAdmPick)')
      + lbl('lblGbPvWho', 6, Text=_pub, X='=940', Y='=432', Width='=386', Height='=22', Size='=11', Color='=cInk2', Wrap='=false', Visible='=!IsBlank(gGbAdmPick)')
      + lbl('lblGbPvState', 6, Text=f'=If({PK}.Hidden = "Y", "숨김 · 방명록 화면에 보이지 않습니다", "공개 · 방명록 화면에 보입니다") & "   작성자 " & {PK}.Title & " · " & Trim({PK}.Company & " " & {PK}.Team)',
            X='=920', Y='=478', Width='=422', Height='=40', Size='=11', Color=f'=If({PK}.Hidden = "Y", cInk2, cGreen)', Visible='=!IsBlank(gGbAdmPick)'))
before(Q, 'lblVer_scrGuestAdmin', _t, '방명록 관리: 고른 글 미리보기')
log.append('R8 방명록 관리: 목록 + 공개 모습 미리보기')
