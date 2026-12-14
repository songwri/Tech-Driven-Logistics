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
# R9. 12/3 의견: 투어 카드 이름 안 잘림 · 참석자 이메일에 누구를 적는지 · 고객 유형 → 방문 목적 미리 고름 · 투어 언어 '기타'
#     완료 화면 ① 카드 넓힘 + 예상 인원보다 메일이 적으면 알림 · 내 신청 미니 달력 · 예약 달력 처음부터 이번 달 · 서랍 열면 달력 좁힘
#     가이드 배정: 인솔 · 운영 한 목록(사람마다 [인솔] [운영]) · 방명록 관리 미리보기(R8)는 뺌
# =====================================================================================================
B = 'scrBook'
# 1) 투어 카드: '여러 곳' 태그를 빼고 이름 폭을 카드 끝까지, 설명은 두 줄
delete(B, 'tagMulti', '투어 카드: 여러 곳 태그 삭제(이름 자리)')
put_prop(B, 'lblTourName', 'Width', '=Parent.TemplateWidth - 32', '투어 이름 폭')
put_prop(B, 'lblTourName', 'Size', '=14', '투어 이름 크기')
geo(B, 'lblTourName', y=10, h=24)
put_prop(B, 'lblTourDesc', 'Wrap', '=true', '투어 설명 두 줄')
put_prop(B, 'lblTourDesc', 'Size', '=11', '투어 설명 크기')
put_prop(B, 'lblTourDesc', 'VerticalAlign', '=VerticalAlign.Top', '투어 설명 위 맞춤')
geo(B, 'lblTourDesc', y=36, h=40)

# 2) 참석자 이메일: 누구를 적는지
put_prop(B, 'lblAttMailHint', 'Text', '=If(gCategory = "external", "고객사 방문객만 적습니다 · 신청자 본인은 적지 않습니다", "방문하는 분을 모두 적습니다 · 신청자 본인도 가면 함께 적습니다") & " · 여러 명은 ; 로 구분"'
         '  // [PA 전용] 참석자 이메일에 누구를 적는지 · 웹에는 없음', '참석자 이메일 안내: 신청자 본인 포함 여부')
geo(B, 'lblAttMailHint', w=770)

# 3) 고객 유형을 고르면 방문 목적을 미리 고름(이미 투어 · 교육 · 기타를 골랐으면 그대로)
for c_, ct in (('btnClientOld', '기존 고객사'), ('btnClientNew', '신규 고객사'), ('btnClientPartner', '파트너사 소개 고객')):
    pu = '기존 고객사 Lock-in' if ct == '기존 고객사' else '신규 영업'
    set_prop(B, c_, 'OnSelect', f'=Set(gClientType, "{ct}"); If(IsBlank(gPurpose) || gPurpose in ["기존 고객사 Lock-in", "신규 영업"], Set(gPurpose, "{pu}"))'
             '  // [PA 전용] 고객 유형에 맞춰 방문 목적 미리 고름 · 웹에는 없음', f'{c_}: 방문 목적 미리 고름')
put_prop(B, 'lblPurposeRest', 'Text', '=If(gCategory = "external", "(가장 가까운 한 가지만 선택)", "(가장 가까운 한 가지만 선택)")',
         '방문 목적 안내')
geo(B, 'lblPurposeRest', w=880)

# 4) 투어 언어 '기타' + 언어 이름 칸
_b = block(B, 'btnLangZh')
_n = (_b.replace('- btnLangZh:', '- btnLangEtc:', 1).replace('gLang = "zh"', 'gLang = "etc"').replace('Text: ="중국어"', 'Text: ="기타"')
      .replace('OnSelect: =Set(gLang, "zh")', 'OnSelect: =Set(gLang, "etc")  // [PA 전용] 투어 언어 기타(일본어 등) · 웹은 한국어 · 영어 · 중국어만').replace('X: =224', 'X: =326'))
_t = (block(B, 'txtInterpLang').replace('- txtInterpLang:', '- txtLangEtc:', 1).replace('HintText: ="통역 언어"', 'HintText: ="언어 이름 (일본어 등)"')
      .replace('X: =520', 'X: =428').replace('Width: =112', 'Width: =130').replace('Visible: =(chkInterp.Value)', 'Visible: =gLang = "etc"'))
assert _n.count('etc') >= 5 and 'txtLangEtc' in _t and 'gLang = "etc"' in _t, '기타 언어 복제 실패'
after(B, 'btnLangZh', _n + _t, '투어 언어 기타 + 언어 이름 칸')
geo(B, 'chkInterp', x=572)
geo(B, 'txtInterpLang', x=762, w=150)
edit(B, 'Reset(txtInterpLang);', 'Reset(txtInterpLang); Reset(txtLangEtc);', why='기타 언어 칸 초기화')
edit(B, 'langName: LookUp(Languages, Id = gLang).Name', 'langName: If(gLang = "etc", Trim(txtLangEtc.Text), LookUp(Languages, Id = gLang).Name)', why='저장 언어: 기타면 적은 이름')
edit(B, '=LookUp(Languages, Id = gLang).Name & If(chkInterp.Value, " · 통역", "")',
     '=If(gLang = "etc", Coalesce(Trim(txtLangEtc.Text), "기타"), LookUp(Languages, Id = gLang).Name) & If(chkInterp.Value, " · 통역", "")', why='방문증 언어: 기타')
edit(B, '{n: "통역 언어", m:', '{n: "투어 언어", m: gLang = "etc" && Len(Trim(txtLangEtc.Text)) = 0}, {n: "통역 언어", m:', why='빠진 항목: 기타 언어 이름')

# 5) 완료 화면 ① 카드: 글이 다 보이게 높이 · 단추 폭, 예상 인원보다 메일 받은 사람이 적으면 알려 줌
D = 'scrDone'
_N = 'Coalesce(gDoneMailN, 0)'
_H = 'Value(txtHeadcount.Text)'
ALLM = f'({_N} >= {_H})'
set_prop(D, 'lblDoneLinkCap', 'Text', f'=If({_N} = 0, "참석자 이메일을 적지 않아 정보 입력 메일이 나가지 않았습니다", If({ALLM}, "참석자 " & {_N} & "명 모두에게 정보 입력 메일(Forms)을 보냈습니다", '
         f'"참석자 " & {_N} & "명에게만 메일을 보냈습니다 · 예상 " & {_H} & "명 중 " & ({_H} - {_N}) & "명은 아직 받지 못했습니다"))'
         '  // [PA 전용] 예상 인원 대비 메일 받은 참석자 수 · 웹에는 없음', '완료: 메일 받은 수 vs 예상 인원')
put_prop(D, 'lblDoneLinkCap', 'Color', f'=If({ALLM}, cGreen, cPrimary)', '완료: 모자라면 빨강')
set_prop(D, 'lblDoneHint', 'Text', f'=If({ALLM}, "입력 현황은 [내 신청]에서 볼 수 있습니다.", "방문 전까지 방문객 모두 정보를 입력해야 합니다.")', '완료: 안내 한 줄')
geo(D, 'lblDoneHint', y=270, h=22)
put_prop(D, 'btnCopy', 'Visible', f'=!{ALLM}', '모자라면 전달 단추')
put_prop(D, 'btnCopy', 'Text', f'=If({_N} = 0, "참석자에게 메일로 전달하기", "나머지 분께 메일로 전달하기")', '전달 단추 글')
geo(D, 'btnCopy', y=302, w=280, h=36)
for c_ in ('recDc1', 'recDc1Bar'):
    put_prop(D, c_, 'Height', f'=If({ALLM}, 110, 156)', '① 카드 높이')
_y2 = lambda d: f'=If({ALLM}, {324 + d}, {370 + d})'
put_prop(D, 'recDc2', 'Y', _y2(0), '② 카드 위치')
put_prop(D, 'lblDc2H', 'Y', _y2(16), '② 제목 위치')
put_prop(D, 'lblDc2', 'Y', _y2(44), '② 안내 위치')
put_prop(D, 'btnNew', 'Y', _y2(124), '새 신청 위치')
put_prop(D, 'btnGoMy', 'Y', _y2(124), '내 신청 위치')

# 6) 예약 달력: 처음(편집기 포함)부터 이번 달. gAdmMI 가 비어 있으면 오늘 달
A = 'scrAdmin'
_ap = mfiles[yname('App')].decode('utf-8')
_m = re.search(r'\n( *)MyPastN = [^\n]*\n', _ap)
edit('App', _m.group(0), _m.group(0) + _m.group(1) + 'AdmMI = Coalesce(gAdmMI, Year(Today()) * 12 + Month(Today()) - 1);\n', why='AdmMI: 비어 있으면 이번 달')
_s = mfiles[yname(A)].decode('utf-8')
_s2 = (_s.replace('Set(gAdmMI,', 'Set(@@,').replace('IsBlank(gAdmMI)', 'IsBlank(@@)').replace('gAdmMI', 'AdmMI').replace('@@', 'gAdmMI'))
edit(A, _s, _s2, why='예약 달력: gAdmMI 읽기를 AdmMI 로(1900년 방지)')

# 7) 서랍이 열리면 달력 카드를 서랍 왼쪽까지로 좁힘(금 · 토가 가려지지 않게)
CW = '896'
for c_ in ('shCardAdmCal', 'cardAdmCal'):
    put_prop(A, c_, 'Width', f'={CW}', '달력 카드 폭: 서랍 열리면 좁힘')
put_prop(A, 'galAdmCal', 'Width', f'={CW}  // [PA 전용] 오른쪽 다가오는 방문 · 서랍 자리만큼 달력 폭 · 웹에는 없음', '달력 폭: 서랍 열리면 좁힘')
for i in range(7):
    put_prop(A, f'lblAcWd{i}', 'X', f'=Round(30 + {i} * {CW} / 7, 0)', '요일 위치')
    geo(A, f'lblAcWd{i}', w=110)
put_prop(A, 'lblAdmCalLegend', 'Visible', '=false', '범례 숨김(자리 없음)')
geo(A, 'lblAdmCalSum', w=320)
put_prop(A, 'btnAdmBlock', 'X', '=680', '일정 막기 위치')
put_prop(A, 'btnManualOpen', 'X', '=792', '수기 등록 위치')

# 8) 내 신청: 아래 목록 왼쪽에 미니 달력(내 신청한 날 = 상태 색, 누르면 그 신청을 위에 보임)
M = 'scrMy'
for c_, x_ in (('lblMyH', 332), ('btnMyTabOpen', 458), ('btnMyTabPast', 560), ('recMyTabBase', 458), ('lblMyEmpty', 332), ('galMy', 332)):
    geo(M, c_, x=x_)
put_prop(M, 'recMyTabLine', 'X', '=If(gMyTab = "past", 560, 458)', '탭 밑줄 위치')
geo(M, 'lblMyEmpty', w=990)
geo(M, 'galMy', w=1002)
MC = 'Coalesce(gMyCalM, Date(Year(Coalesce(galMy.Selected.VisitDate, Today())), Month(Coalesce(galMy.Selected.VisitDate, Today())), 1))'
put_prop(M, 'galMy', 'OnSelect', '=UpdateContext({locCancelAsk: false}); Set(gMyCalM, Date(Year(galMy.Selected.VisitDate), Month(galMy.Selected.VisitDate), 1))', '목록 고르면 달력도 그 달')
edit(M, 'Set(gMyTab, "open");', 'Set(gMyTab, "open"); Set(gMyCalM, Blank());', count=2, why='미니 달력: 고른 신청의 달')
edit(M, 'Set(gMyTab, "past");', 'Set(gMyTab, "past"); Set(gMyCalM, Blank());', why='미니 달력: 지난 탭')
_cal = ('=// [PA 전용] 내 신청 미니 달력: 신청한 날을 상태 색으로 · 웹에는 없음\n'
        f'With({{M0: {MC}}}, With({{MR: Filter(MyReqs, StartsWith(DateKey, Text(M0, "yyyy-mm")) || StartsWith(DateKey, Text(DateAdd(M0, -1, TimeUnit.Months), "yyyy-mm")) '
        '|| StartsWith(DateKey, Text(DateAdd(M0, 1, TimeUnit.Months), "yyyy-mm")))}, ForAll(Sequence(42), With({D: DateAdd(M0, Value - Weekday(M0, StartOfWeek.Sunday), TimeUnit.Days)}, '
        'With({E: Filter(MR, DateKey = Text(D, "yyyy-mm-dd"))}, {D: D, Out: Month(D) <> Month(M0), N: CountRows(E), '
        'R: If(IsBlank(LookUp(E, !(Status in ["거절", "취소"]))), First(E), LookUp(E, !(Status in ["거절", "취소"])))})))))')
_cells = [
    rect('recMyCal', 12, X='=2', Y='=1', Width='=32', Height='=28', Fill='=If(ThisItem.N = 0, Color.Transparent, LookUp(StatusStyle, S = ThisItem.R.Status).Bg)',
         BorderColor='=If(ThisItem.N > 0 && ThisItem.R.Title = galMy.Selected.Title, cBrand, Color.Transparent)', BorderThickness='=2',
         Tooltip='=If(ThisItem.N = 0, "", ThisItem.R.TourName & " · " & ThisItem.R.Company & " (" & ThisItem.R.Status & ")")', OnSelect='=Select(Parent)'),
    lbl('lblMyCalDay', 12, Text='=Day(ThisItem.D)', X='=2', Y='=1', Width='=32', Height='=28', Align='=Align.Center', Size='=11', Wrap='=false',
        Color='=If(ThisItem.N > 0, LookUp(StatusStyle, S = ThisItem.R.Status).Fg, If(ThisItem.Out, cLine, If(ThisItem.D = Today(), cBrand, cInk2)))',
        FontWeight='=If(ThisItem.N > 0 || ThisItem.D = Today(), FontWeight.Bold, FontWeight.Normal)', OnSelect='=Select(Parent)'),
]
_mc = (rect('recMyCalDiv', 6, X='=316', Y='=520', Width='=1', Height='=216', Fill='=cLine')
       + btn('btnMyCalPrev', 6, '="‹"', X='=44', Y='=516', Width='=28', Height='=26', Size='=14', OnSelect=f'=Set(gMyCalM, DateAdd({MC}, -1, TimeUnit.Months))')
       + lbl('lblMyCalMonth', 6, Text=f'=Year({MC}) & "년 " & Month({MC}) & "월"', X='=76', Y='=516', Width='=192', Height='=26', Size='=13', Align='=Align.Center',
             FontWeight='=FontWeight.Semibold', Wrap='=false')
       + btn('btnMyCalNext', 6, '="›"', X='=272', Y='=516', Width='=28', Height='=26', Size='=14', OnSelect=f'=Set(gMyCalM, DateAdd({MC}, 1, TimeUnit.Months))')
       + ''.join(lbl(f'lblMyCalWd{i}', 6, Text=f'="{w_}"', X=f'={44 + i * 36}', Y='=546', Width='=36', Height='=16', Size='=9', Align='=Align.Center',
                     Color='=cPrimary' if i == 0 else '=cInk3', Wrap='=false') for i, w_ in enumerate('일월화수목금토'))
       + gal('galMyCal', 6, _cells, Items=_cal, X='=44', Y='=562', Width='=252', Height='=186', TemplateSize='=31', WrapCount='=7',
             OnSelect='=If(ThisItem.N > 0, Set(gMyTab, If(ThisItem.R.Status in ["완료", "거절", "취소"] || ThisItem.R.VisitDate < Today(), "past", "open")); '
                      'Set(gMyDef, ThisItem.R); UpdateContext({locCancelAsk: false}); Reset(galMy))'))
after(M, 'cardMyList', _mc, '내 신청: 미니 달력')

# 9) 가이드 배정: 인솔자 목록 · 운영 인원 목록을 한 목록으로(사람마다 [인솔] [운영] 중 하나)
G = 'scrGuides'
geo(G, 'btnGdTab4', w=140)
_vis = get_prop(G, 'galGdLeads', 'Visible')
_lead_on = get_prop(G, 'btnGdLead', 'OnSelect')
L_ = 'ThisItem.Title in gGdLeads.Value'
O_ = 'ThisItem.Title in gGdOps.Value'
for c_ in ('galGdLeads', 'galGdOps', 'lblGdLeadHint', 'lblGdLeadNote', 'lblGdOpHead', 'lblGdOpHint'):
    delete(G, c_, f'가이드 배정: {c_} 삭제(한 목록으로)')
set_prop(G, 'lblGdLeadHead', 'Text', '="인원 배정"', '목록 제목')
geo(G, 'lblGdLeadHead', y=238, w=120, h=24)
geo(G, 'btnGdOpAll', x=1226, y=236, w=100, h=26)
put_prop(G, 'btnGdOpAll', 'Text', get_prop(G, 'btnGdOpAll', 'Text').replace('"☑  전체"', '"☑  운영 전체"').replace('"☐  전체"', '"☐  운영 전체"'), '운영 전체 단추 글')
_row = [
    rect('rctGdRosterRow', 12, X='=0', Y='=0', Width='=Parent.TemplateWidth', Height='=30', Fill=f'=If({L_} || {O_}, cSel, Color.Transparent)'),
    rect('rctGdRosterLine', 12, X='=0', Y='=29', Width='=Parent.TemplateWidth', Height='=1', Fill='=cLine'),
    lbl('lblGdRosterName', 12, Text='=ThisItem.Title & " " & ThisItem.RankTitle', X='=6', Y='=0', Width='=154', Height='=30', Size='=12', Wrap='=false',
        FontWeight=f'=If({L_} || {O_}, FontWeight.Semibold, FontWeight.Normal)'),
    btn('btnGdRoleLead', 12, f'=If({L_}, "✓ 인솔", "인솔")', fill=f'=If({L_}, cPrimary, cSurface)', color=f'=If({L_}, cWhite, cInk2)', border=f'=If({L_}, cPrimary, cLine)',
        X='=164', Y='=3', Width='=64', Height='=24', Size='=11', HoverFill=f'=If({L_}, cPrimaryHover, cSoft)', PressedFill=f'=If({L_}, cInk, cLine)', OnSelect=_lead_on),
    btn('btnGdRoleOp', 12, f'=If({O_}, "✓ 운영", "운영")', fill=f'=If({O_}, cInk, cSurface)', color=f'=If({O_}, cWhite, cInk2)', border=f'=If({O_}, cInk, cLine)',
        X='=234', Y='=3', Width='=64', Height='=24', Size='=11', HoverFill=f'=If({O_}, cInk, cSoft)', PressedFill=f'=If({O_}, cInk, cLine)', Visible='=ThisItem.CanOperate = "Y"',
        OnSelect=f'=If({O_}, Set(gGdOps, Filter(gGdOps, Value <> ThisItem.Title)), Set(gGdOps, ForAll(Filter(colRoster, Title in gGdOps.Value || Title = ThisItem.Title), {{Value: Title}})); '
                 'Set(gGdLeads, Filter(gGdLeads, Value <> ThisItem.Title)))'),
    lbl('lblGdRoleOnly', 12, Text='="인솔만"', X='=234', Y='=0', Width='=64', Height='=30', Size='=10', Align='=Align.Center', Color='=cInk3', Wrap='=false',
        Visible='=ThisItem.CanOperate <> "Y"'),
]
after(G, 'lblGdLeadHead', gal('galGdRoster', 6, _row, Items='=colRoster', X='=1012', Y='=266', Width='=314', Height='=330', TemplateSize='=30', WrapCount='=1',
                              ShowScrollbar='=true', Visible=_vis), '가이드 배정: 인원 한 목록')
set_prop(G, 'lblGdOpNote', 'Text', '="인솔 " & CountRows(gGdLeads) & "명 · 운영 " & CountRows(gGdOps) & "명"', '배정 요약')
geo(G, 'lblGdOpNote', y=604, h=22)
put_prop(G, 'lblGdOpNote', 'Size', '=11', '배정 요약 크기')

# 10) 화면만 봐도 아는 안내 글 지움 · 줄임 (12/3: '보낼 메일을 먼저 보여 줍니다' · '오른쪽이 실제 발송 내용입니다' 같은 글)
#     경고 · 규칙 · 개인정보 · 메일이 안 나간다는 안내처럼 화면만으로 모르는 것은 남김
def _gone(scr, c_):
    _all = ''.join(v.decode('utf-8') for k, v in mfiles.items() if k.endswith('.pa.yaml'))
    if len(re.findall(r'\b' + c_ + r'\b', _all)) > 1:
        put_prop(scr, c_, 'Visible', '=false', f'{c_}: 안내 숨김(다른 수식이 참조)')
    else:
        delete(scr, c_, f'{c_}: 뻔한 안내 삭제')
for scr, c_ in (('scrAdmin', 'lblAdmMailHint'), ('scrBook', 'lblHostHint'), ('scrBook', 'lblHeadHint'), ('scrDone', 'lblDoneSub'),
                ('scrData', 'lblDaEdNone'), ('scrGuest', 'lblGbPreviewNote')):
    _gone(scr, c_)
set_prop('scrAdmin', 'lblMailPickCap', 'Text', '="자주 쓰는 문구"', '문구 단추 제목만')
set_prop('scrAdmin', 'lblMailWarn', 'Text', '=If(gMailMode <> "승인" && IsBlank(Trim(txtMailMsg.Text)), "사유를 입력해야 보낼 수 있습니다.", "")', '메일 창: 사유 없을 때만 알림')
set_prop('scrAdmin', 'lblEdSub', 'Text', '=If(gEditMode = "new", "", gSel.Title & " · ") & "신청자에게 메일은 가지 않습니다."', '수기 등록 · 수정: 메일 안 감만')
set_prop('scrAdmin', 'lblCtSub', 'Text', '=gSel.Company', '고객 구분 창: 업체명만')
for scr, c_ in (('scrAdmin', 'lblBlkHint'), ('scrCalendar', 'lblBlkHintC')):
    set_prop(scr, c_, 'Text', '="시작일과 끝날을 차례로 누르면 기간으로 막힙니다."', '막기 창 안내 줄임')
set_prop('scrBook', 'lblPassMiss', 'Text', '=lblBookMissing.Text', '방문증: 빠진 항목만')
set_prop('scrData', 'lblDaRecAllHint', 'Text', '="제출 인원이 0 이거나 어긋난 신청만 한 번에 맞춥니다. 메일은 나가지 않습니다."', '제출 인원 맞춤 안내 줄임')
set_prop('scrData', 'lblDlQCap', 'Text', '="연결할 신청 찾기 (신청번호 · 업체명)"', '연결 찾기 제목 줄임')
set_prop('scrGuest', 'lblGbAvgCount', 'Text', '="공개된 소감 " & CountRows(colGbPublic) & "건"', '방명록: 건수만')
set_prop('scrGuest', 'lblGbPreviewTitle', 'Text', '="공개 표시"', '방명록 미리보기 제목만')
set_prop('scrGuestAdmin', 'lblGbAdmSub', 'Text', '="숨긴 글은 방명록 화면에서 빠지고 원본에는 남습니다. 삭제는 되돌릴 수 없습니다."', '방명록 관리 안내 줄임')
set_prop('scrGuides', 'lblGdHint', 'Text', '="승인 · 완료된 Lab 포함 투어만"', '가이드 배정 안내 줄임')
set_prop('scrGuides', 'lblGdPanelEmpty', 'Text', '=If(CountRows(Filter(colGdVisits, Year(D) = Year(gGdMonth) && Month(D) = Month(gGdMonth))) = 0, "이 달에는 확정된 방문이 없습니다.", "")',
         '배정 빈 칸 안내 줄임')
set_prop('scrGuides', 'lblGdYSub', 'Text', '="사람 × 월"', '연간 부제 줄임')
set_prop('scrStats', 'lblTrendSub', 'Text', '=StatYear & "년"', '추이 부제 줄임')
set_prop('scrStats', 'lblHeatSub', 'Text', '="선택 기간 · 거절 · 취소 제외"', '분포 부제 줄임')
log.append('R9 12/3 의견: 투어 카드 · 참석자 이메일 안내 · 목적 미리 고름 · 기타 언어 · 완료 ① 카드 · 내 신청 미니 달력 · 예약 달력 이번 달 · 서랍 · 가이드 배정 한 목록')

# =====================================================================================================
# R11. 12/3 의견 2: 투어 카드 시간은 둘째 줄 · 투어를 고르면 아래 입력 영역 전체를 그 투어 색 틀로 감쌈(스크롤할 곳이 있다는 걸 알게)
#      예약 요청 목록 머리에 ‹ 달 › (위 달력까지 올라가지 않고 달을 넘김)
# =====================================================================================================
B = 'scrBook'
put_prop(B, 'lblTourDesc', 'Text', '=If(" · " & ThisItem.Hours in ThisItem.Desc, Substitute(ThisItem.Desc, " · " & ThisItem.Hours, "") & Char(10) & ThisItem.Hours, ThisItem.Desc)',
         '투어 카드: 시간은 둘째 줄')
put_prop(B, 'lblTourDesc', 'Wrap', '=false', '투어 설명 줄바꿈은 글에서만')
geo(B, 'lblTourDesc', w='=Parent.TemplateWidth - 32')

# 입력 영역 틀: 본문을 8 넓히고(오른쪽 끝까지), 투어 아래 컨트롤은 오른쪽 8 · 아래 48 밀고, 맨 위에 투어 색 띠 + 연한 바탕 틀
DX, DY, TOP = 8, 48, 150
geo(B, 'conBookBody', x=332, w=1034)
_pg = block(B, 'conBookPage')
_ind = re.match(r'( *)- ', _pg).group(1)
_kids = re.findall(r'^' + _ind + r'      - (\w+):\n', _pg, re.M)
_ext = re.compile(r'^=If\(gCategory = "external", (\d+), (\d+)\)$')
for c_ in _kids:
    _y = get_prop(B, c_, 'Y')
    if re.fullmatch(r'=-?\d+', _y):
        if int(_y[1:]) < TOP:
            continue
        put_prop(B, c_, 'Y', f'={int(_y[1:]) + DY}', '틀 자리만큼 아래로')
    else:
        m_ = _ext.match(_y)
        assert m_, (c_, _y)
        put_prop(B, c_, 'Y', f'=If(gCategory = "external", {int(m_.group(1)) + DY}, {int(m_.group(2)) + DY})', '틀 자리만큼 아래로')
    _x = get_prop(B, c_, 'X')
    assert re.fullmatch(r'=-?\d+', _x), (c_, _x)
    put_prop(B, c_, 'X', f'={int(_x[1:]) + DX}', '틀 안으로')
_h = int(get_prop(B, 'conBookPage', 'Height')[1:])
put_prop(B, 'conBookPage', 'Height', f'={_h + DY + 16}', '틀 높이만큼')
put_prop(B, 'conBookPage', 'Width', '=1018', '틀 폭')
TC = 'Coalesce(gTour.Color, cInk3)'
_frame = (rect('recTourFrame', len(_ind) + 6, X='=0', Y=f'={TOP}', Width='=1018', Height=f'={_h + DY + 16 - TOP - 8}', Fill=f'=ColorFade({TC}, 0.9)', BorderColor=f'={TC}',
               BorderThickness='=2')
          + rect('recTourBand', len(_ind) + 6, X='=0', Y=f'={TOP}', Width='=1018', Height='=40', Fill=f'={TC}')
          + lbl('lblTourBand', len(_ind) + 6, Text='=If(IsBlank(gTour.Id), "투어를 먼저 고르세요", gTour.Name & " 신청 정보 · 아래 ② ~ ⑤")  // [PA 전용] 고른 투어 색 틀 · 웹에는 없음',
                X='=16', Y=f'={TOP}', Width='=980', Height='=40', Size='=13', Color='=cWhite', FontWeight='=FontWeight.Semibold', Wrap='=false'))
after(B, 'galTour', _frame, '방문 신청: 고른 투어 색 틀')

# 예약 요청 목록: ‹ 달 › 로 달 넘김(위 달력도 같이 넘어감)
A = 'scrAdmin'
_mv = 'Set(gAdmScope, ""); Set(gAdmDayOnly, false)'
geo(A, 'btnScMonth', x=328, w=70)
put_prop(A, 'btnScMonth', 'Text', f'=Text({MI0.replace("gAdmMI", "AdmMI")}, "yyyy.mm")', '목록 달: 연.월')
after(A, 'btnScMonth',
      btn('btnScPrev', P, '="‹"', border='=cLine', X='=300', Y='=715', Width='=26', Height='=30', Size='=14', OnSelect=f'=Set(gAdmMI, AdmMI - 1); {_mv}')
      + btn('btnScNext', P, '="›"', border='=cLine', X='=400', Y='=715', Width='=26', Height='=30', Size='=14', OnSelect=f'=Set(gAdmMI, AdmMI + 1); {_mv}'),
      '예약 요청 목록: 달 넘김')
for c_, x_ in (('btnScUp', 430), ('btnScAll', 516), ('btnAdmDayOnly', 604), ('btnFltWait', 712), ('btnFltOk', 798), ('btnFltNo', 884), ('btnFltAll', 990)):
    geo(A, c_, x=x_)
geo(A, 'txtAdmSearch', x=1080, w=136)
log.append('R11 투어 카드 시간 둘째 줄 · 투어 색 틀 · 예약 요청 목록 달 넘김')

# =====================================================================================================
# R12. 12/3 의견 3: 내 신청도 투어 색 틀 · 목록 카드 투어 이름 안 잘림 · 참석자 막대가 글자 위로 지나가던 것 고침
#      신청 정보는 '항목 이름 + 값' 칸으로(가운데 점 나열 대신) · 예약 화면 오른쪽에 늘 '다가오는 방문'(누르면 서랍에서 승인 · 거절)
# =====================================================================================================
M = 'scrMy'
TCM = 'Coalesce(LookUp(Tours, Id = galMy.Selected.Tour).Color, cInk3)'
_ind = len(re.match(r'( *)- ', block(M, 'shCardMyDetail')).group(1))
before(M, 'shCardMyDetail', rect('recMyFrame', _ind, X='=16', Y='=64', Width='=1334', Height='=432', Fill=f'=ColorFade({TCM}, 0.9)', BorderColor=f'={TCM}', BorderThickness='=2',
                                    Visible='=!IsBlank(galMy.Selected)  // [PA 전용] 고른 신청의 투어 색 틀 · 웹에는 없음'), '내 신청: 투어 색 틀')
put_prop(M, 'recMySel', 'Fill', '=Coalesce(LookUp(Tours, Id = ThisItem.Tour).Color, cInk3)', '목록 카드 왼쪽 띠 = 투어 색')
put_prop(M, 'recMySel', 'Width', '=If(ThisItem.Title = galMy.Selected.Title, 6, 3)', '고른 카드는 띠 굵게')
geo(M, 'lblMyCo', y=12, w='=Parent.TemplateWidth - 104')
put_prop(M, 'lblMyCo', 'Size', '=14', '투어 이름 크기')
geo(M, 'lblMyDday', x='=Parent.TemplateWidth - 84', y=40)
geo(M, 'lblMyWhen', y=40, w='=Parent.TemplateWidth - 180')
geo(M, 'lblMySub', w='=Parent.TemplateWidth - 104')
geo(M, 'recMyAttBg', x=92, y=84, w='=Parent.TemplateWidth - 108', h=3)
geo(M, 'recMyAtt', x=92, y=84, h=3)
put_prop(M, 'recMyAtt', 'Width', '=Round((Parent.TemplateWidth - 108) * Min(1, Coalesce(ThisItem.AttendeeCount, 0) / Max(1, Coalesce(ThisItem.ExpectedHeadcount, 0))), 0)', '참석자 막대 폭')

# 신청 정보: 칸마다 작은 항목 이름 + 값
_hn = re.search(r'With\(\{t: (.*?) & " " & galMy\.Selected\.HostTitle', get_prop(M, 'myr1V', 'Text')).group(1)
for c_ in ('myr1K', 'myr1V', 'myr2K', 'myr2V'):
    delete(M, c_, f'{c_}: 칸 나눈 신청 정보로 바꿈')
S_ = 'galMy.Selected'
_cells = (
    ('신청 담당자', f'={_hn} & " " & {S_}.HostTitle', 52, 150),
    ('소속', f'=Trim({S_}.HostDivision & " " & {S_}.HostOrg)', 208, 300),
    ('방문 유형', f'={S_}.Category', 514, 150),
    ('고객 유형', f'=If(IsBlank({S_}.ClientType) || {S_}.ClientType = "-", "-", {S_}.ClientType & If({S_}.ClientType = "파트너사 소개 고객" && {S_}.PartnerName <> "-", " (" & {S_}.PartnerName & ")", ""))', 670, 206),
    ('업종', f'=If(IsBlank({S_}.Industry) || {S_}.Industry = "-", "-", {S_}.Industry)', 52, 150),
    ('방문 목적', f'={S_}.Purpose', 208, 300),
    ('투어 언어', f'={S_}.Language & If({S_}.Interpreter = "Y", " · 통역(" & {S_}.InterpreterLanguage & ")", "")', 514, 150),
    ('예상 인원', f'={S_}.ExpectedHeadcount & "명"', 670, 206),
)
_t = ''
for k, (cap, val, x_, w_) in enumerate(_cells):
    y_ = 364 if k < 4 else 402
    _t += (lbl(f'myc{k}K', _ind, Text=f'="{cap}"', X=f'={x_}', Y=f'={y_}', Width=f'={w_}', Height='=14', Size='=10', Color='=cInk3', Wrap='=false')
           + lbl(f'myc{k}V', _ind, Text=val, X=f'={x_}', Y=f'={y_ + 15}', Width=f'={w_ - 8}', Height='=20', Size='=12', Color='=cInk', FontWeight='=FontWeight.Semibold',
                 Wrap='=false', Tooltip=val))
before(M, 'myr5K', _t, '신청 정보: 항목 이름 + 값 칸')
geo(M, 'myr5K', y=446, w=100, h=20)
geo(M, 'myr5V', y=446, h=34)
for c_ in ('myr5K',):
    put_prop(M, c_, 'Size', '=10', '사전 정보 이름 작게')
    put_prop(M, c_, 'Color', '=cInk3', '사전 정보 이름 색')

# 예약: 오른쪽 '다가오는 방문'(확정 · 대기). 누르면 서랍(상세 · 승인 · 거절)
A = 'scrAdmin'
UPF = 'VisitDate >= Today() && If(gUpMode = "wait", Status = "대기", Status = "승인")'
_d = 'DateDiff(Today(), ThisItem.VisitDate, TimeUnit.Days)'
_row = [
    rect('recUpRow', P + 6, X='=0', Y='=0', Width='=Parent.TemplateWidth', Height='=56', Fill='=If(!IsBlank(gSel) && ThisItem.Title = gSel.Title, cSel, cSurface)',
         BorderColor='=cLine', BorderThickness='=1', OnSelect='=Select(Parent)'),
    rect('recUpBar', P + 6, X='=0', Y='=0', Width='=4', Height='=56', Fill='=Coalesce(LookUp(Tours, Id = ThisItem.Tour).Color, cInk3)', OnSelect='=Select(Parent)'),
    lbl('lblUpDate', P + 6, Text='=Text(ThisItem.VisitDate, "mm.dd") & " (" & Mid("일월화수목금토", Max(1, Weekday(ThisItem.VisitDate, StartOfWeek.Sunday)), 1) & ")"',
        X='=14', Y='=8', Width='=100', Height='=20', Size='=12', FontWeight='=FontWeight.Semibold', Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblUpTime', P + 6, Text='=ThisItem.ScheduleText', X='=14', Y='=30', Width='=100', Height='=18', Size='=11', Color='=cInk2', Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblUpCo', P + 6, Text='=ThisItem.Company', X='=118', Y='=8', Width='=Parent.TemplateWidth - 178', Height='=20', Size='=13', FontWeight='=FontWeight.Semibold',
        Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblUpTour', P + 6, Text='=Coalesce(LookUp(Tours, Id = ThisItem.Tour).Short, ThisItem.TourName) & " · " & Coalesce(ThisItem.ExpectedHeadcount, 0) & "명"',
        X='=118', Y='=30', Width='=Parent.TemplateWidth - 178', Height='=18', Size='=11', Color='=cInk2', Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblUpDday', P + 6, Text=f'=If({_d} = 0, "오늘", "D-" & {_d})', X='=Parent.TemplateWidth - 60', Y='=8', Width='=50', Height='=20', Size='=12', Align='=Align.Right',
        FontWeight='=FontWeight.Bold', Color=f'=If({_d} <= 3, cPrimary, cInk2)', Wrap='=false', OnSelect='=Select(Parent)'),
]
_up = (rect('shCardAdmUp', P, X='=936', Y='=19', Width='=406', Height='=668', Fill='=RGBA(30, 34, 41, 0.07)')
       + rect('cardAdmUp', P, X='=936', Y='=16', Width='=406', Height='=668', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1')
       + lbl('lblUpH', P, Text='="다가오는 방문"', X='=956', Y='=28', Width='=180', Height='=30', Size='=16', FontWeight='=FontWeight.Bold', Wrap='=false')
       + seg_btn('btnUpOk', 1150, 30, 84, '="확정 " & CountRows(Filter(SiteReqs, VisitDate >= Today() && Status = "승인"))', 'gUpMode <> "wait"', '=Set(gUpMode, "ok")')
       + seg_btn('btnUpWait', 1238, 30, 84, '="대기 " & CountRows(Filter(SiteReqs, VisitDate >= Today() && Status = "대기"))', 'gUpMode = "wait"', '=Set(gUpMode, "wait")')
       + gal('galUp', P, _row, Items=f'=// [PA 전용] 예약 화면 오른쪽 다가오는 방문(확정 · 대기), 누르면 서랍에서 승인 · 거절 · 웹에는 없음\nFirstN(Sort(Filter(SiteReqs, {UPF}), DateKey & Slot), 50)',
             X='=948', Y='=72', Width='=382', Height='=600', TemplateSize='=60', WrapCount='=1', ShowScrollbar='=true',
             OnSelect='=Set(gSel, ThisItem); Set(gAdmDay, ThisItem.DateKey); Set(gAdmMI, Year(ThisItem.VisitDate) * 12 + Month(ThisItem.VisitDate) - 1)')
       + lbl('lblUpEmpty', P, Text='=If(gUpMode = "wait", "대기 중인 신청이 없습니다", "다가오는 확정 방문이 없습니다")', X='=956', Y='=90', Width='=366', Height='=24', Size='=12',
             Color='=cInk3', Visible='=CountRows(galUp.AllItems) = 0'))
after(A, 'galAdmCal', _up, '예약: 오른쪽 다가오는 방문')
log.append('R12 내 신청 투어 색 틀 · 카드 글자 · 신청 정보 칸 · 예약 다가오는 방문')

# R13. 내 신청 '진행 중' 목록은 방문일이 가까운 순(지난 신청은 그대로 최근 신청 순)
#   VisitRequests 열은 내부 이름이 field_n 이라 SortByColumns("VisitDate") 는 안 됨 → Sort(…, DateKey & Slot) 로 정렬
_old = 'MyShow = Filter(MyReqs, If(gMyTab = "past", Status in ["완료", "거절", "취소"] || VisitDate < Today(), !(Status in ["완료", "거절", "취소"]) && VisitDate >= Today()));'
_ap = mfiles[yname('App')].decode('utf-8')
_i = re.search(r'( *)' + re.escape(_old), _ap).group(1)
edit('App', _old, '// [PA 전용] 진행 중 목록은 방문일이 가까운 순 · 웹에는 진행 중 · 지난 탭이 없음\n' + _i
     + 'MyShow = If(gMyTab = "past", Filter(MyReqs, Status in ["완료", "거절", "취소"] || VisitDate < Today()), '
       'Sort(Filter(MyReqs, !(Status in ["완료", "거절", "취소"]) && VisitDate >= Today()), DateKey & Slot));',
     why='내 신청 진행 중: 방문일 가까운 순')
edit('scrMy', 'If(IsBlank(hit), First(Filter(MyReqs, !(Status in ["완료", "거절", "취소"]) && VisitDate >= Today())), hit)',
     'If(IsBlank(hit), First(Sort(Filter(MyReqs, !(Status in ["완료", "거절", "취소"]) && VisitDate >= Today()), DateKey & Slot)), hit)',
     why='내 신청 처음 고른 건: 가장 가까운 방문')
log.append('R13 내 신청 진행 중: 방문일 가까운 순')

# R14. 다가오는 방문 '대기' 줄마다 [승인] → 그 건의 승인 메일 미리보기(서랍의 승인과 같은 길: 센터별 승인 · 메일 그대로)
A = 'scrAdmin'
_av = get_prop(A, 'btnApprove', 'Visible')
assert _av.startswith('=(!IsBlank(gSel)) && '), _av[:40]
_av = '=' + _av[len('=(!IsBlank(gSel)) && '):].replace('gSel.', 'ThisItem.')
_ao = get_prop(A, 'btnApprove', 'OnSelect')
assert _ao == '=If(!locWorking, Reset(txtMailMsg); Set(gMailPick, ""); Set(gMailMode, "승인"))', _ao
after(A, 'lblUpDday',
      btn('btnUpApprove', P + 6, '="승인"', fill='=cGreen', color='=cWhite', X='=Parent.TemplateWidth - 66', Y='=29', Width='=58', Height='=22', Size='=11',
          DisplayMode='=If(locWorking, DisplayMode.Disabled, DisplayMode.Edit)', Visible=_av,
          OnSelect='=If(!locWorking, Set(gSel, ThisItem); Set(gAdmDay, ThisItem.DateKey); Set(gAdmMI, Year(ThisItem.VisitDate) * 12 + Month(ThisItem.VisitDate) - 1); '
                   'Reset(txtMailMsg); Set(gMailPick, ""); Set(gMailMode, "승인"))  // [PA 전용] 다가오는 방문 대기 건 바로 승인(메일 미리보기) · 웹에는 없음'),
      '다가오는 방문: 대기 건 바로 승인')
geo(A, 'lblUpTour', w='=Parent.TemplateWidth - 190')
# 대기가 있으면 단추를 빨강 글자로 눈에 띄게
put_prop(A, 'btnUpWait', 'Color', '=If(gUpMode = "wait", cWhite, If(CountRows(Filter(SiteReqs, VisitDate >= Today() && Status = "대기")) > 0, cPrimary, cInk))', '대기 있으면 빨강')
put_prop(A, 'btnUpWait', 'BorderColor', '=If(gUpMode = "wait", cInk, If(CountRows(Filter(SiteReqs, VisitDate >= Today() && Status = "대기")) > 0, cPrimary, cLine))', '대기 있으면 빨강 테두리')
log.append('R14 다가오는 방문 대기 건 바로 승인')

# =====================================================================================================
# R15. 12/4 의견: 투어는 팝업에서 먼저 고름(새 신청마다 뜸) → 본문은 ① 날짜부터 · 띠의 '아래 ② ~ ⑤' 없앰
#      방문증 빈 칸 문구를 사람 말로(골라 주세요 · 적어 주세요) · 기관 → 방문 업체 · 언어 → 투어 언어
#      빠진 필수 목록은 쉼표로 나누고 칸을 키움(글자가 칸 밖으로 내려가지 않게)
# =====================================================================================================
B = 'scrBook'
# 1) 위쪽 '① 투어' 줄 삭제
for c_ in ('lblTourH', 'lblTourHint', 'galTour'):
    delete(B, c_, f'투어는 팝업에서: {c_} 삭제')
# 2) 그 자리만큼 위로(틀 · 띠 · 카드). 주의 문구는 맨 위 한 줄
UP, TOP = -98, 150
_pg = block(B, 'conBookPage')
_ind = re.match(r'( *)- ', _pg).group(1)
_kids = re.findall(r'^' + _ind + r'      - (\w+):\n', _pg, re.M)
_ext = re.compile(r'^=If\(gCategory = "external", (\d+), (\d+)\)$')
for c_ in _kids:
    _y = get_prop(B, c_, 'Y')
    if re.fullmatch(r'=-?\d+', _y):
        if int(_y[1:]) < TOP:
            continue
        put_prop(B, c_, 'Y', f'={int(_y[1:]) + UP}', '투어 줄 빠진 만큼 위로')
    else:
        m_ = _ext.match(_y)
        assert m_, (c_, _y)
        put_prop(B, c_, 'Y', f'=If(gCategory = "external", {int(m_.group(1)) + UP}, {int(m_.group(2)) + UP})', '투어 줄 빠진 만큼 위로')
_h = int(get_prop(B, 'conBookPage', 'Height')[1:])
put_prop(B, 'conBookPage', 'Height', f'={_h + UP}', '투어 줄 빠진 만큼 짧게')
geo(B, 'recWarn', 8, 12, 1002, 32)
geo(B, 'lblWarn', 20, 12, 980, 32)
put_prop(B, 'lblWarn', 'Wrap', '=false', '주의 문구 한 줄')
# 3) 띠: 투어 이름 (시간) + [투어 바꾸기]
TC = 'Coalesce(gTour.Color, cInk3)'
put_prop(B, 'lblTourBand', 'Text', '=If(IsBlank(gTour.Id), "투어를 먼저 골라 주세요", gTour.Name & "  (" & gTour.Hours & ")")  // [PA 전용] 고른 투어 색 틀 · 웹에는 없음',
         '띠: 투어 이름과 시간')
geo(B, 'lblTourBand', w=840)
after(B, 'lblTourBand',
      btn('btnTourChange', len(_ind) + 6, '="투어 바꾸기"', fill='=cWhite', color=f'={TC}', X='=882', Y='=58', Width='=120', Height='=28', Size='=12',
          HoverFill='=cSoft', OnSelect='=Set(gShowTourPick, true)  // [PA 전용] 투어 고르기 팝업 다시 열기 · 웹은 맨 위 투어 칸에서 바꿈'),
      '띠: 투어 바꾸기')
# 4) 제목 번호: ① 날짜 ② 시간 ③ 담당자와 방문 업체 ④ 업종, 방문 목적, 투어 언어
for c_, t_ in (('lblDateH', '① 날짜'), ('lblTimeH', '② 시간'), ('lblHostH', '③ 담당자와 방문 업체'), ('lblBizH', '④ 업종, 방문 목적, 투어 언어'), ('lblOrgH', '방문 업체')):
    put_prop(B, c_, 'Text', f'="{t_}"', f'{c_} 제목')
geo(B, 'lblHostH', w=400)
geo(B, 'lblBizH', w=400)
put_prop(B, 'lblLegOff', 'Text', '="흐린 날짜는 휴무"', '범례 문구')
put_prop(B, 'lblRule', 'Text', '="월, 수, 금 운영 (공휴일 제외). 당일과 다음 날은 신청할 수 없습니다"', '운영 규칙 문구')
# 5) 방문증 문구
PH = 'RGBA(255, 138, 128, 1)'
put_prop(B, 'lblPassTour', 'Text', '=Coalesce(gTour.Name, "투어를 골라 주세요")', '방문증: 투어 빈 칸 문구')
_pd = get_prop(B, 'lblPassDate', 'Text')
assert '"날짜 선택 전"' in _pd
put_prop(B, 'lblPassDate', 'Text', _pd.replace('"날짜 선택 전"', '"날짜를 골라 주세요"'), '방문증: 날짜 빈 칸 문구')
put_prop(B, 'lblPassDate', 'Size', '=If(IsBlank(gDate), 17, 24)', '빈 칸 문구는 작게')
put_prop(B, 'lblPassTime', 'Text', '=If(IsBlank(gSlot.Slot), "시간을 골라 주세요", gSlot.Show)', '방문증: 시간 빈 칸 문구')
for c_, k_ in (('lblPassK0', '방문 업체'), ('lblPassK2', '방문 목적'), ('lblPassK3', '투어 언어')):
    put_prop(B, c_, 'Text', f'="{k_}"', f'{c_} 이름')
for c_, a_, b_ in (('lblPassV0', '"입력 전"', '"적어 주세요"'), ('lblPassV1', '"입력 전"', '"적어 주세요"'), ('lblPassV2', '"선택 전"', '"골라 주세요"'),
                   ('lblPassV4', '"입력 전"', '"적어 주세요"'), ('lblPassV3', '" · 통역"', '" (통역)"')):
    _v = get_prop(B, c_, 'Text')
    assert a_ in _v, (c_, _v)
    put_prop(B, c_, 'Text', _v.replace(a_, b_), f'{c_} 빈 칸 문구')
# 6) 빠진 필수: 쉼표로 나눔 · 칸 키움
_m = get_prop(B, 'lblBookMissing', 'Text')
assert _m.count('"날짜 · 시간"') == 1 and _m.endswith('n, " · ")'), _m[-30:]
put_prop(B, 'lblBookMissing', 'Text', _m.replace('"날짜 · 시간"', '"방문 일시"')[:-len('n, " · ")')] + 'n, ", ")', '빠진 필수: 쉼표로 나눔')
_mh = get_prop(B, 'lblPassMissH', 'Text')
assert 'Split(lblBookMissing.Text, " · ")' in _mh
put_prop(B, 'lblPassMissH', 'Text', _mh.replace('Split(lblBookMissing.Text, " · ")', 'Split(lblBookMissing.Text, ", ")'), '빠진 필수 개수: 쉼표로 셈')
geo(B, 'recPassMiss', h=150)
geo(B, 'lblPassMiss', h=110)
put_prop(B, 'lblPassMiss', 'Wrap', '=true', '빠진 필수 여러 줄')
geo(B, 'lblErr', y=600)
# 7) 투어 고르기 팝업(새 신청마다 먼저 뜸, 투어를 고르기 전에는 닫히지 않음)
edit(B, 'Set(gTour, First(OpenTours)); Set(gDate, Blank());', 'Set(gTour, Blank()); Set(gShowTourPick, true); Set(gDate, Blank());', why='새 신청: 투어 팝업부터')
edit('App', 'Set(gTour, First(OpenTours));', 'Set(gTour, Blank()); Set(gShowTourPick, true);', why='앱 시작: 투어 팝업부터')
V = '=gShowTourPick'
_tp = [
    rect('recTp', 10, X='=0', Y='=0', Width='=Parent.TemplateWidth - 12', Height='=104', Fill='=If(ThisItem.Id = gTour.Id, ColorFade(ThisItem.Color, 0.88), cSurface)',
         BorderColor='=If(ThisItem.Id = gTour.Id, ThisItem.Color, cLine)', BorderThickness='=If(ThisItem.Id = gTour.Id, 2, 1)', OnSelect='=Select(Parent)'),
    rect('recTpBar', 10, X='=0', Y='=0', Width='=6', Height='=104', Fill='=ThisItem.Color', OnSelect='=Select(Parent)'),
    lbl('lblTpName', 10, Text='=ThisItem.Name', X='=24', Y='=14', Width='=Parent.TemplateWidth - 56', Height='=28', Size='=16', FontWeight='=FontWeight.Bold', Wrap='=false',
        OnSelect='=Select(Parent)'),
    lbl('lblTpDesc', 10, Text='=Substitute(ThisItem.Desc, " · " & ThisItem.Hours, "")', X='=24', Y='=46', Width='=Parent.TemplateWidth - 56', Height='=22', Size='=12',
        Color='=cInk2', Wrap='=false', OnSelect='=Select(Parent)'),
    lbl('lblTpHours', 10, Text='=ThisItem.Hours', X='=24', Y='=72', Width='=Parent.TemplateWidth - 56', Height='=20', Size='=12', Color='=ThisItem.Color',
        FontWeight='=FontWeight.Semibold', Wrap='=false', OnSelect='=Select(Parent)'),
]
_pop = (rect('scrimTour', 6, X='=0', Y='=0', Width='=1366', Height='=768', Fill='=cScrim', OnSelect='=false', Visible=V)
        + rect('cardTourPick', 6, X='=283', Y='=100', Width='=800', Height='=516', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1', OnSelect='=false', Visible=V)
        + lbl('lblTpH', 6, Text='="어떤 투어를 신청하시나요?"', X='=315', Y='=124', Width='=600', Height='=34', Size='=20', FontWeight='=FontWeight.Bold', Wrap='=false', Visible=V)
        + lbl('lblTpSub', 6, Text='="투어를 고르면 그 투어로 갈 수 있는 날짜와 시간이 열립니다."', X='=315', Y='=160', Width='=700', Height='=22', Size='=12', Color='=cInk2',
              Wrap='=false', Visible=V)
        + btn('btnTpClose', 6, '="✕"', X='=1035', Y='=112', Width='=36', Height='=36', Size='=16', Visible='=gShowTourPick && !IsBlank(gTour.Id)',
              OnSelect='=Set(gShowTourPick, false)')
        + gal('galTourPick', 6, _tp,
              Items='=// [PA 전용] 투어 고르기 팝업(새 신청마다 먼저 뜸) · 웹은 맨 위 투어 칸에서 고름\nOpenTours',
              X='=303', Y='=200', Width='=772', Height='=348', TemplateSize='=116', WrapCount='=2', Visible=V,
              OnSelect='=If(ThisItem.Id <> gTour.Id, Set(gTour, ThisItem); Set(gDate, Blank()); Set(gDateKey, ""); Set(gSlot, NoSlot)); Set(gShowTourPick, false)')
        + lbl('lblTpMtv', 6, Text='="시화MTV 투어는 준비 중입니다"', X='=315', Y='=568', Width='=600', Height='=22', Size='=12', Color='=cInk3', Wrap='=false',
              Visible='=gShowTourPick && !MtvEnabled'))
after(B, 'lblVer_scrBook', _pop, '투어 고르기 팝업')
log.append('R15 투어 팝업 먼저 · ① 날짜부터 · 방문증 문구 · 빠진 필수 칸')

# =====================================================================================================
# R16. 12/4 의견: 담당(실)은 목록 없이 직접 입력(조직도상 소속 팀의 상위 조직). 웹도 같이 바꿈(목록 힌트 제거)
#      ddHostDivision(목록) + txtHostDivOther(기타 입력) → txtHostDivision 한 칸. 저장 값(HostDivision) 열은 그대로
# =====================================================================================================
B = 'scrBook'
_old = 'If(ddHostDivision.Selected.Value = "기타", Trim(txtHostDivOther.Text), ddHostDivision.Selected.Value)'
_n = mfiles[yname(B)].decode('utf-8').count(_old)
assert _n >= 1, _n
edit(B, _old, 'Trim(txtHostDivision.Text)', count=_n, why='담당(실): 직접 입력한 값 그대로')
edit(B, 'm: ddHostDivision.Selected.Value = "선택하세요" || (ddHostDivision.Selected.Value = "기타" && Len(Trim(txtHostDivOther.Text)) = 0)',
     'm: Len(Trim(txtHostDivision.Text)) = 0', why='담당(실) 빠짐: 빈 칸이면')
edit(B, 'Reset(ddHostDivision); Reset(txtHostDivOther);', 'Reset(txtHostDivision);', why='새 신청: 담당(실) 칸 비움')
delete(B, 'ddHostDivision', '담당(실) 목록 삭제')
edit(B, '- txtHostDivOther:', '- txtHostDivision:', why='기타 입력 칸을 담당(실) 입력 칸으로')
put_prop(B, 'txtHostDivision', 'Visible', '=true', '담당(실) 칸 항상 보임')
put_prop(B, 'txtHostDivision', 'HintText', '="상위 조직 (CL운영담당 등)"', '담당(실) 안내 글')
geo(B, 'txtHostDivision', w=196)
put_prop(B, 'txtHostDivision', 'MaxLength', '=40', '담당(실) 최대 40자')
_ind = re.match(r'( *)- ', block(B, 'conBookPage')).group(1)
_y = get_prop(B, 'lblHostDivisionReq', 'Y')
after(B, 'lblHostDivisionReq',
      lbl('lblHostDivisionRest', len(_ind) + 6, Text='="(소속 팀의 상위 조직)"', X='=104', Y=_y, Width='=130', Height='=18', Size='=12', Color='=cInk3', Wrap='=false'),
      '담당(실): 무엇을 적는지 안내')
log.append('R16 담당(실) 직접 입력')

# =====================================================================================================
# R17. 12/4 의견: 담당(실) 통계는 적은 이름 그대로 센다. 기타 · 미입력은 통계에서 뺌 (웹 statsData.divisionStats 와 같은 규칙)
#      공백 · 대소문자 차이는 같은 담당으로 묶고 처음 나온 표기로 보임. 건수 큰 순 위 8개
# =====================================================================================================
ST = 'scrStats'
_gi = get_prop(ST, 'galDiv', 'Items')
assert 'DivisionGroups As o' in _gi, _gi[:80]
put_prop(ST, 'galDiv', 'Items',
         '=// [PA 전용] 담당(실)별 건수: 적은 이름 그대로 · 기타 · 미입력 제외 · 공백 · 대소문자 차이는 같은 담당 · 웹은 같은 규칙(웹 통계는 전체 표시, 여기는 위 8개)\n'
         'With({rows: FirstN(Sort(ForAll(GroupBy(Filter(AddColumns(StatBase, dk, Lower(Substitute(Trim(HostDivision), " ", "")), dv, Trim(HostDivision)), '
         'Len(dk) > 0 && dv <> "기타"), dk, g), {k: First(g).dv, v: CountRows(g), c: cPrimary}), v, SortOrder.Descending), 8)}, '
         'AddColumns(rows, mx, Max(1, Max(rows, v)), tot, Max(1, Sum(rows, v))))',
         '담당(실) 통계: 적은 이름 그대로')
put_prop(ST, 'lblW1Sub', 'Text', '="적은 이름 그대로 (기타와 미입력은 뺌)"', '담당(실) 설명')
log.append('R17 담당(실) 통계: 적은 이름 그대로 · 기타 제외')

# =====================================================================================================
# R18. 12/4 의견: 담당(실) 칸 자리 고침 · 투어 팝업 다시 디자인(투어 수에 맞춰 크기) · 담당자 / 방문 업체 / 업종 카드를 오른쪽 끝까지 펼침
#      모두 채우면 [신청하기] 둘레에 번지는 테두리 · 참석자 전달 메일의 링크는 <> 로 감싸 끊기지 않게 · 내 신청 카드 / 큰 카드에 방문 업체명
# =====================================================================================================
B = 'scrBook'
EXT = 'gCategory = "external"'


def _ie(a, b):
    return f'=If({EXT}, {a}, {b})'


_S = 'If(gPurpose = "기타", 0, 52)'  # 목적 '기타' 직접 입력 칸은 기타를 골랐을 때만 자리를 차지


def _ies(a, b):
    return f'=If({EXT}, {a}, {b}) - {_S}'


def _row(lab, req, req_dx, x, y, w=None, inp=None, extra=()):
    geo(B, lab, x=x, y=y)
    geo(B, req, x=x + req_dx, y=y)
    if inp:
        geo(B, inp, x=x, y=y + 20, w=w)


# --- 담당자 카드 (왼쪽 612 → 오른쪽 끝 946 폭)
_row('lblHostName', 'lblHostNameReq', 32, 28, 746, 220, 'txtHostName')
_row('lblHostTitle', 'lblHostTitleReq', 32, 270, 746, 220, 'txtHostTitle')
_row('lblHostDivision', 'lblHostDivisionReq', 62, 512, 746, 220, 'txtHostDivision')
geo(B, 'lblHostDivisionRest', x=588, y=746, w=140)
_row('lblHostOrg', 'lblHostOrgReq', 77, 754, 746, 220, 'txtHostOrg')
_row('lblHostPhone', 'lblHostPhoneReq', 47, 28, 814, 220, 'txtHostPhone')
_row('lblHostEmail', 'lblHostEmailReq', 47, 270, 814, 704, 'txtHostEmail')
geo(B, 'lineHost', x=28, y=894, w=946)
# --- 방문 업체
geo(B, 'lblOrgH', y=910)
_row('lblCategory', 'lblCategoryReq', 67, 28, 946)
geo(B, 'btnCatInternal', x=28, y=968, w=150)
geo(B, 'btnCatExternal', x=184, y=968, w=150)
_row('lblClientType', 'lblClientTypeReq', 67, 370, 946)
geo(B, 'btnClientOld', x=370, y=968, w=110)
geo(B, 'btnClientNew', x=486, y=968, w=110)
geo(B, 'btnClientPartner', x=602, y=968, w=140)
_hx = _ie(774, 370)
geo(B, 'lblHeadcount', x=_hx, y=946)
geo(B, 'lblHeadcountReq', x=_ie(774 + 131, 370 + 131), y=946)
geo(B, 'txtHeadcount', x=_hx, y=968, w=200)
geo(B, 'lblHeadErr', x=_ie(674, 270), y=1008, w=300, h=16)
put_prop(B, 'lblHeadErr', 'Text', '="1~50명 사이 숫자로 입력해 주세요."', '예상 인원 오류 문구 짧게')
put_prop(B, 'lblHeadErr', 'Align', '=Align.Right', '예상 인원 오류: 칸 오른쪽 끝에 맞춤')
put_prop(B, 'lblHeadErr', 'Size', '=11', '예상 인원 오류 글자 크기')
_row('lblCompany', 'lblCompanyReq', 47, 28, 1028)
geo(B, 'txtCompany', x=28, y=1048, w='=If(gClientType = "파트너사 소개 고객", 456, 946)')
geo(B, 'lblCompany', w='=If(gClientType = "파트너사 소개 고객", 456, 946)')
_row('lblPartner', 'lblPartnerReq', 77, 502, 1028, 472, 'txtPartner')
geo(B, 'lblPartner', w=472)
geo(B, 'lblPartnerRest', x=593, y=1028, w=200)
# --- 참석자 이메일(담당자 카드 맨 아래)
geo(B, 'lineConsent', x=28, y=_ie(1108, 1032), w=946)
geo(B, 'lblAttMail', y=_ie(1124, 1048))
geo(B, 'lblAttMailHint', y=_ie(1126, 1050), w=754)
geo(B, 'txtAttMail', x=28, y=_ie(1148, 1072), w=946)
for c_ in ('shCardHost', 'cardHost'):
    geo(B, c_, h=_ie(518, 442))
# --- 업종 / 목적 / 언어 카드
for c_, dy in (('shCardBiz', 3), ('cardBiz', 0)):
    geo(B, c_, y=_ie(1224 + dy, 1148 + dy), h=_ies(486, 446))
geo(B, 'lblBizH', y=_ie(1240, 1164))
for c_ in ('lblIndustry', 'lblIndustryReq', 'lblIndustryRest'):
    geo(B, c_, y=1276)
geo(B, 'recIndMiss', x=22, y=1294, w=958, h=88)
geo(B, 'galIndustry', x=28, y=1298, w=946, h=80)
for c_ in ('lblPurpose', 'lblPurposeReq', 'lblPurposeRest'):
    geo(B, c_, y=_ie(1396, 1200))
geo(B, 'recPurMiss', x=22, y=_ie(1392, 1196), w=958, h=68)
geo(B, 'galPurpose', x=28, y=_ie(1418, 1222), w=946, h=40)
put_prop(B, 'galPurpose', 'WrapCount', '=5', '방문 목적 가로 5칸')
geo(B, 'txtPurOther', y=_ie(1464, 1268), w=460)
for c_ in ('lblLang', 'lblLangReq'):
    geo(B, c_, y=_ies(1508, 1312))
for c_ in ('btnLangKo', 'btnLangEn', 'btnLangZh', 'btnLangEtc', 'txtLangEtc', 'txtInterpLang'):
    geo(B, c_, y=_ies(1530, 1334))
geo(B, 'chkInterp', y=_ies(1532, 1336))
geo(B, 'lblComment', y=_ies(1584, 1388), w=500)
geo(B, 'txtComment', x=28, y=_ies(1606, 1410), w=946, h=_ie(80, 160))
put_prop(B, 'conBookPage', 'Height', _ies(1734, 1618), '입력 영역 높이')
geo(B, 'recTourFrame', h=_ies(1674, 1558))

# --- 투어 팝업 다시 디자인: 투어 수에 맞춰 크기가 변함 · 카드마다 색 동그라미(짧은 이름) · 이름 · 설명 · 시간 칩 · '선택 ›'
_ap = mfiles[yname('App')].decode('utf-8')
_oi = re.search(r'( *)OpenTours = Filter\(Tours, MtvEnabled \|\| !Mtv\);\n', _ap)
assert _oi
edit('App', _oi.group(0), _oi.group(0) + _oi.group(1) + '// [PA 전용] 투어 고르기 팝업 크기(투어 수에 맞춤) · 웹에는 없음\n'
     + _oi.group(1) + 'TpRows = RoundUp(CountRows(OpenTours) / 2, 0);\n'
     + _oi.group(1) + 'TpH = 112 + TpRows * 144 + If(MtvEnabled, 0, 40) + 20;\n'
     + _oi.group(1) + 'TpY = Round((768 - TpH) / 2, 0);\n', why='투어 팝업 크기 수식')
for c_ in ('cardTourPick', 'lblTpH', 'lblTpSub', 'btnTpClose', 'galTourPick', 'lblTpMtv'):
    delete(B, c_, f'투어 팝업 다시: {c_}')
V = '=gShowTourPick'
_tp = [
    rect('recTp', 10, X='=0', Y='=0', Width='=Parent.TemplateWidth - 12', Height='=132', Fill='=If(ThisItem.Id = gTour.Id, ColorFade(ThisItem.Color, 0.88), cSurface)',
         BorderColor='=If(ThisItem.Id = gTour.Id, ThisItem.Color, cLine)', BorderThickness='=If(ThisItem.Id = gTour.Id, 2, 1)', OnSelect='=Select(Parent)'),
    rect('recTpTop', 10, X='=0', Y='=0', Width='=Parent.TemplateWidth - 12', Height='=6', Fill='=ThisItem.Color', OnSelect='=Select(Parent)'),
    rect('recTpBadge', 10, X='=20', Y='=28', Width='=56', Height='=56', Fill='=ThisItem.Color', OnSelect='=Select(Parent)'),
    lbl('lblTpBadge', 10, Text='=ThisItem.Short', X='=20', Y='=28', Width='=56', Height='=56', Size='=11', Color='=cWhite', FontWeight='=FontWeight.Bold', Wrap='=false',
        Align='=Align.Center', PaddingLeft='=0', PaddingRight='=0', OnSelect='=Select(Parent)'),
    lbl('lblTpName', 10, Text='=ThisItem.Name', X='=92', Y='=22', Width='=Parent.TemplateWidth - 116', Height='=28', Size='=16', FontWeight='=FontWeight.Bold', Wrap='=false',
        OnSelect='=Select(Parent)'),
    lbl('lblTpDesc', 10, Text='=Substitute(ThisItem.Desc, ", " & ThisItem.Hours, "")', X='=92', Y='=52', Width='=Parent.TemplateWidth - 116', Height='=22', Size='=12',
        Color='=cInk2', Wrap='=false', OnSelect='=Select(Parent)'),
    rect('recTpChip', 10, X='=92', Y='=88', Width='=100', Height='=26', Fill='=ColorFade(ThisItem.Color, 0.86)', OnSelect='=Select(Parent)'),
    lbl('lblTpHours', 10, Text='=ThisItem.Hours', X='=92', Y='=88', Width='=100', Height='=26', Size='=12', Color='=ThisItem.Color', FontWeight='=FontWeight.Semibold', Wrap='=false',
        Align='=Align.Center', PaddingLeft='=0', PaddingRight='=0', OnSelect='=Select(Parent)'),
    lbl('lblTpGo', 10, Text='=If(ThisItem.Id = gTour.Id, "선택됨", "선택하기 ›")', X='=Parent.TemplateWidth - 132', Y='=88', Width='=108', Height='=26', Size='=13', Color='=ThisItem.Color',
        FontWeight='=FontWeight.Bold', Wrap='=false', Align='=Align.Right', PaddingRight='=0', OnSelect='=Select(Parent)'),
]
_pop = (rect('cardTourPick', 6, X='=283', Y='=TpY', Width='=800', Height='=TpH', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1', OnSelect='=false', Visible=V)
        + rect('recTpHead', 6, X='=283', Y='=TpY', Width='=800', Height='=6', Fill='=cPrimary', Visible=V)
        + lbl('lblTpH', 6, Text='="어떤 투어를 신청하시나요?"', X='=315', Y='=TpY + 28', Width='=600', Height='=34', Size='=20', FontWeight='=FontWeight.Bold', Wrap='=false', Visible=V)
        + lbl('lblTpSub', 6, Text='="투어를 고르면 그 투어로 갈 수 있는 날짜와 시간이 열립니다."', X='=315', Y='=TpY + 66', Width='=700', Height='=22', Size='=12', Color='=cInk2',
              Wrap='=false', Visible=V)
        + btn('btnTpClose', 6, '="✕"', X='=1035', Y='=TpY + 20', Width='=36', Height='=36', Size='=16', Visible='=gShowTourPick && !IsBlank(gTour.Id)',
              OnSelect='=Set(gShowTourPick, false)')
        + gal('galTourPick', 6, _tp,
              Items='=// [PA 전용] 투어 고르기 팝업(새 신청마다 먼저 뜸) · 웹은 맨 위 투어 칸에서 고름\nOpenTours',
              X='=303', Y='=TpY + 112', Width='=760', Height='=TpRows * 144', TemplateSize='=144', WrapCount='=2', Visible=V,
              OnSelect='=If(ThisItem.Id <> gTour.Id, Set(gTour, ThisItem); Set(gDate, Blank()); Set(gDateKey, ""); Set(gSlot, NoSlot)); Set(gShowTourPick, false)')
        + lbl('lblTpMtv', 6, Text='="시화MTV 투어는 준비 중입니다"', X='=315', Y='=TpY + 112 + TpRows * 144 + 6', Width='=600', Height='=22', Size='=12', Color='=cInk3', Wrap='=false',
              Visible='=gShowTourPick && !MtvEnabled'))
after(B, 'scrimTour', _pop, '투어 팝업 다시')

# --- [신청하기] 효과: 필수를 모두 채우면 버튼 둘레 테두리가 번져 나감(움직이는 그림)
edit('App', '// [PA 전용] 투어 고르기 팝업 크기(투어 수에 맞춤) · 웹에는 없음\n',
     '// [PA 전용] 신청하기 효과 그림(필수 항목을 모두 채우면 버튼 둘레가 번져 나감) · 웹은 같은 효과를 CSS 로\n' + _oi.group(1)
     + 'PulseSvg = "data:image/svg+xml;utf8," & EncodeUrl("<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 280 72\'>'
     + ''.join(f'<rect x=\'12\' y=\'12\' width=\'256\' height=\'48\' rx=\'2\' fill=\'none\' stroke=\'rgb(255,255,255)\' stroke-width=\'4\'>'
               f'<animate attributeName=\'x\' values=\'12;1;1\' dur=\'1.8s\' begin=\'{b}s\' repeatCount=\'indefinite\'/>'
               f'<animate attributeName=\'y\' values=\'12;1;1\' dur=\'1.8s\' begin=\'{b}s\' repeatCount=\'indefinite\'/>'
               f'<animate attributeName=\'width\' values=\'256;278;278\' dur=\'1.8s\' begin=\'{b}s\' repeatCount=\'indefinite\'/>'
               f'<animate attributeName=\'height\' values=\'48;70;70\' dur=\'1.8s\' begin=\'{b}s\' repeatCount=\'indefinite\'/>'
               f'<animate attributeName=\'stroke-opacity\' values=\'1;0;0\' dur=\'1.8s\' begin=\'{b}s\' repeatCount=\'indefinite\'/></rect>' for b in ('0', '0.9'))
     + '</svg>");\n' + _oi.group(1) + '// [PA 전용] 투어 고르기 팝업 크기(투어 수에 맞춤) · 웹에는 없음\n', why='신청하기 효과 그림 수식')
before(B, 'btnNext', img('imgNextPulse', 6, Image='=PulseSvg', X='=34', Y='=672', Width='=280', Height='=72',
                        Visible='=IsBlank(lblBookMissing.Text) && !gSaving  // [PA 전용] 필수 항목을 모두 채우면 신청하기 둘레 효과 · 웹은 CSS 효과'),
       '신청하기 효과')

# --- 참석자 전달 메일: 링크를 <> 로 감싸 메일 프로그램이 줄을 나눠도 한 링크로 이어지게, 링크는 한 줄에 혼자
_o = get_prop('scrDone', 'btnCopy', 'OnSelect')
assert 'Char(10) & gDoneLink))' in _o, _o
put_prop('scrDone', 'btnCopy', 'OnSelect', _o.replace('& Char(10) & gDoneLink))', '& Char(10) & Char(10) & "<" & gDoneLink & ">" & Char(10)))'), '전달 메일 링크: <> 로 감쌈')

# --- 내 신청: 카드는 방문 업체명이 먼저, 큰 카드는 업체명을 날짜 크기로
M = 'scrMy'
put_prop(M, 'lblMyCo', 'Text', '=ThisItem.Company', '내 신청 카드: 방문 업체명이 첫 줄')
put_prop(M, 'lblMyCo', 'Size', '=15', '내 신청 카드: 업체명 크게')
put_prop(M, 'lblMyCo', 'FontWeight', '=FontWeight.Bold', '내 신청 카드: 업체명 굵게')
put_prop(M, 'lblMyWhen', 'Text', '=ThisItem.TourName & ", " & Mid("일월화수목금토", Max(1, Weekday(ThisItem.VisitDate, StartOfWeek.Sunday)), 1) & " " & ThisItem.ScheduleText',
         '내 신청 카드: 둘째 줄 = 투어, 요일, 시간')
put_prop(M, 'lblMyWhen', 'Size', '=12', '내 신청 카드: 둘째 줄 크기')
put_prop(M, 'lblMyTour', 'Text', '=galMy.Selected.Company', '큰 카드: 방문 업체명')
put_prop(M, 'lblMyTour', 'Size', '=28', '큰 카드: 업체명은 날짜와 같은 크기')
put_prop(M, 'lblMyTour', 'FontWeight', '=FontWeight.Semibold', '큰 카드: 업체명 굵게')
put_prop(M, 'lblMyTour', 'Color', '=cInk0', '큰 카드: 업체명 색')
geo(M, 'lblMyTour', 52, 116, 640, 44)
geo(M, 'lblMyCoBig', 52, 160, 640, 44)
_ind = len(re.match(r'( *)- ', block(M, 'lblMyTour')).group(1))
after(M, 'tagMyDetail', lbl('lblMyTourName', _ind, Text='=galMy.Selected.TourName', X='=164', Y='=92', Width='=346', Height='=26', Size='=13',
                            Color='=Coalesce(LookUp(Tours, Id = galMy.Selected.Tour).Color, cInk2)', FontWeight='=FontWeight.Semibold', Wrap='=false'),
      '큰 카드: 투어 이름은 상태 옆에 작게')
log.append('R18 담당(실) 칸 · 투어 팝업 · 입력 영역 펼침 · 신청하기 효과 · 메일 링크 · 내 신청 업체명')

# =====================================================================================================
# R19. 12/4 의견: 신청하기 효과는 흰색(R18 수정) · 비어 있는 필수 칸은 연한 노랑 음영 + 노랑 테두리, 채우면 흰색으로
#      (신청 담당자 이름처럼 자동으로 들어간 칸은 처음부터 흰색이라 구분됨)
# =====================================================================================================
B = 'scrBook'
_ap = mfiles[yname('App')].decode('utf-8')
_cr = re.search(r'( *)cRedBg = ColorValue\("#FBF4F4"\);\n', _ap)
assert _cr
edit('App', _cr.group(0), _cr.group(0) + _cr.group(1) + '// [PA 전용] 비어 있는 필수 칸 음영 · 웹에는 없음\n' + _cr.group(1) + 'cReqBg = ColorValue("#FFF3D6");\n'
     + _cr.group(1) + 'cReqLine = ColorValue("#E0A03C");\n', why='필수 칸 음영 색')
_t = mfiles[yname(B)].decode('utf-8')
_n1 = len(re.findall(r'If\(gTried && ("[^"]+") in lblBookMissing\.Text, cRedBg, cSurface\)', _t))
_n2 = len(re.findall(r'If\(gTried && ("[^"]+") in lblBookMissing\.Text, cPrimary, cLine\)', _t))
assert _n1 >= 10 and _n2 >= 8, (_n1, _n2)
_t = re.sub(r'If\(gTried && ("[^"]+") in lblBookMissing\.Text, cRedBg, cSurface\)',
            r'If(\1 in lblBookMissing.Text, If(gTried, cRedBg, cReqBg), cSurface)  // [PA 전용] 비어 있는 필수 칸 음영 · 웹에는 없음', _t)
_t = re.sub(r'If\(gTried && ("[^"]+") in lblBookMissing\.Text, cPrimary, cLine\)',
            r'If(\1 in lblBookMissing.Text, If(gTried, cPrimary, cReqLine), cLine)', _t)
mfiles[yname(B)] = _t.encode('utf-8')
# 업종 · 방문 목적 고르는 줄: 안 골랐으면 처음부터 음영(눌러 보기 전에도)
put_prop(B, 'recIndMiss', 'Visible', '=gCategory = "external" && "업종" in lblBookMissing.Text', '업종 안 골랐으면 음영')
put_prop(B, 'recIndMiss', 'Fill', '=If(gTried, cRedBg, cReqBg)', '업종 음영 색')
put_prop(B, 'recPurMiss', 'Visible', '="방문 목적" in lblBookMissing.Text', '목적 안 골랐으면 음영')
put_prop(B, 'recPurMiss', 'Fill', '=If(gTried, cRedBg, cReqBg)', '목적 음영 색')
log.append('R19 필수 칸 음영 · 신청하기 효과 흰색')

# =====================================================================================================
# R20. 12/4 의견: 데이터 관리 > 관리자 명단 [+ 관리자 추가] · 담당 사이트는 목록에서 고름(코드 대신 권한 이름)
#      center = 메가와이즈센터 관리자 · lab = TDL Lab 관리자 · main = 메가와이즈센터 + TDL Lab 관리자(이전 방식) · mtv = 시화MTV 관리자 · hq = 통합 관리자(보기 전용) · data = 데이터 관리자
# =====================================================================================================
D = 'scrData'
_ap = mfiles[yname('App')].decode('utf-8')
_oi = re.search(r'( *)OpenTours = Filter\(Tours, MtvEnabled \|\| !Mtv\);\n', _ap)
assert _oi
edit('App', _oi.group(0), _oi.group(0) + _oi.group(1) + '// [PA 전용] 관리자 명단의 담당 사이트 목록(코드 → 권한 이름) · 웹에는 없음\n'
     + _oi.group(1) + 'AdminSiteChoices = Table(\n'
     + _oi.group(1) + '    {V: "", Value: "선택하세요"},\n'
     + _oi.group(1) + '    {V: "center", Value: "메가와이즈센터 관리자"},\n'
     + _oi.group(1) + '    {V: "lab", Value: "TDL Lab 관리자"},\n'
     + _oi.group(1) + '    {V: "main", Value: "메가와이즈센터 + TDL Lab 관리자 (이전 방식)"},\n'
     + _oi.group(1) + '    {V: "mtv", Value: "시화MTV 관리자"},\n'
     + _oi.group(1) + '    {V: "hq", Value: "통합 관리자 (전체 센터 보기 전용)"},\n'
     + _oi.group(1) + '    {V: "data", Value: "데이터 관리자 (이 화면 사용)"}\n'
     + _oi.group(1) + ');\n', why='관리자 담당 사이트 목록 수식')

# 입력 칸 → 목록
_sc = 'Trim(txtEfMSite.Text)'
_n = mfiles[yname(D)].decode('utf-8').count(_sc)
delete(D, 'txtEfMSite', '담당 사이트 직접 입력 칸 삭제')
_t = mfiles[yname(D)].decode('utf-8')
_n = _t.count(_sc)
assert _n >= 3, _n
_t = _t.replace(_sc, 'ddEfMSite.Selected.V').replace('Reset(txtEfMSite)', 'Reset(ddEfMSite)')
assert 'txtEfMSite' not in _t.replace('errEfMSite', '').replace('lblEfMSite', ''), 'txtEfMSite 남음'
mfiles[yname(D)] = _t.encode('utf-8')
_dd = ctl_yaml('ddEfMSite', 'Classic/DropDown@2.4.0', {
    'Default': '=Coalesce(LookUp(AdminSiteChoices, V = gDaOM.Site).Value, "선택하세요")',
    'Items': '=AdminSiteChoices  // [PA 전용] 담당 사이트는 목록에서 고름(권한 이름으로 보임) · 웹에는 없음',
    'X': '=829', 'Y': '=312', 'Width': '=330', 'Height': '=32',
    'BorderColor': '=If(Len(errEfMSite.Text) > 0, cRed, cLine)', 'BorderThickness': '=1',
    'ChevronBackground': '=cSurface', 'ChevronFill': '=cInk2', 'ChevronHoverBackground': '=cSoft', 'ChevronHoverFill': '=cInk',
    'Color': '=cInk', 'Fill': '=cSurface', 'Font': "=Font.'Segoe UI'", 'HoverColor': '=cInk', 'HoverFill': '=cSoft', 'PressedColor': '=cInk', 'PressedFill': '=cSoft',
    'SelectionColor': '=cInk', 'SelectionFill': '=cSoft', 'Size': '=13', 'Visible': '=gDaTab = 4 && gDaEdit && gDaPage = 1'}, 6)
after(D, 'errEfMSite', _dd, '담당 사이트 목록')
geo(D, 'errEfMSite', x=1087)
put_prop(D, 'errEfMSite', 'Text', '=If(IsBlank(ddEfMSite.Selected.V), "필수", "")', '담당 사이트 오류: 안 골랐을 때만')
put_prop(D, 'errEfMTitle', 'Text',
         '=If(Len(Trim(txtEfMTitle.Text)) = 0, "필수", If(!IsMatch(Trim(txtEfMTitle.Text), Match.Email), "메일 형식", '
         'If(IsBlank(gDaM.ID) && !IsBlank(LookUp(colDaAdm, Lower(Title) = Lower(Trim(txtEfMTitle.Text)) && Site = ddEfMSite.Selected.V)), "이미 있음", "")))',
         '메일 주소 오류: 형식, 같은 사이트 중복')
put_prop(D, 'txtEfMTitle', 'HintText', '="name@회사 메일 주소"', '메일 안내 글')
# 목록 줄: 코드 대신 권한 이름
put_prop(D, 'lblDaAdm2', 'Text', '=Coalesce(LookUp(AdminSiteChoices, V = ThisItem.Site).Value, "알 수 없는 값 (" & ThisItem.Site & ")")', '관리자 줄: 권한 이름')
# 추가 버튼 + 추가 저장
after(D, 'lblDaListH', btn('btnDaAdmNew', 6, '="+ 관리자 추가"', fill='=cPrimary', color='=cWhite', X='=190', Y='=232', Width='=130', Height='=32', Size='=13',
                           Visible='=gDaTab = 4 && varIsDataAdmin',
                           OnSelect='=Reset(chkDaAdv); Set(gDaM, Defaults(TourAdmins)); Set(gDaOM, {Title: "", Site: ""}); Set(gDaEdit, true); Set(gDaPage, 1); Set(gDaMsg, ""); '
                                    'Reset(txtEfMTitle); Reset(ddEfMSite)  // [PA 전용] 관리자 명단에 새 관리자 직접 추가 · 웹에는 없음'),
      '관리자 추가 단추')
geo(D, 'lblDaListH', w=170)
_so = get_prop(D, 'btnDaSaveM', 'OnSelect')
_k = 'IsBlank(LookUp(TourAdmins, ID = old.ID)),'
assert _so.count(_k) == 1
_add = ('IsBlank(old.ID),\n'
        'With({res: Patch(TourAdmins, Defaults(TourAdmins), {Title: Lower(Trim(txtEfMTitle.Text)), Site: ddEfMSite.Selected.V})},\n'
        '    If(IsEmpty(Errors(TourAdmins)),\n'
        '        IfError(Patch(DataAdminLog, Defaults(DataAdminLog), {Title: Lower(Trim(txtEfMTitle.Text)), ListName: "TourAdmins", Action: "추가", ItemId: res.ID, ActorEmail: Lower(User().Email), '
        'Changes: "추가: " & Lower(Trim(txtEfMTitle.Text)) & ", " & ddEfMSite.Selected.Value, BeforeJson: "", '
        'AfterJson: IfError(JSON({ID: res.ID, Title: res.Title, Site: res.Site}, JSONFormat.IgnoreUnsupportedTypes), "")}), '
        'Notify("변경 기록(DataAdminLog)을 남기지 못했습니다.", NotificationType.Warning));\n'
        '        Notify("관리자를 추가했습니다. 관리자 명단은 그 사람이 앱을 다시 열면 반영됩니다.", NotificationType.Success);\n'
        '        Set(gDaWorking, false);\n'
        '        Set(gDaEdit, false);\n'
        '        Select(btnDaFind),\n'
        '        Set(gDaMsg, "추가하지 못했습니다: " & Coalesce(Concat(Errors(TourAdmins), Column & " " & Message, " / "), "SharePoint 권한이나 입력값을 확인해 주세요.")); Notify(gDaMsg, NotificationType.Error);\n'
        '        Set(gDaWorking, false)\n'
        '    )\n'
        '),\n')
put_prop(D, 'btnDaSaveM', 'OnSelect', _so.replace(_k, _add + _k), '관리자 추가 저장')
# 머리 글: 추가 상태
_eh = get_prop(D, 'lblDaEdH', 'Text')
assert _eh.count('"관리자 명단 · " & gDaM.Title') == 1
put_prop(D, 'lblDaEdH', 'Text', _eh.replace('"관리자 명단 · " & gDaM.Title', 'If(IsBlank(gDaM.ID), "관리자 추가", "관리자 명단 · " & gDaM.Title)'), '머리 글: 추가')
_es = get_prop(D, 'lblDaEdSys', 'Text')
put_prop(D, 'lblDaEdSys', 'Text', '=If(gDaTab = 4 && IsBlank(gDaM.ID), "새 관리자, 저장하면 명단에 추가되고 변경 기록에 남습니다", ' + _es[1:] + ')', '시스템 줄: 추가')
log.append('R20 관리자 명단: 추가 · 담당 사이트 목록')

# =====================================================================================================
# R21. 12/4 규칙: 화면에 ... (말줄임)이 보이면 안 됨. 칸에 안 들어가는 글자는 칸 · 글자 크기 · 문구를 고쳐서 다 보이게
#      (고정 문구는 tools/check_src.py 의 글자 폭 점검이 빌드마다 확인, 글자에 … 를 직접 쓰는 것도 v3_nodots.py 가 지움)
# =====================================================================================================
B = 'scrBook'
# 투어 팝업 색 동그라미: '센터+Lab' 이 56 폭에서 센터+... 로 잘리던 것 → 72 폭, 오른쪽 글자는 그만큼 밀어 줌
geo(B, 'recTpBadge', w=72)
geo(B, 'lblTpBadge', w=72)
for c_ in ('lblTpName', 'lblTpDesc'):
    geo(B, c_, x=108, w='=Parent.TemplateWidth - 132')
for c_ in ('recTpChip', 'lblTpHours'):
    geo(B, c_, x=108)
put_prop(B, 'lblRule', 'Text', '="월, 수, 금 운영 (공휴일 제외), 당일과 다음 날은 신청 불가"', '운영 규칙: 칸에 맞게 짧게')
put_prop(B, 'lblHostDivisionRest', 'Text', '="(상위 조직)"', '담당(실) 안내: 칸에 맞게 짧게')
put_prop(B, 'txtHostDivision', 'HintText', '="CL운영담당 등"', '담당(실) 안내 글: 칸에 맞게 짧게')
edit('scrData', '"신청번호 또는 BLK-…"', '"신청번호 또는 BLK 번호"', why='안내 글에서 … 뺌')
edit('scrData', '"투어 코드 (lab/center…)"', '"투어 코드 (lab, center 등)"', why='안내 글에서 … 뺌')
put_prop('scrAdmin', 'lblBlkRule', 'Text', '="월, 수, 금 운영일만 막힘, 공휴일은 자동 휴무"', '막기 규칙: 짧게')
put_prop('scrCalendar', 'lblBlkRuleC', 'Text', '="월, 수, 금 운영일만 막힘, 공휴일은 자동 휴무"', '막기 규칙: 짧게')
put_prop('scrAdmin', 'lblEdStatusNote', 'Text', '="승인과 대기는 달력 시간을 막습니다"', '상태 안내: 한 줄에 다 보이게')
put_prop('scrData', 'lblDaDelWarn', 'Text', '="삭제 전 값은 [변경 기록]에 남습니다. 되돌리기는 직접 합니다"', '삭제 안내: 한 줄에 다 보이게')
put_prop('scrData', 'lblDlWarn', 'Text', '="연결하면 응답의 신청번호가 바뀌고 상태가 ""연결됨""이 됩니다. 이전 번호는 변경 기록에 남고 메일은 안 나갑니다."', '연결 안내: 한 줄에 다 보이게')
put_prop('scrCalendar', 'btnTfComb', 'Size', '=10', '투어 필터 단추 글자가 칸에 들어가게')
log.append('R21 말줄임 없애기: 투어 팝업 동그라미 · 안내 문구 · 두 줄 문구')

# =====================================================================================================
# R22. 신청 화면: 아래로 내려 달라는 깜빡임 안내 · 투어 언어(가이드 안내 언어 / 고객사 통역) 구분 · 글자 크기 한 단계 작게(v3_fontscale.py)
# =====================================================================================================
B = 'scrBook'
D_ = 74  # 언어 카드가 길어진 만큼 아래 칸을 내림

# --- 투어 언어: 윗줄 = 가이드가 안내할 언어(필수), 아랫줄 = 고객사가 통역을 직접 준비하는지(선택)
_L = _ies(1508, 1312)[1:]  # '=' 뺀 식


def _lo(dy):
    return f'={_L} + {dy}' if dy else f'={_L}'


put_prop(B, 'lblLang', 'Text', '="가이드 안내 언어"', '투어 언어: 윗줄 이름')
put_prop(B, 'lblLang', 'FontWeight', '=FontWeight.Semibold', '투어 언어: 윗줄 이름 굵게')
geo(B, 'lblLang', w=130)
geo(B, 'lblLangReq', x=130)
_ind_p = len(re.match(r'( *)- ', block(B, 'conBookPage')).group(1)) + 6
after(B, 'lblLangReq',
      lbl('lblLangHint', _ind_p, Text='="우리 가이드가 이 언어로 직접 안내합니다"', X='=156', Y=_lo(0), Width='=520', Height='=18', Size='=12', Color='=cInk3', Wrap='=false'), '투어 언어 설명')
before(B, 'chkInterp',
       lbl('lblInterpH', _ind_p, Text='="고객사 통역"', X='=28', Y=_lo(64), Width='=100', Height='=18', Size='=12', Color='=cInk2', FontWeight='=FontWeight.Semibold', Wrap='=false')
       + lbl('lblInterpHint', _ind_p, Text='="선택 항목입니다. 고객사에서 통역할 분이 함께 오면 체크해 주세요"', X='=104', Y=_lo(64), Width='=620', Height='=18', Size='=12', Color='=cInk3', Wrap='=false'),
       '고객사 통역 줄 머리말')
put_prop(B, 'chkInterp', 'Text', '="고객사에서 통역을 직접 준비해 옵니다"', '고객사 통역 체크 문구')
geo(B, 'chkInterp', x=28, y=_lo(88), w=340)
geo(B, 'txtInterpLang', x=380, y=_lo(86), w=230)
put_prop(B, 'txtInterpLang', 'HintText', '="방문객 언어 예 베트남어"', '통역 언어 칸 안내')
after(B, 'txtInterpLang',
      lbl('lblInterpNote', _ind_p,
          Text='=If(chkInterp.Value, "가이드는 위에서 선택한 언어로 안내하고, 고객사 통역이 방문객 언어로 전달합니다", "통역이 없으면 위에서 선택한 언어로 우리 가이드가 직접 안내합니다")  // [PA 전용] 가이드 안내 언어와 고객사 통역 구분 안내 · 웹은 같은 뜻을 두 줄로 따로 보여줌',
          X='=28', Y=_lo(128), Width='=900', Height='=18', Size='=12', Color='=cInk2', Wrap='=false'), '통역 안내 줄')
geo(B, 'lblComment', y=_ies(1584 + D_, 1388 + D_), w=500)
geo(B, 'txtComment', x=28, y=_ies(1606 + D_, 1410 + D_), w=946, h=_ie(80, 160))
put_prop(B, 'conBookPage', 'Height', _ies(1734 + D_, 1618 + D_), '입력 영역 높이')
geo(B, 'recTourFrame', h=_ies(1674 + D_, 1558 + D_))
for c_, dy in (('shCardBiz', 3), ('cardBiz', 0)):
    geo(B, c_, h=_ies(486 + D_, 446 + D_))
# 방문증 언어 줄: 통역 → 고객사 통역
put_prop(B, 'lblPassV3', 'Text', get_prop(B, 'lblPassV3', 'Text').replace('" (통역)"', '" (고객사 통역)"'), '방문증: 고객사 통역 표기')

# --- 아래로 내려 보라는 표시(신청 화면 · 예약 화면 같은 모양): 빨간 동그라미 안 아래 세모가 위아래로 움직이고 둘레가 번져 나감
#     스크롤 영역 안 첫 화면 맨 아래에 두어, 내리면 함께 올라가 사라짐 (Power Apps 는 스크롤 위치를 못 읽음)
_ap2 = mfiles[yname('App')].decode('utf-8')
_oi2 = re.search(r'( *)// \[PA 전용\] 투어 고르기 팝업 크기\(투어 수에 맞춤\)', _ap2)
assert _oi2
_an = 'dur=\'1.6s\' repeatCount=\'indefinite\''
edit('App', _oi2.group(0),
     _oi2.group(1) + '// 아래로 내려 보라는 표시(동그라미 안 아래 세모, 움직임) · 웹 ScrollDownHint 와 같은 모양\n'
     + _oi2.group(1) + 'ScrollSvg = "data:image/svg+xml;utf8," & EncodeUrl("<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 56 56\'>'
     + f'<circle cx=\'28\' cy=\'28\' r=\'18\' fill=\'none\' stroke=\'rgb(167,43,43)\' stroke-width=\'2\'>'
     + f'<animate attributeName=\'r\' values=\'18;27\' {_an}/><animate attributeName=\'stroke-opacity\' values=\'0.7;0\' {_an}/></circle>'
     + f'<g><animateTransform attributeName=\'transform\' type=\'translate\' values=\'0 -3;0 3;0 -3\' {_an}/>'
     + '<circle cx=\'28\' cy=\'28\' r=\'18\' fill=\'rgb(167,43,43)\'/><path d=\'M20 24 L36 24 L28 34 Z\' fill=\'white\'/></g></svg>");\n'
     + _oi2.group(0), why='아래로 표시 그림 수식')


def _last_child(screen, parent):
    b = block(screen, parent)
    ind = len(re.match(r'( *)- ', b).group(1)) + 6
    return re.findall(r'\n {%d}- (\w+):' % ind, b)[-1], ind


_lc, _li = _last_child(B, 'conBookPage')
after(B, _lc, img('imgScrollHint', _li, Image='=ScrollSvg', X='=481', Y='=654', Width='=56', Height='=56', Tooltip='="아래로 내려 더 입력해 주세요"',
                  Visible='=true  // 첫 화면 아래 가운데 아래로 표시, 내리면 함께 사라짐 · 웹과 같음'),
      '신청 화면 아래로 표시')
_lc, _li = _last_child('scrAdmin', 'conPageAd')
after('scrAdmin', _lc, img('imgAdmScrollHint', _li, Image='=ScrollSvg', X='=451', Y='=672', Width='=42', Height='=42', Tooltip='="아래에 예약 요청 목록이 있습니다"',
                           Visible='=true  // 달력 아래 예약 요청 목록이 있다는 아래로 표시, 내리면 함께 사라짐 · 웹과 같음'),
      '예약 화면 아래로 표시')
# 통계: 한 화면 아래로 이어지는 갤러리(galStatPage) 안 첫 화면 맨 아래에 같은 표시 (내리면 함께 올라가 사라짐)
_lc, _li = _last_child('scrStats', 'galStatPage')
after('scrStats', _lc, img('imgStatScrollHint', _li, Image='=ScrollSvg', X='=631', Y='=412', Width='=56', Height='=56', Tooltip='="아래로 내려 더 보세요"',
                           Visible='=true  // 통계 첫 화면 아래 가운데 아래로 표시, 내리면 함께 사라짐 · 웹과 같음'), '통계 아래로 표시')
log.append('R22 신청 화면: 스크롤 안내 깜빡임 · 투어 언어 두 줄 구분 · 방문증 고객사 통역')

# =====================================================================================================
# R23. 언슬롭 다듬기(12/7): 영문 대문자 머리말 → 한국어, 방문증 절취선(웹 신청 요약 카드와 같은 모양)
#      글자 크기는 그대로 둠 (작은 화면에서 만들고 큰 모니터에서 쓰는 앱이라 일부러 작게 맞춘 값)
# =====================================================================================================
put_prop('scrBook', 'lblPassCap', 'Text', '="방문증"', '방문증 머리말: 영문 대문자 대신 한국어')
put_prop('scrBook', 'lblPassCap', 'Size', '=10', '방문증 머리말 크기')
for k_, v_ in (('Fill', '=Color.Transparent'), ('BorderStyle', '=BorderStyle.Dashed'), ('BorderThickness', '=1'), ('BorderColor', '=RGBA(120, 128, 138, 1)')):
    put_prop('scrBook', 'recPassL4', k_, v_, f'방문증 절취선 {k_}')
log.append('R23 언슬롭: 방문증 머리말 한국어 · 절취선')

# =====================================================================================================
# R24. 12/7: 데이터 관리 > [설정 항목] 탭 (데이터 관리자만)
#      ① 업종 ② 방문 목적: 넣고 빼기 · 순서 · 사용 안 함 (삭제 대신, 지난 통계 보존). '기타' 는 잠금(항상 맨 끝)
#      ③ 쉬는 날: 앱에 든 2026~2045 공휴일 밖의 임시공휴일 · 선거일 · 회사 휴무 → 모든 투어 막힘 + 영업일 계산에 반영
#      ④ 가이드 명단: GuideRoster 추가 · 수정 · 삭제
#      새 SharePoint 목록 없이 기존 목록에 저장 (가져오기만으로 바로 동작):
#        선택 항목 = TourBusy 행 (MonthKey 'OPT', Kind '선택:업종' 등, Reason = 이름, CFrom = 순서, CTo = 1 사용 / 0 사용 안 함)
#        쉬는 날   = TourBusy 막힘 행 (Title 'HOL-yyyymmdd', 하루 전체 0~1440, Reason '공휴일 이름')
# =====================================================================================================
D = 'scrData'
V6 = 'gDaTab = 6'
_ap = mfiles[yname('App')].decode('utf-8')
_m = re.search(r'\n( *)Industries = \[', _ap)
assert _m
_i = _m.group(1)
edit('App', 'Industries = [', 'IndustriesBase = [', why='업종 기본 목록 이름')
edit('App', 'Purposes = [', 'PurposesBase = [', why='방문 목적 기본 목록 이름')
edit('App', '      HolidayKeys = Holidays;\n',
     _i + '// [PA 전용] 데이터 관리 설정 항목: 선택 항목과 쉬는 날을 TourBusy 에 두고 읽음 · 웹에는 없음\n'
     + _i + 'OptRows = Filter(TourBusy, MonthKey = "OPT");\n'
     + _i + 'Industries = With({o: Sort(Filter(OptRows, Kind = "선택:업종" && CTo = 1), CFrom)}, If(IsEmpty(o), IndustriesBase, ForAll(o, {Value: Reason})));\n'
     + _i + 'Purposes = With({o: Sort(Filter(OptRows, Kind = "선택:방문 목적" && CTo = 1), CFrom)}, If(IsEmpty(o), PurposesBase, ForAll(o, {Value: Reason})));\n'
     + _i + 'HolidayExtra = Filter(TourBusy, StartsWith(Title, "HOL-"));\n'
     + _i + 'HolidayKeys = Ungroup(Table({h: ShowColumns(Holidays, Value)}, {h: ForAll(HolidayExtra, {Value: DateKey})}), h);\n',
     why='선택 항목 · 쉬는 날 수식')
# 일정 막기 목록에는 선택 항목 행을 안 보임
_t = mfiles[yname(D)].decode('utf-8')
_o = 'Filter(TourBusy, StartsWith(Title, gDaQ))'
assert _t.count(_o) == 1
edit(D, _o, 'Filter(TourBusy, StartsWith(Title, gDaQ) && MonthKey <> "OPT")', why='일정 막기 목록: 선택 항목 행 뺌')

# --- 탭 6개로: 폭 212, 간격 9
for n_ in range(1, 6):
    geo(D, f'btnDaTab{n_}', x=24 + (n_ - 1) * 221, w=212)
_b5 = block(D, 'btnDaTab5')
_b6 = (_b5.replace('- btnDaTab5:', '- btnDaTab6:', 1).replace('gDaTab = 5', V6).replace('Set(gDaTab, 5)', 'Set(gDaTab, 6); Set(gSetTab, If(IsBlank(gSetTab), 1, gSetTab))')
       .replace('="변경 기록 " & CountRows(colDaLog) & "건" & Char(10) & "DataAdminLog"', '="설정 항목" & Char(10) & "선택 항목, 쉬는 날, 가이드"')
       .replace('X: =1088', 'X: =1129'))
assert '설정 항목' in _b6 and 'gSetTab' in _b6
after(D, 'btnDaTab5', _b6, '설정 항목 탭')

LOG = ('IfError(Patch(DataAdminLog, Defaults(DataAdminLog), {Title: $T, ListName: "$L", Action: "$A", ItemId: $I, ActorEmail: Lower(User().Email), Changes: $C, BeforeJson: "", AfterJson: ""}), '
       'Notify("변경 기록(DataAdminLog)을 남기지 못했습니다.", NotificationType.Warning))')


def _log(t, l, a, i, c):
    return LOG.replace('$T', t).replace('$L', l).replace('$A', a).replace('$I', i).replace('$C', c)


def _txt(name, x, y, w, hint, vis, default='=""', extra=None):
    p = {'Default': default, 'HintText': hint, 'X': f'={x}', 'Y': f'={y}', 'Width': f'={w}', 'Height': '=36', 'BorderColor': '=cLine', 'BorderThickness': '=1',
         'Color': '=If(IsBlank(Self.Text), cInk3, cInk)', 'Fill': '=cSurface', 'FocusedBorderColor': '=cInk', 'Font': "=Font.'Segoe UI'", 'HoverBorderColor': '=cInk3',
         'PaddingLeft': '=10', 'PaddingRight': '=10', 'RadiusBottomLeft': '=2', 'RadiusBottomRight': '=2', 'RadiusTopLeft': '=2', 'RadiusTopRight': '=2', 'Size': '=13',
         'Visible': vis}
    p.update(extra or {})
    return ctl_yaml(name, 'Classic/TextInput@2.3.2', p, 6)


K = 'If(gSetTab = 1, "선택:업종", "선택:방문 목적")'
OPT = f'{V6} && gSetTab < 3'
ERR_TB = 'Notify("저장하지 못했습니다. TourBusy 목록 편집 권한을 확인해 주세요.", NotificationType.Error)'

# --- 바탕 · 작은 탭 · 안내
_y = ''
_y += rect('recSetBg', 6, X='=0', Y='=224', Width='=1366', Height='=544', Fill='=cBg', Visible=f'={V6}')
for n_, (t_, x_) in enumerate((('업종', 40), ('방문 목적', 164), ('쉬는 날', 288), ('가이드 명단', 412)), 1):
    _y += btn(f'btnSetTab{n_}', 6, f'="{t_}"', fill=f'=If(gSetTab = {n_}, cInk, cSurface)', color=f'=If(gSetTab = {n_}, cWhite, cInk)', border='=cLine',
              X=f'={x_}', Y='=236', Width='=116', Height='=32', Size='=12', Visible=f'={V6}',
              OnSelect=f'=Set(gSetTab, {n_}); Set(gSetG, Blank()); Set(gSetDelAsk, false)  // [PA 전용] 설정 항목 작은 탭 · 웹에는 없음')
_y += lbl('lblSetSub', 6, Text='=Switch(gSetTab, 1, "신청 화면의 업종 목록입니다. 순서대로 보이고, 사용 안 함은 신청 화면에서만 숨습니다.", 2, "신청 화면의 방문 목적 목록입니다. 순서대로 보이고, 사용 안 함은 신청 화면에서만 숨습니다.", 3, "따로 쉬는 날 목록입니다. 넣은 날은 모든 투어가 막힙니다.", "투어 가이드 명단입니다. 가이드 배정 화면이 이 순서로 보여 줍니다.")',
          X='=540', Y='=242', Width='=786', Height='=20', Size='=12', Color='=cInk2', Wrap='=false', Visible=f'={V6}')
# --- 왼쪽 목록: 선택 항목 · 쉬는 날
_rows = (rect('recSoLine', 10, X='=0', Y='=43', Width='=620', Height='=1', Fill='=cLine')
         + lbl('lblSoName', 10, Text='=If(gSetTab = 3, ThisItem.DateKey & "   " & Substitute(ThisItem.Reason, "공휴일 ", ""), ThisItem.Reason)', X='=12', Y='=0', Width='=260', Height='=44', Size='=13',
               Color='=If(gSetTab < 3 && ThisItem.CTo <> 1, cInk3, cInk)', Wrap='=false')
         + lbl('lblSoState', 10, Text='=If(gSetTab = 3, Mid("일월화수목금토", Weekday(DateValue(ThisItem.DateKey)), 1) & "요일", If(ThisItem.CTo = 1, "사용 중", "사용 안 함"))',
               X='=280', Y='=0', Width='=90', Height='=44', Size='=12', Color='=If(gSetTab < 3 && ThisItem.CTo = 1, cGreen, cInk3)', Wrap='=false')
         + btn('btnSoUp', 10, '="▲"', border='=cLine', X='=380', Y='=8', Width='=36', Height='=28', Size='=11', Visible='=gSetTab < 3 && ThisItem.Reason <> "기타"',
               OnSelect='=With({m: ThisItem}, With({p: First(Sort(Filter(TourBusy, MonthKey = "OPT" && Kind = m.Kind && Reason <> "기타" && CFrom < m.CFrom), CFrom, SortOrder.Descending))}, '
                        'If(!IsBlank(p), Patch(TourBusy, p, {CFrom: m.CFrom}); Patch(TourBusy, m, {CFrom: p.CFrom}))))  // [PA 전용] 선택 항목 순서 올림 · 웹에는 없음')
         + btn('btnSoDn', 10, '="▼"', border='=cLine', X='=420', Y='=8', Width='=36', Height='=28', Size='=11', Visible='=gSetTab < 3 && ThisItem.Reason <> "기타"',
               OnSelect='=With({m: ThisItem}, With({p: First(Sort(Filter(TourBusy, MonthKey = "OPT" && Kind = m.Kind && Reason <> "기타" && CFrom > m.CFrom), CFrom))}, '
                        'If(!IsBlank(p), Patch(TourBusy, p, {CFrom: m.CFrom}); Patch(TourBusy, m, {CFrom: p.CFrom}))))  // [PA 전용] 선택 항목 순서 내림 · 웹에는 없음')
         + btn('btnSoTog', 10, '=If(ThisItem.CTo = 1, "사용 안 함", "다시 사용")', border='=cLine', X='=468', Y='=8', Width='=112', Height='=28', Size='=12',
               Visible='=gSetTab < 3 && ThisItem.Reason <> "기타"',
               OnSelect='=With({m: ThisItem}, Patch(TourBusy, m, {CTo: If(m.CTo = 1, 0, 1)}); '
                        + _log('m.Reason', 'TourBusy', '수정', 'm.ID', 'm.Kind & ": " & m.Reason & If(m.CTo = 1, " 사용 안 함", " 다시 사용")')
                        + ')  // [PA 전용] 선택 항목 사용 안 함 · 다시 사용 · 웹에는 없음')
         + lbl('lblSoLock', 10, Text='="항상 맨 끝"', X='=468', Y='=0', Width='=112', Height='=44', Size='=12', Color='=cInk3', Align='=Align.Center', Wrap='=false',
               Visible='=gSetTab < 3 && ThisItem.Reason = "기타"')
         + btn('btnSoDel', 10, '="삭제"', border='=cLine', X='=468', Y='=8', Width='=112', Height='=28', Size='=12', Visible='=gSetTab = 3',
               OnSelect='=With({m: ThisItem}, Remove(TourBusy, m); '
                        + _log('m.Title', 'TourBusy', '삭제', 'm.ID', '"쉬는 날 삭제: " & m.DateKey & " " & m.Reason')
                        + ')  // [PA 전용] 쉬는 날 삭제 · 웹에는 없음'))
_y += gal('galSetOpt', 6, _rows, Items='=If(gSetTab = 3, Sort(HolidayExtra, DateKey), Sort(Filter(OptRows, Kind = ' + K + '), CFrom))',
          X='=40', Y='=284', Width='=620', Height='=456', TemplateSize='=44', ShowScrollbar='=true', Visible=f'={V6} && gSetTab < 4')
_y += lbl('lblSetEmpty', 6, Text='=If(gSetTab = 3, "따로 넣은 쉬는 날이 없습니다.", "아직 앱에 들어 있는 기본 목록을 씁니다." & Char(10) & "오른쪽 단추로 이 목록을 불러오면 넣고 뺄 수 있습니다.")',
          X='=52', Y='=300', Width='=600', Height='=48', Size='=13', Color='=cInk2', Visible=f'={V6} && gSetTab < 4 && IsEmpty(galSetOpt.AllItems)')
# --- 왼쪽 목록: 가이드 명단
_grow = (rect('recSgSel', 10, X='=0', Y='=0', Width='=620', Height='=44', Fill='=If(!IsBlank(gSetG) && gSetG.ID = ThisItem.ID, cSel, Color.Transparent)')
         + rect('recSgLine', 10, X='=0', Y='=43', Width='=620', Height='=1', Fill='=cLine')
         + lbl('lblSgName', 10, Text='=ThisItem.Title & "  " & ThisItem.RankTitle', X='=12', Y='=0', Width='=260', Height='=44', Size='=13', Color='=cInk', Wrap='=false')
         + lbl('lblSgOp', 10, Text='=If(ThisItem.CanOperate = "Y", "투어 진행", "보조")', X='=300', Y='=0', Width='=120', Height='=44', Size='=12',
               Color='=If(ThisItem.CanOperate = "Y", cGreen, cInk3)', Wrap='=false')
         + lbl('lblSgOrd', 10, Text='="순서 " & ThisItem.SortOrder', X='=440', Y='=0', Width='=120', Height='=44', Size='=12', Color='=cInk3', Wrap='=false'))
_y += gal('galSetGd', 6, _grow, Items='=Sort(GuideRoster, SortOrder)', X='=40', Y='=284', Width='=620', Height='=456', TemplateSize='=44', ShowScrollbar='=true',
          Visible=f'={V6} && gSetTab = 4',
          OnSelect='=Set(gSetG, ThisItem); Set(gSetDelAsk, false); Reset(txtSgName); Reset(txtSgRank); Reset(chkSgOp); Reset(txtSgOrd)  // [PA 전용] 가이드 고르기 · 웹에는 없음')
# --- 오른쪽 카드
_y += rect('recSetCard', 6, X='=680', Y='=284', Width='=646', Height='=456', Fill='=cSurface', BorderColor='=cLine', BorderThickness='=1', Visible=f'={V6}')
_y += lbl('lblSetH', 6, Text='=Switch(gSetTab, 1, "업종 추가", 2, "방문 목적 추가", 3, "쉬는 날 추가", If(IsBlank(gSetG), "가이드 추가", "가이드 수정"))',
          X='=700', Y='=300', Width='=600', Height='=24', Size='=15', FontWeight='=FontWeight.Semibold', Color='=cInk', Wrap='=false', Visible=f'={V6}')
_y += lbl('lblSetNote', 6, Text='=Switch(gSetTab, 3, "2026~2045년 공휴일(설, 추석, 대체공휴일 포함)은 앱에 이미 들어 있습니다." & Char(10) & "여기에는 임시공휴일, 선거일, 회사 휴무처럼 따로 쉬는 날만 넣습니다.", '
          '4, "가이드 배정 화면의 명단입니다." & Char(10) & "사이트별로 나누려면 GuideRoster 목록에 Site 열을 먼저 추가해야 합니다.", '
          '"이름을 바꾸면 지난 신청 통계와 맞지 않게 됩니다." & Char(10) & "바꾸려면 새로 추가하고 이전 항목은 사용 안 함으로 두세요.")',
          X='=700', Y='=332', Width='=610', Height='=44', Size='=12', Color='=cInk2', Wrap='=true', Visible=f'={V6}')
# 선택 항목: 처음 불러오기 / 추가
_y += btn('btnSetSeed', 6, '="지금 쓰는 목록 불러오기"', fill='=cPrimary', color='=cWhite', X='=700', Y='=396', Width='=260', Height='=36', Size='=13',
          Visible=f'={OPT} && IsEmpty(galSetOpt.AllItems)',
          OnSelect='=With({k: ' + K + ', b: If(gSetTab = 1, IndustriesBase, PurposesBase)}, '
                   'ForAll(Sequence(CountRows(b)) As i, With({v: Index(b, i.Value).Value}, Patch(TourBusy, Defaults(TourBusy), {Title: "OPT-" & Text(Now(), "yymmddhhmmss") & "-" & i.Value, '
                   'DateKey: "OPT", MonthKey: "OPT", CFrom: If(v = "기타", 999, i.Value), CTo: 1, LFrom: -1, LTo: -1, MFrom: -1, MTo: -1, Kind: k, Reason: v}))); '
                   'If(IsEmpty(Errors(TourBusy)), ' + _log('k', 'TourBusy', '추가', '0', '"기본 목록 불러옴: " & k') + '; Notify("불러왔습니다. 이제 넣고 뺄 수 있습니다.", NotificationType.Success), '
                   + ERR_TB + '))  // [PA 전용] 앱 기본 목록을 TourBusy 로 옮김 · 웹에는 없음')
_y += _txt('txtSetVal', 700, 396, 440, '=If(gSetTab = 1, "새 업종 이름", "새 방문 목적 이름")', f'={OPT} && !IsEmpty(galSetOpt.AllItems)', extra={'MaxLength': '=30'})
_y += btn('btnSetAdd', 6, '="추가"', fill='=cPrimary', color='=cWhite', X='=1150', Y='=396', Width='=150', Height='=36', Size='=13',
          Visible=f'={OPT} && !IsEmpty(galSetOpt.AllItems)',
          OnSelect='=With({k: ' + K + ', v: Trim(txtSetVal.Text)}, If(Len(v) = 0, Notify("이름을 적어 주세요.", NotificationType.Error), '
                   '!IsBlank(LookUp(OptRows, Kind = k && Reason = v)), Notify("이미 있는 항목입니다.", NotificationType.Error), '
                   'With({res: Patch(TourBusy, Defaults(TourBusy), {Title: "OPT-" & Text(Now(), "yymmddhhmmss"), DateKey: "OPT", MonthKey: "OPT", '
                   'CFrom: Coalesce(Max(Filter(OptRows, Kind = k && Reason <> "기타"), CFrom), 0) + 1, CTo: 1, LFrom: -1, LTo: -1, MFrom: -1, MTo: -1, Kind: k, Reason: v})}, '
                   'If(IsEmpty(Errors(TourBusy)), ' + _log('v', 'TourBusy', '추가', 'res.ID', 'k & " 추가: " & v') + '; Reset(txtSetVal); '
                   'Notify("추가했습니다. 신청 화면에 바로 나옵니다.", NotificationType.Success), ' + ERR_TB + ')))) // [PA 전용] 선택 항목 추가 · 웹에는 없음')
# 쉬는 날 추가
_y += ctl_yaml('dpSetHol', 'Classic/DatePicker@2.6.0', {'X': '=700', 'Y': '=396', 'Width': '=200', 'Height': '=36', 'BorderColor': '=cLine', 'Color': '=cInk',
                                                       'DefaultDate': '=Today()', 'EndYear': '=2045', 'Fill': '=cSurface', 'Font': "=Font.'Segoe UI'", 'Size': '=13',
                                                       'StartYear': '=2026', 'Visible': f'={V6} && gSetTab = 3'}, 6)
_y += _txt('txtSetHolName', 910, 396, 230, '="이름 예 임시공휴일"', f'={V6} && gSetTab = 3', extra={'MaxLength': '=30'})
_y += btn('btnSetHolAdd', 6, '="추가"', fill='=cPrimary', color='=cWhite', X='=1150', Y='=396', Width='=150', Height='=36', Size='=13', Visible=f'={V6} && gSetTab = 3',
          OnSelect='=With({d: dpSetHol.SelectedDate, n: Trim(txtSetHolName.Text)}, With({k: Text(d, "yyyy-mm-dd")}, '
                   'If(IsBlank(d), Notify("날짜를 선택해 주세요.", NotificationType.Error), Len(n) = 0, Notify("이름을 적어 주세요.", NotificationType.Error), '
                   'k in HolidayKeys.Value, Notify("이미 쉬는 날로 들어 있습니다.", NotificationType.Error), '
                   '!IsBlank(LookUp(VisitRequests, DateKey = k && Status = "승인")), Notify("이날 승인된 예약이 있습니다. 예약을 먼저 처리해 주세요.", NotificationType.Error), '
                   'With({res: Patch(TourBusy, Defaults(TourBusy), {Title: "HOL-" & Text(d, "yyyymmdd"), DateKey: k, MonthKey: Text(d, "yyyy-mm"), CFrom: 0, CTo: 1440, LFrom: 0, LTo: 1440, '
                   'MFrom: 0, MTo: 1440, Kind: "막힘", Reason: "공휴일 " & n})}, If(IsEmpty(Errors(TourBusy)), '
                   + _log('res.Title', 'TourBusy', '추가', 'res.ID', '"쉬는 날 추가: " & k & " " & n') + '; Reset(txtSetHolName); '
                   'Notify("쉬는 날로 넣었습니다. 이날은 모든 투어가 막힙니다.", NotificationType.Success), ' + ERR_TB + ')))))  // [PA 전용] 쉬는 날 추가 · 웹은 공휴일을 해마다 계산')
# 가이드 명단 편집
G4 = f'{V6} && gSetTab = 4'
_y += _txt('txtSgName', 700, 396, 300, '="이름"', f'={G4}', default='=If(IsBlank(gSetG), "", gSetG.Title)', extra={'MaxLength': '=20'})
_y += _txt('txtSgRank', 1010, 396, 160, '="직책"', f'={G4}', default='=If(IsBlank(gSetG), "", gSetG.RankTitle)', extra={'MaxLength': '=20'})
_y += ctl_yaml('chkSgOp', 'Classic/CheckBox@2.1.0', {'Text': '="투어 진행 가능"', 'Default': '=If(IsBlank(gSetG), true, gSetG.CanOperate = "Y")', 'X': '=700', 'Y': '=446',
                                                    'Width': '=240', 'Height': '=32', 'CheckboxBackgroundFill': '=If(Self.Value, cPrimary, cWhite)', 'CheckboxBorderColor': '=cInk3',
                                                    'CheckmarkFill': '=cWhite', 'Color': '=cInk', 'Font': "=Font.'Segoe UI'", 'Size': '=13', 'Visible': f'={G4}'}, 6)
_y += _txt('txtSgOrd', 1010, 444, 160, '="순서 숫자"', f'={G4}', default='=If(IsBlank(gSetG), "", Text(gSetG.SortOrder))', extra={'Format': '=TextFormat.Number'})
_y += btn('btnSgNew', 6, '="새 가이드"', border='=cLine', X='=700', Y='=500', Width='=130', Height='=36', Size='=13', Visible=f'={G4}',
          OnSelect='=Set(gSetG, Blank()); Set(gSetDelAsk, false); Reset(txtSgName); Reset(txtSgRank); Reset(chkSgOp); Reset(txtSgOrd)  // [PA 전용] 새 가이드 칸 비움 · 웹에는 없음')
_GV = '{Title: n, RankTitle: r, CanOperate: If(chkSgOp.Value, "Y", "N"), SortOrder: '
_y += btn('btnSgSave', 6, '="저장"', fill='=cPrimary', color='=cWhite', X='=840', Y='=500', Width='=130', Height='=36', Size='=13', Visible=f'={G4}',
          OnSelect='=With({n: Trim(txtSgName.Text), r: Trim(txtSgRank.Text), o: Value(txtSgOrd.Text)}, If(Len(n) = 0, Notify("이름을 적어 주세요.", NotificationType.Error), '
                   'With({res: If(IsBlank(gSetG), Patch(GuideRoster, Defaults(GuideRoster), ' + _GV + 'Coalesce(o, CountRows(GuideRoster) + 1)}), '
                   'Patch(GuideRoster, LookUp(GuideRoster, ID = gSetG.ID), ' + _GV + 'Coalesce(o, gSetG.SortOrder)}))}, '
                   'If(IsEmpty(Errors(GuideRoster)), ' + _log('n', 'GuideRoster', 'If(IsBlank(gSetG), "추가", "수정")', 'res.ID', '"가이드 " & n & " " & r & If(chkSgOp.Value, " 진행", " 보조")')
                   .replace('Action: "If(IsBlank(gSetG), "추가", "수정")"', 'Action: If(IsBlank(gSetG), "추가", "수정")')
                   + '; Set(gSetG, res); Notify("저장했습니다. 가이드 배정 화면을 다시 열면 반영됩니다.", NotificationType.Success), '
                   'Notify("저장하지 못했습니다. GuideRoster 목록 편집 권한을 확인해 주세요.", NotificationType.Error)))))  // [PA 전용] 가이드 명단 저장 · 웹은 가이드 명단 파일')
_y += btn('btnSgDel', 6, '=If(gSetDelAsk, "정말 삭제", "삭제")', fill='=If(gSetDelAsk, cRed, cSurface)', color='=If(gSetDelAsk, cWhite, cRed)', border='=cLine',
          X='=980', Y='=500', Width='=130', Height='=36', Size='=13', Visible=f'={G4} && !IsBlank(gSetG)',
          OnSelect='=If(!gSetDelAsk, Set(gSetDelAsk, true), With({m: gSetG}, Remove(GuideRoster, LookUp(GuideRoster, ID = m.ID)); '
                   + _log('m.Title', 'GuideRoster', '삭제', 'm.ID', '"가이드 삭제: " & m.Title')
                   + '; Set(gSetG, Blank()); Set(gSetDelAsk, false); Reset(txtSgName); Reset(txtSgRank); Reset(chkSgOp); Reset(txtSgOrd)))  // [PA 전용] 가이드 삭제(두 번 눌러 확인) · 웹에는 없음')
_scr = mfiles[yname(D)].decode('utf-8')
_last = re.findall(r'\n {6}- (\w+):\n', _scr)[-1]
after(D, _last, _y, '설정 항목 화면')
log.append('R24 데이터 관리 설정 항목: 업종, 방문 목적, 쉬는 날, 가이드 명단')

# =====================================================================================================
# R25. 12/7: 아래로 표시를 조용한 글자 알약으로 (흰 바탕 · 얇은 테두리 · 진회색 글자 · 얇은 꺾쇠)
#      빨강은 [신청하기] 에만. 꺾쇠는 처음에 두 번만 살짝 끄덕이고 멈춤. 스크롤 영역 안이라 내리면 함께 사라짐 (웹 ScrollDownHint 와 같은 모양)
# =====================================================================================================
_ap = mfiles[yname('App')].decode('utf-8')
_m = re.search(r'ScrollSvg = "data:image/svg\+xml;utf8," & EncodeUrl\(".*?"\);\n', _ap)
assert _m
edit('App', _m.group(0),
     'ScrollSvg = "data:image/svg+xml;utf8," & EncodeUrl("<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 16 16\'>'
     '<path d=\'M4 6 L8 10 L12 6\' fill=\'none\' stroke=\'rgb(83,74,71)\' stroke-width=\'1.5\' stroke-linecap=\'round\' stroke-linejoin=\'round\'>'
     '<animateTransform attributeName=\'transform\' type=\'translate\' values=\'0 0;0 2.5;0 0\' dur=\'0.9s\' begin=\'0.6s\' repeatCount=\'2\'/></path></svg>");\n',
     why='아래로 표시: 얇은 꺾쇠, 두 번만 끄덕임')


def _pill(screen, parent, old, pre, x, y, w, text, tip):
    delete(screen, old, f'아래로 표시 바꿈: {old}')
    lc, li = _last_child(screen, parent)
    y_ = (btn(f'btn{pre}Hint', li, text, border='=cLine', X=f'={x}', Y=f'={y}', Width=f'={w}', Height='=36', Size='=12', FontWeight='=FontWeight.Normal',
              Color='=cInk2', HoverColor='=cInk2', HoverFill='=cSurface', PressedFill='=cSurface', PaddingLeft='=16', PaddingRight='=36',
              RadiusTopLeft='=18', RadiusTopRight='=18', RadiusBottomLeft='=18', RadiusBottomRight='=18', Tooltip=f'="{tip}"',
              OnSelect='=false  // 첫 화면 아래 가운데 아래로 표시(글자 알약), 내리면 함께 사라짐 · 웹 ScrollDownHint 와 같음')
          + img(f'img{pre}Hint', li, Image='=ScrollSvg', X=f'={x + w - 32}', Y=f'={y + 10}', Width='=16', Height='=16'))
    after(screen, lc, y_, f'아래로 표시 글자 알약: {pre}')


_pill('scrBook', 'conBookPage', 'imgScrollHint', 'Book', 349, 664, 320,
      '=If(IsBlank(lblBookMissing.Text), "아래에서 신청하기를 눌러 주세요", "아래에 입력할 항목이 " & CountRows(Split(lblBookMissing.Text, " · ")) & "개 더 있습니다")',
      '아래로 내려 더 입력해 주세요')
_pill('scrAdmin', 'conPageAd', 'imgAdmScrollHint', 'Adm', 362, 674, 220, '="아래에 예약 요청 목록"', '아래로 내리면 예약 요청 목록이 있습니다')
_pill('scrStats', 'galStatPage', 'imgStatScrollHint', 'Stat', 549, 424, 220, '="아래로 더 보기"', '아래로 내려 더 보세요')
log.append('R25 아래로 표시: 조용한 글자 알약')

# =====================================================================================================
# R26. 12/8: 시작 화면 · 투어 고르기 1x3 · ④ 카드 소제목 위계와 간격 · 왼쪽 신청 요약 카드(방문증 모양) · 내 신청 달력 색 오류
# =====================================================================================================
import base64 as _b64r
_logo_l = _b64r.b64encode(open(os.path.join(_TOOLS, '..', '..', '..', 'public', 'tdl-logo-light.png'), 'rb').read()).decode()


# 12/14 시작 화면 로고는 LAB 줄을 뺀 TDL 글자만 (이 앱은 TDL Lab 만이 아니라 3개 센터 방문 예약이라서). public/tdl-logo-light.png 의 위 162 줄을 자른 것
_logo_w = _b64r.b64encode(open(os.path.join(_TOOLS, 'templates', 'tdl-wordmark-light.png'), 'rb').read()).decode()


def _svg_uri(svg):
    return 'data:image/svg+xml;base64,' + _b64r.b64encode(svg.encode('utf-8')).decode()


# ---------- 1) 시작 화면 scrIntro (Src/scrIntro.pa.yaml 을 그대로 넣음) ----------
_intro = ("<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' viewBox='0 0 480 200'>"
          "<g opacity='0'><animate attributeName='opacity' from='0' to='1' dur='0.6s' fill='freeze'/>"
          "<animateTransform attributeName='transform' type='translate' from='0 8' to='0 0' dur='0.6s' fill='freeze'/>"
          f"<image x='150' y='40' width='180' height='49' href='data:image/png;base64,{_logo_w}' xlink:href='data:image/png;base64,{_logo_w}'/></g>"
          "<line x1='150' y1='132' x2='330' y2='132' stroke='rgb(255,255,255)' stroke-opacity='0.14' stroke-width='2' stroke-linecap='round'/>"
          "<line x1='150' y1='132' x2='330' y2='132' stroke='rgb(255,138,128)' stroke-width='2' stroke-linecap='round' stroke-dasharray='180' stroke-dashoffset='180'>"
          "<animate attributeName='stroke-dashoffset' from='180' to='0' begin='0.3s' dur='1.5s' calcMode='spline' keyTimes='0;1' keySplines='0.4 0 0.2 1' fill='freeze'/></line>"
          "</svg>")
_bandA = ("<svg xmlns='http://www.w3.org/2000/svg' xmlns:xlink='http://www.w3.org/1999/xlink' viewBox='0 0 300 64'>"
          "<rect x='126' y='10' width='48' height='8' rx='4' fill='rgb(247,246,245)'/>"
          f"<image x='22' y='30' width='70' height='19' href='data:image/png;base64,{_logo_w}' xlink:href='data:image/png;base64,{_logo_w}'/>"
          "<rect x='22' y='62' width='256' height='2' fill='rgb(167,43,43)'/></svg>")
_ap = mfiles[yname('App')].decode('utf-8')
_m = re.search(r'\n( *)TpRows = [^\n]*\n', _ap)
_ind = _m.group(1)
edit('App', _m.group(0), '\n' + _ind + '// [PA 전용] 시작 화면 그림(로고가 떠오르고 준비 막대가 한 번 참) · 웹에는 없음\n'
     + _ind + f'IntroSvg = "{_svg_uri(_intro)}";\n'
     + _ind + '// 왼쪽 신청 요약 카드 머리(목걸이 구멍 + 흰 로고 + 빨간 줄, 방문증 모양) · 웹 신청 요약 카드는 위 빨간 띠\n'
     + _ind + f'PassBand = "{_svg_uri(_bandA)}";\n'
     + _ind + 'TpRows = RoundUp(CountRows(OpenTours) / 3, 0);\n', why='시작 화면 · 신청 요약 머리 그림, 투어 팝업 3열')
edit('App', 'TpH = 112 + TpRows * 144 + If(MtvEnabled, 0, 40) + 20;', 'TpH = 112 + TpRows * 200 + If(MtvEnabled, 0, 40) + 20;', why='투어 팝업 높이 (3열 카드)')
_t = mfiles[yname('App')].decode('utf-8')
_sm = re.search(r'StartScreen: \|-\n( *)=(.*), scrBook\)\n', _t)
assert _sm, 'StartScreen'
edit('App', _sm.group(0), _sm.group(0).replace(', scrBook)\n', ', scrIntro)  // [PA 전용] 처음엔 시작 화면 · 웹에는 없음\n'), why='시작 화면부터')
# 화면 파일 추가 + 화면 순서 맨 앞
_iname = next(n for n in ms_order if n.replace('\\', '/') == 'Src/scrBook.pa.yaml').replace('scrBook', 'scrIntro')
ms_order.insert(ms_order.index(yname('scrBook')), _iname)
mfiles[_iname] = open(os.path.join(OUR_SRC, 'scrIntro.pa.yaml'), 'rb').read()
_en = next(n for n in ms_order if n.replace('\\', '/') == 'Src/_EditorState.pa.yaml')
_es = mfiles[_en].decode('utf-8')
assert '    - scrBook\n' in _es
mfiles[_en] = _es.replace('    - scrBook\n', '    - scrIntro\n    - scrBook\n', 1).encode('utf-8')
_tj = json.loads(mfiles[tpl_name].decode('utf-8-sig'))
if not any(t['Name'] == 'timer' for t in _tj['UsedTemplates']):
    _tj['UsedTemplates'].append(json.load(open(os.path.join(_TOOLS, 'templates', 'timer_2.1.0.json'), encoding='utf-8')))
    mfiles[tpl_name] = (b'\xef\xbb\xbf' if _bom else b'') + json.dumps(_tj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
log.append('scrIntro 시작 화면 추가 (화면 순서 맨 앞, 타이머 부품 등록)')

# ---------- 2) 투어 고르기 팝업: 2열 → 3열(1x3) ----------
B = 'scrBook'
geo(B, 'cardTourPick', x=183, w=1000)
geo(B, 'recTpHead', x=183, w=1000)
geo(B, 'lblTpH', x=215)
geo(B, 'lblTpSub', x=215)
geo(B, 'btnTpClose', x=1131)
geo(B, 'galTourPick', x=203, w=960)
put_prop(B, 'galTourPick', 'Height', '=TpRows * 200', '투어 칸 높이')
put_prop(B, 'galTourPick', 'TemplateSize', '=200', '투어 칸 높이')
put_prop(B, 'galTourPick', 'WrapCount', '=3', '투어 3열')
geo(B, 'lblTpMtv', x=215)
put_prop(B, 'lblTpMtv', 'Y', '=TpY + 112 + TpRows * 200 + 6', '준비 중 안내 위치')
_TW = 'Parent.TemplateWidth - 16'
for c, x, y, w, h in (('recTp', 0, 0, f'{_TW}', 188), ('recTpTop', 0, 0, f'{_TW}', 6), ('recTpBadge', 20, 26, 64, 40), ('lblTpBadge', 20, 26, 64, 40),
                      ('recTpChip', f'{_TW} - 104', 33, 84, 26), ('lblTpHours', f'{_TW} - 104', 33, 84, 26),
                      ('lblTpName', 20, 84, f'{_TW} - 40', 28), ('lblTpDesc', 20, 114, f'{_TW} - 40', 22), ('lblTpGo', 20, 150, f'{_TW} - 40', 26)):
    for k, v in (('X', x), ('Y', y), ('Width', w), ('Height', h)):
        put_prop(B, c, k, f'={v}', f'투어 칸 세로 배치: {c}')
put_prop(B, 'lblTpGo', 'Align', '=Align.Left', '선택하기 왼쪽 정렬')

# ---------- 3) ④ 업종 · 방문 목적 · 투어 언어 카드: 소제목 위계 · 설명은 아랫줄 · 묶음 사이 간격과 구분선 ----------
def _tw26(t, s, bold=True):
    """글자 폭 추정(px): 한글 1자 ≈ 0.98em = 1.31 × pt (18절과 같은 기준)"""
    w = 0
    for ch in t:
        w += 1.31 if '가' <= ch <= '힣' else (0.37 if ch == ' ' else (0.45 if ch in '()' else 0.72))
    return int(w * s * (1.04 if bold else 1) + 0.5)


EXT = 'gCategory = "external"'
P = ' - If(gPurpose = "기타", 0, 44)'


def _y26(y, after_pur=False, ext_only=False):
    base = f'={y}' if ext_only else f'=If({EXT}, {y}, {y - 238})'
    return base + (P if after_pur else '')


HS = 14   # 소제목 글자 크기(빌드 뒤 13)
_hint = dict(Size='=12', Color='=cInk2', Wrap='=false', Height='=18', X='=28', Width='=946', FontWeight='=FontWeight.Normal')
for nm in ('shCardBiz', 'cardBiz'):
    put_prop(B, nm, 'Height', f'=If({EXT}, 804, 722){P}', '④ 카드 높이')
put_prop(B, 'conBookPage', 'Height', f'=If({EXT}, 2052, 1894){P}', '신청 화면 길이')
# 12/10: 투어 색 틀이 ④ 카드(cardBiz) 끝 + 16 까지 내려오게 (카드 높이를 바꿔도 따라감)
put_prop(B, 'recTourFrame', 'Height', '=cardBiz.Y + cardBiz.Height + 16 - Self.Y', '투어 색 틀 높이')


def _head(name, req, text, y, err_key=None):
    put_prop(B, name, 'Text', f'="{text}"', f'{name} 소제목')
    put_prop(B, name, 'Y', y, f'{name} 위치')
    put_prop(B, name, 'X', '=28', f'{name} 위치')
    put_prop(B, name, 'Height', '=22', f'{name} 높이')
    put_prop(B, name, 'Size', f'={HS}', f'{name} 소제목 크기')
    w = _tw26(text, HS - 1)
    put_prop(B, name, 'Width', f'={w + 4}', f'{name} 폭')
    if err_key:
        put_prop(B, name, 'FontWeight', f'=If(gTried && "{err_key}" in lblBookMissing.Text, FontWeight.Bold, FontWeight.Semibold)', f'{name} 굵게')
        put_prop(B, name, 'Color', f'=If(gTried && "{err_key}" in lblBookMissing.Text, cPrimary, cInk)', f'{name} 색')
    else:
        put_prop(B, name, 'FontWeight', '=FontWeight.Semibold', f'{name} 굵게')
        put_prop(B, name, 'Color', '=cInk', f'{name} 색')
    if req:
        for k, v in (('X', f'={28 + w + 4}'), ('Y', y), ('Height', '=22'), ('Size', f'={HS}')):
            put_prop(B, req, k, v, f'{req} 위치')
    return 28 + w + 10


def _hint_lbl(name, text, y, exists=True, after_ctl=None, vis=None):
    props = dict(_hint, Text=f'="{text}"', Y=y)
    if vis:
        props['Visible'] = vis
    if exists:
        for k, v in props.items():
            put_prop(B, name, k, v, f'{name} 설명 아랫줄')
    else:
        after(B, after_ctl, lbl(name, _ind_b, **props), f'{name} 설명 줄')


def _opt(name, x, y, after_ctl):
    after(B, after_ctl, lbl(name, _ind_b, Text='="(선택)"', X=f'={x}', Y=y, Width='=60', Height='=22', Size='=13', Color='=cInk3', Wrap='=false'), f'{name} (선택) 표시')


_ind_b = len(re.match(r'( *)- ', block(B, 'lblIndustry')).group(1))
# 업종 (고객 방문만)
_head('lblIndustry', 'lblIndustryReq', '업종', _y26(1284, ext_only=True), '업종')
_hint_lbl('lblIndustryRest', '주 업종 한 가지만 선택해 주세요', _y26(1308, ext_only=True))
geo(B, 'galIndustry', y=1334)
geo(B, 'recIndMiss', y=1330)
# 방문 목적
_head('lblPurpose', 'lblPurposeReq', '방문 목적', _y26(1446), '방문 목적')
_hint_lbl('lblPurposeRest', '가장 가까운 한 가지만 선택해 주세요', _y26(1470))
put_prop(B, 'galPurpose', 'Y', _y26(1496), '방문 목적 칩 위치')
put_prop(B, 'recPurMiss', 'Y', _y26(1492), '방문 목적 강조는 칩 줄만 (제목을 덮지 않게)')
put_prop(B, 'recPurMiss', 'Height', '=48', '방문 목적 강조 높이')
put_prop(B, 'txtPurOther', 'Y', _y26(1544), '기타 목적 칸 위치')
# 가이드 안내 언어
_head('lblLang', 'lblLangReq', '가이드 안내 언어', _y26(1620, True))
_hint_lbl('lblLangHint', '우리 가이드가 이 언어로 직접 안내합니다', _y26(1644, True))
for c in ('btnLangKo', 'btnLangEn', 'btnLangZh', 'btnLangEtc', 'txtLangEtc'):
    put_prop(B, c, 'Y', _y26(1670, True), f'{c} 위치')
# 고객사 통역 (선택)
_ox = _head('lblInterpH', None, '고객사 통역', _y26(1746, True))
_opt('lblInterpOpt', _ox - 4, _y26(1746, True), 'lblInterpH')
_hint_lbl('lblInterpHint', '고객사에서 통역할 분이 함께 오면 체크해 주세요', _y26(1770, True))
put_prop(B, 'chkInterp', 'Y', _y26(1796, True), '통역 체크 위치')
put_prop(B, 'txtInterpLang', 'Y', _y26(1794, True), '통역 언어 칸 위치')
put_prop(B, 'lblInterpNote', 'Y', _y26(1838, True), '통역 안내 위치')
# 고객사 물성 및 관심 설비 사전 정보 (선택)
_ox = _head('lblComment', None, '고객사 물성 및 관심 설비 사전 정보', _y26(1896, True))
_opt('lblCommentOpt', _ox - 4, _y26(1896, True), 'lblComment')
put_prop(B, 'txtComment', 'Y', _y26(1924, True), '사전 정보 칸 위치 (설명은 칸 안 안내 글자)')
# 묶음 사이 얇은 구분선 (업종 아래는 고객 방문만)
_divs = (('lineBiz1', _y26(1426, ext_only=True), f'={EXT}'), ('lineBiz2', _y26(1600, True), None), ('lineBiz3', _y26(1726, True), None), ('lineBiz4', _y26(1876, True), None))
for nm, y, vis in _divs:
    p_ = dict(X='=28', Y=y, Width='=946', Height='=1', Fill='=cLine')
    if vis:
        p_['Visible'] = vis
    after(B, 'lblCommentOpt', rect(nm, _ind_b, **p_), f'④ 카드 구분선 {nm}')
# 참석자 이메일 (선택): 같은 모양으로
put_prop(B, 'lblAttMail', 'Text', '="참석자 이메일"', '참석자 이메일 소제목')
put_prop(B, 'lblAttMail', 'Size', f'={HS}', '소제목 크기')
_w = _tw26('참석자 이메일', HS - 1)
put_prop(B, 'lblAttMail', 'Width', f'={_w + 4}', '소제목 폭')
_ia = len(re.match(r'( *)- ', block(B, 'lblAttMail')).group(1))
after(B, 'lblAttMail', lbl('lblAttMailOpt', _ia, Text='="(선택)"', X=f'={28 + _w + 6}', Y=get_prop(B, 'lblAttMail', 'Y'), Width='=60', Height='=20', Size='=13',
                           Color='=cInk3', Wrap='=false'), '참석자 이메일 (선택) 표시')
put_prop(B, 'lblAttMailHint', 'X', f'={28 + _w + 6 + 60}', '참석자 이메일 설명 위치')
put_prop(B, 'lblAttMailHint', 'Width', f'={946 - _w - 66}', '참석자 이메일 설명 폭')

# ---------- 4) 왼쪽 신청 요약 카드: 방문증 모양 머리(목걸이 구멍 · 흰 로고 · 빨간 줄) + 제목 '신청 요약' ----------
_ip = len(re.match(r'( *)- ', block(B, 'lblPassCap')).group(1))
after(B, 'lblPassCap', img('imgPassBand', _ip, Image='=PassBand', X='=24', Y='=72', Width='=300', Height='=64', Tooltip='="TDL Lab 방문 신청 요약"')
      + lbl('lblPassTitle', _ip, Text='="신청 요약"', X='=150', Y='=96', Width='=152', Height='=26', Size='=15', FontWeight='=FontWeight.Semibold',
            Color='=RGBA(255, 255, 255, 1)', Align='=Align.Right', Wrap='=false'), '신청 요약 머리')
delete(B, 'lblPassCap', '방문증 작은 글자 삭제 (머리 제목으로)')
for c in ('lblPassTour', 'lblPassTourSub', 'lblPassDate', 'lblPassTime') + tuple(f'{a}{i}' for i in range(5) for a in ('lblPassK', 'lblPassV', 'recPassL')):
    geo(B, c, y=int(get_prop(B, c, 'Y').lstrip('=')) + 42)
geo(B, 'recPassMiss', y=476, h=118)
geo(B, 'lblPassMissH', y=486)
geo(B, 'lblPassMiss', y=508, h=80)

# ---------- 5) 내 신청 미니 달력: 목록과 같은 날짜(VisitDate) · 취소 · 거절은 칠하지 않음 ----------
M = 'scrMy'
put_prop(M, 'galMyCal', 'Items',
         '=// [PA 전용] 내 신청 미니 달력: 신청한 날을 상태 색으로(목록과 같은 VisitDate, 취소 거절은 색 없이 줄 긋기) · 웹에는 없음\n'
         'With({M0: Coalesce(gMyCalM, Date(Year(Coalesce(galMy.Selected.VisitDate, Today())), Month(Coalesce(galMy.Selected.VisitDate, Today())), 1))}, '
         'With({MR: Filter(MyReqs, VisitDate >= DateAdd(M0, -7, TimeUnit.Days) && VisitDate < DateAdd(M0, 43, TimeUnit.Days))}, '
         'ForAll(Sequence(42), With({D: DateAdd(M0, Value - Weekday(M0, StartOfWeek.Sunday), TimeUnit.Days)}, '
         'With({E: Filter(MR, Text(VisitDate, "yyyy-mm-dd") = Text(D, "yyyy-mm-dd"))}, With({A: Filter(E, !(Status in ["거절", "취소"]))}, '
         '{D: D, Out: Month(D) <> Month(M0), N: CountRows(E), NA: CountRows(A), R: If(IsEmpty(A), First(E), First(A))}))))))',
         '미니 달력: 목록과 같은 날짜 기준')
put_prop(M, 'recMyCal', 'Fill', '=If(ThisItem.NA = 0, Color.Transparent, LookUp(StatusStyle, S = ThisItem.R.Status).Bg)', '취소 거절은 칠하지 않음')
put_prop(M, 'lblMyCalDay', 'Color', '=If(ThisItem.NA > 0, LookUp(StatusStyle, S = ThisItem.R.Status).Fg, If(ThisItem.Out, cLine, If(ThisItem.N > 0, cInk3, If(ThisItem.D = Today(), cBrand, cInk2))))',
         '미니 달력 글자 색')
put_prop(M, 'lblMyCalDay', 'FontWeight', '=If(ThisItem.NA > 0 || ThisItem.D = Today(), FontWeight.Bold, FontWeight.Normal)', '미니 달력 굵기')
put_prop(M, 'lblMyCalDay', 'Strikethrough', '=ThisItem.N > 0 && ThisItem.NA = 0', '취소 거절만 있는 날 줄 긋기')

# ---------- 6) 전 화면 점검에서 나온 것: 글자가 칸보다 긴 곳 ----------
put_prop('scrAdmin', 'chkEdMail', 'Text', '="방문 완료 후 방명록 메일 보내기"', '수기 등록 방명록 메일 체크 글자 줄임')
put_prop('scrCalendar', 'btnTfCenter', 'Text', '="메가와이즈 센터"', '큰 달력 투어 필터 글자 줄임')
edit('App', '// 아래로 내려 보라는 표시(동그라미 안 아래 세모, 움직임)', '// 아래로 내려 보라는 표시(얇은 꺾쇠가 두 번 끄덕이고 멈춤)', why='주석 정리')
log.append('R26 시작 화면 · 투어 3열 · ④ 카드 위계 · 신청 요약 머리 · 내 신청 달력')

# =====================================================================================================
# R27. 12/8: 투어 색 = 장소(센터) 색. 여러 센터를 도는 투어는 새 색 없이 그 센터 색을 나란히(2 · 3칸)
#   빨강은 투어 색에서 빼고 브랜드(신청하기 · 선택 · 오류)에만. 작은 글자는 진한 색(Ink)으로 대비 4.5:1 이상
#   웹도 같은 규칙 (src/lib/visit.ts PLACE_COLOR · tourPaint · tourEdge, 12/8)
# =====================================================================================================
_ap = mfiles[yname('App')].decode('utf-8')
_m = re.search(r'\n( *)// ---------- 3\. 투어 ----------\n', _ap)
_ind = _m.group(1)
_SITE = ['// 장소(센터) 색: 투어 색은 가는 센터 색으로 정함, 여러 센터 투어는 센터 색을 나란히 · 웹 src/lib/visit.ts PLACE_COLOR 와 같음',
         '// 12/14 같은 건물이라 함께 나오는 메가와이즈와 TDL Lab 은 보색(노랑과 보라)으로 한눈에 갈리게. 시화MTV 는 청록 (예전 메가와이즈 청록 1A8FA0, 시화 갈색 9C6644)',
         '// 파랑과 주황 짝은 상태 색(대기 주황, 승인 초록, 파랑)과 겹쳐 쓰지 않음. 새 센터 예비 색: 올리브 6E7B1F (글자 56601A), 남색 3D5A80. 빨강은 브랜드 전용이라 쓰지 않음',
         'cSiteC = ColorValue("#E0A100");      // 메가와이즈 센터 (노랑, 막대 띠 테두리용)',
         'cSiteCInk = ColorValue("#8A6500");   // 메가와이즈 작은 글자, 흰 글자 바탕용 (흰 바탕 대비 5.3)',
         'cSiteL = ColorValue("#7C5CC4");      // TDL Lab (보라)',
         'cSiteLInk = ColorValue("#6447AE");   // TDL Lab 작은 글자용',
         'cSiteM = ColorValue("#1A8FA0");      // 시화MTV (청록)',
         'cSiteMInk = ColorValue("#126F7C");   // 시화MTV 작은 글자용']
edit('App', _m.group(0), _m.group(0) + ''.join(_ind + l + '\n' for l in _SITE), why='장소 색 토큰')
# Color = 첫 센터 색, Color2 · Color3 = 둘째 · 셋째 센터 색(한 곳이면 같은 색), N = 센터 수, Ink = 글자 색
_TC = {'lab': ('cSiteL', 'cSiteL', 'cSiteL', 1, 'cSiteLInk'), 'center': ('cSiteC', 'cSiteC', 'cSiteC', 1, 'cSiteCInk'),
       'mtv': ('cSiteM', 'cSiteM', 'cSiteM', 1, 'cSiteMInk'), 'combined': ('cSiteC', 'cSiteL', 'cSiteL', 2, 'cInk'),
       'center_mtv': ('cSiteC', 'cSiteM', 'cSiteM', 2, 'cInk'), 'all3': ('cSiteC', 'cSiteL', 'cSiteM', 3, 'cInk')}
for _id, (c1, c2, c3, n, ink) in _TC.items():
    _ap = mfiles[yname('App')].decode('utf-8')
    _r = re.search(r'\{Id: "' + _id + r'", Name: [^\n]*?Color: ColorValue\("#[0-9A-Fa-f]{6}"\)\}', _ap)
    assert _r, _id
    edit('App', _r.group(0), re.sub(r'Color: ColorValue\("#[0-9A-Fa-f]{6}"\)\}$', f'Color: {c1}, Color2: {c2}, Color3: {c3}, N: {n}, Ink: {ink}}}', _r.group(0)),
         why=f'투어 색 {_id}')


def _raw(scr, c, k, d=None):
    try:
        v = get_prop(scr, c, k)
    except AssertionError:
        return d
    return re.sub(r'\s*//.*$', '', v.lstrip('='), flags=re.M).strip()


def _split(scr, c, rec, axis, why):
    """색 막대 · 점 c 위에 둘째 · 셋째 센터 색 칸을 얹음 (axis 'h' = 가로로 나눔, 'v' = 세로로 나눔)"""
    X, Y, W, H = (_raw(scr, c, k) for k in ('X', 'Y', 'Width', 'Height'))
    vis = _raw(scr, c, 'Visible', 'true')
    sel = _raw(scr, c, 'OnSelect')
    N = f'Coalesce({rec}.N, 1)'
    ind = len(re.match(r'( *)- ', block(scr, c)).group(1))
    out = ''
    for i in (2, 3):
        p_ = dict(X=f'={X}', Y=f'={Y}', Width=f'={W}', Height=f'={H}')
        if axis == 'h':
            p_['X'] = f'=({X}) + ({W}) * {i - 1} / {N}'
            p_['Width'] = f'=({W}) / {N}'
        else:
            p_['Y'] = f'=({Y}) + ({H}) * {i - 1} / {N}'
            p_['Height'] = f'=({H}) / {N}'
        p_['Fill'] = f'={rec}.Color{i}  // 여러 센터 투어는 센터 색을 나눠 표시 · 웹 tourPaint 와 같음'
        p_['Visible'] = f'=({vis}) && {N} >= {i}'
        if sel:
            p_['OnSelect'] = f'={sel}'
        out += rect(f'{c}S{i}', ind, **p_)
    after(scr, c, out, f'{why}: 센터 색 나눔')


_LT = 'LookUp(Tours, Id = ThisItem.Tour)'
_split('scrAdmin', 'recAcChipBar', _LT, 'v', '예약 작은 달력 칩 띠')
_split('scrAdmin', 'recUpBar', _LT, 'v', '예약 목록 띠')
_split('scrCalendar', 'recChipBar', _LT, 'v', '큰 달력 칩 띠')
_split('scrCalendar', 'recDayBar', _LT, 'v', '큰 달력 그날 목록 띠')
_split('scrMy', 'recMySel', _LT, 'v', '내 신청 목록 띠')
_split('scrBook', 'recTpTop', 'ThisItem', 'h', '투어 칸 위 띠')
_split('scrBook', 'recTpBadge', 'ThisItem', 'h', '투어 칸 배지')
# 가이드 배정: colGdVisits 에 둘째 · 셋째 색과 센터 수
edit('scrGuides', 'Color: Coalesce(LookUp(Tours, Id = r.Tour, Color), cInk3)',
     'Color: Coalesce(LookUp(Tours, Id = r.Tour, Color), cInk3), Color2: Coalesce(LookUp(Tours, Id = r.Tour, Color2), cInk3), '
     'Color3: Coalesce(LookUp(Tours, Id = r.Tour, Color3), cInk3), N: Coalesce(LookUp(Tours, Id = r.Tour, N), 1)', why='가이드 배정 방문에 센터 색')
_split('scrGuides', 'rctGdChipBar', 'ThisItem', 'v', '가이드 배정 달력 칩 띠')
_split('scrGuides', 'rctGdWeekBar', 'ThisItem', 'v', '가이드 배정 주간 띠')
_split('scrGuides', 'rctGdSelBar', 'gGdSel', 'v', '가이드 배정 고른 방문 띠')
# 방명록 관리 투어 점
edit('scrGuestAdmin', 'Table({Id: "all", Name: "전체", Color: cInk3})', 'Table({Id: "all", Name: "전체", Color: cInk3, Color2: cInk3, Color3: cInk3, N: 1})', why='방명록 관리 점 열 맞춤')
edit('scrGuestAdmin', 'Table({Id: "none", Name: "미분류", Color: cInk3})', 'Table({Id: "none", Name: "미분류", Color: cInk3, Color2: cInk3, Color3: cInk3, N: 1})', why='방명록 관리 점 열 맞춤')
edit('scrGuestAdmin', 'Color: LookUp(Tours, Id = t.Id, Color)})', 'Color: LookUp(Tours, Id = t.Id, Color), Color2: LookUp(Tours, Id = t.Id, Color2), Color3: LookUp(Tours, Id = t.Id, Color3), N: LookUp(Tours, Id = t.Id, N)})',
     why='방명록 관리 점 센터 색')
_split('scrGuestAdmin', 'rctGbAdmTourDot', 'ThisItem', 'h', '방명록 관리 투어 점')

# 신청 화면: 고른 투어 틀 · 띠 (여러 센터는 중립 바탕 + 띠 아래 센터 색 줄)
B = 'scrBook'
put_prop(B, 'recTourFrame', 'BorderColor', '=If(gTour.N > 1, cInk3, Coalesce(gTour.Color, cInk3))', '여러 센터 투어 틀 중립')
put_prop(B, 'recTourFrame', 'Fill', '=If(gTour.N > 1, cSoft, ColorFade(Coalesce(gTour.Color, cInk3), 0.9))  // 여러 센터 투어는 중립 바탕 · 웹 tourTint 와 같음',
         '여러 센터 투어 틀 바탕')
put_prop(B, 'recTourBand', 'Fill', '=Coalesce(gTour.Ink, cInk3)', '띠는 진한 색 (흰 글자 대비)')
_ib = len(re.match(r'( *)- ', block(B, 'recTourBand')).group(1))
_st = ''
for i in (1, 2, 3):
    _st += rect(f'recTourStripe{i}', _ib, X=f'=1018 * {i - 1} / Coalesce(gTour.N, 1)', Y='=89', Width='=1018 / Coalesce(gTour.N, 1)', Height='=3',
                Fill=f'=gTour.Color{"" if i == 1 else i}  // 투어가 가는 센터 색 줄 · 웹 tourPaint 와 같음', Visible=f'=!IsBlank(gTour.Id) && Coalesce(gTour.N, 1) >= {i}')
after(B, 'recTourBand', _st, '띠 아래 센터 색 줄')
for k in ('Color', 'HoverColor', 'PressedColor'):
    put_prop(B, 'btnTourChange', k, '=Coalesce(gTour.Ink, cInk3)', f'투어 바꾸기 글자 {k}')
# 투어 고르기 칸
put_prop(B, 'recTp', 'BorderColor', '=If(ThisItem.Id = gTour.Id, ThisItem.Ink, cLine)', '고른 칸 테두리 진한 색')
put_prop(B, 'recTp', 'Fill', '=If(ThisItem.Id = gTour.Id, If(ThisItem.N > 1, cSoft, ColorFade(ThisItem.Color, 0.9)), cSurface)', '고른 칸 바탕')
put_prop(B, 'recTpChip', 'Fill', '=If(ThisItem.N > 1, cSoft, ColorFade(ThisItem.Color, 0.88))', '시간 칩 바탕')
put_prop(B, 'lblTpHours', 'Color', '=ThisItem.Ink', '시간 칩 글자 진한 색')
put_prop(B, 'lblTpGo', 'Color', '=ThisItem.Ink', '선택하기 글자 진한 색')

# 내 신청: 고른 신청 틀 · 투어 이름 글자
M = 'scrMy'
put_prop(M, 'recMyFrame', 'BorderColor', '=With({t: LookUp(Tours, Id = galMy.Selected.Tour)}, If(t.N > 1, cInk3, Coalesce(t.Color, cInk3)))', '여러 센터 투어 틀 중립')
put_prop(M, 'recMyFrame', 'Fill', '=With({t: LookUp(Tours, Id = galMy.Selected.Tour)}, If(t.N > 1, cSoft, ColorFade(Coalesce(t.Color, cInk3), 0.9)))', '여러 센터 투어 틀 바탕')
_t = mfiles[yname(M)].decode('utf-8')
assert _t.count('Color: =Coalesce(LookUp(Tours, Id = galMy.Selected.Tour).Color, cInk2)') == 1
edit(M, 'Color: =Coalesce(LookUp(Tours, Id = galMy.Selected.Tour).Color, cInk2)', 'Color: =Coalesce(LookUp(Tours, Id = galMy.Selected.Tour).Ink, cInk2)', why='내 신청 투어 글자 진한 색')

# 큰 달력 투어 거르기 버튼 · 통계
put_prop('scrCalendar', 'btnTfLab', 'BorderColor', '=cSiteL', '거르기 버튼 장소 색')
put_prop('scrCalendar', 'btnTfCenter', 'BorderColor', '=cSiteC', '거르기 버튼 장소 색')
put_prop('scrCalendar', 'btnTfComb', 'BorderColor', '=cInk2', '여러 센터 투어 거르기 버튼 중립')
_t = mfiles[yname('scrStats')].decode('utf-8')
for h, tok in (('#1A8FA0', 'cSiteC'), ('#7C5CC4', 'cSiteL'), ('#3D5A80', 'cSiteM')):
    edit('scrStats', f'ColorValue("{h}")', tok, count=_t.count(f'ColorValue("{h}")'), why=f'통계 장소 색 {tok}')
edit('scrStats', '{k: t.Name, v: CountIf(StatBase, Tour = t.Id), c: t.Color}', '{k: t.Name, v: CountIf(StatBase, Tour = t.Id), c: If(t.N > 1, cInk2, t.Color)}',
     why='통계 투어 막대: 여러 센터 투어는 중립')
log.append('R27 투어 색 = 장소 색, 여러 센터 투어는 센터 색 나란히')

# =====================================================================================================
# R28. 12/10 투어 고르기 화면 새로 (신청 화면 위 팝업 → 신청 화면을 가리는 전용 화면)
#   - 신청 화면이 비쳐 보이는 팝업 대신 본문 칸 전체를 덮는 투어 고르기 화면 (왼쪽 메뉴는 그대로 보임)
#   - 위 짙은 머리띠: 제목 한 줄 + 센터 위치 그림 (12/10 설명 글 · 묶음 부제 · 아래 안내 줄은 빼고 담백하게)
#     센터 위치 그림(메가와이즈 · TDL Lab 같은 건물, 시화MTV 떨어진 센터, 시화 열기 전에는 흐리게)
#   - 아래 두 줄: 단독 투어(한 센터) 3칸, 복합 투어(여러 센터) 3칸. 시화MTV 가 들어간 투어는 열기 전 '오픈 준비 중' 으로 흐리게 보이고 고를 수 없음
#   - 카드: 센터 알약(센터 색 칸을 이어 붙인 알약, 12/9 시안 A) + 투어 이름 + 설명 + 소요 시간 + 선택 상태
# =====================================================================================================
_tp_start = mfiles[yname(B)].decode('utf-8').index('      - scrimTour:\n')
_tp_txt = mfiles[yname(B)].decode('utf-8')
_tp_end = _tp_txt.index(block(B, 'lblTpMtv')) + len(block(B, 'lblTpMtv'))
_tp_old = _tp_txt[_tp_start:_tp_end]
_tp_sel = 'If(ThisItem.Id <> gTour.Id, Set(gTour, ThisItem); Set(gDate, Blank()); Set(gDateKey, ""); Set(gSlot, NoSlot)); Set(gShowTourPick, false)'
assert _tp_sel in _tp_old

# 머리띠 그림: 센터 위치 (열림 / 준비 중 두 가지)
def _tp_map(mtv_open):
    mo = '1' if mtv_open else '0.4'
    lab = '시화MTV' if mtv_open else '시화MTV, 오픈 준비 중'
    f = "font-family='Segoe UI, Malgun Gothic, sans-serif'"
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 640 184'>"
            "<rect x='24' y='28' width='300' height='128' rx='16' fill='none' stroke='rgb(74,82,94)' stroke-width='1.5'/>"
            f"<text x='44' y='54' {f} font-size='12' fill='rgb(154,161,170)'>같은 건물</text>"
            "<line x1='112' y1='100' x2='236' y2='100' stroke='rgb(90,98,110)' stroke-width='2'/>"
            "<circle cx='96' cy='100' r='20' fill='rgb(224,161,0)' opacity='0.22'/><circle cx='96' cy='100' r='9' fill='rgb(224,161,0)'/>"
            "<circle cx='252' cy='100' r='20' fill='rgb(124,92,196)' opacity='0.22'/><circle cx='252' cy='100' r='9' fill='rgb(124,92,196)'/>"
            f"<text x='96' y='138' text-anchor='middle' {f} font-size='13' fill='rgb(230,232,235)'>메가와이즈 센터</text>"
            f"<text x='252' y='138' text-anchor='middle' {f} font-size='13' fill='rgb(230,232,235)'>TDL Lab</text>"
            f"<g opacity='{mo}'>"
            "<path d='M 324 100 C 392 44, 476 44, 532 92' fill='none' stroke='rgb(90,98,110)' stroke-width='2' stroke-dasharray='5 7'/>"
            "<circle cx='548' cy='100' r='20' fill='rgb(38,170,188)' opacity='0.22'/><circle cx='548' cy='100' r='9' fill='rgb(38,170,188)'/>"
            f"<text x='548' y='138' text-anchor='middle' {f} font-size='13' fill='rgb(230,232,235)'>{lab}</text></g></svg>")


_ap28 = mfiles[yname('App')].decode('utf-8')
_m28 = re.search(r'\n( *)TpRows = [^\n]*\n', _ap28)
edit('App', _m28.group(0), '\n' + _m28.group(1) + '// [PA 전용] 투어 고르기 화면 머리 그림(센터 위치, 시화MTV 열기 전에는 흐리게) · 웹에는 없음\n'
     + _m28.group(1) + f'TpMapOpen = "{_svg_uri(_tp_map(True))}";\n' + _m28.group(1) + f'TpMapSoon = "{_svg_uri(_tp_map(False))}";\n' + _m28.group(0)[1:],
     why='투어 고르기 머리 그림')

_V = '=gShowTourPick'
_OPEN = '(MtvEnabled || !ThisItem.Mtv)'
_SELT = 'ThisItem.Id = gTour.Id'
# 알약 칸: 이름 · 진한 색 · 폭 (Size 11 Semibold 기준 글자 폭 + 좌우 12)
_P1 = 'If(ThisItem.Id = "lab", "TDL Lab", ThisItem.Id = "mtv", "시화MTV", "메가와이즈")'
_P2 = 'If(ThisItem.Id = "center_mtv", "시화MTV", "TDL Lab")'
_P3 = '"시화MTV"'


def _ink(n):
    return f'Switch({n}, "메가와이즈", cSiteCInk, "TDL Lab", cSiteLInk, cSiteMInk)'


def _pw(n):
    return f'If({n} = "메가와이즈", 84, 68)'


def _tp_card(sfx):
    c = []
    TW = 'Parent.TemplateWidth - 16'
    c.append(rect(f'recTpc{sfx}', 10, X='=0', Y='=0', Width=f'={TW}', Height='=168',
                  Fill=f'=If(!{_OPEN}, cSoft, {_SELT}, If(ThisItem.N > 1, cSoft, ColorFade(ThisItem.Color, 0.92)), cSurface)',
                  BorderColor=f'=If({_SELT}, If(ThisItem.N > 1, cInk2, ThisItem.Color), cLine)', BorderThickness=f'=If({_SELT}, 2, 1)',
                  OnSelect='=Select(Parent)'))
    for k, (nm, cond) in enumerate([(_P1, 'true'), (_P2, 'ThisItem.N >= 2'), (_P3, 'ThisItem.N >= 3')], 1):
        x = '=20' if k == 1 else (f'=22 + {_pw(_P1)}' if k == 2 else f'=24 + {_pw(_P1)} + {_pw(_P2)}')
        last = {1: 'ThisItem.N = 1', 2: 'ThisItem.N = 2', 3: 'true'}[k]
        rl = '=11' if k == 1 else '=0'
        rr = f'=If({last}, 11, 0)'
        c.append(btn(f'btnTpcP{k}{sfx}', 10, f'={nm}', fill=f'=If({_OPEN}, {_ink(nm)}, ColorFade({_ink(nm)}, 0.55))', color='=cWhite',
                     X=x, Y='=22', Width=f'={_pw(nm)}', Height='=22', Size='=11', PaddingLeft='=0', PaddingRight='=0',
                     RadiusTopLeft=rl, RadiusBottomLeft=rl, RadiusTopRight=rr, RadiusBottomRight=rr,
                     HoverFill=f'=If({_OPEN}, {_ink(nm)}, ColorFade({_ink(nm)}, 0.55))', PressedFill=f'=If({_OPEN}, {_ink(nm)}, ColorFade({_ink(nm)}, 0.55))',
                     HoverColor='=cWhite', PressedColor='=cWhite', Visible=f'={cond}', OnSelect='=Select(Parent)'))
    c.append(lbl(f'lblTpcName{sfx}', 10, Text='=ThisItem.Name', X='=20', Y='=58', Width=f'={TW} - 40', Height='=26', Size='=16',
                 FontWeight='=FontWeight.Semibold', Color=f'=If({_OPEN}, cInk, cInk3)', Wrap='=false', OnSelect='=Select(Parent)'))
    c.append(lbl(f'lblTpcDesc{sfx}', 10, Text='=Substitute(ThisItem.Desc, ", " & ThisItem.Hours, "")', X='=20', Y='=86', Width=f'={TW} - 40',
                 Height='=20', Size='=13', Color=f'=If({_OPEN}, cInk2, cInk3)', Wrap='=false', OnSelect='=Select(Parent)'))
    c.append(rect(f'recTpcLine{sfx}', 10, X='=20', Y='=120', Width=f'={TW} - 40', Height='=1', Fill='=cLine', OnSelect='=Select(Parent)'))
    c.append(lbl(f'lblTpcHours{sfx}', 10, Text='=ThisItem.Hours', X='=20', Y='=132', Width='=160', Height='=20', Size='=12',
                 Color='=cInk2', Wrap='=false', OnSelect='=Select(Parent)'))
    c.append(lbl(f'lblTpcGo{sfx}', 10, Text=f'=If(!{_OPEN}, "오픈 준비 중", {_SELT}, "선택됨", "선택하기")', X=f'={TW} - 180', Y='=132',
                 Width='=160', Height='=20', Size='=12', Align='=Align.Right', FontWeight='=FontWeight.Semibold', Wrap='=false',
                 Color=f'=If(!{_OPEN}, cInk3, {_SELT}, cPrimary, cInk)', OnSelect='=Select(Parent)'))
    return c


_hint_c = 'RGBA(154, 161, 170, 1)'
_tp_new = ''.join([
    rect('recTpBg', 6, X='=0', Y='=0', Width='=1366', Height='=768', Fill='=cBg  // [PA 전용] 투어 고르기 화면(신청 화면을 가림, 단독, 복합 투어 나눔) · 웹은 맨 위 투어 칸에서 고름',
         OnSelect='=false', Visible=_V),
    rect('recTpHero', 6, X='=0', Y='=0', Width='=1366', Height='=216', Fill='=cHeader', Visible=_V),
    img('imgTpMap', 6, Image='=If(MtvEnabled, TpMapOpen, TpMapSoon)', X='=700', Y='=16', Width='=640', Height='=184', Visible=_V,
        Tooltip='="메가와이즈 센터와 TDL Lab 은 같은 건물, 시화MTV 는 떨어진 센터"'),
    lbl('lblTpH', 6, Text='="어떤 투어를 신청하시나요"', X='=40', Y='=90', Width='=600', Height='=36', Size='=24', FontWeight='=FontWeight.Semibold',
        Color='=cWhite', Wrap='=false', Visible=_V),
    btn('btnTpClose', 6, '="닫기"', fill='=Color.Transparent', color='=cWhite', border='=RGBA(255, 255, 255, 0.3)', X='=1262', Y='=24', Width='=80',
        Height='=32', Size='=12', HoverFill='=RGBA(255, 255, 255, 0.08)', PressedFill='=RGBA(255, 255, 255, 0.12)', HoverColor='=cWhite', PressedColor='=cWhite',
        RadiusTopLeft='=6', RadiusTopRight='=6', RadiusBottomLeft='=6', RadiusBottomRight='=6',
        Visible='=gShowTourPick && !IsBlank(gTour.Id)', OnSelect='=Set(gShowTourPick, false)'),
    lbl('lblTpSecOne', 6, Text='="단독 투어"', X='=40', Y='=240', Width='=96', Height='=24', Size='=16', FontWeight='=FontWeight.Semibold',
        Color='=cInk', Wrap='=false', Visible=_V),
    gal('galTpOne', 6, _tp_card(''), Variant='Horizontal', Items='=Filter(Tours, !Multi)', X='=40', Y='=272', Width='=1302', Height='=168',
        TemplateSize='=434', Visible=_V, OnSelect=f'=If({_OPEN}, {_tp_sel})'),
    lbl('lblTpSecMulti', 6, Text='="복합 투어"', X='=40', Y='=464', Width='=96', Height='=24', Size='=16', FontWeight='=FontWeight.Semibold',
        Color='=cInk', Wrap='=false', Visible=_V),
    gal('galTpMulti', 6, _tp_card('M'), Variant='Horizontal', Items='=Filter(Tours, Multi)', X='=40', Y='=496', Width='=1302', Height='=168',
        TemplateSize='=434', Visible=_V, OnSelect=f'=If({_OPEN}, {_tp_sel})'),
])
edit(B, _tp_old, _tp_new, why='R28 투어 고르기 화면 새로')
log.append('R28 투어 고르기 화면: 단독 / 복합 두 줄, 머리 그림')


# =====================================================================================================
# R29. 12/14 신청하기 단추: 필수 항목을 다 채우기 전에는 회색(누를 수 없을 것 같은 색), 다 채우면 빨강
#   누를 수는 있음: 누르면 빠진 항목을 빨갛게 표시하고 안내 (앞 단계 그대로). 빠진 항목 판단은 lblBookMissing (빈 글자면 다 채움)
# =====================================================================================================
def _ready_btn(scr, name, miss):
    ok = f'IsBlank({miss}.Text) || gSaving'
    set_prop(scr, name, 'Fill', f'=If({ok}, cPrimary, cLine)  // [PA 전용] 필수 항목을 다 채우기 전에는 회색, 다 채우면 빨강 · 웹은 늘 빨강, 다 채우면 깜빡임', f'{name} 다 채우기 전 회색')
    for p_, v_ in (('Color', f'=If({ok}, cWhite, cInk2)'), ('HoverFill', f'=If({ok}, cPrimaryHover, cLine)'), ('HoverColor', f'=If({ok}, cWhite, cInk2)'),
                   ('PressedFill', f'=If({ok}, cInk, cLine)'), ('PressedColor', f'=If({ok}, cWhite, cInk2)')):
        put_prop(scr, name, p_, v_, f'{name} {p_}')


_ready_btn(B, 'btnNext', 'lblBookMissing')
log.append('R29 신청하기: 다 채우기 전 회색, 다 채우면 빨강')



# =====================================================================================================
# R30. 12/14 내 신청 '신청 취소': 단추가 '취소 확정' 으로 바뀌던 2단계 대신 확인 팝업
#   신청 취소 → 화면을 어둡게 덮는 팝업 '신청을 취소할까요?' (투어, 일정 표시) → [돌아가기] / [신청 취소]
#   좌표는 최종 화면(왼쪽 메뉴 포함 1582 x 768) 기준. 글자 크기 · 위치를 따로 바꾸지 않음 (v3_from48 에서 그대로 실행)
# =====================================================================================================
MY = 'scrMy'
_ck = '[PA 전용] 신청 취소 확인 팝업 · 웹에는 신청자 취소가 없음'
_cx = 'galMy.Selected'
_save = mfiles[yname(MY)].decode('utf-8')
_m = re.search(r'\n( *)=If\(\n\1    locCancelAsk,\n((?:\1    .*\n)+?)\1    UpdateContext\(\{locCancelAsk: false\}\),\n\1    UpdateContext\(\{locCancelAsk: true\}\)\n\1\)', _save)
assert _m, 'R30: btnMyCancel 의 2단계 취소 수식을 찾지 못함'
_do = ''.join(ln.strip() + '\n' for ln in _m.group(2).split('\n') if ln.strip())
set_prop(MY, 'btnMyCancel', 'OnSelect', '=UpdateContext({locCancelAsk: true})  // ' + _ck, '신청 취소: 확인 팝업 열기')
set_prop(MY, 'btnMyCancel', 'Text', '="신청 취소"', '신청 취소 글자 고정')
for p_, v_ in (('Color', '=cRed'), ('DisabledColor', '=cRed'), ('DisabledFill', '=cSurface'), ('Fill', '=cSurface'), ('HoverColor', '=cRed'),
               ('HoverFill', '=cRedBg'), ('PressedColor', '=cRed')):
    put_prop(MY, 'btnMyCancel', p_, v_, f'신청 취소 {p_} 고정')
_last = re.findall(r'^      - (\w+):\n', mfiles[yname(MY)].decode('utf-8'), re.M)[-1]
_V = '=locCancelAsk'
_pop = (
    rect('recMyCxScrim', 6, X='=0', Y='=0', Width='=Parent.Width', Height='=Parent.Height', Fill='=RGBA(30, 34, 41, 0.45)', OnSelect='=false',
         Visible='=locCancelAsk  // ' + _ck)
    + rect('recMyCxCard', 6, X='=(Parent.Width - 460) / 2', Y='=(Parent.Height - 236) / 2', Width='=460', Height='=236', Fill='=cSurface',
           BorderColor='=cLine', BorderThickness='=1', OnSelect='=false', Visible=_V)
    + rect('recMyCxTop', 6, X='=(Parent.Width - 460) / 2', Y='=(Parent.Height - 236) / 2', Width='=460', Height='=4', Fill='=cRed', Visible=_V)
    + lbl('lblMyCxTitle', 6, Text='="신청을 취소할까요?"', X='=(Parent.Width - 460) / 2 + 28', Y='=(Parent.Height - 236) / 2 + 28', Width='=404', Height='=30',
          Size='=16', FontWeight='=FontWeight.Semibold', Color='=cInk', Wrap='=false', Visible=_V)
    + lbl('lblMyCxWhat', 6, Text=f'={_cx}.TourName & Char(10) & Month({_cx}.VisitDate) & "월 " & Day({_cx}.VisitDate) & "일 (" & Mid("일월화수목금토", Max(1, Weekday({_cx}.VisitDate, StartOfWeek.Sunday)), 1) & ")  " & {_cx}.ScheduleText',
          X='=(Parent.Width - 460) / 2 + 28', Y='=(Parent.Height - 236) / 2 + 66', Width='=404', Height='=44', Size='=12', FontWeight='=FontWeight.Semibold',
          Color='=cInk', Wrap='=true', VerticalAlign='=VerticalAlign.Top', Visible=_V)
    + lbl('lblMyCxNote', 6, Text='="취소하면 되돌릴 수 없습니다." & Char(10) & "다시 방문하려면 새로 신청해 주세요."', X='=(Parent.Width - 460) / 2 + 28',
          Y='=(Parent.Height - 236) / 2 + 116', Width='=404', Height='=40', Size='=11', Color='=cInk2', Wrap='=true', VerticalAlign='=VerticalAlign.Top', Visible=_V)
    + btn('btnMyCxBack', 6, '="돌아가기"', border='=cLine', X='=(Parent.Width - 460) / 2 + 460 - 28 - 120 - 12 - 120', Y='=(Parent.Height - 236) / 2 + 236 - 28 - 40',
          Width='=120', Height='=40', OnSelect='=UpdateContext({locCancelAsk: false})', Visible=_V)
    + btn('btnMyCxOk', 6, '="신청 취소"', fill='=cRed', color='=cWhite', X='=(Parent.Width - 460) / 2 + 460 - 28 - 120', Y='=(Parent.Height - 236) / 2 + 236 - 28 - 40',
          Width='=120', Height='=40', HoverFill='=cPrimaryHover', PressedFill='=cInk', Visible=_V,
          OnSelect='=// ' + _ck + '\n' + _do + 'UpdateContext({locCancelAsk: false})')
)
after(MY, _last, _pop, '신청 취소 확인 팝업 (맨 위에)')
log.append('R30 내 신청: 신청 취소 확인 팝업')

# (개발용) V3_DUMP=<폴더> 로 실행하면 이 시점(R 단계 끝, 글자 정리 전)의 화면 YAML 을 그 폴더에 씀
if os.environ.get('V3_DUMP'):
    os.makedirs(os.environ['V3_DUMP'], exist_ok=True)
    for _n in ms_order:
        if _n.replace('\\', '/').startswith('Src/'):
            open(os.path.join(os.environ['V3_DUMP'], os.path.basename(_n.replace('\\', '/'))), 'wb').write(mfiles[_n])
