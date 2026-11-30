import { lazy, Suspense, useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import { fetchLab, type GuestbookEntry } from '@/lib/labApi'
import { LabContext } from '@/lib/labContext'
import type { GuestbookLang } from '@/guestbook/i18n'

const GuestbookDialog = lazy(() => import('./GuestbookDialog'))

/** 방명록 데이터와 방명록 작성창을 제공한다. (방명록 페이지 /guestbook/ 과 소개 사이트가 함께 쓴다) */
export default function LabProvider({ children, lang = 'ko' }: { children: ReactNode; lang?: GuestbookLang }) {
  const [entries, setEntries] = useState<GuestbookEntry[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [guestbookOpen, setGuestbookOpen] = useState(false)
  const [highlightId, setHighlightId] = useState<string | null>(null)

  useEffect(() => {
    if (!highlightId) return
    const timer = setTimeout(() => setHighlightId(null), 8000)
    return () => clearTimeout(timer)
  }, [highlightId])

  useEffect(() => {
    let cancelled = false
    fetchLab()
      .then((snapshot) => {
        if (!cancelled) setEntries(snapshot.entries)
      })
      .catch((loadError: unknown) => {
        if (!cancelled) setError(loadError instanceof Error ? loadError.message : '방명록을 불러오지 못했습니다.')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  const openGuestbook = useCallback(() => setGuestbookOpen(true), [])
  const closeGuestbook = useCallback(() => setGuestbookOpen(false), [])

  // 서버 오류 문구는 한국어라 영문 화면에서는 일반 안내로 바꾼다.
  const shownError = error && lang === 'en' ? 'Please try again in a moment.' : error
  const value = useMemo(
    () => ({ entries, loading, error: shownError, openGuestbook, highlightId }),
    [entries, loading, shownError, openGuestbook, highlightId],
  )

  return (
    <LabContext.Provider value={value}>
      {children}
      <Suspense fallback={null}>
        {guestbookOpen && (
          <GuestbookDialog
            lang={lang}
            onClose={closeGuestbook}
            onSubmitted={(entry) => {
              setEntries((current) => [entry, ...current])
              setHighlightId(entry.id)
            }}
          />
        )}
      </Suspense>
    </LabContext.Provider>
  )
}
