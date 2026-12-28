import { ask, cta, tiktok } from '../content/copy'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Headline, Reveal } from '../lib/motion'
import { ArrowUpRight, Container, PhoneIcon } from './ui'

/** "Before you buy, ask." Four questions a buyer should have answered. */
export function AskSection() {
  const { t } = useLang()
  return (
    <section className="bg-cream py-20 lg:py-28">
      <Container className="lg:grid lg:grid-cols-[0.9fr_1.1fr] lg:gap-20">
        <div>
          <Headline lines={t(ask.title)} className="text-[clamp(3rem,14.5vw,6.5rem)] lg:sticky lg:top-28" />
        </div>

        <ol className="mt-10 lg:mt-2">
          {ask.items.map((item, i) => (
            <Reveal as="li" key={i} delay={i * 70} className="grid grid-cols-[3rem_1fr] gap-x-3 border-t-2 border-ink py-6">
              <span className="display text-[2.75rem] text-orange-deep">{i + 1}</span>
              <div>
                <h3 className="display text-[1.85rem] leading-[1.02] lg:text-[2.4rem]">{t(item.q)}</h3>
                <p className="mt-2 text-[1.125rem] font-medium leading-snug">{t(item.a)}</p>
              </div>
            </Reveal>
          ))}
          <Reveal as="li" className="border-t-2 border-ink pt-7">
            <p className="text-[1.375rem] font-bold leading-snug">{t(ask.close)}</p>
            <a href={site.phoneHref} className="btn btn-ink mt-5">
              <PhoneIcon /> {t(cta.call)}
            </a>
          </Reveal>
        </ol>
      </Container>
    </section>
  )
}

/** Green band that sends visitors to her TikTok. */
export function TikTokBand() {
  const { t } = useLang()
  return (
    <section className="tone-green bg-green py-20 text-cream lg:py-28">
      <Container>
        <Headline lines={t(tiktok.title)} className="text-[clamp(3.2rem,15.5vw,7.5rem)]" />
        <Reveal delay={150} className="mt-9 flex flex-col items-start gap-6 lg:flex-row lg:items-center lg:gap-10">
          <a
            href={site.tiktokUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="display text-[clamp(1.9rem,9.4vw,4rem)] underline decoration-[0.09em] underline-offset-[0.18em]"
          >
            {site.tiktokHandle}
          </a>
          <a href={site.tiktokUrl} target="_blank" rel="noopener noreferrer" className="btn btn-cream">
            {t(cta.tiktok)} <ArrowUpRight size={20} />
          </a>
        </Reveal>
      </Container>
    </section>
  )
}
