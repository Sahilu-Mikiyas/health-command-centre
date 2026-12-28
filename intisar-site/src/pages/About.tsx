import { AskSection } from '../components/Sections'
import { Container, PhoneIcon, Portrait } from '../components/ui'
import { about, cta } from '../content/copy'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Headline, Reveal } from '../lib/motion'

export default function About() {
  const { t } = useLang()
  return (
    <>
      <section>
        <div className="mx-auto max-w-7xl lg:grid lg:grid-cols-[1.08fr_0.92fr] lg:items-center lg:gap-14 lg:px-10 lg:pb-24 lg:pt-36">
          <div className="relative z-10 px-5 pt-[100px] lg:px-0 lg:pt-0">
            <Headline as="h1" lines={t(about.lines)} className="text-[clamp(2.9rem,13.6vw,7rem)]" delay={100} />
            <Reveal as="p" delay={450} className="mt-8 hidden max-w-lg text-[1.5rem] font-semibold leading-[1.3] lg:block">
              {t(about.body)}
            </Reveal>
          </div>

          <div className="hero-photo -mt-4 lg:mt-0 lg:rounded-[2.5rem]">
            <Portrait eager sizes="(min-width: 1024px) 560px, 100vw" />
          </div>
        </div>

        <div className="-mt-px bg-orange px-5 pb-12 pt-3 lg:hidden">
          <Reveal as="p" className="text-[1.45rem] font-bold leading-[1.25]">
            {t(about.body)}
          </Reveal>
        </div>
      </section>

      <section className="py-16 lg:py-24">
        <Container>
          <dl className="border-b-2 border-ink">
            {about.facts.map((f, i) => (
              <Reveal key={i} delay={i * 70} className="grid gap-1 border-t-2 border-ink py-6 lg:grid-cols-[1fr_2fr] lg:items-baseline">
                <dt className="text-[1.0625rem] font-bold">{t(f.k)}</dt>
                <dd className="display text-[clamp(2.4rem,11vw,5rem)]">{t(f.v)}</dd>
              </Reveal>
            ))}
          </dl>
          <Reveal className="mt-10">
            <a href={site.phoneHref} className="btn btn-ink">
              <PhoneIcon /> {t(cta.callShort)} {site.phoneDisplay}
            </a>
          </Reveal>
        </Container>
      </section>

      <AskSection />
    </>
  )
}
