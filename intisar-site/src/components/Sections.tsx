import { ask, cta, tiktok } from '../content/copy'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Headline, Reveal } from '../lib/motion'
import { Street } from './Sketch'
import { ArrowUpRight, Container, PhoneIcon } from './ui'

/** "Before you buy, ask." Four questions a buyer should have answered. */
export function AskSection() {
  const { t } = useLang()
  return (
    <section className="bg-sand py-20 lg:py-28">
      <Container className="lg:grid lg:grid-cols-[0.9fr_1.1fr] lg:gap-20">
        <div>
          <Headline lines={t(ask.title)} className="text-[clamp(3rem,14.2vw,6rem)] lg:sticky lg:top-28" />
        </div>

        <ol className="mt-10 lg:mt-2">
          {ask.items.map((item, i) => (
            <Reveal as="li" key={i} delay={i * 80} className="rule grid grid-cols-[2.9rem_1fr] gap-x-3 border-t py-6">
              <span className="display text-[2.6rem] italic text-clay">{i + 1}</span>
              <div>
                <h3 className="display text-[1.8rem] !leading-[1.06] lg:text-[2.3rem]">{t(item.q)}</h3>
                <p className="mt-2 text-[1.0938rem] leading-snug">{t(item.a)}</p>
              </div>
            </Reveal>
          ))}
          <Reveal as="li" className="rule border-t pt-7">
            <p className="display text-[1.55rem] !leading-[1.15]">{t(ask.close)}</p>
            <a href={site.phoneHref} className="btn btn-primary mt-5">
              <PhoneIcon size={20} /> {t(cta.call)}
            </a>
          </Reveal>
        </ol>
      </Container>
    </section>
  )
}

/** Green band that sends visitors to her TikTok, with the street drawn along its foot. */
export function TikTokBand() {
  const { t } = useLang()
  return (
    <section className="tone-dark bg-forest pt-20 text-cream lg:pt-28">
      <Container>
        <Headline lines={t(tiktok.title)} className="text-[clamp(3.1rem,15vw,7rem)]" />
        <Reveal delay={150} className="mt-9 flex flex-col items-start gap-6 lg:flex-row lg:items-center lg:gap-10">
          <a
            href={site.tiktokUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="display text-[clamp(1.8rem,8.8vw,3.6rem)] italic underline decoration-apricot decoration-[0.06em] underline-offset-[0.2em]"
          >
            {site.tiktokHandle}
          </a>
          <a href={site.tiktokUrl} target="_blank" rel="noopener noreferrer" className="btn btn-light">
            {t(cta.tiktok)} <ArrowUpRight size={20} />
          </a>
        </Reveal>
      </Container>
      <Street className="mt-14 text-cream" />
    </section>
  )
}
