import type { CSSProperties } from 'react'
import { Link } from 'react-router-dom'
import { cta } from '../content/copy'
import type { Project, Tone } from '../content/projects'
import { useLang } from '../lib/lang'
import { Reveal } from '../lib/motion'
import { ArrowRight } from './ui'

/** Background, text and marker colours for each project. */
export const toneClass: Record<Tone, string> = {
  orange: 'tone-orange bg-orange text-ink',
  ink: 'tone-ink bg-ink text-cream',
  green: 'tone-green bg-green text-cream',
  cream: 'bg-cream text-ink',
}

export const chipClass: Record<Tone, string> = {
  orange: 'bg-ink text-white',
  ink: 'bg-orange text-ink',
  green: 'bg-cream text-green-deep',
  cream: 'bg-ink text-white',
}

const arrowFg: Record<Tone, string> = {
  orange: '#f76921',
  ink: '#17110d',
  green: '#0f5a3c',
  cream: '#fff3e8',
}

export function ProjectCard({ project: p, i }: { project: Project; i: number }) {
  const { t } = useLang()
  return (
    <Reveal
      as="article"
      delay={(i % 2) * 90}
      style={{ '--i': i } as CSSProperties}
      className={`card ${toneClass[p.tone]} ${p.tone === 'cream' ? 'ring-2 ring-inset ring-ink' : ''}`}
    >
      <Link
        to={`/projects/${p.slug}`}
        className="flex h-full min-h-[inherit] flex-col p-6 md:min-h-[31rem] lg:p-10"
        style={{ '--arrow-fg': arrowFg[p.tone] } as CSSProperties}
      >
        <div className="flex items-center justify-between gap-3">
          <span className="display text-[1.5rem]">{p.no}</span>
          {p.status && (
            <span className={`chip ${chipClass[p.tone]}`}>
              <i /> {t(p.status)}
            </span>
          )}
        </div>

        <h3 className="display mt-5 text-[clamp(3.2rem,15vw,5.5rem)]">{t(p.name)}</h3>
        {p.where && <p className="mt-2 max-w-md text-[1.0625rem] font-semibold leading-snug">{t(p.where)}</p>}

        <dl className="mt-auto pt-7">
          {p.offers.map((o, n) =>
            o.minor ? (
              <div key={n} className="border-t-2 border-current/30 py-3 text-[1rem] font-bold leading-tight">
                <dt className="inline">
                  {t(o.label)}
                  {o.size && <span className="font-semibold"> · {t(o.size)}</span>}
                </dt>
                <dd className="inline"> · {t(o.price)}</dd>
              </div>
            ) : (
              <div key={n} className="border-t-2 border-current/30 py-2.5">
                <dt className="text-[1rem] font-bold leading-tight">
                  {t(o.label)}
                  {o.size && <span className="font-semibold"> · {t(o.size)}</span>}
                </dt>
                <dd className="display mt-1 text-[1.75rem] tabular-nums lg:text-[2.1rem]">{t(o.price)}</dd>
              </div>
            ),
          )}
          {p.note && <p className="max-w-xs text-[1.375rem] font-bold leading-snug">{t(p.note)}</p>}
        </dl>

        <span className="mt-5 inline-flex items-center justify-between gap-3 border-t-2 border-current/30 pt-4 text-[1.0625rem] font-bold">
          {t(cta.details)}
          <span className="arrow-pill">
            <ArrowRight size={20} />
          </span>
        </span>
      </Link>
    </Reveal>
  )
}
