import { tourChartColor,
  INDUSTRIES,
  JOBS,
  OTHER,
  PURPOSES,
  STATUS_LABEL,
  TOURS,
  TOUR_BY_ID,
  baseOption,
  clientSegment,
  divisionKey,
  divisionLabel,
  formatDateShort,
  headcountOf,
  isConfirmed,
  isCounted,
  languageSummary,
  toursForSite,
  type AdminSite,
  type TourType,
  type VisitRequest,
} from '@/lib/visit'
import type { Sheet, SheetColumn } from '@/lib/xlsx'

/** 기간(월/연) 한 줄의 집계값. 투어 종류별 건수는 투어 id 를 키로 쓴다. */
export interface PeriodRow extends Record<TourType, number> {
  label: string
  total: number
  pending: number
  /** 승인(예정) */
  approved: number
  completed: number
  rejected: number
  cancelled: number
  /** 처리(승인·완료+거절) 대비 승인 비율, 0~1 */
  approvalRate: number | null
  visitors: number
  internal: number
  existing: number
  newClient: number
  partner: number
  unclassified: number
  korean: number
  foreign: number
  interpreter: number
}

export type MetricKey = Exclude<keyof PeriodRow, 'label'>

export interface MetricColumn {
  key: MetricKey
  label: string
  group: string
  percent?: boolean
  /** 열 머리에 붙일 색 막대 (투어 종류 열: 달력 · 차트와 같은 투어 색) */
  color?: string
}

export const METRIC_COLUMNS: MetricColumn[] = [
  { key: 'total', label: '신청(거절·취소 제외)', group: '처리 현황' },
  { key: 'pending', label: '대기', group: '처리 현황' },
  { key: 'approved', label: '승인', group: '처리 현황' },
  { key: 'completed', label: '완료', group: '처리 현황' },
  { key: 'rejected', label: '거절', group: '처리 현황' },
  { key: 'cancelled', label: '취소', group: '처리 현황' },
  { key: 'approvalRate', label: '승인률', group: '처리 현황', percent: true },
  { key: 'visitors', label: '방문 인원(승인·완료)', group: '처리 현황' },
  ...TOURS.map((tour): MetricColumn => ({ key: tour.id, label: tour.short, group: '투어 종류', color: tourChartColor(tour.id) })),
  { key: 'internal', label: '내부 방문', group: '방문 유형' },
  { key: 'existing', label: '고객·기존', group: '방문 유형' },
  { key: 'newClient', label: '고객·신규', group: '방문 유형' },
  { key: 'partner', label: '고객·파트너사', group: '방문 유형' },
  { key: 'unclassified', label: '고객·미분류', group: '방문 유형' },
  { key: 'korean', label: '한국어', group: '투어 언어' },
  { key: 'foreign', label: '외국어', group: '투어 언어' },
  { key: 'interpreter', label: '통역 동반', group: '투어 언어' },
]

/**
 * 기간 한 줄 집계. 거절된 예약은 통계에서 제외한다(처음부터 거절이든, 승인 후 거절로 바꾼 것이든).
 * '거절' 열과 승인률 계산에만 거절 건수를 쓴다.
 */
/** 관리자 페이지별 통계 열: 투어 종류는 그 페이지에서 보는 투어만 */
export function metricColumns(site: AdminSite) {
  const tours = new Set<string>(toursForSite(site).map((tour) => tour.id))
  return METRIC_COLUMNS.filter((column) => column.group !== '투어 종류' || tours.has(column.key))
}

export function summarize(label: string, all: VisitRequest[]): PeriodRow {
  const rejected = all.filter((request) => request.status === 'rejected').length
  const cancelled = all.filter((request) => request.status === 'cancelled').length
  const requests = all.filter((request) => isCounted(request.status))
  const count = (test: (request: VisitRequest) => boolean) => requests.filter(test).length
  const approvedList = requests.filter((request) => isConfirmed(request.status))
  return {
    label,
    total: requests.length,
    pending: count((request) => request.status === 'pending'),
    approved: count((request) => request.status === 'approved'),
    completed: count((request) => request.status === 'completed'),
    rejected,
    cancelled,
    approvalRate: approvedList.length + rejected > 0 ? approvedList.length / (approvedList.length + rejected) : null,
    visitors: approvedList.reduce((sum, request) => sum + headcountOf(request), 0),
    ...(Object.fromEntries(TOURS.map((tour) => [tour.id, count((request) => request.tour === tour.id)])) as Record<
      TourType,
      number
    >),
    internal: count((request) => request.category === 'internal'),
    existing: count((request) => request.category === 'external' && request.clientType === 'existing'),
    newClient: count((request) => request.category === 'external' && request.clientType === 'new'),
    partner: count((request) => request.category === 'external' && request.clientType === 'partner'),
    unclassified: count((request) => request.category === 'external' && !request.clientType),
    korean: count((request) => request.language !== 'foreign'),
    foreign: count((request) => request.language === 'foreign'),
    interpreter: count((request) => request.interpreter),
  }
}

export function monthlyRows(requests: VisitRequest[], year: number) {
  const rows = Array.from({ length: 12 }, (_, index) => {
    const prefix = `${year}-${String(index + 1).padStart(2, '0')}-`
    return summarize(`${index + 1}월`, requests.filter((request) => request.date.startsWith(prefix)))
  })
  return [...rows, summarize('합계', requests.filter((request) => request.date.startsWith(`${year}-`)))]
}

export function yearlyRows(requests: VisitRequest[], years: number[]) {
  const rows = years.map((year) => summarize(`${year}년`, requests.filter((request) => request.date.startsWith(`${year}-`))))
  return [...rows, summarize('합계', requests.filter((request) => years.some((year) => request.date.startsWith(`${year}-`))))]
}

/* ---------------------------------------------------------- 엑셀 */

function periodSheet(name: string, firstHeader: string, rows: PeriodRow[], metrics: MetricColumn[]): Sheet {
  const columns: SheetColumn[] = [
    { header: firstHeader, width: 10 },
    ...metrics.map((column) => ({
      header: `${column.group} · ${column.label}`,
      width: Math.max(12, column.group.length + column.label.length + 6),
      percent: column.percent,
    })),
  ]
  return {
    name,
    columns,
    rows: rows.map((row) => [row.label, ...metrics.map((column) => row[column.key])]),
    totalRow: true,
  }
}

/**
 * 담당(실)별 방문 건수(방문 횟수, 인원수 아님). 신청자가 적은 이름 그대로 센다.
 * 공백 · 대소문자 차이는 같은 담당으로 보고(처음 나온 표기로 표시), 미입력 · '기타' 는 통계에서 뺀다. 건수 큰 순.
 */
export function divisionStats(requests: VisitRequest[]) {
  const map = new Map<string, { label: string; count: number }>()
  for (const request of requests) {
    const label = divisionLabel(request.host.division)
    if (!label) continue
    const key = divisionKey(label)
    const row = map.get(key)
    if (row) row.count += 1
    else map.set(key, { label, count: 1 })
  }
  return [...map.values()].sort((a, b) => b.count - a.count || a.label.localeCompare(b.label, 'ko'))
}

/* ---------------------------------------------------------- 파트너사별 실적 */

const NO_PARTNER_NAME = '(파트너사명 미입력)'

/** 파트너사명 비교용 키: 공백 · (주) · 대소문자 차이는 같은 곳으로 본다 */
const partnerKey = (name: string) => name.toLowerCase().replace(/\s+|\(주\)|㈜|주식회사/g, '')

export interface PartnerRow {
  /** 가장 최근 방문에 적힌 표기 */
  name: string
  /** 소개한 방문 건 */
  requests: VisitRequest[]
  count: number
  /** 방문 인원 합계 (명) */
  visitors: number
  /** 소개한 고객사 수 (같은 업체는 한 곳) */
  companies: number
  /** 가장 최근 방문일 */
  last: string
}

/** 파트너사가 소개한 고객 방문을 파트너사별로 묶는다. 건수가 많은 순. */
export function partnerStats(requests: VisitRequest[]): PartnerRow[] {
  const groups = new Map<string, VisitRequest[]>()
  const sorted = requests
    .filter((request) => request.category === 'external' && request.clientType === 'partner')
    .sort((a, b) => b.date.localeCompare(a.date))
  for (const request of sorted) {
    const key = partnerKey(request.partnerName ?? '') || NO_PARTNER_NAME
    groups.set(key, [...(groups.get(key) ?? []), request])
  }
  return [...groups.values()]
    .map((list) => ({
      name: (list[0].partnerName ?? '').trim() || NO_PARTNER_NAME,
      requests: list,
      count: list.length,
      visitors: list.reduce((sum, request) => sum + headcountOf(request), 0),
      companies: new Set(list.map((request) => partnerKey(request.company))).size,
      last: list[0].date,
    }))
    .sort((a, b) => b.count - a.count || b.visitors - a.visitors || a.name.localeCompare(b.name, 'ko'))
}

/** 이미 기록된 파트너사 이름 (많이 소개한 순). 입력칸 제안과 같은 곳이 다르게 적히지 않게 하는 데 쓴다. */
export const partnerNames = (requests: VisitRequest[]) =>
  partnerStats(requests)
    .map((row) => row.name)
    .filter((name) => name !== NO_PARTNER_NAME)

function partnerSheet(name: string, requests: VisitRequest[]): Sheet {
  const rows = partnerStats(requests)
  return {
    name,
    columns: [
      { header: '순위', width: 6 },
      { header: '파트너사', width: 24 },
      { header: '소개 방문 건수', width: 14 },
      { header: '방문 인원', width: 10 },
      { header: '소개 고객사 수', width: 14 },
      { header: '최근 방문일', width: 14 },
    ],
    rows: rows.map((row, index) => [index + 1, row.name, row.count, row.visitors, row.companies, formatDateShort(row.last)]),
  }
}

function divisionSheet(name: string, requests: VisitRequest[]): Sheet {
  const rows = divisionStats(requests)
  const count = rows.reduce((sum, row) => sum + row.count, 0)
  return {
    name,
    columns: [
      { header: '담당(실)', width: 18 },
      { header: '방문 건수', width: 10 },
      { header: '건수 비율', width: 10, percent: true },
    ],
    rows: [
      ...rows.map((row) => [row.label, row.count, count > 0 ? row.count / count : 0]),
      ['합계', count, count > 0 ? 1 : 0],
    ],
  }
}

function distributionSheet(name: string, requests: VisitRequest[]): Sheet {
  const rows: (string | number)[][] = []
  const push = (group: string, counts: [string, number][], base: number) => {
    for (const [label, value] of counts) rows.push([group, label, value, base > 0 ? value / base : 0])
  }
  const tally = (keys: (request: VisitRequest) => string[], order: string[], list = requests) => {
    const map = new Map(order.map((key) => [key, 0]))
    for (const request of list) for (const key of new Set(keys(request))) map.set(key, (map.get(key) ?? 0) + 1)
    return [...map]
  }
  const external = requests.filter((request) => request.category === 'external')

  push('방문 목적', tally((request) => request.purposes.map(baseOption), [...PURPOSES, OTHER]), requests.length)
  push('방문 유형', tally((request) => [clientSegment(request)], ['고객 · 기존', '고객 · 신규', '고객 · 파트너사', '내부 방문', '고객 · 미분류']), requests.length)
  push('투어 종류', tally((request) => [TOUR_BY_ID[request.tour].label], TOURS.map((tour) => tour.label)), requests.length)
  push(
    '투어 언어',
    tally((request) => [languageSummary(request)], ['한국어']),
    requests.length,
  )
  push('업종(고객 방문)', tally((request) => request.industries.map(baseOption), [...INDUSTRIES, OTHER], external), external.length)
  const visitorCount = requests.reduce((sum, request) => sum + headcountOf(request), 0)
  push(
    '방문자 직무',
    JOBS.map((job) => [
      job,
      requests.reduce((sum, request) => sum + request.visitors.filter((visitor) => visitor.jobs.includes(job)).length, 0),
    ]),
    visitorCount,
  )

  return {
    name,
    columns: [
      { header: '구분', width: 16 },
      { header: '항목', width: 22 },
      { header: '건수', width: 10 },
      { header: '비율', width: 10, percent: true },
    ],
    rows,
  }
}

function listSheet(name: string, requests: VisitRequest[]): Sheet {
  const sorted = [...requests].sort((a, b) => (a.date + a.slot).localeCompare(b.date + b.slot))
  return {
    name,
    columns: [
      { header: '방문일', width: 16 },
      { header: '시간', width: 13 },
      { header: '투어', width: 13 },
      { header: '투어 언어', width: 18 },
      { header: '방문 유형', width: 12 },
      { header: '파트너사', width: 18 },
      { header: '업체/조직', width: 22 },
      { header: '업종', width: 18 },
      { header: '방문 목적', width: 22 },
      { header: '담당자', width: 10 },
      { header: '담당(실)', width: 16 },
      { header: '담당자 조직', width: 22 },
      { header: '방문 인원', width: 10 },
      { header: '주요 인원', width: 22 },
      { header: '가이드', width: 22 },
      { header: '유관부서', width: 22 },
      { header: '상태', width: 9 },
      { header: '후속 진행', width: 26 },
      { header: '관리자 메모', width: 30 },
      { header: '출처', width: 9 },
    ],
    rows: sorted.map((request) => [
      formatDateShort(request.date),
      request.slot ? request.slot : '미정',
      TOUR_BY_ID[request.tour].label,
      languageSummary(request),
      clientSegment(request),
      request.clientType === 'partner' ? (request.partnerName ?? '') : '',
      request.company,
      request.industries.join(', '),
      request.purposes.join(', '),
      request.host.name,
      request.host.division,
      request.host.org,
      headcountOf(request),
      request.keyPersons ?? '',
      (request.guides ?? '').replace(/\n+/g, ', '),
      (request.departments ?? []).join(', '),
      STATUS_LABEL[request.status],
      request.followUp ?? '',
      request.adminMemo,
      request.source === 'manual' ? '수기 등록' : '웹 신청',
    ]),
  }
}

export function buildStatsSheets({
  requests,
  periodRequests,
  scoped,
  year,
  years,
  periodLabel,
  site,
}: {
  /** 전체 예약 (상태 무관) */
  requests: VisitRequest[]
  /** 선택 기간의 예약 (상태 무관) */
  periodRequests: VisitRequest[]
  /** 선택 기간 · 집계 기준(전체/승인)이 적용된 예약 */
  scoped: VisitRequest[]
  year: number
  years: number[]
  periodLabel: string
  site: AdminSite
}): Sheet[] {
  const metrics = metricColumns(site)
  return [
    periodSheet(`${year}년 월별`, '월', monthlyRows(requests, year), metrics),
    periodSheet('연도별', '연도', yearlyRows(requests, years), metrics),
    distributionSheet(`항목별 분포(${periodLabel})`, scoped),
    divisionSheet(`담당(실)별(${periodLabel})`, scoped),
    partnerSheet(`파트너사별(${periodLabel})`, scoped),
    listSheet(`예약 목록(${periodLabel})`, periodRequests),
  ]
}
