import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import type { ReactNode } from 'react'

export type Lang = 'en' | 'am'
/** A piece of text in both languages. */
export type L = Record<Lang, string>

interface LangValue {
  lang: Lang
  setLang: (l: Lang) => void
  /** Pick the current language out of a two-language text. */
  t: <T>(text: Record<Lang, T>) => T
}

const LangContext = createContext<LangValue | null>(null)

function firstLang(): Lang {
  try {
    const saved = localStorage.getItem('lang')
    if (saved === 'en' || saved === 'am') return saved
  } catch {
    /* private mode: fall through */
  }
  return typeof navigator !== 'undefined' && navigator.language?.toLowerCase().startsWith('am')
    ? 'am'
    : 'en'
}

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(firstLang)

  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  const setLang = useCallback((l: Lang) => {
    setLangState(l)
    try {
      localStorage.setItem('lang', l)
    } catch {
      /* ignore */
    }
  }, [])

  const value = useMemo<LangValue>(
    () => ({ lang, setLang, t: (text) => text[lang] }),
    [lang, setLang],
  )

  return <LangContext.Provider value={value}>{children}</LangContext.Provider>
}

export function useLang() {
  const ctx = useContext(LangContext)
  if (!ctx) throw new Error('useLang must be used inside <LangProvider>')
  return ctx
}
