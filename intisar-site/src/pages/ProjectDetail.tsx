import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { chipClass, toneClass } from '../components/ProjectCard'
import { ArrowLeft, ArrowRight, Container, PhoneIcon, formatNumber } from '../components/ui'
import { callAbout, cta, projectsCopy as c } from '../content/copy'
import { getProject, projects } from '../content/projects'
import type { FloorBand, Project } from '../content/projects'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Headline, Reveal, useInView } from '../lib/motion'
import NotFound from './NotFound'

function SectionTitle({ children }: { children: string }) {
  return <h2 className="display text-[2.5rem] lg:text-[3.25rem]">{children}</h2>
}

/** Draft-only box that marks where a real photo will go. */
function PhotoSlot({ name }: { name: string }) {
  const { t } = useLang()
  if (!site.showPhotoSlots) return null
  return (
    <div className="grid aspect-[4/3] place-items-center rounded-[2rem] border-[3px] border-dashed border-ink bg-cream p-6 text-center lg:aspect-[16/9]">
      <div>
        <p className="display text-[1.75rem] leading-[1.05]">
          {t(c.photoSlot)}: {name}
        </p>
        <p className="mx-auto mt-3 max-w-[16rem] text-[1rem] font-semibold leading-snug">{t(c.photoSlotNote)}</p>
      </div>
    </div>
  )
}

function Building({ p }: { p: Project }) {
  const { t } = useLang()
  const [ref, inView] = useInView<HTMLDivElement>(0.4)
  if (p.progress === undefined || !p.status) return null
  return (
    <Reveal>
      <SectionTitle>{t(c.building)}</SectionTitle>
      <div ref={ref} className="mt-6 rounded-[2rem] bg-ink p-6 text-cream lg:p-9">
        <p className="display text-[2rem] lg:text-[2.6rem]">{t(p.status)}</p>
        <div className={`bar mt-5 text-orange ${inView ? 'is-in' : ''}`} style={{ '--p': p.progress } as React.CSSProperties}>
          <i />
        </div>
        {p.timeline && <p className="mt-5 text-[1.25rem] font-bold leading-snug">{t(p.timeline)}</p>}
      </div>
    </Reveal>
  )
}

function Payment({ p }: { p: Project }) {
  const { t } = useLang()
  if (!p.payment) return null
  const { downPct, basePrice } = p.payment
  const down = Math.round((basePrice * downPct) / 100)
  const rest = basePrice - down
  return (
    <Reveal>
      <SectionTitle>{t(c.payment)}</SectionTitle>

      <div className="mt-6 flex h-16 overflow-hidden rounded-2xl text-[1.25rem] font-extrabold">
        <div className="grid place-items-center bg-orange" style={{ width: `${downPct}%` }}>
          {downPct}%
        </div>
        <div className="grid flex-1 place-items-center bg-ink text-cream">{100 - downPct}%</div>
      </div>
      <div className="mt-3 grid grid-cols-2 gap-4 text-[1.0625rem] font-bold leading-snug">
        <p>
          {downPct}% {t(c.down)}
        </p>
        <p className="text-right">{t(c.rest)}</p>
      </div>

      <div className="mt-7 rounded-[2rem] bg-cream p-6 lg:p-9">
        <p className="text-[1rem] font-bold">
          {t(c.example)} ({formatNumber(basePrice)} {t(c.birr)})
        </p>
        <p className="display mt-4 text-[2.4rem] tabular-nums lg:text-[3rem]">{formatNumber(down)}</p>
        <p className="text-[1.0625rem] font-bold">{t(c.exampleDown)}</p>
        <p className="display mt-5 text-[2.4rem] tabular-nums lg:text-[3rem]">{formatNumber(rest)}</p>
        <p className="text-[1.0625rem] font-bold">{t(c.exampleRest)}</p>
      </div>
    </Reveal>
  )
}

/** Bethel: tap a group of floors to see its price, then work out a total. */
function FloorPrices({ bands }: { bands: FloorBand[] }) {
  const { t, lang } = useLang()
  const [active, setActive] = useState(1)
  const [size, setSize] = useState(100)
  const band = bands[active]
  const range = (b: FloorBand) =>
    lang === 'am' ? `ከ${b.from}ኛ እስከ ${b.to}ኛ ${t(c.floors)}` : `${t(c.floors)} ${b.from} to ${b.to}`

  return (
    <>
      <Reveal>
        <SectionTitle>{t(c.ladderTitle)}</SectionTitle>
        <div className="mt-6 grid gap-2">
          {bands.map((b, i) => (
            <button
              key={b.from}
              type="button"
              onClick={() => setActive(i)}
              aria-pressed={active === i}
              className={`band grid grid-cols-[4.5rem_1fr] items-center gap-4 rounded-2xl p-3 text-left transition-colors duration-300 lg:grid-cols-[7rem_1fr] lg:p-4 ${
                active === i ? 'is-active bg-ink text-cream' : 'bg-cream'
              }`}
            >
              <span className="grid gap-1">
                {Array.from({ length: b.to - b.from + 1 }, (_, n) => (
                  <span key={n} className="floor" />
                ))}
              </span>
              <span>
                <span className="block text-[1rem] font-bold">{range(b)}</span>
                <span className="display mt-1 block text-[2.3rem] tabular-nums lg:text-[3rem]">
                  {formatNumber(b.price)}
                </span>
                <span className="block text-[1rem] font-bold">{t(c.perM2)}</span>
              </span>
            </button>
          ))}
        </div>
      </Reveal>

      <Reveal>
        <SectionTitle>{t(c.calcTitle)}</SectionTitle>
        <div className="mt-6 rounded-[2rem] bg-orange p-6 lg:p-9">
          <label htmlFor="size" className="flex items-end justify-between gap-4 text-[1.0625rem] font-bold">
            {t(c.calcSize)}
            <span className="display text-[2.6rem] tabular-nums">{size}</span>
          </label>
          <input
            id="size"
            type="range"
            className="slider mt-1"
            min={30}
            max={300}
            step={1}
            value={size}
            onChange={(e) => setSize(Number(e.target.value))}
          />
          <p className="mt-2 text-[1.0625rem] font-bold">
            {range(band)} · {formatNumber(band.price)} {t(c.perM2)}
          </p>

          <div className="mt-6 border-t-[3px] border-ink pt-5">
            <p className="text-[1.0625rem] font-bold">{t(c.calcResult)}</p>
            <p className="display mt-1 text-[clamp(2.6rem,12.5vw,4.5rem)] tabular-nums" aria-live="polite">
              {formatNumber(size * band.price)}
            </p>
            <p className="text-[1.0625rem] font-bold">{t(c.birr)}</p>
            <p className="mt-4 text-[1rem] font-semibold leading-snug">{t(c.calcNote)}</p>
          </div>
        </div>
      </Reveal>
    </>
  )
}

export default function ProjectDetail() {
  const { slug } = useParams()
  const { t } = useLang()
  const p = getProject(slug)
  if (!p) return <NotFound />

  const next = projects[(projects.indexOf(p) + 1) % projects.length]
  const name = t(p.name)

  return (
    <>
      <section className={`${toneClass[p.tone]} pb-12 pt-[84px] lg:pb-20 lg:pt-36`}>
        <Container>
          <Link to="/projects" className="inline-flex min-h-11 items-center gap-2 text-[1.0625rem] font-bold">
            <ArrowLeft size={20} /> {t(cta.allProjects)}
          </Link>

          <div className="mt-8 flex items-center justify-between gap-3">
            <span className="display text-[1.75rem]">{p.no}</span>
            {p.status && (
              <span className={`chip ${chipClass[p.tone]}`}>
                <i /> {t(p.status)}
              </span>
            )}
          </div>

          <Headline as="h1" lines={[name]} className="mt-4 text-[clamp(4rem,21vw,11rem)]" delay={100} />

          {p.where && (
            <Reveal delay={250}>
              <p className="eyebrow mt-6">{t(c.where)}</p>
              <p className="mt-1 max-w-xl text-[1.5rem] font-bold leading-[1.15] lg:text-[2rem]">{t(p.where)}</p>
            </Reveal>
          )}
          {p.note && (
            <Reveal delay={250}>
              <p className="mt-6 max-w-md text-[1.6rem] font-bold leading-[1.15]">{t(p.note)}</p>
            </Reveal>
          )}
        </Container>
      </section>

      {!p.soon && (
        <section className="py-12 lg:py-20">
          <Container className="grid gap-14 lg:grid-cols-2 lg:gap-x-16 lg:gap-y-20">
            <Reveal className="lg:col-span-2">
              <PhotoSlot name={name} />
            </Reveal>

            {p.groups.map((g, i) => (
              <Reveal key={i}>
                <SectionTitle>{t(g.title)}</SectionTitle>
                <dl className="mt-5 border-b-2 border-ink">
                  {g.rows.map((r, n) => (
                    <div key={n} className="flex items-baseline justify-between gap-5 border-t-2 border-ink py-4">
                      <dt className="text-[1.0625rem] font-semibold">{t(r.k)}</dt>
                      <dd className="text-right text-[1.375rem] font-extrabold leading-tight tabular-nums">{t(r.v)}</dd>
                    </div>
                  ))}
                </dl>
              </Reveal>
            ))}

            <Payment p={p} />
            <Building p={p} />
            {p.ladder && <FloorPrices bands={p.ladder} />}

            <Reveal className="lg:col-span-2">
              <p className="max-w-xl text-[1.125rem] font-bold leading-snug">{t(c.disclaimer)}</p>
            </Reveal>
          </Container>
        </section>
      )}

      <section className={`${p.soon ? 'pt-12' : ''} pb-16 lg:pb-24`}>
        <Container className="grid gap-5 lg:grid-cols-2 lg:gap-7">
          <Reveal as="div" className="card tone-orange bg-orange p-7 lg:p-10">
            <p className="text-[1.0625rem] font-bold">{t(callAbout)(name)}</p>
            <a href={site.phoneHref} className="display mt-3 block whitespace-nowrap text-[clamp(2.3rem,11vw,5rem)] tabular-nums">
              {site.phoneDisplay}
            </a>
            <a href={site.phoneHref} className="btn btn-ink mt-6">
              <PhoneIcon /> {t(cta.call)}
            </a>
          </Reveal>

          <Reveal delay={90}>
            <Link
              to={`/projects/${next.slug}`}
              className="card flex h-full min-h-[11rem] flex-col justify-between bg-ink p-7 text-cream lg:p-10"
            >
              <span className="text-[1.0625rem] font-bold">{t(cta.next)}</span>
              <span className="flex items-end justify-between gap-4">
                <span className="display text-[clamp(2.8rem,13.5vw,5rem)]">{t(next.name)}</span>
                <span className="arrow-pill mb-1 shrink-0 text-orange" style={{ '--arrow-fg': '#17110d' } as React.CSSProperties}>
                  <ArrowRight size={20} />
                </span>
              </span>
            </Link>
          </Reveal>
        </Container>
      </section>
    </>
  )
}
