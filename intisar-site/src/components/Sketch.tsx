import type { CSSProperties } from 'react'
import { useInView } from '../lib/motion'
import { busScene, streetScene } from '../lib/sketch'
import type { Scene } from '../lib/sketch'

/**
 * A line drawing that draws itself, building by building, when it comes into view.
 * Pass `play` to control it by hand (for example when the menu opens).
 */
export function Sketch({
  scene,
  className = '',
  fit = 'xMidYMax meet',
  play,
}: {
  scene: Scene
  className?: string
  fit?: string
  play?: boolean
}) {
  const [ref, inView] = useInView<SVGSVGElement>(0.1)
  const on = play ?? inView
  return (
    <svg
      ref={ref}
      viewBox={`0 0 ${scene.w} ${scene.h}`}
      preserveAspectRatio={fit}
      className={`sketch ${on ? 'is-in' : ''} ${className}`}
      aria-hidden="true"
      focusable="false"
    >
      {scene.groups.map((g, i) => (
        <g key={i} style={{ '--d': `${g.delay}ms` } as CSSProperties}>
          {g.strokes.map((s, n) => (
            <path
              key={n}
              d={s.d}
              strokeWidth={s.w}
              strokeDasharray={`${s.len} ${s.len + 8}`}
              style={{ '--len': s.len } as CSSProperties}
            />
          ))}
          {g.fill && <path d={g.fill} className="sk-fill" />}
        </g>
      ))}
    </svg>
  )
}

const STREET = streetScene()
const BUS = busScene()

/** A street of line-drawn buildings, with a minibus drifting past. Used between sections. */
export function Street({ className = '', play }: { className?: string; play?: boolean }) {
  return (
    <div className={`street ${className}`} aria-hidden="true">
      <Sketch scene={STREET} fit="xMidYMax slice" play={play} />
      <div className="street-bus">
        <Sketch scene={BUS} play={play} />
      </div>
    </div>
  )
}
