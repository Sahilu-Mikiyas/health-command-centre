import { Link } from 'react-router-dom'
import { ArtCredits, ProjectCard } from '../components/ProjectCard'
import { AskSection, TikTokBand } from '../components/Sections'
import { Street } from '../components/Sketch'
import { ArrowRight, Container, HeroPortrait, PhoneIcon } from '../components/ui'
import { cta, hero, projectsCopy } from '../content/copy'
import { projects } from '../content/projects'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { CountUp, Headline, Marquee, Reveal } from '../lib/motion'

function HeroActions({ withCall = false }: { withCall?: boolean }) {
  const { t } = useLang()
  return (
    <Reveal delay={600}>
      <div className="flex items-end gap-4">
        <span className="display text-[3.7rem] !leading-[0.85] lg:text-[4.6rem]">
          <CountUp to={50} suffix="+" />
        </span>
        <p className="max-w-[13rem] pb-0.5 text-[1.0313rem] leading-[1.3] text-soft">{t(hero.statLabel)}</p>
      </div>
      <div className="mt-7 grid gap-3 sm:flex sm:flex-wrap">
        {withCall && (
          <a href={site.phoneHref} className="btn btn-primary">
            <PhoneIcon size={20} /> {t(cta.callShort)} {site.phoneDisplay}
          </a>
        )}
        <Link to="/projects" className={`btn ${withCall ? 'btn-line' : 'btn-primary'}`}>
          {t(cta.projects)} <ArrowRight size={20} />
        </Link>
      </div>
    </Reveal>
  )
}

export default function Home() {
  const { t } = useLang()
  return (
    <>
      <section className="hero-sunset pt-[86px] lg:pt-[calc(76px+11.5vw)]">
        <div className="hero-sky" aria-hidden="true">
          <picture>
            <source media="(min-width: 1024px)" srcSet="/hero/sky-wide.jpg" />
            <img src="/hero/sky-phone.jpg" alt="" decoding="async" fetchPriority="high" />
          </picture>
        </div>

        <Container className="relative lg:grid lg:grid-cols-[1.05fr_0.95fr] lg:items-start lg:gap-16">
          {/* On wide screens the words start where the picture has faded out, whatever its height. */}
          <div className="lg:pt-[calc(8.75vw+0.75rem)]">
            <Reveal as="p" className="eyebrow eyebrow-accent">
              {t(hero.eyebrow)}
            </Reveal>
            <Headline as="h1" lines={t(hero.lines)} className="hero-title mt-4" delay={150} step={120} />
            <div className="mt-12 hidden lg:block">
              <HeroActions withCall />
            </div>
          </div>

          <HeroPortrait sizes="(min-width: 1024px) 540px, 100vw" className="mt-7 lg:mt-0" />
        </Container>

        <Container className="relative mt-10 lg:hidden">
          <HeroActions />
        </Container>
      </section>

      <Street className="mt-12 lg:mt-20" />
      <Marquee items={projects.map((p) => t(p.name))} className="border-y border-line py-3.5 text-ink" />

      <section className="pb-16 pt-20 lg:pb-28 lg:pt-28">
        <Container>
          <Headline lines={t(projectsCopy.title)} className="text-[clamp(2.5rem,10.6vw,4.4rem)]" />
          <Reveal as="p" delay={120} className="mt-4 max-w-md text-[1.125rem] leading-[1.5] text-soft">
            {t(projectsCopy.lead)}
          </Reveal>

          <div className="mt-9 grid gap-4 md:grid-cols-2 lg:mt-12 lg:gap-6">
            {projects.map((p, i) => (
              <ProjectCard key={p.slug} project={p} i={i} />
            ))}
          </div>

          <Reveal as="p" className="mt-8 max-w-xl text-[1rem] leading-[1.5] text-muted">
            {t(projectsCopy.disclaimer)}
          </Reveal>
          <ArtCredits />
        </Container>
      </section>

      <AskSection />
      <TikTokBand />
    </>
  )
}
