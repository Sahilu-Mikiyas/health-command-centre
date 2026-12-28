import { Link } from 'react-router-dom'
import { artCredits, callAbout, cta, projectsCopy } from '../content/copy'
import type { Project, Tone } from '../content/projects'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Reveal } from '../lib/motion'
import { projectScene } from '../lib/sketch'
import { PhoneIcon } from './ui'

/** Kept for the detail pages. */
export const toneClass: Record<Tone, string> = {
  peach: 'bg-card text-ink',
  sage: 'bg-card text-ink',
  forest: 'tone-dark bg-night text-cream',
  paper: 'bg-paper text-ink',
}

/**
 * A pencil drawing for each area. Three are made from real photographs of a
 * landmark (credited in ArtCredits below); Bethel's signpost is our own invention.
 */
const ART: Record<string, string> = {
  piassa: '/landmarks/piassa.jpg',
  'sebara-babur': '/landmarks/sebara-babur.jpg',
  bethel: '/landmarks/bethel.jpg',
  merkato: '/landmarks/merkato.jpg',
}

const scenes = new Map<string, ReturnType<typeof projectScene>>()
export const sceneFor = (slug: string) => {
  if (!scenes.has(slug)) scenes.set(slug, projectScene(slug))
  return scenes.get(slug)!
}

/**
 * One project, complete: where it is, what is for sale, the prices, how you pay and
 * how far the building is. Nothing is hidden behind a tap. The drawing and the name
 * open the project's own page.
 */
export function ProjectCard({ project: p, i }: { project: Project; i: number }) {
  const { t, lang } = useLang()
  const to = `/projects/${p.slug}`
  const floors = p.groups[0]?.rows.find((r) => r.k.en === 'Floors')
  return (
    <Reveal as="article" delay={(i % 2) * 90} className={`card full-card bg-card text-ink ${p.soon ? 'card-soon' : ''}`}>
      <Link
        to={to}
        className={`card-art ${ART[p.slug] ? '' : 'card-art-empty'}`}
        aria-label={`${t(p.name)}: ${t(cta.details)}`}
      >
        <span className="card-art-labels">
          <span className="eyebrow">No. {p.no}</span>
          {p.status && (
            <span className="chip">
              <i /> {t(p.status)}
            </span>
          )}
        </span>
        {ART[p.slug] && <img src={ART[p.slug]} alt="" loading="lazy" decoding="async" />}
      </Link>

      <div className="flex-1 p-6 pb-5 lg:p-8">
        <h3 className="display mt-3 text-[clamp(2.2rem,9.8vw,3rem)]">
          <Link to={to}>{t(p.name)}</Link>
        </h3>
        {p.where && <p className="sub mt-2 text-[1rem] leading-[1.45]">{t(p.where)}</p>}

        {p.note ? (
          <p className="display mt-6 text-[1.3rem] !leading-[1.3]">{t(p.note)}</p>
        ) : (
          <dl className="facts mt-6">
            {p.offers.map((o, n) => (
              <div key={n}>
                <dt>
                  {t(o.label)}
                  {o.size && <span> · {t(o.size)}</span>}
                </dt>
                <dd className="display">{t(o.price)}</dd>
              </div>
            ))}
            {floors && (
              <div>
                <dt>{t(floors.k)}</dt>
                <dd>{t(floors.v)}</dd>
              </div>
            )}
            {p.payment && (
              <div>
                <dt>{t(projectsCopy.payment)}</dt>
                <dd>
                  {p.payment.downPct}% {t(projectsCopy.down)}
                  {lang === 'am' ? '፣' : ','}
                  <br />
                  {t(projectsCopy.restShort)}
                </dd>
              </div>
            )}
            {p.timeline && (
              <div>
                <dt>{t(projectsCopy.building)}</dt>
                <dd>{t(p.timeline)}</dd>
              </div>
            )}
          </dl>
        )}
      </div>

      <div className="card-foot">
        <a href={site.phoneHref} className="btn btn-light w-full">
          <PhoneIcon size={18} /> {callAbout[lang](t(p.name))}
        </a>
      </div>
    </Reveal>
  )
}

/**
 * Who took the photographs the drawings are made from. The licences ask for the
 * photographer's name, a link to the licence and a note that the picture was changed.
 */
export function ArtCredits() {
  const { t } = useLang()
  return (
    <details className="credits mt-4 max-w-xl text-[1rem] leading-[1.5] text-muted">
      <summary>{t(artCredits.title)}</summary>
      <p className="mt-3">{t(artCredits.lead)}</p>
      <ul className="mt-2 grid gap-1.5">
        {artCredits.items.map((c) => (
          <li key={c.photo}>
            {t(c.what)}:{' '}
            <a href={c.photo} target="_blank" rel="noopener noreferrer">
              {c.by}
            </a>
            ,{' '}
            <a href={c.licenceUrl} target="_blank" rel="noopener noreferrer">
              {c.licence}
            </a>
          </li>
        ))}
      </ul>
      <p className="mt-3">{t(artCredits.same)}</p>
      <p className="mt-2">{t(artCredits.own)}</p>
    </details>
  )
}
