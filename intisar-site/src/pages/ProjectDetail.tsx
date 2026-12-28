import { useState } from 'react'
import type { CSSProperties } from 'react'
import { Link, useParams } from 'react-router-dom'
import { sceneFor, toneClass } from '../components/ProjectCard'
import { Sketch } from '../components/Sketch'
import { ArrowLeft, ArrowRight, Container, PhoneIcon, formatNumber } from '../components/ui'
import { callAbout, cta, projectsCopy as c } from '../content/copy'
import { getProject, projects } from '../content/projects'
import type { FloorBand, Project } from '../content/projects'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Headline, Reveal, useInView } from '../lib/motion'
import NotFound from './NotFound'

function SectionTitle({ children }: { children: string }) {
  return <h2 className="display text-[2.4rem] lg:text-[3rem]">{children}</h2>
}

/** Draft-only box that marks where a real photo will go. */
function PhotoSlot({ name }: { name: string }) {
  const { t } = useLang()
  if (!site.showPhotoSlots) return null
  return (
    <div className="grid aspect-[4/3] place-items-center rounded-[1.5rem] border-[1.5px] border-dashed border-ink bg-sand p-6 text-center lg:aspect-[16/9]">
      <div>
        <p className="display text-[1.6rem] !leading-[1.1]">
          {t(c.photoSlot)}: {name}
        </p>
        <p className="mx-auto mt-3 max-w-[16rem] text-[1rem] font-semibold leading-snug">{t(c.photoSlotNote)}</p>
      </div>
    </div>
  )
}

/** "Half built", shown as ten floors with the lower ones filled in. */
function Building({ p }: { p: Project }) {
  const { t } = useLang()
  const [ref, inView] = useInView<HTMLDivElement>(0.4)
  if (p.progress === undefined || !p.status) return null
  const floors = 10
  const done = Math.round(p.progress * floors)
  return (
    <Reveal>
      <SectionTitle>{t(c.building)}</SectionTitle>
      <div className="tone-dark mt-6 grid grid-cols-[5rem_1fr] items-center gap-6 rounded-[1.5rem] bg-forest p-6 text-cream lg:p-9">
        <div ref={ref} className={`rise ${inView ? 'is-in' : ''}`} aria-hidden="true">
          {Array.from({ length: floors }, (_, i) => {
            const fromGround = floors - 1 - i
            return <i key={i} className={fromGround < done ? 'on' : ''} style={{ '--n': fromGround } as CSSProperties} />
          })}
        </div>
        <div>
          <p className="display text-[2rem] !leading-[1.05] lg:text-[2.5rem]">{t(p.status)}</p>
          {p.timeline && <p className="mt-3 text-[1.1875rem] font-semibold leading-snug">{t(p.timeline)}</p>}
        </div>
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

      <div className="mt-6 flex h-14 overflow-hidden rounded-full text-[1.125rem] font-bold">
        <div className="grid place-items-center bg-apricot" style={{ width: `${downPct}%` }}>
          {downPct}%
        </div>
        <div className="grid flex-1 place-items-center bg-forest text-cream">{100 - downPct}%</div>
      </div>
      <div className="mt-3 grid grid-cols-2 gap-4 text-[1.0625rem] font-semibold leading-snug">
        <p>
          {downPct}% {t(c.down)}
        </p>
        <p className="text-right">{t(c.rest)}</p>
      </div>

      <div className="mt-7 rounded-[1.5rem] bg-sand p-6 lg:p-9">
        <p className="text-[1rem] font-semibold">
          {t(c.example)} ({formatNumber(basePrice)} {t(c.birr)})
        </p>
        <p className="display mt-4 text-[2.5rem] tabular-nums lg:text-[3rem]">{formatNumber(down)}</p>
        <p className="mt-1 text-[1.0625rem] font-semibold">{t(c.exampleDown)}</p>
        <p className="display mt-5 text-[2.5rem] tabular-nums lg:text-[3rem]">{formatNumber(rest)}</p>
        <p className="mt-1 text-[1.0625rem] font-semibold">{t(c.exampleRest)}</p>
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
              className={`band grid grid-cols-[4.5rem_1fr] items-center gap-5 rounded-[1.25rem] p-4 text-left transition-colors duration-300 lg:grid-cols-[7rem_1fr] ${
                active === i ? 'is-active tone-dark bg-forest text-cream' : 'bg-sand'
              }`}
            >
              <span className="grid gap-1">
                {Array.from({ length: b.to - b.from + 1 }, (_, n) => (
                  <span key={n} className="floor" />
                ))}
              </span>
              <span>
                <span className="block text-[1rem] font-semibold">{range(b)}</span>
                <span className="display mt-1 block text-[2.3rem] tabular-nums lg:text-[3rem]">{formatNumber(b.price)}</span>
                <span className="mt-1 block text-[1rem] font-semibold">{t(c.perM2)}</span>
              </span>
            </button>
          ))}
        </div>
      </Reveal>

      <Reveal>
        <SectionTitle>{t(c.calcTitle)}</SectionTitle>
        <div className="mt-6 rounded-[1.5rem] bg-peach p-6 lg:p-9">
          <label htmlFor="size" className="flex items-end justify-between gap-4 text-[1.0625rem] font-semibold">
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
          <p className="mt-2 text-[1.0625rem] font-semibold">
            {range(band)} · {formatNumber(band.price)} {t(c.perM2)}
          </p>

          <div className="mt-6 border-t-[1.5px] border-ink pt-5">
            <p className="text-[1.0625rem] font-semibold">{t(c.calcResult)}</p>
            <p className="display mt-1 text-[clamp(2.6rem,12.4vw,4.4rem)] tabular-nums" aria-live="polite">
              {formatNumber(size * band.price)}
            </p>
            <p className="mt-1 text-[1.0625rem] font-semibold">{t(c.birr)}</p>
            <p className="mt-4 text-[1rem] leading-snug">{t(c.calcNote)}</p>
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
      <section className={`${toneClass[p.tone]} relative overflow-hidden pb-12 pt-[84px] lg:pb-20 lg:pt-36`}>
        <Container className="relative">
          <Link to="/projects" className="inline-flex min-h-11 items-center gap-2 text-[1.0625rem] font-semibold">
            <ArrowLeft size={20} /> {t(cta.allProjects)}
          </Link>

          <Sketch
            scene={sceneFor(p.slug)}
            className="pointer-events-none absolute right-5 top-14 h-[7.4rem] w-[9.9rem] lg:right-10 lg:top-4 lg:h-[19rem] lg:w-[25rem]"
          />

          <div className="mt-8 flex min-h-[4.6rem] flex-col items-start gap-3 pr-[10.5rem] lg:pr-0">
            <span className="eyebrow">No. {p.no}</span>
            {p.status && (
              <span className="chip">
                <i /> {t(p.status)}
              </span>
            )}
          </div>

          <Headline as="h1" lines={[name]} className="mt-5 text-[clamp(3.6rem,19vw,10rem)]" delay={100} />

          {p.where && (
            <Reveal delay={250}>
              <p className="eyebrow mt-7">{t(c.where)}</p>
              <p className="display mt-2 max-w-xl text-[1.6rem] !leading-[1.15] lg:text-[2.1rem]">{t(p.where)}</p>
            </Reveal>
          )}
          {p.note && (
            <Reveal delay={250}>
              <p className="display mt-6 max-w-md text-[1.6rem] !leading-[1.15]">{t(p.note)}</p>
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
                <dl className="rule mt-5 border-b">
                  {g.rows.map((r, n) => (
                    <div key={n} className="rule flex items-baseline justify-between gap-5 border-t py-4">
                      <dt className="text-[1.0625rem]">{t(r.k)}</dt>
                      <dd className="text-right text-[1.3rem] font-bold leading-tight tabular-nums">{t(r.v)}</dd>
                    </div>
                  ))}
                </dl>
              </Reveal>
            ))}

            <Payment p={p} />
            <Building p={p} />
            {p.ladder && <FloorPrices bands={p.ladder} />}

            <Reveal className="lg:col-span-2">
              <p className="max-w-xl text-[1.0938rem] font-semibold leading-snug">{t(c.disclaimer)}</p>
            </Reveal>
          </Container>
        </section>
      )}

      <section className={`${p.soon ? 'pt-12' : ''} pb-16 lg:pb-24`}>
        <Container className="grid gap-5 lg:grid-cols-2 lg:gap-7">
          <Reveal as="div" className="card bg-peach p-7 lg:p-10">
            <p className="text-[1.0625rem] font-semibold">{t(callAbout)(name)}</p>
            <a href={site.phoneHref} className="display mt-3 block whitespace-nowrap text-[clamp(2.3rem,11vw,4.8rem)] tabular-nums">
              {site.phoneDisplay}
            </a>
            <a href={site.phoneHref} className="btn btn-primary mt-6">
              <PhoneIcon size={20} /> {t(cta.call)}
            </a>
          </Reveal>

          <Reveal delay={90}>
            <Link
              to={`/projects/${next.slug}`}
              className="card tone-dark flex h-full min-h-[11rem] flex-col justify-between bg-forest p-7 text-cream lg:p-10"
            >
              <span className="text-[1.0625rem] font-semibold">{t(cta.next)}</span>
              <span className="flex items-end justify-between gap-4">
                <span className="display text-[clamp(2.6rem,12.6vw,4.8rem)]">{t(next.name)}</span>
                <span className="arrow-pill mb-1">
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
