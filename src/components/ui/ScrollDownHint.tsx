import { useEffect, useState } from 'react'
import { ChevronDown } from 'lucide-react'

/**
 * 아래로 내려 보라는 표시 (신청 화면 · 관리자 화면 같은 모양, Power Apps 와도 같음).
 * 화면 아래 가운데 조용한 글자 알약: 흰 바탕, 얇은 테두리, 진회색 글자, 얇은 꺾쇠.
 * 꺾쇠는 처음에 두 번만 살짝 끄덕이고 멈춘다. 조금이라도 내려가면 사라진다.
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
    <button type="button" onClick={go} title={label} className="scroll-down-hint">
      <span>{label}</span>
      <ChevronDown width={16} height={16} strokeWidth={1.5} className="scroll-down-chevron" aria-hidden />
    </button>
  )
}
