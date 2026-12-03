# v3_patch.py 에서 불러 쓰는 메일 디자인 수정. 단독 실행하지 않음.
# 모든 메일을 같은 틀(빨간 머리띠 → 상태 칩 → 제목 → 일정 블록 → 본문 한 가지 행동 → 푸터)로.
# 메일 프로그램(Outlook)이 둥근 모서리 · 가로 배치를 지원하지 않아 표 구조 · 각진 디자인.
FONT = "font-family:'Segoe UI','Malgun Gothic',sans-serif"
T = "triggerOutputs()?['body/{}']"
X_DATE = "@{formatDateTime(concat(" + T.format('field_4') + ", 'T00:00:00'), 'M월 d일 (ddd)', 'ko-KR')}"
X_TIME = "@{" + T.format('field_6') + "}"
X_TOUR = "@{" + T.format('field_2') + "} · @{" + T.format('field_20') + "}"
X_NO = "@{" + T.format('Title') + "}"
X_SHORT = "formatDateTime(concat(" + T.format('field_4') + ", 'T00:00:00'), 'M/d(ddd)', 'ko-KR')"
X_START = "substring(" + T.format('field_6') + ", 0, min(5, length(" + T.format('field_6') + ")))"


def shell(chip, bg, fg, title, tag, middle, foot, sched=True):
    sch = ('<tr><td style="padding:12px 28px"><table width="100%" cellpadding="0" cellspacing="0" style="background:#FAF9F8;border-left:4px solid #A72B2B"><tr><td style="padding:16px 20px">'
           '<div style="font-size:24px;font-weight:700;color:#2B2522">' + X_DATE + ' &nbsp;' + X_TIME + '</div>'
           '<div style="font-size:14px;color:#736662;margin-top:4px">' + X_TOUR + '</div></td></tr></table></td></tr>') if sched else ''
    return ('<table width="100%" cellpadding="0" cellspacing="0" style="background:#F3F2F1;' + FONT + '"><tr><td align="center" style="padding:20px 0">'
            '<table width="600" cellpadding="0" cellspacing="0" style="background:#FFFFFF;border:1px solid #E3E0DE">'
            '<tr><td style="background:#A72B2B;padding:16px 28px"><span style="color:#FFFFFF;font-size:12px;letter-spacing:3px;font-weight:700">TDL LAB</span>'
            '<span style="color:#F2CFCF;font-size:12px;float:right">' + tag + '</span></td></tr>'
            '<tr><td style="padding:28px 28px 8px"><span style="display:inline-block;background:' + bg + ';color:' + fg + ';font-size:12px;font-weight:700;padding:5px 12px">' + chip + '</span>'
            '<div style="font-size:22px;font-weight:700;color:#2B2522;margin-top:12px;line-height:1.3">' + title + '</div></td></tr>'
            + sch + middle +
            '<tr><td style="padding:16px 28px 28px;font-size:12px;color:#736662;line-height:1.7;border-top:1px solid #F0EEED">' + foot + '</td></tr>'
            '</table></td></tr></table>')


def button(url, label, secondary=False):
    st = ('border:1px solid #DDDAD9;color:#2B2522;background:#FFFFFF' if secondary else 'background:#A72B2B;color:#FFFFFF')
    return '<a href="' + url + '" style="display:inline-block;' + st + ';text-decoration:none;font-size:14px;font-weight:700;padding:12px 24px">' + label + '</a>'


def box(inner, bg='#FAF9F8', bar=None):
    b = ('border-left:4px solid ' + bar + ';') if bar else ''
    return ('<tr><td style="padding:12px 28px 4px"><table width="100%" cellpadding="0" cellspacing="0" style="background:' + bg + ';' + b + '"><tr><td style="padding:14px 18px;font-size:14px;line-height:1.8;color:#2B2522">'
            + inner + '</td></tr></table></td></tr>')


def rows(items):
    return ('<tr><td style="padding:8px 28px 0"><table width="100%" cellpadding="0" cellspacing="0" style="font-size:14px">'
            + ''.join('<tr><td width="96" style="padding:9px 0;color:#736662;font-size:13px;border-bottom:1px solid #F0EEED">' + k + '</td><td style="padding:9px 0;color:#2B2522;border-bottom:1px solid #F0EEED">' + v + '</td></tr>' for k, v in items)
            + '</table></td></tr>')


def cta(inner):
    return '<tr><td style="padding:16px 28px 4px">' + inner + '</td></tr>'


def find_action(actions, name):
    for k, v in actions.items():
        if k == name:
            return v
        for sub in ('actions',):
            if sub in v:
                r_ = find_action(v[sub], name)
                if r_:
                    return r_
        if 'else' in v:
            r_ = find_action(v['else'].get('actions', {}), name)
            if r_:
                return r_
        for cv in v.get('cases', {}).values():
            r_ = find_action(cv['actions'], name)
            if r_:
                return r_
    return None


def set_mail(action, subject, body):
    P = action['inputs']['parameters']
    P['emailMessage/Subject'] = subject
    P['emailMessage/Body'] = body


import copy

# 앱으로 가는 링크 (관리자 알림 메일의 링크에서 가져옴: 회사 값은 개발자 흐름에 있는 그대로 사용)
nA, dA = flow('TDLVisitSubmitted')
adm = find_action(dA['properties']['definition']['actions'], '관리자알림')
m_ = re.search(r'href="([^"]*requestNo=@\{triggerBody\(\)\?\[\'Title\'\]\})"', adm['inputs']['parameters']['emailMessage/Body'])
assert m_, '관리자 알림 메일의 앱 링크를 찾지 못함'
ADMIN_HREF = m_.group(1)
APP_HOME = ADMIN_HREF.split('?requestNo=')[0]

# ---------------- 흐름 C: 확정 · 거절 · 취소 (본문은 앱 미리보기 창의 글을 그대로 넣음) ----------------
nC, dC = flow('TDLVisitDecision')
cases = dC['properties']['definition']['actions']['Switch']['cases']


def body_text(action):
    b = action['inputs']['parameters']['emailMessage/Body']
    return b[b.index('@{'):b.rindex('</div>')]          # 기존 식(MailBody 가 비면 기본 문구) 그대로


def subj(status_ko):
    return ("@if(empty(trim(coalesce(" + T.format('field_45') + ", ''))), concat('[TDL] " + status_ko + " · ', coalesce(" + T.format('field_20') + ", ''), ' ', "
            + X_SHORT + "), " + T.format('field_45') + ")")


FOOT_C = '신청번호 ' + X_NO + ' · 문의는 센터 담당자에게 직접 연락해 주세요.'
ok_actions = [cases['승인']['actions']['신청자확정메일'], find_action(cases['승인']['actions'], '참석자확정메일')]
for a_ in ok_actions:
    txt = body_text(a_)
    set_mail(a_, subj('방문 확정'), shell('방문 확정', '#EBFBEE', '#2B8A3E', '방문이 확정되었습니다', '방문 확정', box(txt), FOOT_C))
a_ = cases['거절']['actions']['거절메일']
txt = body_text(a_)
set_mail(a_, subj('방문 거절'), shell('거절', '#EFEFED', '#5F5E5B', '요청하신 일정으로는 방문이 어렵습니다', '방문 요청 결과',
                                  box('<div style="font-size:12px;color:#A72B2B;font-weight:700;margin-bottom:6px">거절 사유</div>' + txt, '#FBF4F4', '#A72B2B')
                                  + cta(button(APP_HOME, '다른 날짜로 다시 신청')), FOOT_C))
a_ = cases['취소']['actions']['취소메일']
txt = body_text(a_)
set_mail(a_, subj('일정 취소'), shell('일정 취소', '#EFEFED', '#5F5E5B', '방문 일정이 취소되었습니다', '일정 취소',
                                  box('<div style="font-size:12px;color:#A72B2B;font-weight:700;margin-bottom:6px">취소 사유</div>' + txt, '#FBF4F4', '#A72B2B')
                                  + cta(button(APP_HOME, '새로 신청하기')), FOOT_C))
save(nC, dC)
log.append('흐름 C: 확정 · 거절 · 취소 메일 서식')

# ---------------- 흐름 A: 접수 · 참석자 안내 · 관리자 알림 ----------------
acts = dA['properties']['definition']['actions']
INV = "trim(coalesce(" + T.format('field_42') + ", ''))"
SENT = "@{if(or(empty(" + INV + "), equals(" + INV + ", '-')), '아래 링크를 참석자 분들께 전달해 주세요. 참석자가 직접 정보를 입력하고 동의합니다.', '입력하신 참석자 이메일로는 링크를 이미 보냈습니다. 이메일을 적지 않은 분께만 아래 링크를 전달해 주세요.')}"
a_ = find_action(acts, '접수메일')
set_mail(a_, "@concat('[TDL] 접수 완료 · ', " + T.format('field_20') + ", ' ', " + X_SHORT + ", ' ', " + X_START + ")",
         shell('접수 완료', '#FBF3DB', '#956400', '방문 신청이 접수되었습니다', '방문 신청',
               cta('<div style="font-size:15px;font-weight:700;color:#2B2522">다음 할 일 · 참석자 정보 입력</div><div style="font-size:13px;color:#736662;margin:4px 0 12px;line-height:1.6">' + SENT + '</div>'
                   + button('@{' + T.format('field_36') + '}', '참석자 정보 입력 링크'))
               + rows([('신청번호', X_NO), ('예상 인원', '@{' + T.format('field_34') + '}명')]),
               '센터 담당자가 승인하면 확정 메일을 보내드립니다. 제출 현황은 앱의 [내 신청]에서 볼 수 있습니다.'))
a_ = find_action(acts, '참석자안내')
RET = '입력하신 정보는 참석자 확인 · 출입 등록 · 방문 안내 · 방문 후 만족도 조사 안내에만 쓰이며 <b><u>방문 종료일로부터 3개월 후 파기</u></b>됩니다.'
set_mail(a_, "@concat('[TDL] 참석자 정보 입력 요청 · ', " + X_SHORT + ", ' ', " + X_START + ")",
         shell('참석자 정보 입력', '#FBF4F4', '#A72B2B', '방문 참석자 정보를 입력해 주세요', '참석자 안내',
               cta('<div style="font-size:14px;color:#534A47;line-height:1.7;margin-bottom:12px">@{triggerBody()?[\'field_26\']} @{triggerBody()?[\'field_27\']}님이 위 일정으로 센터 방문을 신청했습니다.<br>출입 등록을 위해 아래 링크에서 정보를 입력해 주세요. 1분 정도 걸립니다.</div>'
                   + button("@{triggerBody()?['field_36']}", '참석자 정보 입력')), RET))
a_ = find_action(acts, '관리자알림')
set_mail(a_, "@concat('[TDL] 새 방문 요청 · ', " + T.format('field_20') + ", ' ', " + X_SHORT + ", ' ', " + X_START + ")",
         shell('새 요청 · 승인 대기', '#FBF3DB', '#956400', '새 방문 요청이 도착했습니다', '관리자 알림',
               rows([('방문 기관', "@{" + T.format('field_20') + "} (@{" + T.format('field_18') + "} @{" + T.format('field_19') + "})"),
                     ('신청자', "@{" + T.format('field_26') + "} @{" + T.format('field_27') + "} · @{" + T.format('field_28') + "} @{" + T.format('field_29') + "}"),
                     ('목적 · 언어', "@{" + T.format('field_22') + "} · @{" + T.format('field_23') + "}")])
               + cta(button(ADMIN_HREF, '승인하러 가기')),
               '신청번호 ' + X_NO))
save(nA, dA)
log.append('흐름 A: 접수 · 참석자 안내 · 관리자 알림 메일 서식')


# ---------------- 흐름 B: 신청번호 못 찾은 참석자 응답 알림 ----------------
# 받는 사람을 흐름에 적어 두지 않고 관리자 목록(TourAdmins, main)에서 읽음 → 담당자가 바뀌어도 데이터 관리 화면에서 관리자만 바꾸면 됨.
# 관리자가 한 명도 없을 때만 ALERT_MAIL(이 zip 을 만들 때 받은 주소)로 보냄.
nB, dB = flow('TDLAttendeeCollect')
fB = dB['properties']['definition']['actions']
cond = find_action(fB, 'Condition')
mailB = cond['else']['actions']['Send_an_email_(V2)']
srcA = find_action(dA['properties']['definition']['actions'], '관리자목록')
pre = {'관리자목록': copy.deepcopy(srcA)}
pre['관리자목록']['runAfter'] = {}
pre['해당관리자'] = {'type': 'Query', 'runAfter': {'관리자목록': ['Succeeded']},
                 'inputs': {'from': "@outputs('관리자목록')?['body/value']", 'where': "@equals(item()?['field_1'], 'main')"}}
pre['관리자메일'] = {'type': 'Select', 'runAfter': {'해당관리자': ['Succeeded']}, 'inputs': {'from': "@body('해당관리자')", 'select': "@item()?['Title']"}}
mailB['runAfter'] = {'관리자메일': ['Succeeded', 'Failed']}
cond['else']['actions'] = dict(pre, **{'Send_an_email_(V2)': mailB})
RESP = "outputs('응답')?['body/{}']"
set_mail(mailB, '[TDL] 신청번호를 찾을 수 없는 참석자 응답',
         shell('확인 필요', '#FBF3DB', '#956400', '신청번호를 찾을 수 없는 참석자 응답이 있습니다', '관리자 알림',
               rows([('입력된 번호', '@{' + RESP.format('rb7f5fe5a6acd4e4a9682af72e5646fd0') + '}'),
                     ('소속', '@{' + RESP.format('r05454227ba1a4826b90ad1ebe7bb0b77') + '}'),
                     ('Forms 응답 ID', "@{triggerOutputs()?['body/resourceData/responseId']}")])
               + cta('<div style="font-size:13px;color:#736662;line-height:1.7">참석자 등록은 되었지만 어느 신청에도 연결되지 않았습니다. Forms 응답 탭에서 확인한 뒤 수동으로 연결해 주세요.</div>'),
               '개인정보 보호를 위해 이름 · 연락처는 메일에 넣지 않았습니다.', sched=False))
mailB['inputs']['parameters']['emailMessage/To'] = "@if(greater(length(body('관리자메일')), 0), join(body('관리자메일'), ';'), '" + ALERT_MAIL + "')"
# 연결 참조를 다른 흐름과 같은 것으로 통일 → 발송 계정을 바꿀 때 솔루션의 연결 참조 3개(Office 365 · SharePoint · Forms)만 바꾸면 모든 흐름이 따라감
refs = dB['properties']['connectionReferences']
MAP = {'new_sharedoffice365_0b741': 'crebc_sharedoffice365_tdl3', 'new_sharedsharepointonline_35b23': 'crebc_sharedsharepointonline_tdl3'}
for k, v_ in refs.items():
    cur = v_['connection']['connectionReferenceLogicalName']
    if cur in MAP:
        v_['connection']['connectionReferenceLogicalName'] = MAP[cur]
save(nB, dB)
log.append('흐름 B: 알림 받는 사람 = 관리자 목록, 연결 참조를 다른 흐름과 통일, 알림 메일 서식')

# 관리자 3개 센터 (12/2): 알림 받는 사람에 center · lab 관리자 추가 (예전 main 도 그대로)
nA2, dA2 = flow('TDLVisitSubmitted')
tA2 = json.dumps(dA2, ensure_ascii=False)
OLD_W = "@or(and(equals(item()?['field_1'], 'main'), equals(triggerBody()?['field_13'], 'Y')), and(equals(item()?['field_1'], 'mtv'), equals(triggerBody()?['field_14'], 'Y')))"
NEW_W = ("@or(and(equals(item()?['field_1'], 'main'), equals(triggerBody()?['field_13'], 'Y')), and(equals(item()?['field_1'], 'mtv'), equals(triggerBody()?['field_14'], 'Y')), "
         "and(equals(item()?['field_1'], 'center'), contains(createArray('center', 'combined', 'center_mtv', 'all3'), triggerBody()?['field_1'])), "
         "and(equals(item()?['field_1'], 'lab'), contains(createArray('lab', 'combined', 'all3', 'other'), triggerBody()?['field_1'])))")
assert tA2.count(OLD_W) == 1, '흐름 A 관리자 알림 받는 사람 조건을 찾지 못함'
save(nA2, json.loads(tA2.replace(OLD_W, NEW_W)))
log.append('흐름 A: 관리자 알림 받는 사람에 메가와이즈(center) · TDL Lab(lab) 관리자 추가')
nB2, dB2 = flow('TDLAttendeeCollect')
tB2 = json.dumps(dB2, ensure_ascii=False)
OLD_B = "@equals(item()?['field_1'], 'main')"
assert tB2.count(OLD_B) == 1, '흐름 B 관리자 조건을 찾지 못함'
save(nB2, json.loads(tB2.replace(OLD_B, "@or(equals(item()?['field_1'], 'main'), equals(item()?['field_1'], 'center'), equals(item()?['field_1'], 'lab'))")))
log.append('흐름 B: 알림 받는 관리자에 center · lab 추가')

# 직무 수집 제거 (12/2): 흐름 B 가 Forms 직무 답을 VisitAttendees.Jobs(field_6) 에 넣던 칸 삭제
nB3, dB3 = flow('TDLAttendeeCollect')
_cnt = [0]


def _drop_jobs(o):
    if isinstance(o, dict):
        if 'item/field_6' in o and 'string(' in str(o['item/field_6']):
            del o['item/field_6']
            _cnt[0] += 1
        for v_ in o.values():
            _drop_jobs(v_)
    elif isinstance(o, list):
        for v_ in o:
            _drop_jobs(v_)


_drop_jobs(dB3)
assert _cnt[0] == 1, f'흐름 B 직무 칸 {_cnt[0]}곳'
save(nB3, dB3)
log.append('흐름 B: 직무(Jobs) 채우기 삭제')
