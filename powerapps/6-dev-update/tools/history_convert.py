# 웹 예약 시트(Google 스프레드시트를 엑셀로 내려받은 파일) → tdl_history.json (흐름 TDLImportHistory 가 읽는 파일)
#
#   python3 history_convert.py <내려받은 .xlsx> <출력 tdl_history.json> [--today YYYY-MM-DD]
#
# - 'visit_requests' 시트 → VisitRequests 행 (SharePoint 열 내부 이름으로)
# - 앞으로 있을 승인 · 대기 예약 → TourBusy 행 (Kind 예약 · 대기, 달력 시간이 막힘)
# - 'blocked' 시트의 앞으로 있을 일정 막기 → TourBusy 행 (Kind 막힘)
# - 방문자 명단 · 방문자JSON · 개인정보동의 · 토큰 같은 개인정보 · 시스템 열은 옮기지 않음 (참석자는 Power Apps 에서 Forms 로 다시 받음)
# - MailedStatus = Status 로 넣어 흐름이 옛 예약에 메일을 보내지 않게 함
# 규칙은 웹 apps-script/Code.gs (rowToRequest_ · fillVisitRow_) 와 같음
import datetime, json, re, sys
import openpyxl

SRC, OUT = sys.argv[1], sys.argv[2]
TODAY = sys.argv[sys.argv.index('--today') + 1] if '--today' in sys.argv else datetime.date.today().isoformat()

TOURS = {  # id: (이름, 메가 · Lab 포함, 시화MTV 포함)
    'lab': ('TDL Lab 투어', True, False), 'center': ('메가와이즈 센터 투어', True, False), 'mtv': ('시화MTV 투어', False, True),
    'combined': ('메가와이즈 + TDL Lab', True, False), 'center_mtv': ('메가와이즈 + 시화MTV', True, True),
    'all3': ('3개 센터 전체', True, True), 'other': ('기타 방문', True, False)}
ALIAS = {'센터 투어': 'center', '센터': 'center', '종합 투어': 'combined', '종합': 'combined'}
# 투어 · 시간 → (화면 표시, CFrom, CTo, LFrom, LTo, MFrom, MTo)  (App.Formulas TourSlots 와 같음)
SLOTS = {
    ('lab', '10:30-11:30'): ('10:30 – 11:30', -1, -1, 630, 690, -1, -1), ('lab', '14:00-15:00'): ('14:00 – 15:00', -1, -1, 840, 900, -1, -1),
    ('center', '10:00-11:00'): ('10:00 – 11:00', 600, 660, -1, -1, -1, -1), ('center', '13:00-14:00'): ('13:00 – 14:00', 780, 840, -1, -1, -1, -1),
    ('center', '15:00-16:00'): ('15:00 – 16:00', 900, 960, -1, -1, -1, -1),
    ('mtv', '10:00-11:00'): ('10:00 – 11:00', -1, -1, -1, -1, 600, 660), ('mtv', '14:00-15:00'): ('14:00 – 15:00', -1, -1, -1, -1, 840, 900),
    ('combined', '09:30-11:30'): ('09:30 – 11:30', 570, 630, 570, 690, -1, -1), ('combined', '13:00-15:00'): ('13:00 – 15:00', 780, 840, 780, 900, -1, -1),
    ('center_mtv', '10:00-15:00'): ('오전 메가와이즈 → 오후 시화MTV', 600, 660, -1, -1, 840, 900),
    ('center_mtv', '10:00-14:00'): ('오전 시화MTV → 오후 메가와이즈', 780, 840, -1, -1, 600, 660),
    ('all3', '09:30-15:00'): ('오전 메가와이즈+Lab → 오후 시화MTV', 570, 630, 570, 690, 840, 900),
    ('all3', '10:00-15:00'): ('오전 시화MTV → 오후 메가와이즈+Lab', 780, 840, 780, 900, 600, 660)}
STATUS = {'승인': '승인', '확정': '승인', 'approved': '승인', '완료': '완료', 'completed': '완료', '거절': '거절', 'rejected': '거절',
          '취소': '취소', 'cancelled': '취소'}
INDUSTRY = {'가전': '전자', '전자': '전자', '자동차': '오토(Auto)', '오토': '오토(Auto)', '오토(Auto)': '오토(Auto)', '화학': '화학',
            '식품': '식품용품', '식품용품': '식품용품', '화장품': '패션&뷰티', '의류': '패션&뷰티', '패션&뷰티': '패션&뷰티',
            '제약/헬스케어': '헬스케어', '헬스케어': '헬스케어', '유통': '리테일', '이커머스': '리테일', 'CVS/편의점': '리테일', '리테일': '리테일',
            '제조': '기계&금속', '기계&금속': '기계&금속', '가구/인테리어': '건자재', '건자재': '건자재'}


def text(v):
    if v is None:
        return ''
    if isinstance(v, datetime.datetime):
        return v.strftime('%Y-%m-%d %H:%M') if (v.hour or v.minute) else v.strftime('%Y-%m-%d')
    if isinstance(v, datetime.time):
        return v.strftime('%H:%M')
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def dash(v):
    return v if v else '-'


def rows(ws):
    it = ws.iter_rows(values_only=True)
    head = [text(h) for h in next(it)]
    for r in it:
        d = {h: (r[i] if i < len(r) else None) for i, h in enumerate(head) if h}
        if any(text(x) for x in d.values()):
            yield d


def tour_id(label):
    t = text(label)
    for k, (name, _, _) in TOURS.items():
        if t in (k, name):
            return k
    return ALIAS.get(t, 'other' if t else 'lab')


def slot_of(v):
    if isinstance(v, (datetime.datetime, datetime.time)):
        return v.strftime('%H:%M')
    return re.sub(r'\s', '', text(v)).replace('–', '-')


def num(v):
    t = text(v)
    return int(t) if re.fullmatch(r'\d+', t) else None


def language(row):
    if text(row.get('투어언어')) != '외국어':
        return '한국어'
    f = text(row.get('외국어'))
    return '중국어' if ('중' in f or 'chin' in f.lower()) else '영어'


book = openpyxl.load_workbook(SRC, data_only=True)
visit_ws = book['visit_requests'] if 'visit_requests' in book.sheetnames else book.worksheets[0]
visits, busy, skipped = [], [], []
for row in rows(visit_ws):
    rid = text(row.get('id'))
    if not rid:
        continue
    st = STATUS.get(text(row.get('상태')), '대기')
    tid = tour_id(row.get('투어'))
    name, main, mtv = TOURS[tid]
    date = text(row.get('방문일'))[:10]
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
        skipped.append((rid, '방문일 형식'))
        continue
    slot = slot_of(row.get('시간'))
    show, cf, ct, lf, lt, mf, mt = SLOTS.get((tid, slot), (slot.replace('-', ' – ') if slot else '시간 미정', -1, -1, -1, -1, -1, -1))
    internal = '내부' in text(row.get('방문구분'))
    client = text(row.get('고객구분'))
    client = '-' if internal else ('파트너사 소개 고객' if '파트너' in client else '신규 고객사' if '신규' in client else '기존 고객사' if client else '')
    ind = text(row.get('업종')).split(',')[0].strip()
    ind = '-' if internal else (INDUSTRY.get(ind, '기타') if ind else '-')
    appr = dict(p.split(':', 1) for p in text(row.get('센터별승인')).replace(' ', '').split(',') if ':' in p)
    word = {'approved': '승인', 'pending': '대기', 'rejected': '거절'}
    done = st in ('승인', '완료')
    a_main = word.get(appr.get('main', ''), '승인' if done else '대기') if main else '-'
    a_mtv = word.get(appr.get('mtv', ''), '승인' if done else '대기') if mtv else '-'
    heads = num(row.get('방문인원'))
    email = text(row.get('담당자이메일'))
    rec = {
        'Title': rid, 'field_1': tid, 'field_2': name, 'field_3': date, 'field_4': date, 'field_5': slot or '-', 'field_6': show,
        'field_7': cf, 'field_8': ct, 'field_9': lf, 'field_10': lt, 'field_11': mf, 'field_12': mt,
        'field_13': 'Y' if main else 'N', 'field_14': 'Y' if mtv else 'N', 'field_15': a_main, 'field_16': a_mtv,
        'field_17': st, 'field_18': '내부 방문' if internal else '고객 방문', 'field_19': client,
        'field_20': dash(text(row.get('업체명'))), 'field_21': ind, 'field_22': dash(text(row.get('방문목적'))),
        'field_23': language(row), 'field_24': 'Y' if text(row.get('통역동반')) == '동반' else 'N',
        'field_25': dash(text(row.get('통역언어'))) if text(row.get('통역동반')) == '동반' else '-',
        'field_26': dash(text(row.get('담당자'))), 'field_27': dash(text(row.get('담당자직책'))),
        'field_28': dash(text(row.get('담당(실)'))), 'field_29': dash(text(row.get('담당자조직'))),
        'field_30': dash(text(row.get('담당자연락처'))), 'HostEmail': email, 'ApplicantEmail': email.lower(),
        'field_33': dash(text(row.get('담당자의견'))), 'field_34': heads if heads is not None else 0, 'field_35': 0,
        'field_37': dash(text(row.get('관리자메모'))), 'field_40': st,               # MailedStatus = Status → 흐름이 메일을 보내지 않음
        'PartnerName': dash(text(row.get('파트너사명'))) if client == '파트너사 소개 고객' else '-',
        'Guides': text(row.get('가이드')),
        'FeedbackMailOn': 'Y' if text(row.get('후기메일요청')) == '발송' else 'N',
    }
    act = num(row.get('실제방문인원'))
    if act is not None:
        rec['ActualHeadcount'] = act
    visits.append(rec)
    if date >= TODAY and st in ('승인', '대기') and tid != 'other' and max(cf, lf, mf) >= 0:
        busy.append({'Title': rid, 'field_1': date, 'field_2': date[:7], 'field_3': cf, 'field_4': ct, 'field_5': lf, 'field_6': lt,
                     'field_7': mf, 'field_8': mt, 'field_9': '예약' if st == '승인' else '대기', 'field_10': '-'})

blocks = 0
if 'blocked' in book.sheetnames:
    for i, row in enumerate(rows(book['blocked'])):
        date = text(row.get('날짜'))[:10]
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date) or date < TODAY:
            continue
        when = slot_of(row.get('시간대(비우면 종일)'))
        m = re.fullmatch(r'(\d{1,2}):(\d{2})-(\d{1,2}):(\d{2})', when)
        f, t = (int(m.group(1)) * 60 + int(m.group(2)), int(m.group(3)) * 60 + int(m.group(4))) if m else (0, 1440)
        tgt = text(row.get('대상(all/center/lab/mtv)')) or 'all'
        c, l, mm = tgt in ('all', 'center'), tgt in ('all', 'lab'), tgt in ('all', 'mtv')
        busy.append({'Title': 'BLK-' + (text(row.get('id')) or f'{date}-{i}'), 'field_1': date, 'field_2': date[:7],
                     'field_3': f if c else -1, 'field_4': t if c else -1, 'field_5': f if l else -1, 'field_6': t if l else -1,
                     'field_7': f if mm else -1, 'field_8': t if mm else -1, 'field_9': '막힘', 'field_10': dash(text(row.get('사유')))})
        blocks += 1

json.dump({'VisitRequests': visits, 'TourBusy': busy}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'예약 {len(visits)}건 · 달력 자리 {len(busy) - blocks}건 · 일정 막기 {blocks}건 → {OUT}')
for rid, why in skipped:
    print('  건너뜀', rid, why)
