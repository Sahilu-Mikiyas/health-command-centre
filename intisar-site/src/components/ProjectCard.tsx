import { Link } from 'react-router-dom'
import { cta } from '../content/copy'
import type { Project, Tone } from '../content/projects'
import { useLang } from '../lib/lang'
import { Reveal } from '../lib/motion'
import { projectScene } from '../lib/sketch'
import { Sketch } from './Sketch'
import { ArrowRight } from './ui'

/** Quiet cards: paper and ink. One dark card keeps the rhythm; "coming soon" is dashed. */
export const toneClass: Record<Tone, string> = {
  peach: 'bg-card text-ink',
  sage: 'bg-card text-ink',
  forest: 'tone-dark bg-night text-cream',
  paper: 'bg-paper text-ink',
}

const scenes = new Map<string, ReturnType<typeof projectScene>>()
export const sceneFor = (slug: string) => {
  if (!scenes.has(slug)) scenes.set(slug, projectScene(slug))
  return scenes.get(slug)!
}

export function ProjectCard({ project: p, i }: { project: Project; i: number }) {
  const { t } = useLang()
  return (
    <Reveal as="article" delay={(i % 2) * 90} className={`card ${toneClass[p.tone]} ${p.soon ? 'card-soon' : ''}`}>
      <Link to={`/projects/${p.slug}`} className="relative flex h-full flex-col p-6 md:min-h-[28rem] lg:p-8">
        <Sketch
          scene={sceneFor(p.slug)}
          className="pointer-events-none absolute right-5 top-5 h-[5.6rem] w-[7.4rem] lg:right-7 lg:top-7 lg:h-[7.5rem] lg:w-[10rem]"
        />

        <div className="flex min-h-[5rem] flex-col items-start gap-2.5 pr-[8rem] lg:min-h-[6.6rem] lg:pr-[11rem]">
          <span className="eyebrow">No. {p.no}</span>
          {p.status && (
            <span className="chip">
              <i /> {t(p.status)}
            </span>
          )}
        </div>

        <h3 className="display mt-3 text-[clamp(2.2rem,9.8vw,3.2rem)]">{t(p.name)}</h3>
        {p.where && <p className="sub mt-2 max-w-md text-[1rem] leading-[1.45]">{t(p.where)}</p>}

        <dl className="mt-auto pt-8">
          {p.offers.map((o, n) =>
            o.minor ? (
              <div key={n} className="rule sub border-t py-3 text-[0.9688rem] leading-snug">
                <dt className="inline">
                  {t(o.label)}
                  {o.size && <span> · {t(o.size)}</span>}
                </dt>
                <dd className="inline"> · {t(o.price)}</dd>
              </div>
            ) : (
              <div key={n} className="rule border-t py-3">
                <dt className="sub text-[0.9688rem] leading-snug">
                  {t(o.label)}
                  {o.size && <span> · {t(o.size)}</span>}
                </dt>
                <dd className="display mt-1 text-[1.6rem] tabular-nums lg:text-[1.8rem]">{t(o.price)}</dd>
              </div>
            ),
          )}
          {p.note && <p className="display max-w-xs text-[1.3rem] !leading-[1.3]">{t(p.note)}</p>}
        </dl>

        <span className="rule mt-5 inline-flex items-center justify-between gap-3 border-t pt-4 text-[1rem] font-semibold">
          {t(cta.details)}
          <span className="arrow-pill">
            <ArrowRight size={18} />
          </span>
        </span>
      </Link>
    </Reveal>
  )
}
