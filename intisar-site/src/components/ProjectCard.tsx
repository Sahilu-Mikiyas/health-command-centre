import type { CSSProperties } from 'react'
import { Link } from 'react-router-dom'
import { cta } from '../content/copy'
import type { Project, Tone } from '../content/projects'
import { useLang } from '../lib/lang'
import { Reveal } from '../lib/motion'
import { projectScene } from '../lib/sketch'
import { Sketch } from './Sketch'
import { ArrowRight } from './ui'

/** Soft background for each project. One dark card keeps the rhythm. */
export const toneClass: Record<Tone, string> = {
  peach: 'bg-peach text-ink',
  sage: 'bg-sage text-ink',
  forest: 'tone-dark bg-forest text-cream',
  paper: 'bg-paper text-ink card-outline',
}

const scenes = new Map<string, ReturnType<typeof projectScene>>()
export const sceneFor = (slug: string) => {
  if (!scenes.has(slug)) scenes.set(slug, projectScene(slug))
  return scenes.get(slug)!
}

export function ProjectCard({ project: p, i }: { project: Project; i: number }) {
  const { t } = useLang()
  return (
    <Reveal
      as="article"
      delay={(i % 2) * 90}
      style={{ '--i': i } as CSSProperties}
      className={`card ${toneClass[p.tone]}`}
    >
      <Link to={`/projects/${p.slug}`} className="relative flex h-full min-h-[inherit] flex-col p-6 md:min-h-[32rem] lg:p-9">
        <Sketch
          scene={sceneFor(p.slug)}
          className="pointer-events-none absolute right-5 top-5 h-[6.4rem] w-[8.5rem] lg:right-8 lg:top-8 lg:h-[9rem] lg:w-[12rem]"
        />

        <div className="flex min-h-[5.6rem] flex-col items-start gap-3 pr-[9rem] lg:min-h-[8rem] lg:pr-[13rem]">
          <span className="eyebrow">No. {p.no}</span>
          {p.status && (
            <span className="chip">
              <i /> {t(p.status)}
            </span>
          )}
        </div>

        <h3 className="display mt-4 text-[clamp(2.9rem,13.6vw,4.8rem)]">{t(p.name)}</h3>
        {p.where && <p className="mt-2.5 max-w-md text-[1.0625rem] font-semibold leading-snug">{t(p.where)}</p>}

        <dl className="mt-auto pt-7">
          {p.offers.map((o, n) =>
            o.minor ? (
              <div key={n} className="rule border-t py-3 text-[1rem] font-semibold leading-tight">
                <dt className="inline">
                  {t(o.label)}
                  {o.size && <span> · {t(o.size)}</span>}
                </dt>
                <dd className="inline"> · {t(o.price)}</dd>
              </div>
            ) : (
              <div key={n} className="rule border-t py-2.5">
                <dt className="text-[1rem] font-semibold leading-tight">
                  {t(o.label)}
                  {o.size && <span> · {t(o.size)}</span>}
                </dt>
                <dd className="display mt-1 text-[1.75rem] tabular-nums lg:text-[2.1rem]">{t(o.price)}</dd>
              </div>
            ),
          )}
          {p.note && <p className="max-w-xs text-[1.3rem] font-semibold leading-snug">{t(p.note)}</p>}
        </dl>

        <span className="rule mt-5 inline-flex items-center justify-between gap-3 border-t pt-4 text-[1.0625rem] font-bold">
          {t(cta.details)}
          <span className="arrow-pill">
            <ArrowRight size={20} />
          </span>
        </span>
      </Link>
    </Reveal>
  )
}
