/**
 * TDL Lab — 방문 예약 / 방명록 백엔드 (Google Apps Script 웹앱)
 *
 * 사이트는 GitHub Pages 정적 호스팅이라 서버가 없습니다. 이 스크립트를 웹앱으로
 * 배포하면 발급되는 URL 하나만 사이트에 넣으면 되고, 토큰이나 API 키를 사이트
 * 코드에 두지 않습니다.
 *
 *   GET  ?                      → 방명록(마스킹된 값) + 예약 불가 구간 반환
 *   GET  ?action=confirm|cancel → (예전 메일 링크) 관리자 페이지로 안내만 함. 승인·거절은 관리자 페이지에서
 *   GET  ?action=version        → 배포된 코드 버전
 *   POST                        → { type: 'guestbook' | 'reservation' | 'admin', ... }
 *
 * 방명록의 실명·실제 소속과 예약자의 연락처는 시트에만 남고 공개 GET 으로는
 * 나가지 않습니다. 관리자 페이지는 스크립트 속성의 관리자 키를 보내야 예약 목록을 볼 수 있고,
 * 키에 따라 볼 수 있는 예약이 다릅니다.
 *   ADMIN_KEY     → /admin/     메가와이즈 센터 · TDL Lab 이 들어간 예약
 *   MTV_ADMIN_KEY → /admin-mtv/ 시화MTV 가 들어간 예약
 *   HQ_ADMIN_KEY  → /admin-hq/  전체 (보기 전용 통합 관제)
 * 메가와이즈 + 시화MTV, 3개 센터 투어는 두 관리자 페이지에 함께 보이고, 두 곳이 모두 승인해야 확정된다.
 */

/**
 * 알림 메일 수신자: 방문 예약 신청 알림을 투어가 들르는 곳의 담당자에게 보낸다.
 *   TDL Lab 이 들어간 투어      → TDL 투어 담당자 (MAIL_TO)
 *   메가와이즈 센터가 들어간 투어 → 센터 투어 담당자 (CENTER_MAIL_TO)
 *   시화MTV 가 들어간 투어      → 시화MTV 담당자 (MTV_MAIL_TO)
 * 복합 투어는 메가와이즈 · Lab 쪽과 시화MTV 쪽에 각자의 관리자 페이지 버튼이 든 메일을 따로 보낸다.
 * 방명록 등록은 메일을 보내지 않는다. (관리자 페이지 · 시트에서 확인)
 *
 * 이 저장소는 공개라 직원 메일 주소를 코드에 적지 않고, Apps Script 의 스크립트 속성에 둔다.
 *   프로젝트 설정(톱니바퀴) → 스크립트 속성
 *     MAIL_TO        = TDL 투어 담당자 a@lxpantos.com,b@lxpantos.com,...
 *     CENTER_MAIL_TO = 센터 투어 담당자 c@lxpantos.com,d@lxpantos.com,...
 *     MTV_MAIL_TO    = 시화MTV 담당자 e@lxpantos.com,...
 * 쉼표 · 세미콜론 · 줄바꿈으로 여러 명을 구분한다. 속성은 저장 즉시 적용되어 재배포가 필요 없다.
 * MAIL_TO 가 비어 있으면 DEFAULT_MAIL_TO 로, CENTER_MAIL_TO · MTV_MAIL_TO 가 비어 있으면 TDL 담당자에게 대신 보낸다
 * (알림이 아무에게도 가지 않는 일이 없게).
 * 신청자에게 가는 승인 · 거절 메일의 회신 주소는 그 예약의 알림을 받은 담당자들이다.
 */
var DEFAULT_MAIL_TO = 'daehyun.kim1@lxpantos.com';

/**
 * 메일에 표시되는 보내는 사람 이름. 보내는 사람 '주소'는 스크립트를 소유한 구글 계정이라 바꿀 수 없고,
 * 이름만 바뀐다. (예: 'LX판토스 센터 방문관리 <계정 주소>')
 */
var MAIL_SENDER_NAME = 'LX판토스 센터 방문관리';

function mailList_(property) {
  var raw = PropertiesService.getScriptProperties().getProperty(property) || '';
  return String(raw).split(/[,;\s]+/).filter(function (address) { return address; });
}

function uniqueMails_(list) {
  var seen = {};
  return list.filter(function (address) {
    var key = address.toLowerCase();
    if (seen[key]) return false;
    seen[key] = true;
    return true;
  });
}

/** 투어의 한 관리 단위(main = 메가와이즈 · Lab, mtv = 시화MTV) 담당자 메일 목록 */
function siteMailList_(tour, site) {
  var tdl = mailList_('MAIL_TO');
  if (!tdl.length) tdl = [DEFAULT_MAIL_TO];
  var places = tour === 'other' ? ['lab'] : TOURS[tour].places;
  var list = [];
  if (site === 'main') {
    if (places.indexOf('center') !== -1) {
      var center = mailList_('CENTER_MAIL_TO');
      list = list.concat(center.length ? center : tdl);
    }
    if (places.indexOf('lab') !== -1) list = list.concat(tdl);
  } else if (places.indexOf('mtv') !== -1) {
    var mtv = mailList_('MTV_MAIL_TO');
    list = list.concat(mtv.length ? mtv : tdl);
  }
  return uniqueMails_(list);
}

/** 투어 종류별 알림 수신자 전체 (MailApp 의 to · replyTo 에 그대로 쓰는 쉼표 구분 문자열, 중복 제거) */
function mailTo_(tour) {
  return uniqueMails_(siteMailList_(tour, 'main').concat(siteMailList_(tour, 'mtv'))).join(',');
}
var SITE_URL = 'https://songwri.github.io/Tech-Driven-Logistics/';
var ADMIN_URL = SITE_URL + 'admin/';
/** 관리 단위별 관리자 페이지 (메일의 '확인하고 승인 · 거절하기' 버튼이 여는 곳) */
var ADMIN_URLS = { main: ADMIN_URL, mtv: SITE_URL + 'admin-mtv/', hq: SITE_URL + 'admin-hq/' };

/** 배포된 코드 버전 확인용. 웹앱주소?action=version 으로 확인할 수 있다. */
var CODE_VERSION = '2026-10-22.feedback';
/**
 * 관리자 페이지가 기대하는 서버 기능 수준. 관리자 API 가 바뀔 때 올리고,
 * src/lib/labApi.ts 의 REQUIRED_API_LEVEL 도 함께 맞춘다.
 *   2: 수기 등록(create) · 기존 이력 가져오기(import) · 완료/취소 상태 · 운영 기록 열
 *   3: 신청 담당자의 담당(실) 열
 *   4: 관리자 방명록 관리 (guestbookList · guestbookSetHidden · guestbookDelete)
 *   5: 방명록 투어 구분 (투어 열 · guestbookSetTour)
 *   6: 일정 막기 (blocked 시트 대상 · id 열, list 응답의 blocks, blockAdd · blockRemove)
 *   7: 기존 이력 가져오기(import)에 별도 암호키(IMPORT_KEY 스크립트 속성) 필요
 *   8: 시화MTV · 복합 투어, 관리자 키별 역할(ADMIN_KEY · MTV_ADMIN_KEY · HQ_ADMIN_KEY), 센터별승인 열, list 응답의 role
 *   (방명록 팀 열 · 0.5점 단위 평가는 공개 방명록 쓰기 변경이라 수준을 올리지 않는다)
 */
var API_LEVEL = 8;
var ADMIN_ACTIONS = [
  'list', 'health', 'delete', 'setStatus', 'update', 'create', 'import',
  'guestbookList', 'guestbookSetHidden', 'guestbookDelete', 'guestbookSetTour',
  'blockAdd', 'blockRemove',
];

var GUESTBOOK_SHEET = 'guestbook';
var VISIT_SHEET = 'visit_requests';
var BLOCKED_SHEET = 'blocked';
var MESSAGE_LIMIT = 100;
var MAX_VISITORS = 30;

/** 공간별 운영 요일 (월·수·금). src/lib/visit.ts 의 PLACE_WEEKDAYS 와 같아야 합니다. */
var PLACE_WEEKDAYS = { center: [1, 3, 5], lab: [1, 3, 5], mtv: [1, 3, 5] };
/** 당일·익일 신청 불가 (오늘 +2일부터). src/lib/visit.ts 의 MIN_LEAD_DAYS 와 같아야 합니다. */
var MIN_LEAD_DAYS = 2;
/**
 * 시화MTV 가 들어간 투어는 방문일 3영업일 전까지만 신청받는다. src/lib/visit.ts 의 MTV_LEAD_BUSINESS_DAYS 와 같아야 합니다.
 * 서버는 주말만 영업일에서 빼고, 공휴일은 예약 화면 달력이 막는다 (서버가 더 느슨한 쪽이라 화면에서 고른 날짜는 항상 통과한다).
 */
var MTV_LEAD_BUSINESS_DAYS = 3;

/** 오늘부터 영업일(주말 제외)로 days 만큼 뒤의 날짜 'yyyy-MM-dd' */
function businessDaysLaterKey_(days) {
  var date = new Date();
  var left = days;
  while (left > 0) {
    date.setDate(date.getDate() + 1);
    var weekday = Number(Utilities.formatDate(date, Session.getScriptTimeZone(), 'u')) % 7;
    if (weekday !== 0 && weekday !== 6) left -= 1;
  }
  return Utilities.formatDate(date, Session.getScriptTimeZone(), 'yyyy-MM-dd');
}

/**
 * 투어 종류와 시간대. src/lib/visit.ts 의 TOURS 와 값이 같아야 합니다.
 * - combined(메가와이즈 + TDL Lab, 기존 '종합 투어'): 앞 1시간 센터 → 뒤 1시간 TDL Lab
 * - center_mtv · all3: 떨어진 두 센터를 오전 · 오후로 나눠 방문. slots 는 하루 일정 전체이고 순서마다 값이 다르며,
 *   legs 에 구간별 투어 · 시간이 있다.
 * aliases: 이전 이름 (시트에 남은 '종합 투어' · '센터 투어' 를 읽기 위해)
 */
/**
 * 시화MTV 예약을 열지 여부. src/lib/visit.ts 의 MTV_ENABLED 와 같아야 합니다.
 * false 면 시화MTV 가 들어간 투어 신청 · 수기 등록을 받지 않고, 시화MTV · 통합 관제 관리자 키로는 로그인되지 않는다.
 */
var MTV_ENABLED = false;

function tourOpen_(tour) {
  return MTV_ENABLED || !TOURS[tour] || TOURS[tour].places.indexOf('mtv') === -1;
}

var MTV_AM = '10:00-11:00';
var MTV_PM = '14:00-15:00';
var TOURS = {
  lab: { label: 'TDL Lab 투어', slots: ['10:30-11:30', '14:00-15:00'], places: ['lab'] },
  center: {
    label: '메가와이즈 센터 투어',
    slots: ['10:00-11:00', '13:00-14:00', '15:00-16:00'],
    places: ['center'],
    aliases: ['센터 투어', '센터'],
  },
  mtv: { label: '시화MTV 투어', slots: [MTV_AM, MTV_PM], places: ['mtv'] },
  combined: {
    label: '메가와이즈 + TDL Lab',
    slots: ['09:30-11:30', '13:00-15:00'],
    places: ['center', 'lab'],
    aliases: ['종합 투어', '종합'],
  },
  center_mtv: {
    label: '메가와이즈 + 시화MTV',
    slots: ['10:00-15:00', '10:00-14:00'],
    places: ['center', 'mtv'],
    legs: {
      '10:00-15:00': [{ tour: 'center', slot: '10:00-11:00' }, { tour: 'mtv', slot: MTV_PM }],
      '10:00-14:00': [{ tour: 'mtv', slot: MTV_AM }, { tour: 'center', slot: '13:00-14:00' }],
    },
  },
  all3: {
    label: '3개 센터 전체',
    slots: ['09:30-15:00', '10:00-15:00'],
    places: ['center', 'lab', 'mtv'],
    legs: {
      '09:30-15:00': [{ tour: 'combined', slot: '09:30-11:30' }, { tour: 'mtv', slot: MTV_PM }],
      '10:00-15:00': [{ tour: 'mtv', slot: MTV_AM }, { tour: 'combined', slot: '13:00-15:00' }],
    },
  },
  // 기존 방문 이력 · 관리자 수기 등록 전용 (예약 화면에서는 고를 수 없음). 시간 자유.
  other: { label: '기타 방문', slots: [], places: [] },
};

/** 구간 투어가 열리는 곳 (메일 표기) */
var LEG_PLACE = { center: '메가와이즈 센터', lab: 'TDL Lab', combined: '메가와이즈 + TDL Lab', mtv: '시화MTV' };

/** 투어를 관리하는 곳: main = 메가와이즈 · TDL Lab, mtv = 시화MTV. 기타 방문은 main. */
function sitesOf_(tour) {
  if (tour === 'other' || !TOURS[tour]) return ['main'];
  var sites = [];
  TOURS[tour].places.forEach(function (place) {
    var site = place === 'mtv' ? 'mtv' : 'main';
    if (sites.indexOf(site) === -1) sites.push(site);
  });
  return sites;
}

function inSite_(tour, role) {
  return role === 'hq' || sitesOf_(tour).indexOf(role) !== -1;
}

/** 투어가 열리는 요일: 들르는 모든 공간이 운영하는 요일 */
function tourOpenOn_(tour, weekday) {
  return TOURS[tour].places.every(function (place) { return PLACE_WEEKDAYS[place].indexOf(weekday) !== -1; });
}

var STATUS_TEXT = { pending: '대기', approved: '승인', completed: '완료', rejected: '거절', cancelled: '취소' };
var MAX_IMPORT = 500;
/** 승인 · 완료: 성사된 방문 (시간대를 점유) */
function isConfirmed_(status) { return status === 'approved' || status === 'completed'; }
var PURPOSES = ['기존 고객사 Lock-in', '신규 영업', '교육', '투어'];

var BRAND = '#a72b2b';

var GUESTBOOK_HEADERS = [
  'id', 'createdAt', '표시이름', '표시소속', '직함', '평가', '메시지', '실명', '실제소속', '숨김',
  // 새 열은 기존 시트와 맞도록 맨 뒤에 붙인다.
  '팀',
  '투어',
  '개인정보동의',
];
/** src/admin/importLegacy.ts 의 VISIT_SHEET_HEADERS 와 같아야 합니다 (가져오기 양식). */
var VISIT_HEADERS = [
  'id', '신청일시', '상태', '투어', '방문일', '시간', '방문구분', '고객구분', '업체명', '업종',
  '방문목적', '담당자', '담당자직책', '담당자조직', '담당자연락처', '담당자이메일', '담당자의견',
  '방문인원', '방문자명단', '요청사항', '개인정보동의', '관리자메모', '토큰', '수정일시', '방문자JSON',
  '투어언어', '외국어', '통역동반', '출처', '주요인원', '가이드', '유관부서', '후속진행',
  // 새 열은 기존 시트와 맞도록 맨 뒤에 붙인다 (시트를 열면 제목이 자동으로 추가된다).
  '담당(실)', '통역언어', '실제방문인원', '센터별승인', '방문자동의확인', '파트너사명', '후기메일발송', '후기메일요청',
];
var BLOCKED_HEADERS = ['날짜', '시간대(비우면 종일)', '사유', '대상(all/center/lab/mtv)', 'id'];

var GUESTBOOK_HIDDEN_COL = 10; // 1-based
var GUESTBOOK_TEAM_COL = 11; // 1-based
var GUESTBOOK_TOUR_COL = 12; // 1-based
var GUESTBOOK_TOURS = ['lab', 'center', 'mtv', 'combined', 'center_mtv', 'all3'];
function guestbookTour_(value) {
  var tour = String(value == null ? '' : value);
  return GUESTBOOK_TOURS.indexOf(tour) === -1 || !tourOpen_(tour) ? '' : tour;
}

/* ------------------------------------------------------------------ 공통 */

/** 같은 실행 안에서 스프레드시트를 한 번만 연다. */
var bookCache_ = null;
function book_() {
  if (!bookCache_) bookCache_ = SpreadsheetApp.getActiveSpreadsheet();
  return bookCache_;
}

function sheet_(name, headers) {
  var book = book_();
  var target = book.getSheetByName(name);
  if (!target) {
    target = book.insertSheet(name);
    target.appendRow(headers);
    target.setFrozenRows(1);
  } else if (
    target.getLastColumn() < headers.length &&
    String(target.getRange(1, 1).getValue()).trim() === String(headers[0])
  ) {
    // 이전 버전 시트에 새 열이 생긴 경우 헤더를 보강한다.
    // 첫 칸이 제목이 아닐 때(=1행이 데이터일 때)는 덮어쓰지 않는다.
    target.getRange(1, 1, 1, headers.length).setValues([headers]);
  }
  return target;
}

function maskToken_(value) {
  var text = String(value == null ? '' : value).trim();
  if (!text) return '';
  return text.charAt(0) + '**';
}

/** 홍길동 → 홍** / David Kim → D** K** */
function maskName_(value) {
  return String(value == null ? '' : value)
    .trim()
    .split(/\s+/)
    .filter(function (part) { return part; })
    .map(maskToken_)
    .join(' ');
}

function requireText_(value, label, max) {
  var text = String(value == null ? '' : value).trim();
  if (!text) throw new Error(label + '을(를) 입력해 주세요.');
  if (text.length > max) throw new Error(label + '이(가) 너무 깁니다.');
  return text;
}

/**
 * 시트 쓰기를 한 번에 하나씩만 실행한다. 두 요청이 동시에 들어오면 같은 행 번호를 받아
 * 먼저 들어온 예약을 덮어쓰는 문제(→ 메일의 승인 링크가 '예약을 찾을 수 없습니다')를 막는다.
 */
var lockDepth_ = 0; // 같은 실행 안에서 중첩 호출돼도 잠금을 한 번만 잡는다.

function withLock_(task) {
  if (lockDepth_ > 0) return task();
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) throw new Error('요청이 많아 잠시 지연되고 있습니다. 잠시 후 다시 시도해 주세요.');
  lockDepth_++;
  try {
    return task();
  } finally {
    lockDepth_--;
    // 쓰기가 끝나면 공개 일정 캐시를 지워, 다음 조회가 바뀐 일정을 바로 반영하게 한다.
    clearScheduleCache_();
    lock.releaseLock();
  }
}

/* ------------------------------------------------- 예약 화면 일정 캐시 */

var SCHEDULE_CACHE_KEY = 'schedule-v1';
/** 쓰기마다 바뀌는 값. 읽는 도중 쓰기가 끼어들면 그 결과(이전 일정)는 캐시에 넣지 않는다. */
var SCHEDULE_GEN_KEY = 'schedule-gen';
/** 시트를 직접 고친 경우를 대비한 최대 보관 시간(초). warmUp 트리거가 있으면 5분마다 새로 만든다. */
var SCHEDULE_CACHE_SECONDS = 600;

function clearScheduleCache_() {
  try {
    var cache = CacheService.getScriptCache();
    cache.put(SCHEDULE_GEN_KEY, Utilities.getUuid(), 21600);
    cache.remove(SCHEDULE_CACHE_KEY);
  } catch (error) {
    /* 캐시 실패는 무시 (다음 조회가 시트에서 다시 읽는다) */
  }
}

/** 예약 화면용 '신청 불가' 일정. 개인정보 없이 날짜 · 공간 · 시간만 담기므로 캐시해도 된다. */
function cachedSchedule_() {
  var cache = CacheService.getScriptCache();
  var hit = cache.get(SCHEDULE_CACHE_KEY);
  if (hit) {
    try {
      return JSON.parse(hit);
    } catch (error) {
      /* 손상된 캐시 → 새로 만든다 */
    }
  }
  var generation = cache.get(SCHEDULE_GEN_KEY);
  var fresh = busy_(null, true);
  try {
    // 시트를 읽는 동안 다른 요청이 일정을 바꿨으면 (세대 값이 달라짐) 이 결과는 오래된 것일 수 있어 저장하지 않는다.
    if (cache.get(SCHEDULE_GEN_KEY) === generation) {
      cache.put(SCHEDULE_CACHE_KEY, JSON.stringify(fresh), SCHEDULE_CACHE_SECONDS);
    }
  } catch (error) {
    /* 캐시 용량 초과 등은 무시 */
  }
  return fresh;
}

/**
 * 시간 기반 트리거로 5분마다 실행: 일정 캐시를 미리 만들고 웹앱을 깨워 둔다 (첫 응답 지연 감소).
 * 설치: 편집기에서 installWarmUp 을 한 번 실행.
 */
function warmUp() {
  clearScheduleCache_();
  cachedSchedule_();
}

function installWarmUp() {
  ScriptApp.getProjectTriggers().forEach(function (trigger) {
    if (trigger.getHandlerFunction() === 'warmUp') ScriptApp.deleteTrigger(trigger);
  });
  ScriptApp.newTrigger('warmUp').timeBased().everyMinutes(5).create();
  warmUp();
}

/**
 * 메일 버튼이 가리킬 웹앱 주소.
 * ScriptApp.getService().getUrl() 은 환경에 따라 /dev 주소나 다른 배포 주소를 줄 수 있어,
 * 스크립트 속성 WEB_APP_URL 이 있으면 그 값을 우선 쓰고 /dev 는 /exec 로 바꾼다.
 */
function webAppUrl_() {
  var fixed = PropertiesService.getScriptProperties().getProperty('WEB_APP_URL');
  var url = String(fixed || ScriptApp.getService().getUrl() || '').trim();
  return url.replace(/\/dev$/, '/exec');
}

function jsonOutput_(payload) {
  return ContentService.createTextOutput(JSON.stringify(payload)).setMimeType(
    ContentService.MimeType.JSON,
  );
}

function escapeHtml_(value) {
  return String(value == null ? '' : value)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/** 2026-09-09 → 2026년 9월 9일 (수) */
function formatDateKo_(dateKey) {
  var parts = String(dateKey).split('-');
  var date = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
  var days = ['일', '월', '화', '수', '목', '금', '토'];
  return parts[0] + '년 ' + Number(parts[1]) + '월 ' + Number(parts[2]) + '일 ('
    + days[date.getDay()] + ')';
}

/** ISO 문자열 → 2026년 9월 7일 (월) 11:00 */
function formatDateTimeKo_(iso) {
  var date = new Date(iso);
  var days = ['일', '월', '화', '수', '목', '금', '토'];
  var tz = Session.getScriptTimeZone();
  return Utilities.formatDate(date, tz, 'yyyy년 M월 d일')
    + ' (' + days[Number(Utilities.formatDate(date, tz, 'u')) % 7] + ') '
    + Utilities.formatDate(date, tz, 'HH:mm');
}

function normalizeDateKey_(value) {
  if (value instanceof Date) {
    return Utilities.formatDate(value, Session.getScriptTimeZone(), 'yyyy-MM-dd');
  }
  return String(value == null ? '' : value).trim().slice(0, 10);
}

function normalizeTime_(value) {
  if (value instanceof Date) {
    return Utilities.formatDate(value, Session.getScriptTimeZone(), 'HH:mm');
  }
  return String(value == null ? '' : value).trim();
}

/* -------------------------------------------------------------- 방명록 */

/** '숨김' 열에 값이 있으면(체크박스 TRUE, 'Y', '숨김' 등) 숨긴 글이다. */
function isGuestbookHidden_(cell) {
  var hidden = String(cell == null ? '' : cell).trim();
  return Boolean(hidden) && hidden.toLowerCase() !== 'false';
}

function isoOrEmpty_(value) {
  var date = new Date(value);
  return isNaN(date.getTime()) ? '' : date.toISOString();
}

function readGuestbook_() {
  var target = sheet_(GUESTBOOK_SHEET, GUESTBOOK_HEADERS);
  var values = target.getDataRange().getValues();
  var entries = [];

  for (var row = 1; row < values.length; row++) {
    if (!values[row][0]) continue;
    // 숨긴 글은 사이트에 내보내지 않는다.
    if (isGuestbookHidden_(values[row][GUESTBOOK_HIDDEN_COL - 1])) continue;

    entries.push({
      id: String(values[row][0]),
      createdAt: new Date(values[row][1]).toISOString(),
      name: String(values[row][2]),
      company: String(values[row][3]),
      // 팀명도 회사명처럼 가려서 내보낸다 (시트에는 입력한 그대로 있다).
      team: maskToken_(values[row][GUESTBOOK_TEAM_COL - 1]),
      role: String(values[row][4]),
      rating: Number(values[row][5]),
      message: String(values[row][6]),
      tour: guestbookTour_(values[row][GUESTBOOK_TOUR_COL - 1]),
    });
  }

  return entries.reverse();
}

/**
 * 관리자용 방명록 전체 목록: 숨긴 글 포함, 실명 · 실제 소속 포함, 최신순.
 * (공개 GET 은 마스킹된 값만 내보내므로 이 함수는 관리자 키 뒤에서만 호출된다)
 */
function readGuestbookAdmin_() {
  var values = sheet_(GUESTBOOK_SHEET, GUESTBOOK_HEADERS).getDataRange().getValues();
  var entries = [];
  for (var row = 1; row < values.length; row++) {
    if (!values[row][0]) continue;
    entries.push({
      id: String(values[row][0]),
      createdAt: isoOrEmpty_(values[row][1]),
      displayName: String(values[row][2]),
      displayCompany: String(values[row][3]),
      team: String(values[row][GUESTBOOK_TEAM_COL - 1] == null ? '' : values[row][GUESTBOOK_TEAM_COL - 1]),
      role: String(values[row][4]),
      rating: Number(values[row][5]),
      message: String(values[row][6]),
      name: String(values[row][7] == null ? '' : values[row][7]),
      company: String(values[row][8] == null ? '' : values[row][8]),
      hidden: isGuestbookHidden_(values[row][GUESTBOOK_HIDDEN_COL - 1]),
      tour: guestbookTour_(values[row][GUESTBOOK_TOUR_COL - 1]),
    });
  }
  return entries.reverse();
}

/** id 가 같은 방명록의 시트 행 번호 (1-based, 없으면 0) */
function findGuestbookRow_(target, id) {
  var values = target.getDataRange().getValues();
  for (var row = 1; row < values.length; row++) {
    if (String(values[row][0]) === id) return row + 1;
  }
  return 0;
}

/** 방명록 숨김 · 다시 표시. 시트 메뉴의 '숨김'과 같은 값을 쓴다. */
function setGuestbookHidden_(id, hidden) {
  return withLock_(function () {
    var target = sheet_(GUESTBOOK_SHEET, GUESTBOOK_HEADERS);
    var rowNumber = findGuestbookRow_(target, id);
    if (!rowNumber) throw new Error('방명록을 찾을 수 없습니다. 이미 삭제되었을 수 있습니다.');
    target.getRange(rowNumber, GUESTBOOK_HIDDEN_COL).setValue(hidden ? '숨김' : '');
    SpreadsheetApp.flush();
    return { id: id, hidden: hidden };
  });
}

/** 방명록의 투어 구분 지정 (투어 선택이 생기기 전 기록을 분류할 때). 빈 값이면 미분류. */
function setGuestbookTour_(id, tour) {
  var value = guestbookTour_(tour);
  if (tour && !value) throw new Error('알 수 없는 투어입니다.');
  return withLock_(function () {
    var target = sheet_(GUESTBOOK_SHEET, GUESTBOOK_HEADERS);
    var rowNumber = findGuestbookRow_(target, id);
    if (!rowNumber) throw new Error('방명록을 찾을 수 없습니다. 이미 삭제되었을 수 있습니다.');
    target.getRange(rowNumber, GUESTBOOK_TOUR_COL).setValue(value);
    SpreadsheetApp.flush();
    return { id: id, tour: value };
  });
}

/** 방명록을 시트에서 완전히 지운다 (되돌릴 수 없음). */
function deleteGuestbook_(id) {
  return withLock_(function () {
    var target = sheet_(GUESTBOOK_SHEET, GUESTBOOK_HEADERS);
    var rowNumber = findGuestbookRow_(target, id);
    if (!rowNumber) throw new Error('방명록을 찾을 수 없습니다. 이미 삭제되었을 수 있습니다.');
    target.deleteRow(rowNumber);
    SpreadsheetApp.flush();
    return { deleted: id };
  });
}

function addGuestbook_(payload) {
  var name = requireText_(payload.name, '이름', 40);
  // 회사명 · 팀명 · 직책은 선택 입력이다. 쓰지 않으면 지어 내지 않고 비워서 저장한다.
  var company = optionalText_(payload.company, 60);
  var team = optionalText_(payload.team, 60);
  var role = optionalText_(payload.role, 60);
  var message = requireText_(payload.message, '메시지', MESSAGE_LIMIT);
  var tour = guestbookTour_(payload.tour);
  if (!tour) throw new Error('참여하신 투어를 선택해 주세요.');
  var rating = Number(payload.rating);
  // 0.5점 단위 (0.5 ~ 5). 이전 사이트가 보내는 1~5 정수도 그대로 받는다.
  if (!(rating >= 0.5 && rating <= 5) || rating * 2 !== Math.round(rating * 2)) {
    throw new Error('평가는 0.5~5점 사이에서 0.5점 단위로 입력해 주세요.');
  }

  var entry = {
    id: Utilities.getUuid(),
    createdAt: new Date().toISOString(),
    name: maskName_(name),
    company: maskToken_(company),
    team: maskToken_(team),
    role: role,
    rating: rating,
    message: message,
    tour: tour,
  };

  sheet_(GUESTBOOK_SHEET, GUESTBOOK_HEADERS).appendRow([
    entry.id, entry.createdAt, entry.name, entry.company,
    entry.role, entry.rating, entry.message, name, company, '', team, tour,
    // 개인정보 수집 · 이용 동의 시각 (동의 칸이 없던 이전 화면에서 온 글은 비어 있다)
    payload.consent === true ? entry.createdAt : '',
  ]);

  // 방명록은 메일을 보내지 않는다. 관리자 페이지(방명록 탭)나 guestbook 시트에서 확인한다.
  return { entry: entry };
}

/* ---------------------------------------------------------- 방문 예약 */

function toMinutes_(time) {
  var parts = String(time).split(':');
  return Number(parts[0]) * 60 + Number(parts[1]);
}

function fromMinutes_(minutes) {
  var h = Math.floor(minutes / 60);
  var m = minutes % 60;
  return (h < 10 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m;
}

/** 준비 시간(분). src/lib/visit.ts 의 PREP_MINUTES 와 같아야 한다. */
var PREP_MINUTES = 60;

/**
 * 투어 한 건이 점유하는 공간·시간 구간 (src/lib/visit.ts 의 segmentsOf 와 같아야 한다)
 * - 종합 투어: 센터 1시간 → Lab. Lab 은 준비를 위해 종합 투어 시작부터 점유
 * - 복합 투어(center_mtv · all3): 오전 · 오후 구간마다 위 규칙. 시간표 밖(수기 등록)이면 들르는 공간을 그 시간 내내
 * - manual(수기 등록): 모든 공간을 사용 시작 1시간 전부터 점유 (준비 여유)
 * resource 'all' = 메가와이즈 센터 + TDL Lab (떨어진 시화MTV 는 포함하지 않는다)
 */
function segmentsOf_(tour, date, slot, manual) {
  var range = String(slot || '').split('-');
  if (!range[0] || !range[1]) return []; // 시간 미정
  var start = toMinutes_(range[0]);
  var prep = function (minutes) { return fromMinutes_(Math.max(0, manual ? minutes - PREP_MINUTES : minutes)); };
  // 기타 방문은 어느 공간을 쓰는지 모르므로 그 시간의 센터 · Lab 을 모두 막는다.
  if (tour === 'other' || !TOURS[tour]) return [{ date: date, resource: 'all', from: prep(start), to: range[1] }];
  if (TOURS[tour].legs) {
    var legs = TOURS[tour].legs[slot];
    if (legs) {
      var parts = [];
      legs.forEach(function (leg) { parts = parts.concat(segmentsOf_(leg.tour, date, leg.slot, manual)); });
      return parts;
    }
    return TOURS[tour].places.map(function (place) {
      return { date: date, resource: place, from: prep(start), to: range[1] };
    });
  }
  if (tour === 'combined') {
    var handoff = start + 60;
    return [
      { date: date, resource: 'center', from: prep(start), to: fromMinutes_(handoff) },
      { date: date, resource: 'lab', from: fromMinutes_(Math.max(0, handoff - PREP_MINUTES)), to: range[1] },
    ];
  }
  return [{ date: date, resource: tour, from: prep(start), to: range[1] }];
}

/** 'all'(센터 · Lab 전체)은 메가와이즈 센터 · TDL Lab 과 겹치고, 시화MTV 와는 겹치지 않는다. */
function sameSpace_(a, b) {
  if (a === b) return true;
  if (a === 'all') return b !== 'mtv';
  if (b === 'all') return a !== 'mtv';
  return false;
}

function overlaps_(a, b) {
  if (a.date !== b.date) return false;
  if (!sameSpace_(a.resource, b.resource)) return false;
  return toMinutes_(a.from) < toMinutes_(b.to) && toMinutes_(b.from) < toMinutes_(a.to);
}

function isBusy_(tour, date, slot, busy, manual) {
  var wanted = segmentsOf_(tour, date, slot, manual);
  return busy.some(function (segment) {
    return wanted.some(function (part) { return overlaps_(part, segment); });
  });
}

function tourIdFromLabel_(value) {
  var text = String(value == null ? '' : value).trim();
  for (var id in TOURS) {
    if (id === text || TOURS[id].label === text || (TOURS[id].aliases || []).indexOf(text) !== -1) return id;
  }
  return '';
}

/* ------------------------------------------------- 복합 투어 센터별 승인 */

/** '센터별승인' 열: 'main:approved,mtv:pending' ↔ { main: 'approved', mtv: 'pending' } */
function approvalsFromText_(value) {
  var approvals = {};
  String(value == null ? '' : value).split(',').forEach(function (part) {
    var pair = part.split(':');
    var site = String(pair[0] || '').trim();
    var decision = String(pair[1] || '').trim();
    if ((site === 'main' || site === 'mtv') && ['pending', 'approved', 'rejected'].indexOf(decision) !== -1) {
      approvals[site] = decision;
    }
  });
  return approvals;
}

function approvalsText_(approvals) {
  return ['main', 'mtv'].filter(function (site) { return approvals && approvals[site]; })
    .map(function (site) { return site + ':' + approvals[site]; }).join(',');
}

/** 센터별 승인을 받는 예약: 두 관리 단위가 모두 들어간 웹 예약 */
function needsSiteApproval_(request) {
  return sitesOf_(request.tour).length > 1 && request.source !== 'manual';
}

/**
 * 관리자가 상태를 바꿀 때의 결과 (src/lib/visit.ts 의 applyDecision 과 같아야 한다).
 * 복합 투어의 승인 · 거절 · 대기는 그 관리자 센터의 결정으로 기록하고, 전체 상태는
 * 한 곳이라도 거절 → 거절, 모두 승인 → 승인, 그 밖에는 대기. 거절 · 취소된 예약을 다시 열면 두 센터 모두 처음부터.
 */
function applyDecision_(request, role, status) {
  var decision = status === 'pending' || status === 'approved' || status === 'rejected';
  if (!needsSiteApproval_(request) || role === 'hq' || !decision) {
    return { status: status, approvals: request.approvals || {} };
  }
  var reopened = request.status === 'rejected' || request.status === 'cancelled';
  var approvals = {};
  if (!reopened) for (var key in (request.approvals || {})) approvals[key] = request.approvals[key];
  approvals[role] = status;
  var decisions = sitesOf_(request.tour).map(function (site) { return approvals[site] || 'pending'; });
  var next = decisions.indexOf('rejected') !== -1 ? 'rejected'
    : decisions.every(function (item) { return item === 'approved'; }) ? 'approved' : 'pending';
  return { status: next, approvals: approvals };
}

function statusFromText_(value) {
  var text = String(value == null ? '' : value).trim();
  if (text === '승인' || text === '확정' || text === 'approved') return 'approved';
  if (text === '완료' || text === 'completed') return 'completed';
  if (text === '거절' || text === 'rejected') return 'rejected';
  if (text === '취소' || text === 'cancelled') return 'cancelled';
  return 'pending';
}

function splitList_(value) {
  return String(value == null ? '' : value)
    .split(',')
    .map(function (item) { return item.trim(); })
    .filter(function (item) { return item; });
}

/* ------------------------------------------------- 업종 분류 */

/** 고객 방문 업종 분류. src/lib/visit.ts 의 INDUSTRIES 와 같아야 한다. 이 밖의 값은 '기타' 로 저장한다 (직접 입력은 받지 않는다). */
var INDUSTRIES_ = ['리테일', '화학', '헬스케어', '패션&뷰티', '전자', '식품용품', '오토(Auto)', '기계&금속', '건자재'];
/** 예전 업종(14가지) → 현재 분류. src/lib/visit.ts 의 LEGACY_INDUSTRY 와 같아야 한다. */
var LEGACY_INDUSTRY_ = {
  '전자': '전자', '가전': '전자', '자동차': '오토(Auto)', '오토': '오토(Auto)', '화학': '화학', '식품': '식품용품',
  '화장품': '패션&뷰티', '의류': '패션&뷰티', '제약/헬스케어': '헬스케어',
  '유통': '리테일', '이커머스': '리테일', 'CVS/편의점': '리테일',
  '제조': '기계&금속', '가구/인테리어': '건자재',
};

function normalizeIndustry_(value) {
  var text = String(value == null ? '' : value).trim();
  if (!text) return text;
  if (INDUSTRIES_.indexOf(text) >= 0) return text;
  return LEGACY_INDUSTRY_.hasOwnProperty(text) ? LEGACY_INDUSTRY_[text] : '기타';
}

/** 업종은 주 업종 한 가지만 쓴다 (여러 개면 옮긴 뒤 첫 번째). */
function normalizeIndustries_(values) {
  return (values || []).map(normalizeIndustry_).filter(function (item) { return item; }).slice(0, 1);
}

/** 시트의 업종 칸을 읽어 옮길 내용을 계산한다 (쓰지 않는다). */
function planIndustryMigration_() {
  var target = book_().getSheetByName(VISIT_SHEET);
  if (!target || target.getLastRow() < 2) throw new Error(VISIT_SHEET + ' 시트에 데이터가 없습니다.');
  var col = VISIT_HEADERS.indexOf('업종') + 1;
  var rows = target.getLastRow() - 1;
  var before = target.getRange(2, col, rows, 1).getValues();
  var after = [];
  var summary = {}; // '예전 값 → 새 값' : 건수
  var changed = 0;
  var multi = 0;
  before.forEach(function (row) {
    var raw = String(row[0] == null ? '' : row[0]).trim();
    var parts = splitList_(raw);
    var next = normalizeIndustries_(parts).join(', ');
    if (parts.length > 1) multi++;
    if (next !== raw) {
      changed++;
      var key = (raw || '(빈 칸)') + ' → ' + (next || '(빈 칸)');
      summary[key] = (summary[key] || 0) + 1;
    }
    after.push([next]);
  });
  return { sheet: target, col: col, rows: rows, after: after, summary: summary, changed: changed, multi: multi };
}

function industryReport_(plan) {
  var lines = Object.keys(plan.summary).sort().map(function (key) { return '  ' + key + ' : ' + plan.summary[key] + '건'; });
  var otherLines = lines.filter(function (line) { return line.indexOf('→ 기타') >= 0; });
  return '업종 변경 대상 ' + plan.changed + '건 / 전체 ' + plan.rows + '건'
    + (plan.multi > 0 ? ' (여러 개를 적은 ' + plan.multi + '건은 첫 번째만 남김)' : '') + '\n'
    + (lines.length ? lines.join('\n') : '  (바꿀 내용 없음)')
    + (otherLines.length ? '\n\n[기타로 옮기는 값 — 분류에 없는 업종]\n' + otherLines.join('\n') : '');
}

/**
 * 1단계 (미리보기): 시트는 바꾸지 않고, 어떤 값이 어디로 바뀌는지 로그(보기 → 실행 로그)로 보여 준다.
 * 스크립트 편집기에서 이 함수를 선택해 실행하세요.
 */
function previewIndustryMigration() {
  var report = industryReport_(planIndustryMigration_());
  Logger.log(report);
  return report;
}

/**
 * 2단계 (실행): 먼저 visit_requests 시트를 통째로 복사해 `visit_requests_업종변경전_날짜시각` 탭으로 남긴 뒤,
 * 업종 칸만 새 분류로 바꿉니다. 문제가 있으면 백업 탭의 업종 열을 되돌려 놓으면 됩니다.
 * 스크립트 편집기에서 이 함수를 선택해 한 번만 실행하세요. (미리보기로 먼저 확인)
 */
function migrateIndustries() {
  return withLock_(function () {
    var plan = planIndustryMigration_();
    if (plan.changed === 0) {
      Logger.log('바꿀 업종이 없습니다.');
      return '바꿀 업종이 없습니다.';
    }
    var stamp = Utilities.formatDate(new Date(), Session.getScriptTimeZone() || 'Asia/Seoul', 'yyyyMMdd_HHmm');
    var backup = plan.sheet.copyTo(book_());
    backup.setName(VISIT_SHEET + '_업종변경전_' + stamp);
    plan.sheet.getRange(2, plan.col, plan.rows, 1).setValues(plan.after);
    var report = '백업: ' + backup.getName() + '\n' + industryReport_(plan);
    Logger.log(report);
    return report;
  });
}

function visitSheet_() {
  var target = sheet_(VISIT_SHEET, VISIT_HEADERS);
  // 이전 버전의 저장 오류로 제목 행이 예약 데이터로 덮어써진 시트를 자동 복구한다.
  // (덮어써진 행은 지우지 않고 제목 행 아래로 밀어, 그 예약이 목록에 다시 나타난다.)
  if (String(target.getRange(1, 1).getValue()).trim() !== VISIT_HEADERS[0]) {
    // 동시에 들어온 다른 요청이 이미 복구했을 수 있으므로 잠금 안에서 한 번 더 확인한다.
    withLock_(function () {
      if (String(target.getRange(1, 1).getValue()).trim() === VISIT_HEADERS[0]) return;
      target.insertRowBefore(1);
      target.getRange(1, 1, 1, VISIT_HEADERS.length).setValues([VISIT_HEADERS]);
      target.setFrozenRows(1);
      SpreadsheetApp.flush();
    });
  }
  return target;
}

/** 헤더 이름 → 0-based 열 번호. 시트의 열 순서를 바꿔도 동작한다. */
function columns_(values) {
  var map = {};
  (values[0] || []).forEach(function (name, index) { map[String(name).trim()] = index; });
  return map;
}

function rowToRequest_(row, col) {
  var get = function (name) { return col[name] === undefined ? '' : row[col[name]]; };
  var visitors = [];
  try {
    visitors = JSON.parse(String(get('방문자JSON') || '[]'));
  } catch (error) {
    visitors = [];
  }
  var category = String(get('방문구분')).indexOf('내부') !== -1 ? 'internal' : 'external';
  var foreign = String(get('투어언어')).trim() === '외국어';
  var clientText = String(get('고객구분')).trim();
  return {
    id: String(get('id')),
    createdAt: get('신청일시') ? new Date(get('신청일시')).toISOString() : '',
    status: statusFromText_(get('상태')),
    tour: tourIdFromLabel_(get('투어')) || 'lab',
    date: normalizeDateKey_(get('방문일')),
    slot: normalizeSlot_(get('시간')),
    category: category,
    clientType: category === 'external' && clientText
      ? (clientText.indexOf('파트너') !== -1 ? 'partner' : clientText.indexOf('신규') !== -1 ? 'new' : 'existing') : undefined,
    language: foreign ? 'foreign' : 'ko',
    foreignLanguage: foreign ? String(get('외국어')) : '',
    // 통역 동반은 모든 진행 언어에서 받는다 (이전에는 외국어 투어만).
    interpreter: String(get('통역동반')).trim() === '동반',
    interpreterLanguage: String(get('통역언어') || ''),
    company: String(get('업체명')),
    industries: splitList_(get('업종')),
    purposes: splitList_(get('방문목적')),
    host: {
      name: String(get('담당자')),
      title: String(get('담당자직책')),
      division: String(get('담당(실)')),
      org: String(get('담당자조직')),
      phone: String(get('담당자연락처')),
      email: String(get('담당자이메일')),
    },
    hostComment: String(get('담당자의견')),
    visitors: visitors,
    note: String(get('요청사항')),
    consent: String(get('개인정보동의')).trim() !== '',
    visitorConsent: String(get('방문자동의확인')).trim() !== '',
    adminMemo: String(get('관리자메모')),
    source: String(get('출처')).trim() === '수기' ? 'manual' : 'web',
    headcount: headcountFromCell_(get('방문인원')),
    keyPersons: String(get('주요인원')),
    guides: String(get('가이드')),
    departments: splitList_(get('유관부서')),
    followUp: String(get('후속진행')),
    actualHeadcount: headcountFromCell_(get('실제방문인원')),
    partnerName: String(get('파트너사명')).trim(),
    feedbackMailAt: String(get('후기메일발송')).trim(),
    feedbackMail: String(get('후기메일요청')).trim() === '발송',
    approvals: approvalsFromText_(get('센터별승인')),
  };
}

/** 메일에 적는 방문 인원: 관리자가 정한 실제 인원 → 명단 인원 */
function headcountOf_(r) {
  return typeof r.actualHeadcount === 'number' ? r.actualHeadcount : r.visitors.length;
}

function headcountFromCell_(value) {
  var text = String(value == null ? '' : value).trim();
  if (!/^\d+$/.test(text)) return undefined; // 비어 있거나 'TBD'
  return Number(text);
}

/** '09:30-11:30' 형태로 정리 (시트가 시간을 Date 로 바꿔 놓은 경우 대비) */
function normalizeSlot_(value) {
  if (value instanceof Date) return normalizeTime_(value);
  return String(value == null ? '' : value).replace(/\s/g, '').replace('–', '-');
}

function readVisits_() {
  // 빠른 경로: 시트를 한 번만 읽고, 제목 행이 정상이 아닐 때만 복구 경로(visitSheet_)를 탄다.
  var target = book_().getSheetByName(VISIT_SHEET);
  var values = target ? target.getDataRange().getValues() : null;
  if (!values || String(values[0][0]).trim() !== VISIT_HEADERS[0]) {
    values = visitSheet_().getDataRange().getValues();
  }
  var col = columns_(values);
  var list = [];
  for (var row = 1; row < values.length; row++) {
    if (!values[row][col['id']]) continue;
    var request = rowToRequest_(values[row], col);
    request._row = row + 1;
    request._token = String(values[row][col['토큰']] || '');
    list.push(request);
  }
  return list;
}

function publicRequest_(request) {
  var copy = {};
  for (var key in request) {
    if (key.charAt(0) !== '_') copy[key] = request[key]; // _row · _token · _previous 같은 내부 값은 내보내지 않는다
  }
  return copy;
}

function visitorsText_(visitors) {
  return visitors.map(function (v) {
    return v.name + '(' + v.title + ', ' + v.org + ')';
  }).join(' / ');
}

function writeVisit_(rowNumber, request, extra) {
  var target = visitSheet_();
  var col = columns_(target.getRange(1, 1, 1, target.getLastColumn()).getValues());
  var values = target.getRange(rowNumber, 1, 1, target.getLastColumn()).getValues()[0];
  fillVisitRow_(values, col, request, extra);

  // 날짜·시간·연락처가 숫자/날짜로 자동 변환되지 않도록 텍스트 서식으로 기록한다.
  var range = target.getRange(rowNumber, 1, 1, values.length);
  range.setNumberFormat('@');
  range.setValues([values]);
}

/** 예약 객체를 시트 한 행(values, 헤더 순서)에 채운다. */
function fillVisitRow_(values, col, request, extra) {
  var set = function (name, value) { if (col[name] !== undefined) values[col[name]] = value; };
  var visitors = request.visitors || [];
  var hasHeadcount = typeof request.headcount === 'number';

  set('id', request.id);
  set('상태', STATUS_TEXT[request.status] || '대기');
  set('투어', TOURS[request.tour].label);
  set('방문일', request.date);
  set('시간', request.slot);
  set('방문구분', request.category === 'internal' ? '내부 방문' : '고객 방문');
  set('고객구분', request.category === 'internal' || !request.clientType ? ''
    : (request.clientType === 'new' ? '신규 고객사' : request.clientType === 'partner' ? '파트너사 소개 고객' : '기존 고객사'));
  set('투어언어', request.language === 'foreign' ? '외국어' : '한국어');
  set('외국어', request.language === 'foreign' ? request.foreignLanguage : '');
  set('통역동반', request.interpreter ? '동반' : '없음');
  set('통역언어', request.interpreter ? (request.interpreterLanguage || '') : '');
  set('업체명', request.company);
  set('업종', request.industries.join(', '));
  set('방문목적', request.purposes.join(', '));
  set('담당자', request.host.name);
  set('담당자직책', request.host.title);
  set('담당(실)', request.host.division || '');
  set('담당자조직', request.host.org);
  set('담당자연락처', request.host.phone);
  set('담당자이메일', request.host.email);
  set('담당자의견', request.hostComment);
  set('방문인원', visitors.length ? visitors.length : (hasHeadcount ? request.headcount : ''));
  set('방문자명단', visitorsText_(visitors));
  set('요청사항', request.note);
  set('관리자메모', request.adminMemo || '');
  set('수정일시', new Date().toISOString());
  set('방문자JSON', JSON.stringify(visitors));
  set('출처', request.source === 'manual' ? '수기' : '웹');
  set('주요인원', request.keyPersons || '');
  set('가이드', request.guides || '');
  set('유관부서', (request.departments || []).join(', '));
  set('후속진행', request.followUp || '');
  set('실제방문인원', typeof request.actualHeadcount === 'number' ? request.actualHeadcount : '');
  set('센터별승인', needsSiteApproval_(request) ? approvalsText_(request.approvals) : '');
  set('파트너사명', request.clientType === 'partner' ? (request.partnerName || '') : '');
  set('후기메일발송', request.feedbackMailAt || '');
  set('후기메일요청', request.source === 'manual' && request.feedbackMail === true ? '발송' : '');
  for (var key in (extra || {})) set(key, extra[key]);
}

/** blocked 시트의 막힌 일정. 대상 열이 비어 있는 이전 행은 전체(all)로 본다. */
function readBlocks_() {
  var target = book_().getSheetByName(BLOCKED_SHEET);
  if (!target) return [];
  var values = target.getDataRange().getValues();
  var list = [];
  for (var row = 1; row < values.length; row++) {
    var date = normalizeDateKey_(values[row][0]);
    if (!date) continue;
    var target = String(values[row][3] || '').trim();
    list.push({
      id: String(values[row][4] || ''),
      date: date,
      slot: normalizeSlot_(values[row][1]),
      reason: String(values[row][2] || ''),
      resource: target === 'center' || target === 'lab' || target === 'mtv' ? target : 'all',
      _row: row + 1,
    });
  }
  return list;
}

/** 관리자 화면용: id 가 없는 이전 행에 id 를 채워 돌려준다. */
/** 막힌 일정을 관리하는 곳: 시화MTV 는 mtv, 나머지(센터 · Lab · 전체)는 main */
function blockSite_(resource) {
  return resource === 'mtv' ? 'mtv' : 'main';
}

function adminBlocks_(role) {
  var sheet = sheet_(BLOCKED_SHEET, BLOCKED_HEADERS);
  var list = readBlocks_().filter(function (block) { return role === 'hq' || blockSite_(block.resource) === role; });
  list.forEach(function (block) {
    if (!block.id) {
      block.id = Utilities.getUuid();
      sheet.getRange(block._row, 5).setValue(block.id);
    }
  });
  return list.map(function (block) {
    return { id: block.id, date: block.date, slot: block.slot, reason: block.reason, resource: block.resource };
  });
}

function addBlocks_(payload, role) {
  var resource = String(payload.resource || '');
  if (['all', 'center', 'lab', 'mtv'].indexOf(resource) === -1) throw new Error('막을 대상을 선택해 주세요.');
  if (blockSite_(resource) !== role) throw new Error('다른 센터의 일정은 막을 수 없습니다.');
  var dates = Array.isArray(payload.dates) ? payload.dates : [];
  if (dates.length === 0 || dates.length > 120) throw new Error('막을 날짜는 1~120일 사이여야 합니다.');
  var slot = normalizeSlot_(payload.slot);
  if (slot && !/^\d{2}:\d{2}-\d{2}:\d{2}$/.test(slot)) throw new Error('시간대 형식이 올바르지 않습니다.');
  if (slot && toMinutes_(slot.split('-')[0]) >= toMinutes_(slot.split('-')[1])) throw new Error('끝 시간은 시작 시간보다 늦어야 합니다.');
  var reason = optionalText_(payload.reason, 200);
  var rows = dates.map(function (value) {
    var date = String(value);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) throw new Error('날짜 형식이 올바르지 않습니다.');
    return [date, slot, reason, resource, Utilities.getUuid()];
  });
  return withLock_(function () {
    var sheet = sheet_(BLOCKED_SHEET, BLOCKED_HEADERS);
    var start = sheet.getLastRow() + 1;
    sheet.getRange(start, 1, rows.length, 1).setNumberFormat('@');
    sheet.getRange(start, 1, rows.length, 5).setValues(rows);
    SpreadsheetApp.flush();
    return {
      blocks: rows.map(function (row) {
        return { id: row[4], date: row[0], slot: row[1], reason: row[2], resource: row[3] };
      }),
    };
  });
}

function removeBlocks_(payload, role) {
  var ids = (Array.isArray(payload.ids) ? payload.ids : [payload.id]).map(String);
  return withLock_(function () {
    var sheet = sheet_(BLOCKED_SHEET, BLOCKED_HEADERS);
    var rows = readBlocks_().filter(function (block) {
      return ids.indexOf(block.id) !== -1 && blockSite_(block.resource) === role;
    })
      .map(function (block) { return block._row; })
      .sort(function (a, b) { return b - a; });
    rows.forEach(function (row) { sheet.deleteRow(row); });
    SpreadsheetApp.flush();
    return { removed: ids };
  });
}

/** 승인된 예약과 blocked 시트에서 '신청 불가' 구간을 만든다. */
/**
 * includePending: 예약 화면 · 새 신청 검사용. 승인 대기 중인 신청도 시간대를 점유해 다른 사람이 같은 시간에
 * 중복 신청하지 못하게 한다. 관리자 승인 · 수정 검사는 확정(승인 · 완료) 건끼리만 비교한다.
 */
function busy_(excludeId, includePending) {
  // 지난 날짜는 신청·승인 판단에 쓰이지 않으므로 빼서 응답을 가볍게 유지한다.
  var today = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
  var busy = [];
  readVisits_().forEach(function (request) {
    var occupies = isConfirmed_(request.status) || (includePending && request.status === 'pending');
    if (!occupies || request.id === excludeId || request.date < today) return;
    busy = busy.concat(segmentsOf_(request.tour, request.date, request.slot, request.source === 'manual'));
  });

  // 종일 막힘도 공간별 구간으로 보낸다 (센터 · Lab 전체 휴무여도 떨어진 시화MTV 투어는 신청할 수 있게).
  // closedDays 는 이전 예약 화면과의 호환을 위해 응답에 빈 목록으로 남긴다.
  var closedDays = {};
  readBlocks_().forEach(function (block) {
    if (block.date < today) return;
    if (!block.slot) {
      busy.push({ date: block.date, resource: block.resource, from: '00:00', to: '24:00' });
      return;
    }
    var range = block.slot.split('-');
    var to = range[1] || fromMinutes_(toMinutes_(range[0]) + 60);
    busy.push({ date: block.date, resource: block.resource, from: range[0], to: to });
  });
  return { busy: busy, closedDays: Object.keys(closedDays) };
}

function optionalText_(value, max) {
  return String(value == null ? '' : value).trim().slice(0, max);
}

/** 선택 이메일: 비우면 '', 적었으면 형식 확인. 방문자 이메일에 쓴다. */
function optionalEmail_(value, label) {
  var text = optionalText_(value, 120);
  if (text && !EMAIL_RE_.test(text)) throw new Error(label + ' 형식을 확인해 주세요.');
  return text;
}

/** 예약 화면/관리자 수정 공통 검증. 깨끗한 요청 객체를 돌려준다. */
function sanitizeVisit_(payload, requireConsent) {
  var tour = String(payload.tour || '');
  if (!TOURS[tour] || tour === 'other') throw new Error('투어 종류를 선택해 주세요.');
  if (!tourOpen_(tour)) throw new Error('시화MTV 투어는 아직 신청을 받지 않습니다.');
  var date = requireText_(payload.date, '방문 희망일', 10);
  var slot = requireText_(payload.slot, '방문 시간', 11);
  if (TOURS[tour].slots.indexOf(slot) === -1) throw new Error('선택한 투어에서 운영하지 않는 시간입니다.');
  var weekday = new Date(date + 'T00:00:00').getDay();
  if (!tourOpenOn_(tour, weekday)) throw new Error('선택한 투어는 그 요일에 운영하지 않습니다. (월·수·금)');

  var category = payload.category === 'internal' ? 'internal' : 'external';
  var clientType = category === 'external'
    ? (payload.clientType === 'new' ? 'new' : payload.clientType === 'partner' ? 'partner' : 'existing') : undefined;
  var language = payload.language === 'foreign' ? 'foreign' : 'ko';
  var foreignLanguage = language === 'foreign' ? optionalText_(payload.foreignLanguage, 40).replace(/,/g, ' ') : '';
  if (language === 'foreign' && (!foreignLanguage || foreignLanguage === '기타')) {
    throw new Error('투어 진행 언어를 선택해 주세요.');
  }
  // 업종도 하나만 받는다 (통계 중복 집계 방지).
  var industries = normalizeIndustries_((payload.industries || []).map(function (item) { return optionalText_(item, 50).replace(/,/g, ' '); })
    .filter(function (item) { return item; }));
  // 방문 목적은 하나만 받는다 (통계 중복 집계 방지). 이전 화면이 여러 개를 보내도 첫 번째만 저장한다.
  var purposes = (payload.purposes || []).map(function (item) { return optionalText_(item, 50).replace(/,/g, ' '); })
    .filter(function (item) { return item; }).slice(0, 1);
  if (category === 'external' && industries.length === 0) throw new Error('업종을 선택해 주세요.');
  if (purposes.length === 0) throw new Error('방문 목적을 하나 이상 선택해 주세요.');

  var host = payload.host || {};
  var visitors = payload.visitors || [];
  if (!(visitors.length >= 1 && visitors.length <= MAX_VISITORS)) {
    throw new Error('방문자는 1~' + MAX_VISITORS + '명까지 등록할 수 있습니다.');
  }
  if (requireConsent && payload.consent !== true) throw new Error('개인정보 수집·이용에 동의해 주세요.');

  return {
    tour: tour,
    date: date,
    slot: slot,
    category: category,
    clientType: clientType,
    // 신청 화면에서는 파트너사명을 꼭 받고, 관리자 수정(requireConsent=false)은 이전에 이름 없이 저장된 기록도 고칠 수 있게 비워 둘 수 있다.
    partnerName: clientType === 'partner'
      ? (requireConsent ? requireText_(payload.partnerName, '파트너사명', 40) : optionalText_(payload.partnerName, 40)).replace(/,/g, ' ') : '',
    language: language,
    foreignLanguage: foreignLanguage,
    interpreter: payload.interpreter === true,
    interpreterLanguage: payload.interpreter === true ? optionalText_(payload.interpreterLanguage, 40) : '',
    company: requireText_(payload.company, category === 'external' ? '업체명' : '방문 조직명', 60),
    industries: category === 'external' ? industries : [],
    purposes: purposes,
    host: {
      name: requireText_(host.name, '담당자 성함', 40),
      title: requireText_(host.title, '담당자 직책', 40),
      // 웹 신청은 필수, 관리자 수정은 담당(실)이 없던 이전 기록도 고칠 수 있게 선택.
      division: requireConsent
        ? requireText_(host.division, '담당자 담당(실)', 40)
        : optionalText_(host.division, 40),
      org: requireText_(host.org, '담당자 조직명', 60),
      phone: requireText_(host.phone, '담당자 연락처', 30),
      email: requireText_(host.email, '담당자 이메일', 120),
    },
    hostComment: optionalText_(payload.hostComment, 500),
    visitors: visitors.map(function (v, index) {
      var label = '방문자 #' + (index + 1) + ' ';
      return {
        name: requireText_(v.name, label + '성함', 40),
        title: requireText_(v.title, label + '직책', 40),
        org: requireText_(v.org, label + '조직명', 60),
        email: optionalEmail_(v.email, label + '이메일'),
        car: optionalText_(v.car, 20),
        jobs: (v.jobs || []).map(function (job) { return optionalText_(job, 30); }).slice(0, 12),
      };
    }),
    note: optionalText_(payload.note, 500),
    consent: true,
  };
}

function addReservation_(payload) {
  var request = sanitizeVisit_(payload, true);
  var earliest = new Date();
  earliest.setDate(earliest.getDate() + MIN_LEAD_DAYS);
  var earliestKey = Utilities.formatDate(earliest, Session.getScriptTimeZone(), 'yyyy-MM-dd');
  if (request.date < earliestKey) {
    throw new Error('당일 · 익일 방문은 신청할 수 없습니다. ' + formatDateKo_(earliestKey) + ' 이후 날짜를 선택해 주세요.');
  }
  if (TOURS[request.tour].places.indexOf('mtv') !== -1) {
    var mtvKey = businessDaysLaterKey_(MTV_LEAD_BUSINESS_DAYS);
    if (request.date < mtvKey) {
      throw new Error('시화MTV 가 들어간 투어는 방문일 ' + MTV_LEAD_BUSINESS_DAYS + '영업일 전까지 신청할 수 있습니다. '
        + formatDateKo_(mtvKey) + ' 이후 날짜를 선택해 주세요.');
    }
  }

  request.id = Utilities.getUuid();
  request.status = 'pending';
  request.adminMemo = '';
  request.source = 'web';
  request.approvals = {};
  var token = Utilities.getUuid();
  var now = new Date().toISOString();

  var target = visitSheet_();
  withLock_(function () {
    // 승인 · 대기 중인 일정과 겹치지 않는지 잠금 안에서 확인한다.
    // (잠금 밖에서 확인하면 같은 시간에 동시에 들어온 두 신청이 모두 통과할 수 있다)
    var blocked = busy_(null, true);
    if (blocked.closedDays.indexOf(request.date) !== -1 || isBusy_(request.tour, request.date, request.slot, blocked.busy)) {
      throw new Error('이미 신청되었거나 확정된 일정과 겹쳐 신청할 수 없습니다. 다른 날짜나 시간을 선택해 주세요.');
    }

    // 내용 없는 행은 appendRow 로 추가되지 않으므로, 쓸 행 번호를 직접 계산한다.
    // 잠금 안에서 계산해야 동시에 들어온 예약끼리 같은 행을 덮어쓰지 않는다.
    var rowNumber = target.getLastRow() + 1;
    if (rowNumber > target.getMaxRows()) target.insertRowsAfter(target.getMaxRows(), 1);
    // 신청자가 '방문자 분들께 안내하고 동의를 받았음'을 확인한 시각도 남긴다 (대리 입력 동의의 확인 기록).
    // 이전 예약 화면은 이 값을 보내지 않으므로 신청을 막지는 않고, 확인한 경우에만 기록한다.
    writeVisit_(rowNumber, request, {
      '신청일시': now,
      '토큰': token,
      '개인정보동의': now,
      '방문자동의확인': payload.visitorConsent === true ? now : '',
    });

    // 저장이 실제로 됐는지 확인한다. 실패했는데 메일만 나가는 일이 없도록.
    SpreadsheetApp.flush();
    var saved = findVisit_(function (item) { return item.id === request.id; });
    if (!saved || saved._token !== token) {
      throw new Error('예약 저장에 실패했습니다. 잠시 후 다시 시도해 주세요.');
    }
  });

  // 들르는 곳마다(메가와이즈 · Lab / 시화MTV) 그곳 관리자 페이지로 가는 버튼이 든 메일을 따로 보낸다.
  sitesOf_(request.tour).forEach(function (site) {
    MailApp.sendEmail({
      to: siteMailList_(request.tour, site).join(','),
      name: MAIL_SENDER_NAME,
      replyTo: request.host.email,
      subject: mailBrand_(request.tour).tag + ' 방문 예약 신청 · ' + TOURS[request.tour].label + ' · ' + request.company + ' · '
        + request.date + ' ' + scheduleShort_(request),
      htmlBody: reservationMailHtml_(request, site),
    });
  });

  return { ok: true };
}

/**
 * 상태 변경. 승인은 다른 승인 건과 겹치면 거부한다.
 * 복합 투어는 role(관리자 센터)의 결정으로 기록하고, 두 센터가 모두 승인해야 확정된다 (applyDecision_).
 * 전체 상태가 실제로 승인 · 거절로 바뀌면 신청 담당자에게 결과 메일을 보낸다.
 */
function changeStatus_(found, status, role) {
  var request = withLock_(function () {
    // 잠금을 기다리는 사이 행 위치가 바뀌었을 수 있어 id 로 다시 찾는다.
    var current = findVisit_(function (item) { return item.id === found.id; });
    if (!current) throw new Error('예약을 찾을 수 없습니다. 새로고침 후 다시 시도해 주세요.');
    var next = applyDecision_(current, role, status);
    if (isConfirmed_(next.status) && !isConfirmed_(current.status) && current.source !== 'manual'
      && isBusy_(current.tour, current.date, current.slot, busy_(current.id).busy, current.source === 'manual')) {
      throw new Error('이미 승인된 다른 예약과 시간이 겹쳐 승인할 수 없습니다.');
    }
    current._previous = current.status;
    current.status = next.status;
    current.approvals = next.approvals;
    writeVisit_(current._row, current);
    return current;
  });
  // 신청 담당자에게는 웹 예약의 승인 · 거절만 알린다. (완료 · 취소 · 수기 등록 건은 메일 없음)
  var before = request._previous;
  var after = request.status;
  var notify = request.source !== 'manual' && (
    (after === 'approved' && !isConfirmed_(before)) || (after === 'rejected' && before !== 'rejected'));
  if (notify) notifyHost_(request);
  // 방문 완료로 바꾸면 그날 투어에 온 방문자들에게 만족도 · 개선 의견(방명록) 요청 메일을 보낸다. 실패해도 완료 처리는 그대로 둔다.
  if (after === 'completed' && before !== 'completed') {
    try {
      request._feedbackMail = sendFeedbackMail_(request);
    } catch (error) {
      request._feedbackMail = { sent: 0, failed: 0, reason: 'error' };
    }
  }
  return request;
}

/* ------------------------------------------------- 수기 등록 · 이력 가져오기 */

var TIME_RE_ = /^([01]\d|2[0-3]):[0-5]\d$/;

/**
 * 관리자 수기 등록 · 기존 방문 이력 검증. 웹 예약 규칙(월·수·금, 정해진 시간대, 방문자 명단 등)을 적용하지 않는다.
 */
function sanitizeManual_(payload) {
  var tour = TOURS[payload.tour] ? String(payload.tour) : 'other';
  var date = String(payload.date || '').trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || isNaN(new Date(date + 'T00:00:00').getTime())) {
    throw new Error('방문일이 올바르지 않습니다. (예: 2026-09-07)');
  }
  var slot = String(payload.slot || '').replace(/\s/g, '');
  if (slot) {
    var range = slot.split('-');
    if (range.length !== 2 || !TIME_RE_.test(range[0]) || !TIME_RE_.test(range[1]) || range[0] >= range[1]) {
      throw new Error('시간이 올바르지 않습니다. (예: 10:00-11:30, 미정이면 비워 두세요)');
    }
  }
  var status = STATUS_TEXT[payload.status] ? String(payload.status) : 'approved';
  var category = payload.category === 'internal' ? 'internal' : 'external';
  var language = payload.language === 'foreign' ? 'foreign' : 'ko';
  var list = function (items, max) {
    return (items || []).map(function (item) { return optionalText_(item, max).replace(/,/g, ' '); })
      .filter(function (item) { return item; }).slice(0, 20);
  };
  var host = payload.host || {};
  var visitors = (payload.visitors || []).slice(0, MAX_VISITORS).map(function (v) {
    return {
      name: optionalText_(v.name, 40), title: optionalText_(v.title, 40), org: optionalText_(v.org, 60),
      email: optionalText_(v.email, 120), car: optionalText_(v.car, 20),
      jobs: (v.jobs || []).map(function (job) { return optionalText_(job, 30); }).slice(0, 12),
    };
  }).filter(function (v) { return v.name; });
  var headcount = Number(payload.headcount);
  if (payload.feedbackMail === true && feedbackTargets_({ visitors: visitors }).length === 0) {
    throw new Error('방명록 메일을 보내려면 방문자 명단에 올바른 이메일이 한 명 이상 있어야 합니다.');
  }
  return {
    tour: tour,
    date: date,
    slot: slot,
    status: status,
    source: 'manual',
    category: category,
    clientType: category === 'external' && (payload.clientType === 'new' || payload.clientType === 'existing' || payload.clientType === 'partner')
      ? payload.clientType : undefined,
    partnerName: category === 'external' && payload.clientType === 'partner' ? optionalText_(payload.partnerName, 40).replace(/,/g, ' ') : '',
    language: language,
    foreignLanguage: language === 'foreign' ? optionalText_(payload.foreignLanguage, 40).replace(/,/g, ' ') : '',
    interpreter: payload.interpreter === true,
    interpreterLanguage: payload.interpreter === true ? optionalText_(payload.interpreterLanguage, 40) : '',
    company: requireText_(payload.company, '업체(기관)명', 80),
    industries: category === 'external' ? normalizeIndustries_(list(payload.industries, 50)) : [],
    purposes: list(payload.purposes, 80),
    host: {
      name: optionalText_(host.name, 40), title: optionalText_(host.title, 40),
      division: optionalText_(host.division, 40), org: optionalText_(host.org, 60),
      phone: optionalText_(host.phone, 30), email: optionalText_(host.email, 120),
    },
    hostComment: optionalText_(payload.hostComment, 500),
    visitors: visitors,
    // 방문 완료 시 방명록 요청 메일을 보낼지 (관리자가 정함). 보낼 이메일이 하나도 없으면 켤 수 없다.
    feedbackMail: payload.feedbackMail === true,
    headcount: payload.headcount === '' || payload.headcount == null || !(headcount >= 0 && headcount <= 9999)
      ? undefined : Math.floor(headcount),
    note: optionalText_(payload.note, 1000),
    consent: false,
    adminMemo: optionalText_(payload.adminMemo, 1000),
    keyPersons: optionalText_(payload.keyPersons, 1000),
    guides: optionalText_(payload.guides, 1000),
    departments: list(payload.departments, 60),
    followUp: optionalText_(payload.followUp, 2000),
  };
}

/** 운영 기록 필드 (웹 예약에도 방문 후 기록할 수 있다) */
function applyOpsFields_(target, payload) {
  // 실제 방문 인원: 단체 방문처럼 신청 명단과 실제 인원이 다를 때 관리자가 정한다 (비우면 명단 인원).
  var actual = Number(payload.actualHeadcount);
  target.actualHeadcount = payload.actualHeadcount === '' || payload.actualHeadcount == null || !(actual >= 0 && actual <= 9999)
    ? undefined : Math.floor(actual);
  target.keyPersons = optionalText_(payload.keyPersons, 1000);
  target.guides = optionalText_(payload.guides, 1000);
  target.departments = (payload.departments || []).map(function (item) { return optionalText_(item, 60).replace(/,/g, ' '); })
    .filter(function (item) { return item; }).slice(0, 20);
  target.followUp = optionalText_(payload.followUp, 2000);
  return target;
}

/** 같은 방문을 두 번 가져오지 않도록: 날짜 + 업체명 + 시간 */
function visitKey_(request) {
  return [request.date, String(request.company).replace(/\s/g, '').toLowerCase(), request.slot].join('|');
}

/** 여러 건을 한 번에 시트 끝에 기록한다 (잠금 안에서 호출). */
function appendVisits_(requests) {
  if (!requests.length) return;
  var target = visitSheet_();
  var header = target.getRange(1, 1, 1, Math.max(target.getLastColumn(), VISIT_HEADERS.length)).getValues();
  var col = columns_(header);
  var width = header[0].length;
  var now = new Date().toISOString();
  var rows = requests.map(function (request) {
    var values = [];
    for (var i = 0; i < width; i++) values.push('');
    fillVisitRow_(values, col, request, { '신청일시': request.createdAt || now });
    return values;
  });
  var start = target.getLastRow() + 1;
  var needed = start + rows.length - 1 - target.getMaxRows();
  if (needed > 0) target.insertRowsAfter(target.getMaxRows(), needed);
  var range = target.getRange(start, 1, rows.length, width);
  range.setNumberFormat('@');
  range.setValues(rows);
  SpreadsheetApp.flush();
}

function createManual_(payload) {
  var request = sanitizeManual_(payload || {});
  return withLock_(function () {
    // 관리자 수기 등록은 다른 예약과 겹쳐도 등록된다 (공동 진행). 웹 신청에는 적용되지 않는다.
    request.id = Utilities.getUuid();
    request.createdAt = new Date().toISOString();
    appendVisits_([request]);
    return { request: request };
  });
}

/** 수기 등록 + 곧바로 '방문 완료'이고 방명록 메일을 켠 건은 등록 직후 보낸다 (그 밖에는 방문 완료로 바꿀 때 보낸다). */
function createManualAndMail_(payload) {
  var created = createManual_(payload);
  var request = created.request;
  var mail = null;
  if (request.status === 'completed' && request.feedbackMail === true) {
    try {
      mail = sendFeedbackMail_(request);
    } catch (error) {
      mail = { sent: 0, failed: 0, reason: 'error' };
    }
  }
  return { request: publicRequest_(request), feedbackMail: mail };
}

/** 기존 방문 이력 일괄 가져오기. 이미 있는 방문(날짜+업체+시간)은 건너뛴다. */
/**
 * 기존 이력 가져오기는 시트에 대량으로 행을 쌓는 작업이라 관리자 키와 별도의 암호키(IMPORT_KEY)를 한 번 더 요구한다.
 * 기존 행은 지우거나 덮어쓰지 않고, 시트 마지막 행 아래에 이어서 추가한다.
 */
function checkImportKey_(given) {
  var expected = PropertiesService.getScriptProperties().getProperty('IMPORT_KEY');
  if (!expected) throw new Error('가져오기 암호키(IMPORT_KEY)가 설정되지 않았습니다. Apps Script 프로젝트 설정 → 스크립트 속성에 IMPORT_KEY 를 추가해 주세요.');
  if (String(given || '') !== expected) {
    Utilities.sleep(1500); // 무차별 대입을 늦춘다.
    throw new Error('가져오기 암호키가 올바르지 않습니다.');
  }
}

function importManual_(items, importKey) {
  checkImportKey_(importKey);
  if (!Array.isArray(items) || items.length === 0) throw new Error('가져올 방문 기록이 없습니다.');
  if (items.length > MAX_IMPORT) throw new Error('한 번에 ' + MAX_IMPORT + '건까지 가져올 수 있습니다.');
  return withLock_(function () {
    var seen = {};
    readVisits_().forEach(function (item) { seen[visitKey_(item)] = true; });
    var created = [];
    var skipped = [];
    var now = new Date().toISOString();
    items.forEach(function (item, index) {
      try {
        var request = sanitizeManual_(item || {});
        var key = visitKey_(request);
        if (seen[key]) {
          skipped.push({ index: index, reason: '이미 등록된 방문' });
          return;
        }
        seen[key] = true;
        request.id = Utilities.getUuid();
        request.createdAt = now;
        created.push(request);
      } catch (error) {
        skipped.push({ index: index, reason: String(error.message || error) });
      }
    });
    appendVisits_(created);
    return { created: created, skipped: skipped };
  });
}

function findVisit_(predicate) {
  var list = readVisits_();
  for (var i = 0; i < list.length; i++) if (predicate(list[i])) return list[i];
  return null;
}

/* ------------------------------------------------------------ 관리자 API */

/** 관리자 키 → 역할. main = 메가와이즈 · TDL Lab, mtv = 시화MTV, hq = 통합 관제(보기 전용) */
var ADMIN_KEY_PROPERTIES = { main: 'ADMIN_KEY', mtv: 'MTV_ADMIN_KEY', hq: 'HQ_ADMIN_KEY' };
var ROLE_LABEL = { main: '메가와이즈 · TDL Lab', mtv: '시화MTV', hq: '통합 관제' };

function adminRole_(key) {
  var props = PropertiesService.getScriptProperties();
  var configured = false;
  for (var role in ADMIN_KEY_PROPERTIES) {
    var expected = props.getProperty(ADMIN_KEY_PROPERTIES[role]);
    if (!expected) continue;
    configured = true;
    if (String(key || '') === expected) return role;
  }
  if (!configured) throw new Error('관리자 키(ADMIN_KEY)가 설정되지 않았습니다. apps-script/README.md 를 참고하세요.');
  Utilities.sleep(1500); // 무차별 대입을 늦춘다.
  throw new Error('관리자 키가 올바르지 않습니다.');
}

/** 통합 관제는 보기 전용, 방명록 · 기존 이력 가져오기는 메가와이즈 · TDL Lab 관리자만 */
var READ_ACTIONS = ['list', 'health'];
var MAIN_ONLY_ACTIONS = ['import', 'guestbookList', 'guestbookSetHidden', 'guestbookDelete', 'guestbookSetTour'];

function admin_(payload) {
  var role = adminRole_(payload.key);
  if (role !== 'main' && !MTV_ENABLED) throw new Error('시화MTV · 통합 관제 관리자 페이지는 아직 열리지 않았습니다.');
  // 관리자 페이지는 자기 페이지(site)를 함께 보낸다. 다른 페이지의 키로는 로그인되지 않게 한다. (이전 화면은 site 없이 보낸다)
  if (payload.site && payload.site !== role) {
    throw new Error('이 페이지의 관리자 키가 아닙니다. 입력한 키는 ' + ROLE_LABEL[role] + ' 관리자 키입니다.');
  }

  if (ADMIN_ACTIONS.indexOf(String(payload.action)) === -1) {
    throw new Error('서버(Apps Script)가 모르는 관리자 요청입니다: ' + payload.action + ' (서버 버전 ' + CODE_VERSION + ')');
  }
  if (role === 'hq' && READ_ACTIONS.indexOf(String(payload.action)) === -1) {
    throw new Error('통합 관제는 보기 전용입니다. 변경은 각 센터 관리자 페이지에서 해 주세요.');
  }
  if (role !== 'main' && MAIN_ONLY_ACTIONS.indexOf(String(payload.action)) !== -1) {
    throw new Error('메가와이즈 · TDL Lab 관리자 페이지에서만 할 수 있습니다.');
  }

  if (payload.action === 'list') {
    // 버전 정보도 함께 돌려줘 관리자 화면이 따로 health 를 부르지 않아도 된다.
    // 다른 센터의 단독 예약 · 막힌 일정은 보내지 않는다 (복합 투어는 두 센터 모두에 보인다).
    var visible = readVisits_().filter(function (item) { return inSite_(item.tour, role); });
    return {
      requests: visible.map(publicRequest_),
      blocks: adminBlocks_(role),
      role: role,
      version: CODE_VERSION,
      apiLevel: API_LEVEL,
    };
  }

  // light: 버전 확인만 (시트를 읽지 않는다)
  if (payload.action === 'health') return payload.light === true ? { version: CODE_VERSION, apiLevel: API_LEVEL } : health_();
  if (payload.action === 'blockAdd') return addBlocks_(payload, role);
  if (payload.action === 'blockRemove') return removeBlocks_(payload, role);
  if (payload.action === 'create') {
    var manualTour = String((payload.request || {}).tour || 'other');
    if (!inSite_(TOURS[manualTour] ? manualTour : 'other', role)) throw new Error('이 관리자 페이지에서 등록할 수 없는 투어입니다.');
    if (!tourOpen_(manualTour)) throw new Error('시화MTV 투어는 아직 운영하지 않습니다.');
    return createManualAndMail_(payload.request);
  }
  if (payload.action === 'import') return importManual_(payload.requests, payload.importKey);

  if (payload.action === 'guestbookList') return { entries: readGuestbookAdmin_() };
  if (payload.action === 'guestbookSetHidden') return setGuestbookHidden_(String(payload.id), payload.hidden === true);
  if (payload.action === 'guestbookSetTour') return setGuestbookTour_(String(payload.id), String(payload.tour || ''));
  if (payload.action === 'guestbookDelete') return deleteGuestbook_(String(payload.id));

  if (payload.action === 'delete') {
    // 예약을 시트에서 완전히 지운다 (되돌릴 수 없음). 잠금 안에서 id 로 다시 찾아 그 행만 삭제.
    return withLock_(function () {
      var target = findVisit_(function (item) { return item.id === String(payload.id); });
      if (!target || !inSite_(target.tour, role)) throw new Error('예약을 찾을 수 없습니다. 이미 삭제되었을 수 있습니다.');
      visitSheet_().deleteRow(target._row);
      SpreadsheetApp.flush();
      return { deleted: target.id };
    });
  }

  var request = findVisit_(function (item) { return item.id === String(payload.id); });
  // 다른 센터의 예약은 없는 것처럼 다룬다.
  if (!request || !inSite_(request.tour, role)) throw new Error('예약을 찾을 수 없습니다. 새로고침 후 다시 시도해 주세요.');

  if (payload.action === 'setStatus') {
    var status = String(payload.status);
    if (!STATUS_TEXT[status]) throw new Error('알 수 없는 상태입니다.');
    var changed = changeStatus_(request, status, role);
    return { request: publicRequest_(changed), feedbackMail: changed._feedbackMail || null };
  }

  if (payload.action === 'update') {
    var input = payload.request || {};
    // 수기 등록 건은 완화된 규칙, 웹 예약은 예약 화면과 같은 규칙으로 검사한다.
    var next = request.source === 'manual' ? sanitizeManual_(input) : sanitizeVisit_(input, false);
    if (!inSite_(next.tour, role)) throw new Error('이 관리자 페이지에서 다룰 수 없는 투어로는 바꿀 수 없습니다.');
    if (next.tour !== request.tour && !tourOpen_(next.tour)) throw new Error('시화MTV 투어는 아직 운영하지 않습니다.');
    applyOpsFields_(next, input);
    next.source = request.source;
    next.consent = request.consent;
    next.id = request.id;
    next.createdAt = request.createdAt;
    next.adminMemo = optionalText_(input.adminMemo, 1000);
    return withLock_(function () {
      var current = findVisit_(function (item) { return item.id === request.id; });
      if (!current) throw new Error('예약을 찾을 수 없습니다. 새로고침 후 다시 시도해 주세요.');
      next.status = current.status;
      next.approvals = current.approvals;
      next.feedbackMailAt = current.feedbackMailAt; // 관리자 수정이 후기 메일 발송 기록을 지우지 않도록
      next._row = current._row;
      if (isConfirmed_(next.status) && next.source !== 'manual' && isBusy_(next.tour, next.date, next.slot, busy_(next.id).busy, next.source === 'manual')) {
        throw new Error('변경한 일정이 이미 승인된 다른 예약과 겹칩니다.');
      }
      writeVisit_(next._row, next);
      delete next._row;
      return { request: publicRequest_(next) };
    });
  }

  throw new Error('알 수 없는 관리자 요청입니다.');
}

/* ----------------------------------------------------------- 메일 서식 */

/**
 * 메일 머리 표기: 투어가 들르는 곳의 이름을 잇는다.
 * 'TDL Lab' 은 TDL Lab 만 가리키고, 건물(센터)은 '메가와이즈 청라', 떨어진 센터는 '시화MTV' 로 부른다 (한글 표기만 쓴다).
 */
var PLACE_MAIL_NAME = { center: '메가와이즈 청라', lab: 'TDL Lab', mtv: '시화MTV' };

function mailBrand_(tour) {
  if (tour === 'lab' || tour === 'other' || !TOURS[tour]) return { tag: '[TDL Lab]', label: 'TDL LAB' };
  var names = TOURS[tour].places.map(function (place) { return PLACE_MAIL_NAME[place]; }).join(' · ');
  return { tag: '[' + names + ']', label: names };
}

/** 신청 알림 메일의 인사말 대상: 그 메일을 받는 곳(site)의 담당자 */
function mailManager_(tour, site) {
  if (site === 'mtv') return '시화MTV 담당자님';
  var places = tour === 'other' ? ['lab'] : TOURS[tour].places;
  var center = places.indexOf('center') !== -1;
  var lab = places.indexOf('lab') !== -1;
  if (center && lab) return '센터 · TDL Lab 투어 담당자님';
  return center ? '센터 투어 담당자님' : 'TDL Lab 담당자님';
}

/** 복합 투어의 오전 · 오후 구간 (시간표 밖이면 null) */
function legsOf_(r) {
  return TOURS[r.tour] && TOURS[r.tour].legs ? TOURS[r.tour].legs[r.slot] || null : null;
}

function halfOf_(slot) {
  return toMinutes_(String(slot).split('-')[0]) < 12 * 60 ? '오전' : '오후';
}

/** 메일 제목용: '10:00 메가와이즈 센터 → 14:00 시화MTV' 또는 '10:00-11:00' */
function scheduleShort_(r) {
  var legs = legsOf_(r);
  if (!legs) return r.slot;
  return legs.map(function (leg) { return leg.slot.split('-')[0] + ' ' + LEG_PLACE[leg.tour]; }).join(' → ');
}

function mailShell_(title, lead, bodyHtml, brand) {
  return [
    '<div style="margin:0;padding:24px 12px;background:#f3f2f1;',
    'font-family:\'Malgun Gothic\',\'Apple SD Gothic Neo\',Helvetica,Arial,sans-serif;">',
    '<div style="max-width:560px;margin:0 auto;background:#ffffff;',
    'border:1px solid #e3e0de;">',
    '<div style="background:', BRAND, ';padding:20px 28px;">',
    // 영문 'TDL LAB' 만 자간을 넓히고, 한글 이름은 자간 없이 읽기 좋게 둔다.
    '<div style="color:#ffffff;font-size:12px;letter-spacing:', /^[\x00-\x7f]+$/.test((brand || mailBrand_('lab')).label) ? '3px' : '0.5px',
    ';">', escapeHtml_((brand || mailBrand_('lab')).label), '</div>',
    '<div style="color:#ffffff;font-size:19px;font-weight:700;margin-top:6px;">',
    escapeHtml_(title), '</div></div>',
    '<div style="padding:28px;">',
    '<p style="margin:0 0 22px;font-size:14px;line-height:1.75;color:#534a47;">', lead, '</p>',
    bodyHtml,
    '</div>',
    '<div style="padding:16px 28px;border-top:1px solid #eeecea;',
    'font-size:11px;color:#aca8a7;line-height:1.6;">',
    'Tech Driven Logistics · Tech Innovation Team<br>',
    '<a href="', SITE_URL, '" style="color:#aca8a7;">', SITE_URL, '</a>',
    '</div></div></div>',
  ].join('');
}

function rows_(pairs) {
  var html = ['<table cellpadding="0" cellspacing="0" style="width:100%;border-collapse:collapse;">'];
  for (var i = 0; i < pairs.length; i++) {
    html.push(
      '<tr>',
      '<td style="padding:11px 0;width:96px;vertical-align:top;font-size:12px;color:#aca8a7;',
      'border-bottom:1px solid #f1efee;">', escapeHtml_(pairs[i][0]), '</td>',
      '<td style="padding:11px 0;font-size:14px;color:#3d3532;line-height:1.6;',
      'border-bottom:1px solid #f1efee;">', pairs[i][1], '</td>',
      '</tr>',
    );
  }
  html.push('</table>');
  return html.join('');
}

function button_(href, label, filled) {
  var style = filled
    ? 'background:' + BRAND + ';color:#ffffff;border:1px solid ' + BRAND + ';'
    : 'background:#ffffff;color:#736662;border:1px solid #d9d5d3;';
  return '<a href="' + href + '" style="' + style
    + 'display:inline-block;padding:12px 22px;font-size:13px;font-weight:700;'
    + 'text-decoration:none;">' + escapeHtml_(label) + '</a>';
}


/** '한국어' 또는 '<b>영어</b> · 고객사 통역 동반' */
function languageText_(r) {
  var foreign = r.language === 'foreign';
  var name = foreign ? (String(r.foreignLanguage).replace(/^기타:\s*/, '') || '외국어') : '한국어';
  var interpreter = r.interpreter
    ? '고객사 통역 동반' + (r.interpreterLanguage ? ' (' + escapeHtml_(r.interpreterLanguage) + ')' : '')
    : (foreign ? '통역 없음 (' + escapeHtml_(name) + ' 안내 인력 필요)' : '');
  if (!foreign && !r.interpreter) return '한국어';
  return (foreign ? '<b style="color:' + BRAND + ';">' + escapeHtml_(name) + '</b>' : '한국어') + ' · ' + interpreter;
}

function listOrNone_(items) {
  return items && items.length ? escapeHtml_(items.join(', ')) : '<span style="color:#aca8a7;">없음</span>';
}

function textOrNone_(value) {
  return value ? escapeHtml_(value) : '<span style="color:#aca8a7;">없음</span>';
}

/**
 * 메일 투어 배지 색 (흰 글자를 얹으므로 src/lib/visit.ts 의 PLACE_INK 진한 색).
 * 한 센터 투어는 그 센터 색, 여러 센터 투어는 중립 색 (메일 프로그램은 나눠 칠한 띠를 제대로 못 그린다).
 */
var TOUR_MAIL_COLOR = {
  lab: '#6447ae', center: '#126f7c', mtv: '#3d5a80', combined: '#534a47', center_mtv: '#534a47', all3: '#534a47',
  other: '#8a8f98',
};

function scheduleBox_(r) {
  var legs = legsOf_(r);
  // 복합 투어는 오전 · 오후 구간을 줄마다 적는다.
  var schedule = legs
    ? legs.map(function (leg) {
      return '<div style="font-size:15px;font-weight:700;color:#3d3532;margin-top:6px;">'
        + halfOf_(leg.slot) + ' ' + escapeHtml_(leg.slot.replace('-', ' – ')) + ' &nbsp;'
        + '<span style="color:' + (TOUR_MAIL_COLOR[leg.tour] || BRAND) + ';">' + escapeHtml_(LEG_PLACE[leg.tour]) + '</span></div>';
    }).join('')
    : '';
  return [
    '<div style="border:1px solid #e3e0de;border-left:3px solid ', BRAND, ';',
    'background:#faf9f8;padding:16px 18px;margin-bottom:24px;">',
    // 투어 종류는 관리자 화면과 같은 투어 색 배지로 눈에 띄게 표시한다.
    '<span style="display:inline-block;padding:4px 12px;font-size:14px;font-weight:700;color:#ffffff;',
    'background:', TOUR_MAIL_COLOR[r.tour] || TOUR_MAIL_COLOR.other, ';border-radius:3px;">',
    escapeHtml_(TOURS[r.tour].label), '</span>',
    '<div style="font-size:17px;font-weight:700;color:#3d3532;margin-top:10px;">',
    escapeHtml_(formatDateKo_(r.date)), legs ? '' : ' &nbsp;' + escapeHtml_(r.slot.replace('-', ' – ')),
    '</div>', schedule, '</div>',
  ].join('');
}

function visitorsTable_(visitors) {
  var cell = 'padding:6px 8px;border:1px solid #eeecea;font-size:12px;color:#3d3532;';
  var head = 'padding:6px 8px;border:1px solid #eeecea;font-size:11px;color:#736662;background:#faf9f8;text-align:left;';
  var html = ['<table cellpadding="0" cellspacing="0" style="width:100%;border-collapse:collapse;margin-top:8px;">',
    '<tr><th style="', head, '">성함</th><th style="', head, '">직책</th><th style="', head, '">조직</th>',
    '<th style="', head, '">차량</th><th style="', head, '">직무</th></tr>'];
  visitors.forEach(function (v) {
    html.push('<tr><td style="', cell, '">', escapeHtml_(v.name), '</td><td style="', cell, '">',
      escapeHtml_(v.title), '</td><td style="', cell, '">', escapeHtml_(v.org), '</td><td style="', cell, '">',
      escapeHtml_(v.car || '-'), '</td><td style="', cell, '">', escapeHtml_((v.jobs || []).join(', ') || '-'),
      '</td></tr>');
  });
  html.push('</table>');
  return html.join('');
}

/** 관리자 페이지에서 해당 예약 상세를 바로 여는 주소 (site: 메일을 받는 곳의 관리자 페이지) */
function reviewUrl_(id, site) {
  return (ADMIN_URLS[site] || ADMIN_URL) + '?review=' + encodeURIComponent(id);
}

/**
 * 메일의 버튼은 승인을 직접 처리하지 않고 관리자 페이지(해당 예약 상세)를 연다.
 * - 관리자 키가 있어야 승인되므로 메일이 전달되거나 보안 스캐너가 링크를 열어도 자동 승인되지 않는다.
 * - 관리자 페이지는 사이트가 쓰는 웹앱 주소로만 요청하므로 배포 주소가 여러 개여도 어긋나지 않는다.
 */
function reservationMailHtml_(r, site) {
  var review = reviewUrl_(r.id, site);
  var partner = sitesOf_(r.tour).length > 1 ? ROLE_LABEL[site === 'mtv' ? 'main' : 'mtv'] : '';

  var lead = [
    '안녕하세요, ', mailManager_(r.tour, site), '.<br>',
    '<b style="color:#3d3532;">', escapeHtml_([r.host.division, r.host.org].filter(Boolean).join(' ')), ' ',
    escapeHtml_(r.host.name), ' ',
    escapeHtml_(r.host.title), '</b> 님으로부터 방문 예약이 도착하였습니다.<br>',
    '아래 내용을 확인하시고 일정을 승인해 주시기 바랍니다.',
    partner
      ? '<br><b style="color:' + BRAND + ';">' + escapeHtml_(partner) + ' 방문이 함께 있는 복합 투어</b>로, '
        + '두 센터가 모두 승인해야 확정됩니다.'
      : '',
  ].join('');

  var detail = rows_([
    ['방문 유형', r.category === 'internal' ? '내부 방문'
      : '고객 방문 · ' + (r.clientType === 'new' ? '신규 고객사'
        : r.clientType === 'partner' ? '파트너사 소개 고객' + (r.partnerName ? ' (' + escapeHtml_(r.partnerName) + ')' : '')
        : '기존 고객사')],
    ['투어 언어', languageText_(r)],
    [r.category === 'internal' ? '방문 조직' : '업체명', escapeHtml_(r.company)],
    ['업종', listOrNone_(r.industries)],
    ['방문 목적', listOrNone_(r.purposes)],
    ['방문 인원', headcountOf_(r) + '명'],
    ['담당자', escapeHtml_(r.host.name + ' ' + r.host.title + ' · '
      + [r.host.division, r.host.org].filter(Boolean).join(' '))],
    ['연락처', '<a href="tel:' + escapeHtml_(r.host.phone) + '" style="color:#3d3532;">'
      + escapeHtml_(r.host.phone) + '</a>'],
    ['이메일', '<a href="mailto:' + escapeHtml_(r.host.email) + '" style="color:#3d3532;">'
      + escapeHtml_(r.host.email) + '</a>'],
    ['담당자 의견', textOrNone_(r.hostComment)],
    ['요청사항', textOrNone_(r.note)],
  ]);

  var actions = [
    '<div style="margin-top:26px;">',
    button_(review, '확인하고 승인 · 거절하기', true),
    '</div>',
    '<p style="margin:14px 0 0;font-size:12px;color:#aca8a7;line-height:1.7;">',
    '버튼을 누르면 관리자 페이지에서 이 예약의 상세 화면이 열립니다. (관리자 키로 로그인)<br>',
    (partner
      ? '두 센터가 모두 승인하면 해당 시간대는 예약 화면에서 선택 불가 처리되고, 신청 담당자에게 확정 메일이 발송됩니다.<br>'
      : '승인하면 해당 시간대는 예약 화면에서 자동으로 선택 불가 처리되고, 신청 담당자에게 확정 메일이 발송됩니다.<br>'),
    '신청 담당자와의 문의 · 일정 조율은 위 연락처 · 이메일로 직접 소통해 주세요.',
    '</p>',
  ].join('');

  var book = SpreadsheetApp.getActiveSpreadsheet();
  var stored = '<p style="margin:14px 0 0;font-size:11px;color:#aca8a7;">저장 위치: '
    + '<a href="' + book.getUrl() + '" style="color:#aca8a7;">' + escapeHtml_(book.getName())
    + '</a> · ' + VISIT_SHEET + ' 탭 · 예약번호 ' + escapeHtml_(String(r.id).slice(0, 8)) + '</p>';
  return mailShell_('방문 예약 신청', lead, scheduleBox_(r) + detail + stored
    + '<div style="margin-top:20px;font-size:12px;color:#aca8a7;">방문자 명단</div>'
    + visitorsTable_(r.visitors) + actions, mailBrand_(r.tour));
}

/* ---------------------------------------------------- 방문 안내 (확정 메일) */

/** 확정 메일에 들어가는 오시는 길 · 주차 · 미팅 장소. 문구를 바꿀 때는 여기만 고친다. */
var VISIT_GUIDE = {
  address: '인천 서해구 북항단지로 151 (LX판토스 메가와이즈 청라)',
  mapUrl: 'https://naver.me/FNtXUogd',
  /** 주차 · 미팅 위치 지도 (사이트 public/media/visit-map.jpg) */
  mapImage: SITE_URL + 'media/visit-map.jpg',
  arriveBefore: 10,
  /** 모든 투어 공통: 1층 출입구 옆 1번 게이트 (G1-1 도크 앞) */
  parking: '입구(IN)로 들어와 1층 출입구 옆 1번 게이트(G1-1 도크 앞)에 주차해 주세요.',
  /** TDL Lab 투어는 주차장에서 담당자가 Lab 으로 안내 */
  labMeeting: '주차 후 1번 게이트 앞에서 담당자가 TDL Lab 까지 안내해 드립니다.',
};

/**
 * 시화MTV 오시는 길 · 주차. 확정되면 여기만 채운다 (address 가 비어 있으면 '담당자가 따로 안내' 문구만 나간다).
 * mapImage 는 사이트 public/media/ 에 지도 이미지를 올린 뒤 SITE_URL + 'media/파일이름' 으로 적는다.
 */
var VISIT_GUIDE_MTV = {
  address: '',
  mapUrl: '',
  mapImage: '',
  parking: '',
  meeting: '',
};

/** 메가와이즈 청라(센터 · TDL Lab) 오시는 길 */
function megawiseGuideHtml_(r, titled) {
  var pairs = [
    ['위치', escapeHtml_(VISIT_GUIDE.address) + '<br><a href="' + VISIT_GUIDE.mapUrl
      + '" style="color:' + BRAND + ';font-size:13px;font-weight:700;">네이버 지도에서 보기 →</a>'],
    ['주차', escapeHtml_(VISIT_GUIDE.parking)],
  ];
  if (r.tour === 'lab') pairs.push(['미팅 장소', escapeHtml_(VISIT_GUIDE.labMeeting)]);
  return [
    '<div style="margin-top:26px;font-size:15px;font-weight:700;color:#3d3532;">오시는 길',
    titled ? ' · 메가와이즈 청라' : '', '</div>',
    rows_(pairs),
    '<a href="', VISIT_GUIDE.mapUrl, '" style="display:block;margin-top:14px;">',
    '<img src="', VISIT_GUIDE.mapImage, '" alt="주차 위치 안내 지도 (1층 출입구 옆 1번 게이트, G1-1 도크 앞)" width="504" ',
    'style="display:block;width:100%;max-width:504px;height:auto;border:1px solid #e3e0de;"></a>',
  ].join('');
}

/** 시화MTV 오시는 길 (주소가 아직 없으면 담당자 안내 문구) */
function mtvGuideHtml_(titled) {
  var title = '<div style="margin-top:26px;font-size:15px;font-weight:700;color:#3d3532;">오시는 길'
    + (titled ? ' · 시화MTV' : '') + '</div>';
  var guide = VISIT_GUIDE_MTV;
  if (!guide.address) {
    return title + rows_([['위치 · 주차', '시화MTV 위치와 주차 안내는 담당자가 별도로 안내드립니다.']]);
  }
  var pairs = [
    ['위치', escapeHtml_(guide.address) + (guide.mapUrl
      ? '<br><a href="' + guide.mapUrl + '" style="color:' + BRAND + ';font-size:13px;font-weight:700;">지도에서 보기 →</a>'
      : '')],
  ];
  if (guide.parking) pairs.push(['주차', escapeHtml_(guide.parking)]);
  if (guide.meeting) pairs.push(['미팅 장소', escapeHtml_(guide.meeting)]);
  return title + rows_(pairs) + (guide.mapImage
    ? '<img src="' + guide.mapImage + '" alt="시화MTV 주차 위치 안내 지도" width="504" '
      + 'style="display:block;width:100%;max-width:504px;height:auto;border:1px solid #e3e0de;margin-top:14px;">'
    : '');
}

function visitGuideHtml_(r) {
  var places = TOURS[r.tour] ? TOURS[r.tour].places : [];
  var megawise = places.indexOf('center') !== -1 || places.indexOf('lab') !== -1 || places.length === 0;
  var mtv = places.indexOf('mtv') !== -1;
  var both = megawise && mtv;
  // 두 센터를 오가는 투어는 오전에 가는 곳의 안내를 먼저 적는다.
  var legs = legsOf_(r);
  var mtvFirst = both && legs && legs[0].tour === 'mtv';
  var guides = [];
  if (megawise) guides.push(megawiseGuideHtml_(r, both));
  if (mtv) guides[mtvFirst ? 'unshift' : 'push'](mtvGuideHtml_(both));
  return [
    guides.join(''),
    '<div style="margin-top:22px;background:#faf9f8;border:1px solid #eeecea;padding:14px 16px;',
    'font-size:13px;color:#534a47;line-height:1.8;">',
    '· 원활한 진행을 위해 투어 시작 <b>', VISIT_GUIDE.arriveBefore, '분 전</b>까지 도착해 주시기 바랍니다.<br>',
    both ? '· 두 센터는 떨어져 있어, 오전 투어가 끝나면 오후 투어 장소로 이동해 주셔야 합니다. (점심 · 이동 시간 포함 일정)<br>' : '',
    '· 문의나 일정 변경 · 취소는 <b>최소 1일 전</b>까지 담당자와 직접 소통해 주시기 바랍니다.',
    '</div>',
  ].join('');
}

/** 승인/거절 결과를 신청 담당자에게 알린다. */
function notifyHost_(r) {
  if (!r.host.email) return;
  var approved = r.status === 'approved';
  var lead = approved
    ? escapeHtml_(r.host.name) + ' 님, 신청하신 투어 방문 일정이 <b style="color:' + BRAND + ';">확정</b>되었습니다.<br>'
      + '아래 오시는 길과 주차 안내를 확인해 주세요.'
    : escapeHtml_(r.host.name) + ' 님, 아쉽지만 신청하신 일정으로는 방문이 어렵습니다.<br>'
      + '다른 날짜로 다시 신청해 주시거나, 일정 조율 · 문의는 담당자와 직접 소통해 주세요.';
  MailApp.sendEmail({
    to: r.host.email,
    name: MAIL_SENDER_NAME,
    replyTo: mailTo_(r.tour),
    subject: mailBrand_(r.tour).tag + ' 방문 예약 ' + (approved ? '확정' : '불가') + ' 안내 · ' + r.date + ' ' + scheduleShort_(r),
    htmlBody: mailShell_(approved ? '방문 일정 확정' : '방문 예약 결과 안내', lead, scheduleBox_(r) + rows_([
      [r.category === 'internal' ? '방문 조직' : '업체명', escapeHtml_(r.company)],
      ['투어 언어', languageText_(r)],
      ['방문 인원', headcountOf_(r) + '명'],
    ]) + (approved ? visitGuideHtml_(r) : ''), mailBrand_(r.tour)),
  });
}

/* ------------------------------------------------- 방문 후 만족도 · 개선 의견 요청 메일 */

/** 후기(방명록) 링크 */
var FEEDBACK_LINK = SITE_URL + 'guestbook/';
/**
 * 이 날짜(포함) 이후에 신청된 예약만 후기 요청 메일을 보낸다. 신청 화면의 개인정보 동의 문구에
 * '방문 후 만족도 · 개선 의견 조사 안내 메일' 용도를 넣은 날로, 그 이전에 신청한 방문자는 동의한 적 없는 용도라 보내지 않는다.
 * 스크립트 속성 FEEDBACK_MAIL_FROM(YYYY-MM-DD)으로 바꿀 수 있다.
 */
var FEEDBACK_MAIL_FROM = '2026-10-22';
var EMAIL_RE_ = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function feedbackMailFrom_() {
  return PropertiesService.getScriptProperties().getProperty('FEEDBACK_MAIL_FROM') || FEEDBACK_MAIL_FROM;
}

/** 방문자 명단에서 이메일이 올바른 사람만, 같은 주소는 한 번만 */
function feedbackTargets_(r) {
  var seen = {};
  var targets = [];
  (r.visitors || []).forEach(function (v) {
    var email = String(v.email || '').trim();
    var key = email.toLowerCase();
    if (!EMAIL_RE_.test(email) || seen[key]) return;
    seen[key] = true;
    targets.push({ name: String(v.name || '').trim(), email: email });
  });
  return targets;
}

/**
 * 이 방문자에게 영문 메일을 보낼지. 외국어 투어이거나, 한국어 투어라도 이름에 한글이 없으면(외국인 이름) 영문 위 · 한국어 아래로 보낸다.
 * 이름이 비어 있으면 투어 언어를 따른다.
 */
var HANGUL_RE_ = /[\u1100-\u11FF\u3131-\u318E\uAC00-\uD7A3]/;
function feedbackEnglish_(r, name) {
  if (r.language === 'foreign') return true;
  var trimmed = String(name || '').trim();
  return trimmed !== '' && !HANGUL_RE_.test(trimmed);
}

function feedbackMailHtml_(r, name) {
  var brand = mailBrand_(r.tour);
  var dateKo = formatDateKo_(r.date);
  var dateParts = String(r.date).split('-');
  var months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var dateEn = months[Number(dateParts[1]) - 1] + ' ' + Number(dateParts[2]) + ', ' + dateParts[0];
  var foreign = feedbackEnglish_(r, name);
  var ko = {
    lead: (name ? escapeHtml_(name) + ' 님, ' : '') + '<b>' + escapeHtml_(dateKo) + '</b> 투어에 방문해 주셔서 감사합니다.<br>'
      + '이번 방문은 어떠셨나요? 만족하신 점과 더 나아졌으면 하는 점을 남겨 주시면 서비스를 개선하는 데 큰 도움이 됩니다.',
    ask: '방명록에서 아래 내용을 남겨 주세요.',
    items: ['투어 전반에 대한 <b>만족도</b> (별점)', '특히 <b>좋았던 점</b>', '<b>개선했으면 하는 점</b>이나 바라는 점'],
    button: '방명록에 후기 남기기',
    link: FEEDBACK_LINK,
    note: '1분이면 충분합니다. 방명록에는 이름과 소속이 일부만 공개되며, 이 메일은 방문 예약 시 입력하신 이메일로 방문 종료 후 한 번만 발송됩니다.',
    noReply: '본 메일은 <b>발신 전용</b>입니다. 회신하셔도 확인할 수 없으니, 문의는 방문을 담당한 센터 담당자에게 직접 연락해 주세요.',
  };
  var en = {
    lead: 'Dear ' + (name ? escapeHtml_(name) : 'Visitor') + ',<br>Thank you for visiting us on <b>' + escapeHtml_(dateEn) + '</b>. '
      + 'How was your tour? Tell us what you were happy with and what we could do better — it helps us improve.',
    ask: 'Please share the following in our guestbook.',
    items: ['Your overall <b>satisfaction</b> (star rating)', 'What you <b>liked most</b>', 'What we could <b>improve</b>'],
    button: 'Leave your feedback',
    // 영문 버튼은 방명록 영문판으로 연다
    link: FEEDBACK_LINK + '?lang=en',
    note: 'It takes about a minute. Only part of your name and company is shown publicly. This email is sent once, after your visit, to the address you gave when booking.',
    noReply: 'This is a <b>send-only</b> mailbox, so replies are not monitored. Please contact your host at the center directly with any questions.',
  };
  // 한 언어 분량: 질문 목록 + 버튼 + 안내
  var section = function (t, filled) {
    return '<div style="font-size:14px;line-height:1.9;color:#3d3532;margin:0 0 6px;">' + t.ask + '</div>'
      + '<ul style="margin:0 0 22px;padding-left:18px;font-size:13px;line-height:1.9;color:#534a47;">'
      + t.items.map(function (item) { return '<li>' + item + '</li>'; }).join('') + '</ul>'
      + '<div style="margin:0 0 18px;">' + button_(t.link, t.button, filled) + '</div>'
      + '<p style="margin:0;font-size:12px;line-height:1.8;color:#aca8a7;">' + t.note + '<br>' + t.noReply + '</p>';
  };
  // 외국어 투어 · 외국인 이름은 영문을 위에, 한국어를 아래에 둔다.
  var first = foreign ? en : ko;
  var second = foreign ? ko : null;
  var body = scheduleBox_(r) + section(first, true);
  if (second) {
    body += '<hr style="border:0;border-top:1px solid #e3e0de;margin:26px 0;">'
      + '<p style="margin:0 0 14px;font-size:14px;line-height:1.75;color:#534a47;">' + second.lead + '</p>'
      + section(second, false);
  }
  return mailShell_(foreign ? 'Thank you for visiting' : '방문해 주셔서 감사합니다', first.lead, body, brand);
}

/**
 * 방문 완료 시 방문자 명단의 이메일로 후기(방명록) 요청 메일을 한 사람씩 따로 보낸다.
 * 보내지 않는 경우: 이미 보냄 · 수기 등록인데 발송을 켜지 않음 · 개인정보 동의 기록 없음 · 동의 문구 변경 이전 신청 · 아직 오지 않은 날짜 · 이메일 없음 · 일일 발송 한도 부족.
 * 한 건이라도 보내면 '후기메일발송' 열에 시각을 남겨 같은 예약에는 다시 보내지 않는다.
 * 반환: { sent, failed, reason? } (reason 이 있으면 보내지 않은 이유)
 */
function sendFeedbackMail_(r) {
  if (r.feedbackMailAt) return { sent: 0, failed: 0, reason: 'already' };
  // 수기 등록은 관리자가 발송을 켠 건만 보낸다 (방문자 동의는 관리자가 받은 것으로 본다). 웹 예약은 개인정보 동의 기록이 있어야 한다.
  if (r.source === 'manual' ? r.feedbackMail !== true : !r.consent) return { sent: 0, failed: 0, reason: 'noConsent' };
  if (r.source !== 'manual' && String(r.createdAt || '') < feedbackMailFrom_()) return { sent: 0, failed: 0, reason: 'before' };
  var today = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
  if (r.date > today) return { sent: 0, failed: 0, reason: 'future' };
  var targets = feedbackTargets_(r);
  if (targets.length === 0) return { sent: 0, failed: 0, reason: 'noRecipients' };
  if (MailApp.getRemainingDailyQuota() < targets.length) return { sent: 0, failed: 0, reason: 'quota' };

  var sent = 0;
  var failed = 0;
  var brand = mailBrand_(r.tour);
  targets.forEach(function (target) {
    try {
      MailApp.sendEmail({
        to: target.email,
        name: MAIL_SENDER_NAME,
        // 발신 전용 메일: 회신 주소를 두지 않고, Google Workspace 계정이면 noreply 발신 주소로 보낸다(개인 Gmail 은 무시됨).
        noReply: true,
        subject: feedbackEnglish_(r, target.name)
          ? brand.tag + ' Thank you for visiting · 방문해 주셔서 감사합니다'
          : brand.tag + ' 방문해 주셔서 감사합니다 · 만족도와 개선 의견을 남겨 주세요',
        htmlBody: feedbackMailHtml_(r, target.name),
      });
      sent++;
    } catch (error) {
      failed++;
    }
  });
  if (sent > 0) {
    withLock_(function () {
      var current = findVisit_(function (item) { return item.id === r.id; });
      if (current) {
        current.feedbackMailAt = new Date().toISOString();
        writeVisit_(current._row, current);
      }
    });
    r.feedbackMailAt = new Date().toISOString();
  }
  return { sent: sent, failed: failed };
}

function resultPage_(title, message, tone) {
  var color = tone === 'error' ? '#aca8a7' : BRAND;
  return HtmlService.createHtmlOutput(
    '<div style="font-family:\'Malgun Gothic\',\'Apple SD Gothic Neo\',Helvetica,Arial,sans-serif;'
    + 'max-width:460px;margin:64px auto;padding:32px;border:1px solid #e3e0de;text-align:center;">'
    + '<div style="font-size:11px;letter-spacing:3px;color:' + color + ';">TDL LAB</div>'
    + '<h1 style="font-size:20px;color:#3d3532;margin:14px 0 10px;">' + escapeHtml_(title) + '</h1>'
    + '<p style="font-size:14px;color:#736662;line-height:1.8;margin:0;">' + message + '</p>'
    + '</div>',
  ).setTitle('TDL Lab');
}


/* -------------------------------------------------------- 시트 관리 메뉴 */

/** 스프레드시트를 열면 상단에 'TDL Lab' 메뉴가 생긴다. */
function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('TDL Lab')
    .addItem('선택한 방명록 숨기기', 'hideSelectedGuestbook')
    .addItem('선택한 방명록 다시 표시', 'showSelectedGuestbook')
    .addToUi();
}

function setSelected_(sheetName, column, value, done) {
  var active = SpreadsheetApp.getActiveSheet();
  if (active.getName() !== sheetName) {
    SpreadsheetApp.getUi().alert('"' + sheetName + '" 시트에서 행을 선택한 뒤 실행해 주세요.');
    return;
  }
  var range = active.getActiveRange();
  var count = 0;
  for (var i = 0; i < range.getNumRows(); i++) {
    var row = range.getRow() + i;
    if (row === 1) continue;
    active.getRange(row, column).setValue(value);
    count++;
  }
  SpreadsheetApp.getUi().alert(count + '건 ' + done);
}

function hideSelectedGuestbook() {
  setSelected_(GUESTBOOK_SHEET, GUESTBOOK_HIDDEN_COL, '숨김', '숨겼습니다. 사이트에서 즉시 사라집니다.');
}
function showSelectedGuestbook() {
  setSelected_(GUESTBOOK_SHEET, GUESTBOOK_HIDDEN_COL, '', '다시 표시합니다.');
}

/* ------------------------------------------------------------ 진단 */

/** 관리자 키로만 호출된다. 어떤 시트에 무엇이 저장되어 있는지 한 번에 확인하기 위한 정보. */
function health_() {
  var book = SpreadsheetApp.getActiveSpreadsheet();
  var target = book.getSheetByName(VISIT_SHEET);
  var info = {
    version: CODE_VERSION,
    apiLevel: API_LEVEL,
    spreadsheet: { name: book.getName(), url: book.getUrl() },
    webAppUrl: webAppUrl_(),
    tabs: book.getSheets().map(function (sheet) {
      return { name: sheet.getName(), rows: sheet.getLastRow(), columns: sheet.getLastColumn() };
    }),
  };
  if (target) {
    var lastColumn = Math.max(1, target.getLastColumn());
    var header = target.getRange(1, 1, 1, lastColumn).getValues()[0];
    var col = columns_([header]);
    var list = readVisits_();
    var last = list[list.length - 1];
    info.visitSheet = {
      headerOk: String(header[0]) === VISIT_HEADERS[0],
      missingColumns: VISIT_HEADERS.filter(function (name) { return col[name] === undefined; }),
      reservations: list.length,
      withToken: list.filter(function (item) { return item._token; }).length,
      last: last ? { row: last._row, id: last.id.slice(0, 8), hasToken: Boolean(last._token), status: last.status, date: last.date } : null,
    };
  }
  return info;
}

/* ------------------------------------------------------------ 엔드포인트 */

function doGet(e) {
  try {
    var action = e && e.parameter ? e.parameter.action : '';

    if (action === 'version') return jsonOutput_({ version: CODE_VERSION, apiLevel: API_LEVEL });

    // 예약 화면: 방명록 없이 일정만 (캐시)
    if (action === 'schedule') {
      var schedule = cachedSchedule_();
      return jsonOutput_({ busy: schedule.busy, closedDays: schedule.closedDays });
    }

    if (action === 'confirm' || action === 'cancel') {
      // 예전 메일의 승인/거절 링크. 링크만으로 상태를 바꾸지 않고(자동 승인 방지) 관리자 페이지로 안내한다.
      var token = String(e.parameter.token || '').trim();
      var id = String(e.parameter.id || '').trim();
      var found = id
        ? findVisit_(function (item) { return item.id === id; })
        : token ? findVisit_(function (item) { return item._token === token; }) : null;
      var target = found ? reviewUrl_(found.id, sitesOf_(found.tour)[0]) : ADMIN_URL;
      return resultPage_('관리자 페이지에서 처리해 주세요',
        '보안을 위해 메일 링크로는 바로 승인 · 거절되지 않습니다.<br>'
        + '아래 버튼으로 관리자 페이지에서 예약을 확인하고 처리해 주세요.<br><br>'
        + button_(target, found ? '이 예약 열기' : '관리자 페이지 열기', true));
    }

    var blocked = cachedSchedule_();
    return jsonOutput_({
      entries: readGuestbook_(),
      busy: blocked.busy,
      closedDays: blocked.closedDays,
    });
  } catch (error) {
    return jsonOutput_({ error: String(error.message || error) });
  }
}

function doPost(e) {
  try {
    var payload = JSON.parse(e.postData.contents);
    if (payload.type === 'reservation') return jsonOutput_(addReservation_(payload));
    if (payload.type === 'guestbook') return jsonOutput_(addGuestbook_(payload));
    if (payload.type === 'admin') return jsonOutput_(admin_(payload));
    throw new Error('알 수 없는 요청입니다.');
  } catch (error) {
    return jsonOutput_({ error: String(error.message || error) });
  }
}
