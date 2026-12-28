import { AskSection } from '../components/Sections'
import { Street } from '../components/Sketch'
import { Container, PhoneIcon, Portrait } from '../components/ui'
import { about, cta } from '../content/copy'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Headline, Reveal } from '../lib/motion'

export default function About() {
  const { t } = useLang()
  return (
    <>
      <section className="pt-[96px] lg:pt-40">
        <Container className="lg:grid lg:grid-cols-[1.05fr_0.95fr] lg:items-center lg:gap-16">
          <div>
            <Headline as="h1" lines={t(about.lines)} className="text-[clamp(2.9rem,13.4vw,6.4rem)]" delay={100} />
            <Reveal as="p" delay={450} className="mt-8 hidden max-w-lg text-[1.35rem] leading-[1.4] lg:block">
              {t(about.body)}
            </Reveal>
          </div>

          <Portrait eager sizes="(min-width: 1024px) 540px, 100vw" className="mt-8 mr-[0.6rem] lg:mt-0" />
        </Container>

        <Container className="mt-10 lg:hidden">
          <Reveal as="p" className="display text-[1.5rem] !leading-[1.3]">
            {t(about.body)}
          </Reveal>
        </Container>
      </section>

      <section className="pb-4 pt-14 lg:pt-24">
        <Container>
          <dl className="rule border-b">
            {about.facts.map((f, i) => (
              <Reveal key={i} delay={i * 70} className="rule grid gap-1 border-t py-6 lg:grid-cols-[1fr_2fr] lg:items-baseline">
                <dt className="eyebrow">{t(f.k)}</dt>
                <dd className="display text-[clamp(2.3rem,10.6vw,4.6rem)]">{t(f.v)}</dd>
              </Reveal>
            ))}
          </dl>
          <Reveal className="mt-10">
            <a href={site.phoneHref} className="btn btn-primary">
              <PhoneIcon size={20} /> {t(cta.callShort)} {site.phoneDisplay}
            </a>
          </Reveal>
        </Container>
        <Street className="mt-14" />
      </section>

      <AskSection />
    </>
  )
}
