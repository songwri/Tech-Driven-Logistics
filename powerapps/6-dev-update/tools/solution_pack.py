# 개발자 솔루션 zip 과 같은 폴더 · 파일 · 항목 순서로 다시 묶음 (버전 +1)
#
#   python3 solution_pack.py <개발자 솔루션 zip> <msapp_build.py 출력 폴더> <mail-templates.md> <출력 zip>
#
# 바꾸는 것: CanvasApps/*_DocumentUri.msapp (앱), 흐름 4개, solution.xml 버전, customizations.xml 앱 버전 시각
# 이 파일에는 회사 값이 없음 (사이트 주소 · 목록 ID 는 개발자 흐름에서 그대로 가져옴)
import copy, datetime, io, json, os, re, sys, zipfile

SRC_ZIP, MS, MAIL_MD, OUT_ZIP = sys.argv[1:5]
NOW = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
src = zipfile.ZipFile(SRC_ZIP)
files = {i.filename: src.read(i) for i in src.infolist()}
order = [i.filename for i in src.infolist()]
APP = next(n for n in order if n.endswith('_DocumentUri.msapp'))


# ---------------------------------------------------------------- 1. 앱 (.msapp): 원본 항목 순서 · 백슬래시 경로
orig_ms = [i.filename for i in zipfile.ZipFile(io.BytesIO(files[APP])).infolist()]
have = set()
for root, _, fs in os.walk(MS):
    for f in fs:
        have.add(os.path.relpath(os.path.join(root, f), MS).replace('/', '\\'))
ms_order = [n for n in orig_ms if n in have]
new_pairs = []
for n in sorted(have - set(ms_order)):
    if n.startswith('Controls\\'):
        nm = json.load(open(os.path.join(MS, n.replace('\\', '/')), encoding='utf-8'))['TopParent']['Name']
        new_pairs += [n, f'Src\\{nm}.pa.yaml']
i = ms_order.index('Controls\\1.json')
ms_order[i:i] = new_pairs
assert set(ms_order) == have, sorted(have - set(ms_order))
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in ms_order:
        z.writestr(n, open(os.path.join(MS, n.replace('\\', '/')), 'rb').read())
files[APP] = buf.getvalue()


# ---------------------------------------------------------------- 2. 흐름
def flow(prefix):
    n = next(x for x in order if x.startswith('Workflows/' + prefix))
    return n, json.loads(files[n])


def save(n, d):
    files[n] = json.dumps(d, ensure_ascii=False).encode('utf-8')


SITE = json.loads(files[flow('TDLRetention')[0]])['properties']['definition']['actions']['만료']['inputs']['parameters']['dataset']
VR_ID = json.loads(files[flow('TDLVisitSubmitted')[0]])['properties']['definition']['triggers']
VR_ID = next(iter(VR_ID.values()))['inputs']['parameters']['table']          # VisitRequests 목록 ID
TB_ID = '304496d5-dd37-464e-9197-cc91ecb3536d'                                  # TourBusy (개발자 앱 DataSources 와 같음)
TA_ID = '93f81b70-a32a-4d89-8e3c-ac1892798c75'                                  # TourAdmins
HDR_V = {'Accept': 'application/json;odata=nometadata', 'Content-Type': 'application/json;odata=verbose'}
HDR_N = {'Accept': 'application/json;odata=nometadata', 'Content-Type': 'application/json;odata=nometadata'}


def sp_http(method, uri, body, run_after, headers=None):
    """SharePoint 'HTTP 요청 보내기' (표준 커넥터, 개발자 흐름과 같은 연결)"""
    p = {'dataset': SITE, 'parameters/method': method, 'parameters/uri': uri, 'parameters/headers': headers or HDR_N}
    if body is not None:
        p['parameters/body'] = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)
    return {'type': 'OpenApiConnection', 'runAfter': run_after,
            'inputs': {'host': {'apiId': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                                'connectionName': 'shared_sharepointonline', 'operationId': 'HttpRequest'},
                       'parameters': p}}


# 2-1 접수: 관리자 수기 등록(신청번호 M...)은 신청 담당자 접수 메일 · 센터 관리자 알림 없음.
#      단, 참석자 이메일(InviteEmails = field_39)을 넣은 수기 등록은 참석자 정보 입력 Forms 링크 메일만 보낸다.
n, d = flow('TDLVisitSubmitted')
df = d['properties']['definition']
INVITE = "trim(coalesce(triggerOutputs()?['body/field_39'], ''))"
for t in df['triggers'].values():
    # 이력 가져오기(TDLImportHistory)로 들어온 행은 MailedStatus(field_40)가 채워져 있어 메일을 보내지 않음
    t['conditions'] = [{'expression': "@and(empty(trim(coalesce(triggerOutputs()?['body/field_40'], ''))), or(not(startsWith(triggerOutputs()?['body/Title'], 'M')), and(not(equals(" + INVITE + ", '')), not(equals(" + INVITE + ", '-')))))"}]
acts = df['actions']
moved = {k: acts.pop(k) for k in ['Send_an_email_(V2)', '관리자목록', '해당관리자', '관리자메일', 'Debug_001', 'Condition_2']}
invite = acts.pop('Condition')                                    # 참석자 초대 (field_39 가 비어 있지 않으면)
moved['Send_an_email_(V2)']['runAfter'] = {}
moved['관리자목록']['runAfter'] = {'Send_an_email_(V2)': ['Succeeded']}
acts['접수와알림'] = {'type': 'If', 'runAfter': {},
                   'expression': {'and': [{'not': {'startsWith': ["@triggerBody()?['Title']", 'M']}}]},
                   'actions': moved, 'else': {'actions': {}}}
invite['runAfter'] = {'접수와알림': ['Succeeded', 'Skipped']}
acts['참석자초대'] = invite
save(n, d)

# 2-2 참석자 응답: 동의하지 않은 응답(Forms 분기로 성함 없이 끝남)은 저장하지 않음 (보안팀 검토)
n, d = flow('TDLAttendeeCollect')
acts = d['properties']['definition']['actions']
name_expr = acts['Create_item']['inputs']['parameters']['item/Title']          # 성함 답변
assert name_expr.startswith("@outputs('응답')")
acts['동의확인'] = {'type': 'If', 'runAfter': {'응답': ['Succeeded']},
                 'expression': {'and': [{'equals': ['@empty(trim(coalesce(' + name_expr[1:] + ", '')))", True]}]},
                 'actions': {'동의안함_종료': {'type': 'Terminate', 'runAfter': {}, 'inputs': {'runStatus': 'Succeeded'}}},
                 'else': {'actions': {}}}
acts['신청찾기']['runAfter'] = {'동의확인': ['Succeeded']}
save(n, d)

# 2-3 보관 기간: 매일, 방문 종료일로부터 3개월 지난 참석자 정보 삭제 (보안팀 검토)
n, d = flow('TDLRetention')
df = d['properties']['definition']
for t in df['triggers'].values():
    t['recurrence'] = {'frequency': 'Day', 'interval': 1, 'timeZone': 'Korea Standard Time', 'schedule': {'hours': ['3'], 'minutes': [0]}}
p = df['actions']['만료']['inputs']['parameters']
p['$filter'] = "field_9 lt '@{addToTime(utcNow(), -3, 'Month', 'yyyy-MM-dd')}'"   # field_9 = VisitAttendees 의 VisitDate (흐름 B 와 같은 열)
save(n, d)

# 2-4 결정: 완료 → 참석자에게 방명록(만족도 조사) 요청 메일
n, d = flow('TDLVisitDecision')
df = d['properties']['definition']
for t in df['triggers'].values():
    e = t['conditions'][0]['expression']
    t['conditions'][0]['expression'] = e.replace("equals(triggerOutputs()?['body/field_17'], '취소')",
        "equals(triggerOutputs()?['body/field_17'], '취소'),       equals(triggerOutputs()?['body/field_17'], '완료')")
    assert "'완료'" in t['conditions'][0]['expression']
cases = df['actions']['Switch']['cases']
get_tpl = cases['취소']['actions']['점유']
mail_tpl = cases['승인']['actions']['Send_an_email_(V2)']
att_table = json.loads(files[flow('TDLAttendeeCollect')[0]])['properties']['definition']['actions']['Create_item']['inputs']['parameters']['table']

md = open(MAIL_MD, encoding='utf-8').read()
f1 = md.split('## F-1.')[1].split('```html')[1].split('```')[0].strip()
f2 = md.split('## F-2.')[1].split('```html')[1].split('```')[0].strip()
REP = {'{{DateKey}}': "@{triggerBody()?['field_4']}", '{{TourName}}': "@{triggerBody()?['field_2']}",
       '{{ScheduleText}}': "@{triggerBody()?['field_6']}", '{{후기링크}}': "@{outputs('후기링크')}"}
for k, v in REP.items():
    f1, f2 = f1.replace(k, v), f2.replace(k, v)
i = f1.index('<p style="margin:0 0 22px')
j = f1.index('<div style="border:1px solid #e3e0de;border-left')
s = f1.index('<div style="font-size:14px;line-height:1.9')
k = f1.index('\n  </div>\n  <div style="padding:16px 28px')
lead_ko, box, sect_ko = f1[i:j], f1[j:s], f1[s:k]
lead_en, sect_en = f2[:f2.index('<div style="font-size:14px')], f2[f2.index('<div style="font-size:14px'):]
white = sect_ko.replace('background:#a72b2b;color:#ffffff;border:1px solid #a72b2b', 'background:#ffffff;color:#a72b2b;border:1px solid #a72b2b')
body_ko = f1
body_en = (f1[:i].replace('방문해 주셔서 감사합니다</div>', 'Thank you for visiting</div>') + lead_en + box + sect_en
           + '\n<hr style="border:0;border-top:1px solid #e3e0de;margin:26px 0;">\n' + lead_ko + white + f1[k:])
assert '{{' not in body_ko + body_en and body_en.count('<div') == body_en.count('</div>')

get_att = copy.deepcopy(get_tpl)
get_att['inputs']['parameters'] = {'dataset': get_tpl['inputs']['parameters']['dataset'], 'table': att_table,
                                   '$filter': "field_1 eq '@{triggerBody()?['Title']}'"}   # field_1 = RequestNo
get_att['runAfter'] = {}
send = copy.deepcopy(mail_tpl)
send['runAfter'] = {}
# 한국어 메일: 한국어 투어이고, 받는 주소가 외국인 이름(한글 없는 이름) 참석자의 주소가 아닐 때 (웹 feedbackEnglish_ 와 같음)
KO_MAIL = "and(equals(triggerBody()?['field_23'], '한국어'), not(contains(body('영문주소'), items('후기대상_각각'))))"
send['inputs']['parameters'] = {
    'emailMessage/To': "@items('후기대상_각각')",
    'emailMessage/Subject': "@{if(" + KO_MAIL + ", '[TDL] 방문해 주셔서 감사합니다 · 만족도와 개선 의견을 남겨 주세요', '[TDL] Thank you for visiting · 방문해 주셔서 감사합니다')}",
    'emailMessage/Body': "@{if(" + KO_MAIL + ", outputs('본문_한국어'), outputs('본문_외국어'))}",
    'emailMessage/Importance': 'Normal'}
cases['완료'] = {'case': '완료', 'actions': {
    # 방명록 Forms 를 만든 뒤 미리 채운 링크로 바꿈 (TOURQ = 투어 이름, REQNO = 신청번호). 바꾸기 전에는 아래 조건에서 걸러져 보내지 않음
    '설정읽기': sp_http('GET', "_api/web/lists/getbytitle('TDLConfig')/items?$filter=Title eq 'FeedbackLink'&$select=Value", None, {}),
    '후기링크': {'type': 'Compose', 'runAfter': {'설정읽기': ['Succeeded', 'Failed']},
              'inputs': "@replace(replace(coalesce(body('설정읽기')?['value']?[0]?['Value'], ''), 'TOURQ', encodeUriComponent(triggerBody()?['field_2'])), 'REQNO', triggerBody()?['Title'])"},
    '보낼조건': {'type': 'If', 'runAfter': {'후기링크': ['Succeeded']},
             'expression': {'and': [
                 {'startsWith': ["@outputs('후기링크')", 'https://forms']},
                 # 수기 등록(M...)은 FeedbackMailOn = Y 로 정한 건만 (VisitRequests 의 FeedbackMailOn 열, 앱 수기 등록 창의 '방문 완료 시 방명록 메일')
                 {'or': [{'not': {'startsWith': ["@triggerBody()?['Title']", 'M']}},
                         {'equals': ["@coalesce(triggerBody()?['FeedbackMailOn'], 'N')", 'Y']}]},
                 {'greaterOrEquals': ["@formatDateTime(triggerBody()?['Created'], 'yyyy-MM-dd')", '2026-10-22']},
                 {'lessOrEquals': ["@formatDateTime(triggerBody()?['field_3'], 'yyyy-MM-dd')", "@formatDateTime(convertFromUtc(utcNow(), 'Korea Standard Time'), 'yyyy-MM-dd')"]}]},
             'actions': {
                 '후기참석자': get_att,
                 '참석확인': {'type': 'Query', 'runAfter': {'후기참석자': ['Succeeded']},
                          'inputs': {'from': "@outputs('후기참석자')?['body/value']", 'where': "@not(equals(item()?['Status'], '미매칭'))"}},
                 '후기주소': {'type': 'Select', 'runAfter': {'참석확인': ['Succeeded']},
                          'inputs': {'from': "@body('참석확인')", 'select': "@toLower(trim(coalesce(item()?['Email'], '')))"}},
                 '받는사람': {'type': 'Query', 'runAfter': {'후기주소': ['Succeeded']},
                          'inputs': {'from': "@union(body('후기주소'), body('후기주소'))", 'where': "@and(contains(item(), '@'), contains(item(), '.'))"}},
                 # 외국인 이름(이름이 있고 한글이 없음) 참석자의 주소. 한글 음절은 URL 인코딩하면 %EA~%ED 로 시작한다
                 '외국인이름': {'type': 'Query', 'runAfter': {'받는사람': ['Succeeded']},
                           'inputs': {'from': "@body('참석확인')", 'where': "@and(not(empty(trim(coalesce(item()?['Title'], '')))), "
                                      + ", ".join("not(contains(toUpper(uriComponent(trim(coalesce(item()?['Title'], '')))), '%%%s'))" % h for h in ['EA', 'EB', 'EC', 'ED'])
                                      + ")"}},
                 '영문주소': {'type': 'Select', 'runAfter': {'외국인이름': ['Succeeded']},
                          'inputs': {'from': "@body('외국인이름')", 'select': "@toLower(trim(coalesce(item()?['Email'], '')))"}},
                 '본문_한국어': {'type': 'Compose', 'runAfter': {'영문주소': ['Succeeded']}, 'inputs': body_ko},
                 '본문_외국어': {'type': 'Compose', 'runAfter': {'본문_한국어': ['Succeeded']}, 'inputs': body_en},
                 '후기대상_각각': {'type': 'Foreach', 'runAfter': {'본문_외국어': ['Succeeded']},
                              'foreach': "@body('받는사람')", 'actions': {'Send_an_email_(V2)_3': send}},
             }, 'else': {'actions': {}}}}}
save(n, d)


# 2-5 보관 기간: 등록 1년 지난 방명록 삭제 (원본 + 공개 행). 목록은 TDLSetup 이 만든 이름으로 찾음
n, d = flow('TDLRetention')
df = d['properties']['definition']
last = list(df['actions'])[-1]
df['actions']['방명록만료'] = sp_http('GET', "_api/web/lists/getbytitle('Guestbook')/items?$select=Id&$top=5000&$filter=Created lt datetime'@{addDays(utcNow(), -365, 'yyyy-MM-ddTHH:mm:ssZ')}'", None, {last: ['Succeeded', 'Failed']})
df['actions']['방명록삭제'] = {'type': 'Foreach', 'runAfter': {'방명록만료': ['Succeeded']}, 'foreach': "@body('방명록만료')?['value']",
    'actions': {
        '공개행삭제': sp_http('POST', "_api/web/lists/getbytitle('GuestbookPublic')/GetItems", None, {}),
        '원본삭제': sp_http('POST', "_api/web/lists/getbytitle('Guestbook')/items(@{items('방명록삭제')?['Id']})", '', {'공개행삭제': ['Succeeded', 'Failed']},
                        {'Accept': 'application/json;odata=nometadata', 'IF-MATCH': '*', 'X-HTTP-Method': 'DELETE'})}}
# 공개 행: Title = 원본 ID 인 행을 찾아 지움
df['actions']['방명록삭제']['actions']['공개행찾기'] = sp_http('GET', "_api/web/lists/getbytitle('GuestbookPublic')/items?$select=Id&$filter=Title eq '@{items('방명록삭제')?['Id']}'", None, {})
df['actions']['방명록삭제']['actions']['공개행삭제'] = {'type': 'Foreach', 'runAfter': {'공개행찾기': ['Succeeded']}, 'foreach': "@body('공개행찾기')?['value']",
    'actions': {'공개행지움': sp_http('POST', "_api/web/lists/getbytitle('GuestbookPublic')/items(@{items('공개행삭제')?['Id']})", '', {},
                                   {'Accept': 'application/json;odata=nometadata', 'IF-MATCH': '*', 'X-HTTP-Method': 'DELETE'})}}
save(n, d)

# 2-6 새 흐름 2개: 설치(TDLSetup) · 이력 가져오기(TDLImportHistory). 솔루션에 같은 방식으로 등록
import uuid
NS = uuid.UUID('6f3b2a10-7c1d-4e55-9a7e-2d1b0c9f4e11')


def add_flow(name, definition):
    wid = str(uuid.uuid5(NS, name))                       # 다시 만들어도 같은 ID (업그레이드 가져오기에서 같은 흐름으로 인식)
    base = json.loads(files[flow('TDLRetention')[0]])
    base['properties']['definition'] = definition
    fname = f'Workflows/{name}-{wid.upper()}.json'
    files[fname] = json.dumps(base, ensure_ascii=False).encode('utf-8')
    last_wf = max(i for i, x in enumerate(order) if x.startswith('Workflows/'))
    order.insert(last_wf + 1, fname)
    cx = files['customizations.xml'].decode('utf-8')
    m = re.search(r'\s*<Workflow WorkflowId="\{[^}]+\}" Name="TDLRetention">.*?</Workflow>', cx, re.S)
    w = m.group(0)
    w = re.sub(r'WorkflowId="\{[^}]+\}"', f'WorkflowId="{{{wid}}}"', w)
    w = w.replace('Name="TDLRetention"', f'Name="{name}"').replace('description="TDLRetention"', f'description="{name}"')
    w = re.sub(r'<JsonFileName>[^<]*</JsonFileName>', f'<JsonFileName>/{fname}</JsonFileName>', w)
    cx = cx.replace('</Workflows>', w.lstrip('\n') + '\n  </Workflows>', 1)
    files['customizations.xml'] = cx.encode('utf-8')
    sx = files['solution.xml'].decode('utf-8')
    sx = sx.replace('<RootComponent type="300"', f'<RootComponent type="29" id="{{{wid}}}" behavior="0" />\n      <RootComponent type="300"', 1)
    files['solution.xml'] = sx.encode('utf-8')


def manual_trigger(props):
    return {'manual': {'type': 'Request', 'kind': 'Button',
                       'inputs': {'schema': {'type': 'object', 'properties': props, 'required': []}}}}


DEF0 = {k: v for k, v in json.loads(files[flow('TDLRetention')[0]])['properties']['definition'].items() if k not in ('actions', 'triggers')}
VERB = HDR_V
MERGE = {'Accept': 'application/json;odata=nometadata', 'Content-Type': 'application/json;odata=verbose', 'IF-MATCH': '*', 'X-HTTP-Method': 'MERGE'}


def fx(typ, name, extra=''):
    t = {'Text': "Type='Text'", 'Note': "Type='Note' NumLines='6' RichText='FALSE'", 'Number': "Type='Number'",
         'DateTime': "Type='DateTime' Format='DateTime'"}[typ]
    return f"<Field {t} DisplayName='{name}' Name='{name}' StaticName='{name}'>{extra}</Field>"


def add_field(uri_list, typ, name, extra=''):
    return {'parameters': {'__metadata': {'type': 'SP.XmlSchemaFieldCreationInformation'}, 'SchemaXml': fx(typ, name, extra), 'Options': 24}}


steps = []                      # (이름, 메서드, 주소, 본문, 머리글)
VRL = f"_api/web/lists(guid'{VR_ID}')"
for typ, nm, ex in [('Text', 'PartnerName', ''), ('Note', 'Guides', ''), ('Number', 'ActualHeadcount', ''), ('Text', 'FeedbackMailOn', '<Default>N</Default>')]:
    steps.append((f'열_{nm}', 'POST', VRL + '/fields/createfieldasxml', add_field(VRL, typ, nm, ex), VERB))
LISTS = {
    'Guestbook': ('방명록 원본 (실명). 작성자는 자기 글만, 관리자(편집 권한 이상)는 전부', 2, 2,
                  [('Text', 'Company'), ('Text', 'Team'), ('Text', 'Role'), ('Number', 'Rating'), ('Note', 'Message'), ('Text', 'Tour'),
                   ('Text', 'Hidden'), ('DateTime', 'ConsentAt'), ('Text', 'Source'), ('Text', 'RequestNo')]),
    'GuestbookPublic': ('방명록 공개용 (가명 값만). 전 직원 읽기, 작성자는 자기 행만 수정', 1, 2,
                        [('Text', 'DisplayName'), ('Text', 'DisplayCompany'), ('Text', 'DisplayTeam'), ('Text', 'Role'), ('Number', 'Rating'),
                         ('Note', 'Message'), ('Text', 'Tour'), ('DateTime', 'WrittenAt')]),
    'GuideRoster': ('투어 가이드 명단 (가이드 배정 화면)', 1, 1, [('Text', 'RankTitle'), ('Text', 'CanOperate'), ('Number', 'SortOrder')]),
    'TDLConfig': ('TDL 방문 예약 설정 값 (Title = 이름, Value = 값)', 1, 1, [('Note', 'Value')]),
}
for ln, (desc, rs, ws, cols) in LISTS.items():
    steps.append((f'목록_{ln}', 'POST', '_api/web/lists',
                  {'__metadata': {'type': 'SP.List'}, 'AllowContentTypes': True, 'BaseTemplate': 100, 'ContentTypesEnabled': False, 'Description': desc, 'Title': ln}, VERB))
    L = f"_api/web/lists/getbytitle('{ln}')"
    for typ, nm in cols:
        steps.append((f'열_{ln}_{nm}', 'POST', L + '/fields/createfieldasxml', add_field(L, typ, nm), VERB))
    steps.append((f'권한_{ln}', 'POST', L, {'__metadata': {'type': 'SP.List'}, 'ReadSecurity': rs, 'WriteSecurity': ws}, MERGE))

acts, prev = {}, None
for nm, meth, uri, body, hd in steps:
    acts[nm] = sp_http(meth, uri, body, {prev: ['Succeeded', 'Failed']} if prev else {}, hd)   # 이미 있으면 실패해도 다음으로 (다시 실행해도 됨)
    prev = nm
# 실행한 사람을 데이터 관리 계정으로 (TourAdmins: Title = 메일 소문자, field_1 = Site)
ME = "toLower(triggerOutputs()?['headers']?['x-ms-user-email'])"
acts['관리자찾기'] = sp_http('GET', f"_api/web/lists(guid'{TA_ID}')/items?$select=Id&$filter=Title eq '@{{{ME}}}' and field_1 eq 'data'", None, {prev: ['Succeeded', 'Failed']})
acts['관리자등록'] = {'type': 'If', 'runAfter': {'관리자찾기': ['Succeeded']},
                 'expression': {'and': [{'equals': ["@length(body('관리자찾기')?['value'])", 0]}]},
                 'actions': {'관리자추가': sp_http('POST', f"_api/web/lists(guid'{TA_ID}')/items", '{"Title": "@{' + ME + '}", "field_1": "data"}', {})},
                 'else': {'actions': {}}}
# 가이드 명단 (비어 있을 때만)
import csv
roster = [dict(row, SortOrder=int(row['SortOrder'])) for row in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '1-sharepoint', 'GuideRoster.csv'), encoding='utf-8-sig'))]
acts['명단확인'] = sp_http('GET', "_api/web/lists/getbytitle('GuideRoster')/items?$select=Id&$top=1", None, {'관리자등록': ['Succeeded', 'Failed']})
acts['명단넣기'] = {'type': 'If', 'runAfter': {'명단확인': ['Succeeded']},
                'expression': {'and': [{'equals': ["@length(body('명단확인')?['value'])", 0]}]},
                'actions': {'명단각각': {'type': 'Foreach', 'runAfter': {}, 'foreach': '@outputs(\'명단값\')',
                                     'actions': {'명단추가': sp_http('POST', "_api/web/lists/getbytitle('GuideRoster')/items", "@{string(items('명단각각'))}", {})}},
                            '명단값': {'type': 'Compose', 'runAfter': {}, 'inputs': roster}},
                'else': {'actions': {}}}
acts['명단넣기']['actions']['명단각각']['runAfter'] = {'명단값': ['Succeeded']}
# 방명록 Forms 링크 (입력했을 때만 TDLConfig 에 저장 · 바꾸기)
LINK = "trim(coalesce(triggerBody()?['text'], ''))"
acts['링크찾기'] = sp_http('GET', "_api/web/lists/getbytitle('TDLConfig')/items?$select=Id&$filter=Title eq 'FeedbackLink'", None, {'명단넣기': ['Succeeded', 'Failed']})
acts['링크저장'] = {'type': 'If', 'runAfter': {'링크찾기': ['Succeeded', 'Failed']},
                'expression': {'and': [{'not': {'equals': ['@' + LINK, '']}}]},
                'actions': {'링크지움': {'type': 'Foreach', 'runAfter': {}, 'foreach': "@coalesce(body('링크찾기')?['value'], json('[]'))",
                                      'actions': {'링크행지움': sp_http('POST', "_api/web/lists/getbytitle('TDLConfig')/items(@{items('링크지움')?['Id']})", '', {},
                                                                     {'Accept': 'application/json;odata=nometadata', 'IF-MATCH': '*', 'X-HTTP-Method': 'DELETE'})}},
                            '링크넣기': sp_http('POST', "_api/web/lists/getbytitle('TDLConfig')/items", '{"Title": "FeedbackLink", "Value": "@{' + LINK + '}"}', {'링크지움': ['Succeeded']})},
                'else': {'actions': {}}}
setup_def = dict(DEF0, triggers=manual_trigger({'text': {'title': '방명록 Forms 링크 (아직 없으면 비워 두기)', 'type': 'string', 'x-ms-dynamically-added': True,
                                                        'description': 'Forms 미리 채운 링크. 투어 자리는 TOURQ, 신청번호 자리는 REQNO', 'x-ms-content-hint': 'TEXT'}}),
                 actions=acts)
add_flow('TDLSetup', setup_def)

# 이력 가져오기: 사이트 '문서' 라이브러리에 올린 tdl_history.json 을 VisitRequests · TourBusy 에 넣음 (같은 신청번호는 건너뜀)
ITEM = "items('{0}')"
imp = {
    '파일': {'type': 'OpenApiConnection', 'runAfter': {},
           'inputs': {'host': {'apiId': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline', 'connectionName': 'shared_sharepointonline',
                               'operationId': 'GetFileContentByPath'},
                      'parameters': {'dataset': SITE, 'path': '/Shared Documents/tdl_history.json', 'inferContentType': False}}},
    '내용': {'type': 'Compose', 'runAfter': {'파일': ['Succeeded']},
           'inputs': "@json(if(contains(string(body('파일')), '$content'), base64ToString(body('파일')?['$content']), string(body('파일'))))"},
    '신청각각': {'type': 'Foreach', 'runAfter': {'내용': ['Succeeded']}, 'foreach': "@outputs('내용')?['VisitRequests']",
             'actions': {
                 '신청있나': sp_http('GET', f"_api/web/lists(guid'{VR_ID}')/items?$select=Id&$filter=Title eq '@{{items('신청각각')?['Title']}}'", None, {}),
                 '신청넣기': {'type': 'If', 'runAfter': {'신청있나': ['Succeeded']},
                          'expression': {'and': [{'equals': ["@length(body('신청있나')?['value'])", 0]}]},
                          'actions': {'신청추가': sp_http('POST', f"_api/web/lists(guid'{VR_ID}')/items", "@{string(items('신청각각'))}", {})},
                          'else': {'actions': {}}}}},
    '자리각각': {'type': 'Foreach', 'runAfter': {'신청각각': ['Succeeded', 'Failed']}, 'foreach': "@coalesce(outputs('내용')?['TourBusy'], json('[]'))",
             'actions': {
                 '자리있나': sp_http('GET', f"_api/web/lists(guid'{TB_ID}')/items?$select=Id&$filter=Title eq '@{{items('자리각각')?['Title']}}'", None, {}),
                 '자리넣기': {'type': 'If', 'runAfter': {'자리있나': ['Succeeded']},
                          'expression': {'and': [{'equals': ["@length(body('자리있나')?['value'])", 0]}]},
                          'actions': {'자리추가': sp_http('POST', f"_api/web/lists(guid'{TB_ID}')/items", "@{string(items('자리각각'))}", {})},
                          'else': {'actions': {}}}}},
}
add_flow('TDLImportHistory', dict(DEF0, triggers=manual_trigger({}), actions=imp))


# ---------------------------------------------------------------- 3. 버전
sx = files['solution.xml'].decode('utf-8')
v = re.search(r'<Version>(\d+)\.(\d+)\.(\d+)\.(\d+)</Version>', sx)
new_ver = f'{v.group(1)}.{v.group(2)}.{v.group(3)}.{int(v.group(4)) + 1}'
files['solution.xml'] = sx.replace(v.group(0), f'<Version>{new_ver}</Version>', 1).encode('utf-8')
cx = files['customizations.xml'].decode('utf-8')
files['customizations.xml'] = re.sub(r'<AppVersion>[^<]*</AppVersion>', f'<AppVersion>{NOW}</AppVersion>', cx, count=1).encode('utf-8')

# ---------------------------------------------------------------- 4. 묶기 (원본 순서)
with zipfile.ZipFile(OUT_ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in order:
        z.writestr(n, files[n])
print('ok', new_ver, OUT_ZIP, len(ms_order), 'app entries')
