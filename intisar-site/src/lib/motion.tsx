import { useEffect, useRef, useState } from 'react'
import type { CSSProperties, ElementType, ReactNode } from 'react'

/** True once the element has scrolled into view (stays true). */
export function useInView<T extends Element>(threshold = 0.15) {
  const ref = useRef<T>(null)
  const [inView, setInView] = useState(false)

  useEffect(() => {
    const el = ref.current
    if (!el) return
    if (!('IntersectionObserver' in window)) {
      setInView(true)
      return
    }
    const io = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setInView(true)
          io.disconnect()
        }
      },
      { threshold, rootMargin: '0px 0px -6% 0px' },
    )
    io.observe(el)
    return () => io.disconnect()
  }, [threshold])

  return [ref, inView] as const
}

const delayStyle = (ms: number) => ({ '--d': `${ms}ms` }) as CSSProperties

/** Fades and lifts its children into place when scrolled into view. */
export function Reveal({
  children,
  delay = 0,
  className = '',
  style,
  as: Tag = 'div',
}: {
  children: ReactNode
  delay?: number
  className?: string
  style?: CSSProperties
  as?: ElementType
}) {
  const [ref, inView] = useInView<HTMLElement>()
  return (
    <Tag ref={ref} className={`reveal ${inView ? 'is-in' : ''} ${className}`} style={{ ...delayStyle(delay), ...style }}>
      {children}
    </Tag>
  )
}

/** Turns "Call me [[first.]]" into text with the marked word wrapped. */
function renderMarked(line: string) {
  return line.split(/(\[\[.+?\]\])/g).map((part, i) =>
    part.startsWith('[[') ? (
      <span key={i} className="mark">
        {part.slice(2, -2)}
      </span>
    ) : (
      part
    ),
  )
}

/**
 * A headline that rises line by line from behind a mask.
 * Lines are set by hand so they break well in both languages.
 */
export function Headline({
  lines,
  as: Tag = 'h2',
  className = '',
  delay = 0,
  step = 90,
}: {
  lines: string[]
  as?: ElementType
  className?: string
  delay?: number
  step?: number
}) {
  const [ref, inView] = useInView<HTMLElement>(0.2)
  return (
    <Tag ref={ref} className={`display headline ${inView ? 'is-in' : ''} ${className}`}>
      {lines.map((line, i) => (
        <span key={i} className="line">
          <span style={delayStyle(delay + i * step)}>{renderMarked(line)}</span>
        </span>
      ))}
    </Tag>
  )
}

/** Counts up to a number the first time it is seen. */
export function CountUp({ to, suffix = '', duration = 1100 }: { to: number; suffix?: string; duration?: number }) {
  const [ref, inView] = useInView<HTMLSpanElement>(0.4)
  const [n, setN] = useState(0)

  useEffect(() => {
    if (!inView) return
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setN(to)
      return
    }
    let raf = 0
    const start = performance.now()
    const tick = (now: number) => {
      const p = Math.min(1, (now - start) / duration)
      setN(Math.round(to * (1 - Math.pow(1 - p, 3))))
      if (p < 1) raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(raf)
  }, [inView, to, duration])

  return (
    <span ref={ref} className="tabular-nums">
      {n}
      {suffix}
    </span>
  )
}

/** A band of words that slides sideways forever. */
export function Marquee({ items, className = '' }: { items: string[]; className?: string }) {
  const track = (hidden: boolean) => (
    <div className="marquee-track" aria-hidden={hidden || undefined}>
      {items.map((item, i) => (
        <span key={i} className="marquee-item">
          {item}
          <i className="marquee-dot" />
        </span>
      ))}
    </div>
  )
  return (
    <div className={`marquee ${className}`}>
      {track(false)}
      {track(true)}
      {track(true)}
    </div>
  )
}
