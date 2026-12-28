import { Link } from 'react-router-dom'
import { ProjectCard } from '../components/ProjectCard'
import { AskSection, TikTokBand } from '../components/Sections'
import { ArrowRight, Container, PhoneIcon, Portrait } from '../components/ui'
import { cta, hero, projectsCopy } from '../content/copy'
import { projects } from '../content/projects'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { CountUp, Headline, Marquee, Reveal } from '../lib/motion'

function HeroActions({ withCall = false }: { withCall?: boolean }) {
  const { t } = useLang()
  return (
    <Reveal delay={500}>
      <div className="flex items-end gap-4">
        <span className="display text-[6rem] !leading-[0.78] lg:text-[7.5rem]">
          <CountUp to={50} suffix="+" />
        </span>
        <p className="max-w-[12.5rem] pb-1 text-[1.25rem] font-bold leading-[1.15]">{t(hero.statLabel)}</p>
      </div>
      <div className="mt-7 grid gap-3 sm:flex sm:flex-wrap">
        {withCall && (
          <a href={site.phoneHref} className="btn btn-ink">
            <PhoneIcon /> {t(cta.callShort)} {site.phoneDisplay}
          </a>
        )}
        <Link to="/projects" className={`btn ${withCall ? 'btn-line' : 'btn-ink'}`}>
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
      {/* Hero. On a phone her photo melts into the white page above and the orange band below. */}
      <section>
        <div className="mx-auto max-w-7xl lg:grid lg:grid-cols-[1.08fr_0.92fr] lg:items-center lg:gap-14 lg:px-10 lg:pb-24 lg:pt-36">
          <div className="relative z-10 px-5 pt-[82px] lg:px-0 lg:pt-0">
            <Reveal as="p" className="eyebrow">
              {t(hero.eyebrow)}
            </Reveal>
            <Headline as="h1" lines={t(hero.lines)} className="hero-title mt-3" delay={120} step={110} />
            <div className="mt-12 hidden lg:block">
              <HeroActions withCall />
            </div>
          </div>

          <div className="hero-photo -mt-8 lg:mt-0 lg:rounded-[2.5rem]">
            <Portrait eager sizes="(min-width: 1024px) 560px, 100vw" />
          </div>
        </div>

        <div className="-mt-px bg-orange px-5 pb-11 pt-4 lg:hidden">
          <HeroActions />
        </div>
      </section>

      <Marquee items={projects.map((p) => t(p.name))} className="bg-ink py-4 text-cream" />

      <section className="pb-16 pt-20 lg:pb-28 lg:pt-28">
        <Container>
          <Headline lines={t(projectsCopy.title)} className="text-[clamp(3.6rem,17vw,8rem)]" />
          <Reveal as="p" delay={120} className="mt-5 max-w-md text-[1.3rem] font-semibold leading-snug">
            {t(projectsCopy.lead)}
          </Reveal>

          <div className="stack mt-10 gap-5 md:grid md:grid-cols-2 lg:mt-14 lg:gap-7">
            {projects.map((p, i) => (
              <ProjectCard key={p.slug} project={p} i={i} />
            ))}
          </div>

          <Reveal as="p" className="mt-8 max-w-xl text-[1.0625rem] font-semibold leading-snug">
            {t(projectsCopy.disclaimer)}
          </Reveal>
        </Container>
      </section>

      <AskSection />
      <TikTokBand />
    </>
  )
}
