import { useEffect, useState } from 'react'

/**
 * 아래로 내려 보라는 표시 (신청 화면 · 관리자 예약 화면 같은 모양).
 * 빨간 동그라미 안 아래 세모가 위아래로 움직이고 둘레가 번져 나간다. 조금이라도 내려가면 사라진다.
 * 누르면 targetId 칸(없으면 한 화면 아래)으로 내려간다.
 */
export function ScrollDownHint({ label, targetId, show = true }: { label: string; targetId?: string; show?: boolean }) {
  const [scrolled, setScrolled] = useState(false)
  // 페이지가 한 화면보다 충분히 길 때만 보인다 (탭을 바꿔 길이가 달라져도 다시 확인)
  const [scrollable, setScrollable] = useState(false)
  useEffect(() => {
    const check = () => {
      setScrolled(window.scrollY > 120)
      setScrollable(document.documentElement.scrollHeight - window.innerHeight > 200)
    }
    check()
    window.addEventListener('scroll', check, { passive: true })
    window.addEventListener('resize', check)
    const observer = new ResizeObserver(check)
    observer.observe(document.body)
    return () => {
      window.removeEventListener('scroll', check)
      window.removeEventListener('resize', check)
      observer.disconnect()
    }
  }, [])
  if (!show || scrolled || !scrollable) return null
  const go = () => {
    const el = targetId ? document.getElementById(targetId) : null
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' })
    else window.scrollBy({ top: window.innerHeight * 0.7, behavior: 'smooth' })
  }
  return (
    <button type="button" onClick={go} aria-label={label} title={label} className="scroll-down-hint">
      <svg viewBox="0 0 56 56" width="56" height="56" aria-hidden="true">
        <circle className="scroll-down-ring" cx="28" cy="28" r="18" fill="none" stroke="#A72B2B" strokeWidth="2" />
        <g className="scroll-down-dot">
          <circle cx="28" cy="28" r="18" fill="#A72B2B" />
          <path d="M20 24 L36 24 L28 34 Z" fill="#fff" />
        </g>
      </svg>
    </button>
  )
}
