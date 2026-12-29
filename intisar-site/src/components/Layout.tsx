import { useEffect, useState } from 'react'
import type { CSSProperties, ReactNode } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { cta, footer, nav } from '../content/copy'
import { site } from '../content/site'
import { useLang } from '../lib/lang'
import { Headline } from '../lib/motion'
import { Street } from './Sketch'
import { ArrowUpRight, ChatIcon, Container, PhoneIcon } from './ui'

const links = [
  { to: '/', label: nav.home },
  { to: '/projects', label: nav.projects },
  { to: '/about', label: nav.about },
  { to: '/contact', label: nav.contact },
]

function Wordmark({ onClick }: { onClick?: () => void }) {
  return (
    <Link to="/" onClick={onClick} className="flex items-center gap-2.5 leading-none" aria-label={site.name}>
      <span className="font-display text-[1.6rem] font-[500] tracking-[-0.02em]">Intisar</span>
      <i className="h-1.5 w-1.5 rotate-45 bg-orange" />
      <span className="eyebrow !text-ink">Realtor</span>
    </Link>
  )
}

function LangToggle() {
  const { lang, setLang } = useLang()
  return (
    <div className="lang" data-lang={lang} role="group" aria-label="Language">
      <span className="thumb" />
      <button type="button" aria-pressed={lang === 'en'} onClick={() => setLang('en')} lang="en">
        EN
      </button>
      <button type="button" aria-pressed={lang === 'am'} onClick={() => setLang('am')} lang="am" className="am">
        አማ
      </button>
    </div>
  )
}

function Header() {
  const { t } = useLang()
  const { pathname } = useLocation()
  const [open, setOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => setOpen(false), [pathname])

  useEffect(() => {
    document.body.style.overflow = open ? 'hidden' : ''
    return () => {
      document.body.style.overflow = ''
    }
  }, [open])

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <>
      <header
        className={`fixed inset-x-0 top-0 z-50 bg-paper transition-[box-shadow,background-color] duration-300 ${
          scrolled && !open ? 'shadow-[0_1px_0_0_rgb(29_43_37/0.2)]' : ''
        } ${pathname === '/' && !scrolled && !open ? 'max-lg:bg-transparent' : ''}`}
      >
        <Container className="flex h-[60px] items-center justify-between lg:h-[76px]">
          <Wordmark onClick={() => setOpen(false)} />

          <nav className="hidden items-center gap-10 lg:flex" aria-label="Main">
            {links.map((l) => (
              <NavLink
                key={l.to}
                to={l.to}
                end={l.to === '/'}
                className={({ isActive }) =>
                  `text-[1rem] font-semibold decoration-orange decoration-2 underline-offset-8 hover:underline ${
                    isActive ? 'underline' : ''
                  }`
                }
              >
                {t(l.label)}
              </NavLink>
            ))}
          </nav>

          <div className="flex items-center gap-2.5">
            <LangToggle />
            <a href={site.phoneHref} className="btn btn-primary hidden !min-h-11 !px-5 !text-[0.95rem] lg:inline-flex">
              <PhoneIcon size={18} /> {site.phoneDisplay}
            </a>
            <button
              type="button"
              onClick={() => setOpen((o) => !o)}
              aria-expanded={open}
              aria-controls="menu"
              aria-label={t(open ? nav.close : nav.menu)}
              className={`relative grid h-10 w-10 place-items-center rounded-full transition-colors duration-300 lg:hidden ${
                open ? 'bg-cream text-ink' : 'bg-ink text-cream'
              }`}
            >
              <span
                className={`absolute h-[2px] w-[17px] rounded bg-current transition-transform duration-500 ${
                  open ? 'rotate-45' : '-translate-y-[3.5px]'
                }`}
              />
              <span
                className={`absolute h-[2px] w-[17px] rounded bg-current transition-transform duration-500 ${
                  open ? '-rotate-45' : 'translate-y-[3.5px]'
                }`}
              />
            </button>
          </div>
        </Container>
      </header>

      <div
        id="menu"
        className={`menu tone-dark fixed inset-0 z-40 flex flex-col bg-night pt-[86px] text-cream lg:hidden ${
          open ? 'is-open' : ''
        }`}
        aria-hidden={!open}
      >
        <nav className="flex flex-col px-5" aria-label="Menu">
          {links.map((l, i) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.to === '/'}
              tabIndex={open ? 0 : -1}
              style={{ '--i': i } as CSSProperties}
              className={({ isActive }) =>
                `menu-item display rule flex items-baseline gap-5 border-b py-4 text-[2.3rem] ${
                  isActive ? 'italic text-apricot' : ''
                }`
              }
            >
              <span className="eyebrow not-italic">0{i + 1}</span>
              {t(l.label)}
            </NavLink>
          ))}
        </nav>

        <div className="menu-item mt-auto grid gap-3 px-5" style={{ '--i': 5 } as CSSProperties}>
          <a href={site.phoneHref} className="btn btn-light" tabIndex={open ? 0 : -1}>
            <PhoneIcon /> {t(cta.callShort)} {site.phoneDisplay}
          </a>
          {site.whatsappUrl && (
            <a href={site.whatsappUrl} className="btn btn-light" tabIndex={open ? 0 : -1}>
              <ChatIcon /> {t(cta.whatsapp)}
            </a>
          )}
          <a
            href={site.tiktokUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-line"
            tabIndex={open ? 0 : -1}
          >
            TikTok {site.tiktokHandle} <ArrowUpRight size={18} />
          </a>
        </div>
        <Street className="mt-6 !h-24 shrink-0 text-cream" play={open} />
      </div>
    </>
  )
}

/** Call bar that stays at the bottom of a phone screen. */
function CallBar() {
  const { t } = useLang()
  const [on, setOn] = useState(false)

  // Slides up shortly after the page opens, then stays.
  useEffect(() => {
    const id = window.setTimeout(() => setOn(true), 1100)
    return () => window.clearTimeout(id)
  }, [])

  return (
    <div className={`callbar fixed inset-x-0 bottom-0 z-30 flex gap-2.5 bg-paper px-4 pt-2.5 lg:hidden ${on ? 'is-on' : ''}`}>
      <a href={site.phoneHref} className="btn btn-primary flex-1 !px-4" tabIndex={on ? 0 : -1}>
        <PhoneIcon size={20} /> {t(cta.callShort)} {site.phoneDisplay}
      </a>
      {site.whatsappUrl ? (
        <a href={site.whatsappUrl} className="btn btn-line !px-5" tabIndex={on ? 0 : -1}>
          <ChatIcon size={20} /> {t(cta.whatsapp)}
        </a>
      ) : (
        <a
          href={site.tiktokUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="btn btn-line !px-5"
          tabIndex={on ? 0 : -1}
        >
          TikTok
        </a>
      )}
    </div>
  )
}

function Footer() {
  const { t } = useLang()
  return (
    <footer className="tone-dark border-t border-night-line bg-night pb-32 pt-20 text-cream lg:pb-16 lg:pt-28">
      <Container>
        <Headline lines={t(footer.lines)} className="text-[clamp(2.2rem,9.6vw,4.4rem)]" />

        <a
          href={site.phoneHref}
          className="display mt-8 inline-block whitespace-nowrap text-[clamp(2.3rem,10.8vw,5rem)] text-apricot tabular-nums"
        >
          {site.phoneDisplay}
        </a>

        <div className="rule mt-12 grid gap-10 border-t pt-10 lg:grid-cols-[1fr_auto_auto] lg:gap-20">
          <p className="max-w-sm text-[1.0625rem] leading-[1.5]">{t(footer.works)}</p>

          <nav className="grid grid-cols-2 gap-x-10 gap-y-3 text-[1.0625rem] font-medium" aria-label="Footer">
            {links.map((l) => (
              <Link key={l.to} to={l.to} className="underline-offset-4 hover:underline">
                {t(l.label)}
              </Link>
            ))}
          </nav>

          <a
            href={site.tiktokUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 self-start text-[1.0625rem] font-medium underline-offset-4 hover:underline"
          >
            TikTok {site.tiktokHandle} <ArrowUpRight size={18} />
          </a>
        </div>

        <p className="eyebrow mt-12 !text-cream">
          © {new Date().getFullYear()} {site.name} · {t(footer.city)}
        </p>
      </Container>
    </footer>
  )
}

export function Layout({ children }: { children: ReactNode }) {
  const { pathname } = useLocation()

  useEffect(() => {
    window.scrollTo(0, 0)
  }, [pathname])

  return (
    <>
      <Header />
      <main key={pathname} className="page">
        {children}
      </main>
      <Footer />
      <CallBar />
    </>
  )
}
