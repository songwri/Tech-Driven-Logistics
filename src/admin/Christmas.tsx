import { useMemo, useState } from 'react'
import { X } from 'lucide-react'

/**
 * 크리스마스 시즌 장식 (웹에만 있는 기능). 관리자 페이지는 이 파일의 부품을, 방명록 · 예약 페이지는 XmasStrip 을 쓴다.
 * - 12월 1일부터 31일까지만 자동으로 나오고 1월 1일에 저절로 꺼진다. 다른 달에 미리 보려면 주소 뒤에 ?xmas=1, 끄려면 ?xmas=0.
 * - 축전 카드는 닫으면 그 해에는 다시 나오지 않는다(브라우저에만 기록).
 */

const DISMISS_KEY = 'tdl-admin-xmas-dismissed'

export function isChristmasSeason(now = new Date()): boolean {
  try {
    const q = new URLSearchParams(window.location.search).get('xmas')
    if (q === '1') return true
    if (q === '0') return false
  } catch {
    /* 주소를 못 읽으면 날짜 기준으로 */
  }
  return now.getMonth() === 11
}

/** 헤더 안에 깔리는 눈 내림. 헤더의 relative · overflow-hidden 안에서 쓴다. */
export function SnowOverlay() {
  const flakes = useMemo(
    () =>
      Array.from({ length: 28 }, (_, i) => ({
        left: `${(i * 37 + (i % 5) * 11) % 100}%`,
        size: 3 + ((i * 7) % 5),
        dur: 7 + ((i * 13) % 9),
        delay: -((i * 17) % 14),
        drift: ((i % 2 === 0 ? 1 : -1) * (8 + ((i * 5) % 18))),
        opacity: 0.45 + ((i * 3) % 5) / 10,
      })),
    [],
  )
  return (
    <div className="xmas-snow" aria-hidden="true">
      {flakes.map((f, i) => (
        <span
          key={i}
          style={{
            left: f.left,
            width: f.size,
            height: f.size,
            opacity: f.opacity,
            animationDuration: `${f.dur}s`,
            animationDelay: `${f.delay}s`,
            ['--drift' as string]: `${f.drift}px`,
          }}
        />
      ))}
    </div>
  )
}

/** 헤더 맨 위에 걸리는 전구 줄. */
export function LightGarland() {
  const bulbs = Array.from({ length: 40 }, (_, i) => i)
  return (
    <div className="xmas-lights" aria-hidden="true">
      {bulbs.map((i) => (
        <i key={i} style={{ animationDelay: `${(i % 4) * 0.35}s` }} data-c={i % 4} />
      ))}
    </div>
  )
}

/** 헤더 아래 축전 카드. */
export function ChristmasGreeting() {
  const year = new Date().getFullYear()
  const [open, setOpen] = useState(() => {
    try {
      return localStorage.getItem(DISMISS_KEY) !== String(year)
    } catch {
      return true
    }
  })
  if (!open) return null

  const close = () => {
    setOpen(false)
    try {
      localStorage.setItem(DISMISS_KEY, String(year))
    } catch {
      /* 저장이 막혀 있어도 이번 화면에서는 닫힌다 */
    }
  }

  return (
    <section className="xmas-card" aria-label="크리스마스 인사">
      <span className="xmas-card-tree" aria-hidden="true">🎄</span>
      <div className="min-w-0">
        <p className="xmas-card-eyebrow">Merry Christmas &amp; Happy New Year</p>
        <p className="xmas-card-title">한 해 동안 방문객을 맞아 주셔서 감사합니다</p>
        <p className="xmas-card-sub">메가와이즈 · TDL Lab 담당자 여러분, 따뜻한 연말 보내세요 ✨</p>
      </div>
      <span className="xmas-card-gift" aria-hidden="true">🎁</span>
      <button type="button" onClick={close} className="xmas-card-close" aria-label="인사 카드 닫기">
        <X width={14} height={14} />
      </button>
    </section>
  )
}

/**
 * 방명록 · 예약 같은 공개 페이지 맨 위에 붙이는 얇은 크리스마스 띠.
 * 12월(또는 ?xmas=1)에만 나오고, 닫기 버튼은 없다.
 */
export function XmasStrip({ lang = 'ko' }: { lang?: 'ko' | 'en' }) {
  if (!isChristmasSeason()) return null
  const text = lang === 'en' ? 'Merry Christmas & Happy New Year' : '메리 크리스마스, 따뜻하고 행복한 연말 보내세요'
  return (
    <div className="xmas-strip" role="note">
      <SnowOverlay />
      <LightGarland />
      <p className="xmas-strip-text">
        <span aria-hidden="true">🎄</span> {text} <span aria-hidden="true">🎁</span>
      </p>
    </div>
  )
}
