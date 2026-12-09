import { useMemo, useState, type ReactNode } from 'react'
import { Download } from 'lucide-react'
import { cn } from '@/lib/utils'
import { downloadWorkbook } from '@/lib/xlsx'
import { PLACE_COLOR, tourChartColor, tourLanguageName, FOREIGN_LANGUAGES,
  INDUSTRIES,
  JOBS,
  OTHER,
  PURPOSES,
  SITES,
  TOUR_BY_ID,
  baseOption,
  clientSegment,
  headcountOf,
  isConfirmed,
  isCounted,
  divisionKey,
  divisionLabel,
  parseDateKey,
  toDateKey,
  toursForSite,
  type AdminSite,
  type Resource,
  type VisitRequest,
} from '@/lib/visit'
import { BarList, ColumnChart, DonutChart, type Datum } from './charts'
import { LanguageFlag } from './flags'
import { StatsGrid } from './StatsGrid'
import { VisitListModal } from './VisitListModal'
import { buildStatsSheets, divisionStats, metricColumns, monthlyRows, partnerStats, yearlyRows } from './statsData'
import { PartnerPerformance } from './PartnerPerformance'

/** 통합 관제의 센터별 방문: 복합 투어는 들르는 센터마다 한 번씩 센다. */
const PLACES: { id: Resource; label: string; color: string }[] = [
  { id: 'center', label: '메가와이즈 센터', color: PLACE_COLOR.center },
  { id: 'lab', label: 'TDL Lab', color: PLACE_COLOR.lab },
  { id: 'mtv', label: SITES.mtv.label, color: PLACE_COLOR.mtv },
]

/** 방문 유형 색: 차트와 같은 슬레이트 계열 + 신규 고객만 브랜드 색으로 강조 */
const SEGMENTS = [
  { label: '고객 · 기존', color: '#30405f' },
  { label: '고객 · 신규', color: '#a72b2b' },
  { label: '고객 · 파트너사', color: '#3f8f8a' },
  { label: '내부 방문', color: '#8e99ae' },
  { label: '고객 · 미분류', color: '#d5d9e0' },
]

type Period = 'year' | 'month' | 'range' | 'all'

/** 'YYYY-MM-DD' 키에 일수를 더한다 */
function shiftDateKey(key: string, days: number) {
  const date = parseDateKey(key)
  date.setDate(date.getDate() + days)
  return toDateKey(date)
}

/** 2026-03-05 → 2026.03.05 */
const dotted = (key: string) => key.replaceAll('-', '.')
type Basis = 'all' | 'approved'

function countBy(requests: VisitRequest[], keys: (request: VisitRequest) => string[], order: string[]) {
  const counts = new Map(order.map((key) => [key, 0]))
  for (const request of requests) {
    for (const key of new Set(keys(request))) counts.set(key, (counts.get(key) ?? 0) + 1)
  }
  return [...counts].map(([label, value]) => ({ label, value }))
}

/** 항목별 막대그래프는 큰 순서대로. 건수가 같으면 원래 순서를 유지한다. */
const byValue = (data: Datum[]) => [...data].sort((a, b) => b.value - a.value)

function Card({ title, subtitle, children, className }: { title: string; subtitle?: string; children: ReactNode; className?: string }) {
  return (
    <section className={cn('border border-warm-300/50 bg-white p-5', className)}>
      <header className="mb-4 flex items-baseline justify-between gap-2">
        <h3 className="text-[15px] font-bold text-warm-800">{title}</h3>
        {subtitle && <span className="text-[12px] text-warm-600">{subtitle}</span>}
      </header>
      {children}
    </section>
  )
}

function Segmented<T extends string>({
  value,
  options,
  onChange,
  label,
}: {
  value: T
  options: { value: T; label: string }[]
  onChange: (value: T) => void
  label: string
}) {
  return (
    <div className="inline-flex border border-warm-300/60" role="radiogroup" aria-label={label}>
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          role="radio"
          aria-checked={value === option.value}
          onClick={() => onChange(option.value)}
          className={cn(
            'px-3 py-1.5 text-[13px] font-semibold transition',
            value === option.value ? 'bg-warm-800 text-white' : 'text-warm-600 hover:text-warm-800',
          )}
        >
          {option.label}
        </button>
      ))}
    </div>
  )
}

export function StatsView({ requests, site }: { requests: VisitRequest[]; site: AdminSite }) {
  const [now] = useState(() => new Date())
  const years = useMemo(() => {
    const set = new Set(requests.map((request) => Number(request.date.slice(0, 4))))
    set.add(now.getFullYear())
    return [...set].sort((a, b) => a - b)
  }, [requests, now])

  const [year, setYear] = useState(now.getFullYear())
  const [period, setPeriod] = useState<Period>('year')
  const [month, setMonth] = useState(now.getMonth() + 1)
  // 기간 지정: 기본값은 이번 달 1일 ~ 오늘
  const [rangeStart, setRangeStart] = useState(() => toDateKey(new Date(now.getFullYear(), now.getMonth(), 1)))
  const [rangeEnd, setRangeEnd] = useState(() => toDateKey(now))
  const [basis, setBasis] = useState<Basis>('all')
  const [detail, setDetail] = useState<{ title: string; requests: VisitRequest[] } | null>(null)
  const [gridView, setGridView] = useState<'month' | 'year'>('month')

  // 거절된 예약은 모든 통계에서 제외한다. (승인률 계산에만 거절 건수를 쓴다)
  const basisRequests = useMemo(
    () =>
      requests.filter((request) =>
        basis === 'approved' ? isConfirmed(request.status) : isCounted(request.status),
      ),
    [requests, basis],
  )

  // 선택 기간 [start, end] (방문일 기준, 양끝 포함). 'all' 은 전체 기간.
  const mm = String(month).padStart(2, '0')
  const [start, end] =
    period === 'year'
      ? [`${year}-01-01`, `${year}-12-31`]
      : period === 'month'
        ? [`${year}-${mm}-01`, toDateKey(new Date(year, month, 0))]
        : period === 'range'
          ? [rangeStart <= rangeEnd ? rangeStart : rangeEnd, rangeStart <= rangeEnd ? rangeEnd : rangeStart]
          : ['0000-00-00', '9999-99-99']
  const inPeriod = (request: VisitRequest) => request.date >= start && request.date <= end
  const scoped = useMemo(
    () => basisRequests.filter((request) => request.date >= start && request.date <= end),
    [basisRequests, start, end],
  )
  const periodLabel =
    period === 'year'
      ? `${year}년`
      : period === 'month'
        ? `${year}년 ${month}월`
        : period === 'range'
          ? start === end
            ? dotted(start)
            : `${dotted(start)}~${dotted(end)}`
          : '전체 기간'

  // 비교 기간: 전년 / 전월 / 기간 지정은 바로 앞의 같은 일수 / 전체 기간은 비교 없음
  const previousRange: [string, string] | null =
    period === 'year'
      ? [`${year - 1}-01-01`, `${year - 1}-12-31`]
      : period === 'month'
        ? [toDateKey(new Date(year, month - 2, 1)), toDateKey(new Date(year, month - 1, 0))]
        : period === 'range'
          ? [
              shiftDateKey(start, -(Math.round((parseDateKey(end).getTime() - parseDateKey(start).getTime()) / 86_400_000) + 1)),
              shiftDateKey(start, -1),
            ]
          : null
  const previous = previousRange
    ? basisRequests.filter((request) => request.date >= previousRange[0] && request.date <= previousRange[1])
    : []
  const compareLabel = period === 'year' ? '전년' : period === 'month' ? '전월' : '직전 동기간'

  const allInPeriod = requests.filter(inPeriod)
  const approved = allInPeriod.filter((request) => isConfirmed(request.status)).length
  const decided = allInPeriod.filter((request) => isConfirmed(request.status) || request.status === 'rejected').length
  const visitors = scoped.reduce((sum, request) => sum + headcountOf(request), 0)
  const previousVisitors = previous.reduce((sum, request) => sum + headcountOf(request), 0)

  const purposes = countBy(scoped, (request) => request.purposes.map(baseOption), [...PURPOSES, OTHER]).map((datum) => ({
    ...datum,
    requests: scoped.filter((request) => request.purposes.some((item) => baseOption(item) === datum.label)),
  }))
  const segments = SEGMENTS.map((segment) => {
    const list = scoped.filter((request) => clientSegment(request) === segment.label)
    return { ...segment, value: list.length, requests: list }
  })
  const withList = (label: string, list: VisitRequest[], extra: Partial<Datum> = {}): Datum => ({
    label,
    value: list.length,
    requests: list,
    ...extra,
  })
  const places: Datum[] = PLACES.map((place) =>
    withList(place.label, scoped.filter((request) => TOUR_BY_ID[request.tour].places.includes(place.id)), { color: place.color }),
  )
  const tours: Datum[] = toursForSite(site).map((tour) =>
    withList(tour.label, scoped.filter((request) => request.tour === tour.id), { color: tourChartColor(tour.id) }),
  )
  const external = scoped.filter((request) => request.category === 'external')
  // 10개 분류를 모두 보여 준다 (0건 포함). 큰 순서 정렬은 그리는 곳(byValue)에서 한다.
  const industries = countBy(external, (request) => request.industries.map(baseOption), [...INDUSTRIES, OTHER])
    .map((datum) => ({
      ...datum,
      requests: external.filter((request) => request.industries.some((item) => baseOption(item) === datum.label)),
    }))
  const languages: Datum[] = [
    withList('한국어', scoped.filter((request) => request.language !== 'foreign' && !request.interpreter)),
    withList('한국어 · 통역 동반', scoped.filter((request) => request.language !== 'foreign' && request.interpreter)),
    ...FOREIGN_LANGUAGES.map((name) =>
      withList(name, scoped.filter((request) => request.language === 'foreign' && tourLanguageName(request) === name)),
    ),
    ...(() => {
      const others = scoped.filter(
        (request) => request.language === 'foreign' && !(FOREIGN_LANGUAGES as readonly string[]).includes(tourLanguageName(request)),
      )
      return others.length > 0 ? [withList('기타 외국어', others)] : []
    })(),
  ]
  // 직무는 방문자 수 기준이라 값(명)은 그대로 두고, 눌렀을 때는 해당 직무 방문자가 있는 방문 건을 보여준다.
  const jobs: Datum[] = JOBS.map((job) => ({
    label: job,
    value: scoped.reduce((sum, request) => sum + request.visitors.filter((visitor) => visitor.jobs.includes(job)).length, 0),
    requests: scoped.filter((request) => request.visitors.some((visitor) => visitor.jobs.includes(job))),
  }))

  const partners = partnerStats(scoped)
  const divisions = divisionStats(scoped)
  const divisionCounts: Datum[] = divisions.map((row) =>
    withList(row.label, scoped.filter((request) => divisionKey(divisionLabel(request.host.division)) === divisionKey(row.label))),
  )

  // 월별 추이는 기간 지정이면 끝나는 날의 연도를 보여 주고, 선택 기간과 겹치지 않는 달·연도는 흐리게 표시한다.
  const chartYear = period === 'range' ? Number(end.slice(0, 4)) : year
  const monthly: Datum[] = Array.from({ length: 12 }, (_, index) => {
    const key = `${chartYear}-${String(index + 1).padStart(2, '0')}-`
    const list = basisRequests.filter((request) => request.date.startsWith(key))
    return {
      label: `${index + 1}월`,
      value: list.length,
      requests: list,
      dim: `${key}31` < start || `${key}01` > end,
    }
  })
  const yearly: Datum[] = years.map((item) => {
    const list = basisRequests.filter((request) => request.date.startsWith(`${item}-`))
    return { label: `${item}년`, value: list.length, requests: list, dim: `${item}-12-31` < start || `${item}-01-01` > end }
  })

  const gridRows = gridView === 'month' ? monthlyRows(requests, chartYear) : yearlyRows(requests, years)

  const exportExcel = () => {
    const fileLabel =
      period === 'year' ? `${year}` : period === 'month' ? `${year}-${mm}` : period === 'range' ? `${start}_${end}` : 'all'
    downloadWorkbook(
      `TDL_visit_stats_${fileLabel}.xlsx`,
      buildStatsSheets({
        requests,
        periodRequests: allInPeriod.filter((request) => isCounted(request.status)),
        scoped,
        year: chartYear,
        years,
        periodLabel,
        site,
      }),
    )
  }

  /** 막대를 누르면 그 막대에 포함된 방문 건 요약을 팝업으로 보여준다. */
  const select = (group: string) => (datum: Datum) => {
    if (datum.requests) setDetail({ title: `${group} · ${datum.label}`, requests: datum.requests })
  }

  const kpis = [
    {
      label: basis === 'approved' ? '승인·완료 건수' : '신청 건수',
      value: scoped.length,
      unit: '건',
      delta: previousRange ? scoped.length - previous.length : undefined,
    },
    {
      // 집계 기준이 '전체'면 승인 대기까지 포함한 신청 인원이라 아래 통계표의 '방문 인원(승인·완료)'과 다르다.
      label: basis === 'approved' ? '방문 인원' : '신청 인원 (대기 포함)',
      value: visitors,
      unit: '명',
      delta: previousRange ? visitors - previousVisitors : undefined,
    },
    {
      label: '승인률',
      value: decided > 0 ? Math.round((approved / decided) * 100) : 0,
      unit: '%',
      note: `처리 ${decided}건 중 승인 ${approved}건`,
    },
    {
      label: '건당 평균 인원',
      value: scoped.length > 0 ? Math.round((visitors / scoped.length) * 10) / 10 : 0,
      unit: '명',
    },
  ]

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-3 border border-warm-300/50 bg-white px-4 py-3">
        <Segmented
          label="조회 단위"
          value={period}
          onChange={setPeriod}
          options={[
            { value: 'year', label: '연간' },
            { value: 'month', label: '월별' },
            { value: 'range', label: '기간 지정' },
            { value: 'all', label: '전체 기간' },
          ]}
        />
        {(period === 'year' || period === 'month') && (
          <select
            value={year}
            onChange={(e) => setYear(Number(e.target.value))}
            aria-label="연도"
            className="border border-warm-300/60 bg-white px-2 py-1.5 text-[13px] font-semibold text-warm-800"
          >
            {years.map((item) => (
              <option key={item} value={item}>
                {item}년
              </option>
            ))}
          </select>
        )}
        {period === 'month' && (
          <select
            value={month}
            onChange={(e) => setMonth(Number(e.target.value))}
            aria-label="월"
            className="border border-warm-300/60 bg-white px-2 py-1.5 text-[13px] font-semibold text-warm-800"
          >
            {Array.from({ length: 12 }, (_, index) => (
              <option key={index} value={index + 1}>
                {index + 1}월
              </option>
            ))}
          </select>
        )}
        {period === 'range' && (
          <div className="inline-flex items-center gap-1.5">
            <input
              type="date"
              value={rangeStart}
              max={rangeEnd}
              onChange={(e) => e.target.value && setRangeStart(e.target.value)}
              aria-label="시작일"
              className="border border-warm-300/60 bg-white px-2 py-1 text-[13px] font-semibold text-warm-800"
            />
            <span className="text-[13px] text-warm-600">~</span>
            <input
              type="date"
              value={rangeEnd}
              min={rangeStart}
              onChange={(e) => e.target.value && setRangeEnd(e.target.value)}
              aria-label="종료일"
              className="border border-warm-300/60 bg-white px-2 py-1 text-[13px] font-semibold text-warm-800"
            />
          </div>
        )}
        <span className="hidden h-5 w-px bg-warm-300/50 sm:block" />
        <Segmented
          label="집계 기준"
          value={basis}
          onChange={setBasis}
          options={[
            { value: 'all', label: '전체 (거절·취소 제외)' },
            { value: 'approved', label: '승인·완료만' },
          ]}
        />
        <span className="ml-auto text-[12px] text-warm-600">방문일 기준 · {periodLabel}</span>
        <button
          type="button"
          onClick={exportExcel}
          className="inline-flex items-center gap-1.5 border border-warm-800 bg-warm-800 px-3 py-1.5 text-[13px] font-semibold text-white transition hover:brightness-110"
        >
          <Download width={14} height={14} /> 엑셀 다운로드
        </button>
      </div>

      <div className="grid grid-cols-2 border border-warm-300/50 bg-white lg:grid-cols-4">
        {kpis.map((kpi, index) => (
          <div
            key={kpi.label}
            className={cn(
              'px-5 py-4',
              index % 2 === 1 && 'border-l border-warm-300/40',
              index >= 2 && 'border-t border-warm-300/40 lg:border-t-0',
              index === 2 && 'lg:border-l',
            )}
          >
            <p className="text-[13px] font-semibold text-warm-600">{kpi.label}</p>
            <p className="mt-1 text-[2rem] font-semibold leading-none tracking-tight tabular-nums text-warm-800">
              {kpi.value}
              <span className="ml-1 text-base font-medium text-warm-600">{kpi.unit}</span>
            </p>
            <p className="mt-2 text-[12px] tabular-nums text-warm-600">
              {'delta' in kpi && kpi.delta !== undefined ? (
                <>
                  {compareLabel} 대비{' '}
                  <b className={kpi.delta > 0 ? 'text-[#2b8a3e]' : kpi.delta < 0 ? 'text-brand' : 'text-warm-600'}>
                    {kpi.delta > 0 ? '▲' : kpi.delta < 0 ? '▼' : '–'} {Math.abs(kpi.delta)}
                  </b>
                </>
              ) : (
                (kpi.note ?? ' ')
              )}
            </p>
          </div>
        ))}
      </div>

      {/* 핵심: 추이를 가장 크게, 세부 분석은 아래로 작게 */}
      <div className="grid gap-5 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        <Card title="월별 추이" subtitle={`${chartYear}년 · 월별 ${basis === 'approved' ? '승인' : '신청'} 건수`}>
          <ColumnChart data={monthly} height={220} onSelect={select(`${chartYear}년 월별`)} />
        </Card>
        <Card title="연도별 추이" subtitle="연도별 합계">
          <ColumnChart data={yearly} height={220} onSelect={select('연도별')} />
        </Card>
      </div>

      {site === 'hq' && (
        <Card title="센터별 방문 건수" subtitle={`${periodLabel} · 복합 투어는 들르는 센터마다 1건씩`}>
          <ColumnChart data={byValue(places)} height={150} unit="건" onSelect={select('센터별')} />
        </Card>
      )}

      <Card title="담당(실)별 방문 건수" subtitle={`${periodLabel} · 방문 횟수 기준 · 적은 이름 그대로 · 기타 · 미입력 제외`}>
        <ColumnChart data={byValue(divisionCounts)} height={170} unit="건" onSelect={select('담당(실)')} />
      </Card>

      <div className="grid gap-5 lg:grid-cols-3">
        <Card title="방문 유형" subtitle={periodLabel}>
          <div className="flex min-h-[188px] items-center justify-center">
            <DonutChart data={segments} onSelect={select('방문 유형')} />
          </div>
        </Card>
        <Card title="방문 목적" subtitle="복수 선택 포함">
          <ColumnChart data={byValue(purposes)} total={scoped.length} height={150} onSelect={select('방문 목적')} />
        </Card>
        <Card title="투어 종류" subtitle={periodLabel}>
          <BarList data={byValue(tours)} onSelect={select('투어 종류')} />
        </Card>
      </div>

      <Card title="파트너사별 실적" subtitle={`${periodLabel} · 파트너사가 소개해 함께 온 고객 방문 · 많은 순`}>
        <PartnerPerformance
          rows={partners}
          onSelect={(row) => setDetail({ title: `파트너사 · ${row.name}`, requests: row.requests })}
        />
      </Card>

      <div className="grid gap-5 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        <Card title="업종 (고객 방문)" subtitle={`${periodLabel} · 많은 순`}>
          <ColumnChart data={byValue(industries)} height={150} total={external.length} onSelect={select('업종')} />
        </Card>
        <Card title="투어 언어" subtitle="진행 언어 · 한국어 투어의 통역 동반">
          <BarList
            data={byValue(languages).map((datum) => ({ ...datum, icon: <LanguageFlag label={datum.label} /> }))}
            onSelect={select('투어 언어')}
          />
        </Card>
      </div>

      <Card title="방문자 직무" subtitle={`${periodLabel} · 방문자 수 기준`}>
        <ColumnChart data={byValue(jobs)} height={130} unit="명" onSelect={select('방문자 직무')} />
      </Card>

      <section className="border border-warm-300/50 bg-white p-5">
        <header className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-[15px] font-bold text-warm-800">기간별 통계표</h3>
            <p className="mt-0.5 text-[12px] text-warm-600">
              거절 · 취소 건은 통계에서 제외(해당 열만 참고 표시) · 엑셀에는 월별/연도별/항목별/예약 목록 시트가 함께 저장됩니다
            </p>
          </div>
          <Segmented
            label="표 단위"
            value={gridView}
            onChange={setGridView}
            options={[
              { value: 'month', label: `${chartYear}년 월별` },
              { value: 'year', label: '연도별' },
            ]}
          />
        </header>
        <StatsGrid rows={gridRows} firstHeader={gridView === 'month' ? '월' : '연도'} columns={metricColumns(site)} />
      </section>
      {detail && <VisitListModal title={detail.title} periodLabel={periodLabel} requests={detail.requests} onClose={() => setDetail(null)} />}
    </div>
  )
}
