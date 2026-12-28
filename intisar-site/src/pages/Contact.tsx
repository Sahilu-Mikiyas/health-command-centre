import type { ReactNode } from 'react'
import { Street } from '../components/Sketch'
import { ArrowUpRight, Container, PhoneIcon } from '../components/ui'
import { contact, cta } from '../content/copy'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Headline, Reveal } from '../lib/motion'

function Way({
  href,
  label,
  value,
  action,
  className,
  external,
  delay,
  icon,
}: {
  href: string
  label: string
  value: string
  action: string
  className: string
  external?: boolean
  delay: number
  icon: ReactNode
}) {
  return (
    <Reveal delay={delay}>
      <a
        href={href}
        {...(external ? { target: '_blank', rel: 'noopener noreferrer' } : {})}
        className={`card flex min-h-[13rem] flex-col justify-between p-7 lg:min-h-[19rem] lg:p-10 ${className}`}
      >
        <span className="eyebrow flex items-center justify-between">
          {label}
          {icon}
        </span>
        <span>
          <span className="display block text-[clamp(2.1rem,10.2vw,3.5rem)] tabular-nums">{value}</span>
          <span className="mt-3 block text-[1.0625rem] font-bold underline decoration-[1.5px] underline-offset-4">{action}</span>
        </span>
      </a>
    </Reveal>
  )
}

export default function Contact() {
  const { t } = useLang()
  return (
    <section className="pt-[104px] lg:pt-44">
      <Container>
        <Headline as="h1" lines={t(contact.lines)} className="text-[clamp(3.3rem,16vw,8.4rem)]" delay={100} />

        <div className={`mt-10 grid gap-5 lg:mt-14 lg:gap-7 ${site.whatsappUrl ? 'lg:grid-cols-3' : 'lg:grid-cols-2'}`}>
          <Way
            href={site.phoneHref}
            label={t(contact.phone)}
            value={site.phoneDisplay}
            action={t(cta.call)}
            className="bg-peach text-ink"
            delay={200}
            icon={<PhoneIcon size={24} />}
          />
          {site.whatsappUrl && (
            <Way
              href={site.whatsappUrl}
              label={t(contact.whatsapp)}
              value={site.phoneDisplay}
              action={t(contact.whatsappCta)}
              className="bg-sage text-ink"
              external
              delay={280}
              icon={<ArrowUpRight size={24} />}
            />
          )}
          <Way
            href={site.tiktokUrl}
            label={t(contact.tiktok)}
            value={site.tiktokHandle}
            action={t(cta.tiktok)}
            className="tone-dark bg-forest text-cream"
            external
            delay={360}
            icon={<ArrowUpRight size={24} />}
          />
        </div>
      </Container>
      <Street className="mt-16" />
    </section>
  )
}
