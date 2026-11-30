import type { GuestbookTour, Resource } from '@/lib/visit'

/**
 * 방명록 화면의 언어. 기본은 한국어이고, 주소에 ?lang=en 이 있으면 영문으로 연다.
 * 영문 후기 요청 메일(Code.gs feedbackMailHtml_)의 버튼이 /guestbook/?lang=en 으로 연결된다.
 */
export type GuestbookLang = 'ko' | 'en'

export function readGuestbookLang(): GuestbookLang {
  if (typeof window === 'undefined') return 'ko'
  return new URLSearchParams(window.location.search).get('lang') === 'en' ? 'en' : 'ko'
}

/** 주소창의 ?lang 을 바꿔 새로 고쳐도 같은 언어로 열리게 한다 (페이지는 다시 불러오지 않음). */
export function writeGuestbookLang(lang: GuestbookLang) {
  const url = new URL(window.location.href)
  if (lang === 'en') url.searchParams.set('lang', 'en')
  else url.searchParams.delete('lang')
  window.history.replaceState(null, '', url)
}

const ko = {
  // 페이지
  pageTitle: 'TDL Lab 방명록',
  homeAria: 'TDL Lab 방명록',
  reserve: '방문 예약',
  intro: '다녀가신 분들이 남긴 소감입니다. 이름, 회사명, 팀명은 가명 처리되어 일부만 보입니다.',
  privacy: '방명록은 가명 처리해 관리합니다. 실명과 실제 회사명은 공개하지 않으며, 담당 관리자만 확인합니다.',
  cta: '방명록 남기기',
  loading: '불러오는 중',
  loadFailed: '방명록을 불러오지 못했습니다',
  reload: '다시 불러오기',
  emptyTitle: '아직 소개할 방문 기록이 없습니다',
  emptyBody: 'TDL Lab을 다녀가셨다면 첫 방문 기록을 남겨 주세요.',
  switchTo: 'English',
  switchAria: 'View in English',
  heroAria: '휴머노이드 로봇이 컨베이어 위 종이에 펜으로 방명록을 쓰는 그림',
  // 컨베이어
  recentAria: '최근 방명록',
  justArrived: '방금 도착',
  // 작성 창
  stageIntroAria: '휴머노이드 로봇이 컨베이어에서 빈 방명록 용지를 집어 올리는 장면',
  stageOutroAria: '작성한 방명록 용지가 컨베이어를 따라 나가는 장면',
  stageIntro: '빈 방명록 용지를 준비하고 있어요',
  stageOutro: '방명록을 보내는 중이에요',
  skip: '건너뛰기',
  formSub: '이름과 회사명은 가명 처리(일부 가림)되어 공개됩니다.',
  close: '닫기',
  tourQ: '어떤 투어에 참여하셨나요?',
  tourAria: '참여한 투어',
  ratingQ: '이번 방문은 어떠셨나요?',
  ratingAria: '별점',
  ratingStep: '0.5점 단위',
  message: '방문 소감',
  messageCount: (n: number, max: number) => `${n} / ${max}자`,
  messagePh: '인상 깊었던 점을 남겨 주세요.',
  name: '이름',
  company: '회사명',
  companyHint: '쓰지 않으면 비워서 등록됩니다',
  team: '팀명',
  role: '직책',
  optionalPh: '선택 입력',
  previewTitle: '공개 표시 · 가명 처리되어 이렇게 보입니다',
  previewEmpty: '이름을 입력하면 표시됩니다',
  consent: '개인정보 수집 · 이용에 동의합니다',
  required: '(필수)',
  more: '자세히',
  consentDetail: [
    '항목: 이름, 회사명(선택), 팀명(선택), 직책(선택), 별점 · 소감 · 참여 투어',
    '목적: 방명록 등록 · 게시(이름과 회사명은 가명 처리해 공개), 방문 서비스 개선',
    '가명 처리: 공개 화면에는 가명(예: 홍**, L**처럼 일부만 표시)만 보이고, 실명 · 실제 회사명은 공개하지 않으며 담당 관리자만 접근해 관리',
    '보관: 등록일로부터 1년 후 파기, 삭제를 원하시면 담당자에게 요청',
    '동의를 거부할 수 있으나, 거부하시면 방명록을 남기실 수 없습니다.',
  ],
  cancel: '취소',
  submit: '등록하기',
  sending: '등록 중…',
  // 검사 · 오류
  errTour: '참여하신 투어를 선택해 주세요.',
  errRating: '별점을 선택해 주세요.',
  errMessage: '방문 소감을 한 줄 남겨 주세요.',
  errName: '이름을 입력해 주세요.',
  errConsent: '개인정보 수집 · 이용에 동의해 주세요.',
  errSubmit: '방명록 등록에 실패했습니다.',
}

export type GuestbookText = typeof ko

const en: GuestbookText = {
  pageTitle: 'TDL Lab Guestbook',
  homeAria: 'TDL Lab Guestbook',
  reserve: 'Book a visit',
  intro: 'Notes left by our visitors. Names, companies and teams are pseudonymized, so only part of each is shown.',
  privacy: 'Guestbook entries are kept pseudonymized. Real names and company names are never published and are seen only by the administrator in charge.',
  cta: 'Leave a note',
  loading: 'Loading',
  loadFailed: 'We could not load the guestbook',
  reload: 'Try again',
  emptyTitle: 'No visit notes to show yet',
  emptyBody: 'If you have visited TDL Lab, be the first to leave a note.',
  switchTo: '한국어',
  switchAria: '한국어로 보기',
  heroAria: 'A humanoid robot writing a guestbook note with a pen on paper on a conveyor',
  recentAria: 'Recent guestbook notes',
  justArrived: 'Just arrived',
  stageIntroAria: 'A humanoid robot picking up a blank guestbook sheet from the conveyor',
  stageOutroAria: 'The finished guestbook sheet moving away along the conveyor',
  stageIntro: 'Getting a blank guestbook sheet ready',
  stageOutro: 'Sending your note',
  skip: 'Skip',
  formSub: 'Your name and company are shown publicly in pseudonymized form (partly hidden).',
  close: 'Close',
  tourQ: 'Which tour did you join?',
  tourAria: 'Tour you joined',
  ratingQ: 'How was your visit?',
  ratingAria: 'Star rating',
  ratingStep: 'In 0.5 steps',
  message: 'Your thoughts',
  messageCount: (n: number, max: number) => `${n} / ${max}`,
  messagePh: 'What stood out to you?',
  name: 'Name',
  company: 'Company',
  companyHint: 'Leave blank to skip',
  team: 'Team',
  role: 'Job title',
  optionalPh: 'Optional',
  previewTitle: 'Public view · this is how it will appear',
  previewEmpty: 'Enter your name to preview',
  consent: 'I agree to the collection and use of my personal information',
  required: '(required)',
  more: 'Details',
  consentDetail: [
    'Items: name, company (optional), team (optional), job title (optional), star rating, comment and tour joined',
    'Purpose: posting your guestbook note (name and company shown pseudonymized) and improving our visit program',
    'Pseudonymization: only a partial form (e.g. D** K**, L**) is shown publicly. Real names and company names are never published and are accessed only by the administrator in charge',
    'Retention: deleted one year after submission. To have it deleted sooner, contact your host',
    'You may refuse, but you will not be able to leave a guestbook note.',
  ],
  cancel: 'Cancel',
  submit: 'Submit',
  sending: 'Submitting…',
  errTour: 'Please choose the tour you joined.',
  errRating: 'Please choose a star rating.',
  errMessage: 'Please leave a short comment.',
  errName: 'Please enter your name.',
  errConsent: 'Please agree to the collection and use of your personal information.',
  errSubmit: 'We could not submit your note. Please try again.',
}

export const GUESTBOOK_TEXT: Record<GuestbookLang, GuestbookText> = { ko, en }

/** 작성 창 투어 카드의 영문 이름 · 한 줄 설명 (한국어는 visit.ts 의 이름을 쓴다) */
export const TOUR_TEXT_EN: Record<GuestbookTour, { title: string; hint: string }> = {
  combined: { title: 'Combined Tour', hint: 'Visited both the center and the Lab' },
  lab: { title: 'TDL Lab Tour', hint: 'Visited TDL Lab only' },
  center: { title: 'Megawise Center Tour', hint: 'Visited the Megawise center only' },
  mtv: { title: 'Sihwa MTV Tour', hint: 'Visited the Sihwa MTV center only' },
  center_mtv: { title: 'Megawise + Sihwa MTV', hint: 'Two centers, morning and afternoon' },
  all3: { title: 'All 3 Sites', hint: 'Megawise + TDL Lab + Sihwa MTV' },
}

export const PLACE_TEXT: Record<GuestbookLang, Record<Resource, string>> = {
  ko: { lab: 'TDL Lab', center: '메가와이즈', mtv: '시화MTV' },
  en: { lab: 'TDL Lab', center: 'Megawise', mtv: 'Sihwa MTV' },
}

/** 입력하는 사람에게 점수의 의미를 알려주는 짧은 말 (한국어는 rating.ts ratingLabel) */
export function ratingLabelEn(value: number) {
  if (value <= 1.5) return 'Disappointing'
  if (value <= 3) return 'It was okay'
  if (value <= 4) return 'Good'
  return 'Excellent'
}
