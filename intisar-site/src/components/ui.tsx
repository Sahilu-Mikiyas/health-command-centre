import type { ReactNode, SVGProps } from 'react'
import { hero } from '../content/copy'
import { useLang } from '../lib/lang'
import { portraitScene } from '../lib/sketch'
import { Sketch } from './Sketch'

type IconProps = SVGProps<SVGSVGElement> & { size?: number }

function Icon({ size = 22, children, ...rest }: IconProps & { children: ReactNode }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      {...rest}
    >
      {children}
    </svg>
  )
}

export const PhoneIcon = (p: IconProps) => (
  <Icon {...p}>
    <path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2" />
  </Icon>
)
export const ArrowRight = (p: IconProps) => (
  <Icon {...p}>
    <path d="M5 12h14M13 6l6 6-6 6" />
  </Icon>
)
export const ArrowLeft = (p: IconProps) => (
  <Icon {...p}>
    <path d="M19 12H5M11 6l-6 6 6 6" />
  </Icon>
)
export const ArrowUpRight = (p: IconProps) => (
  <Icon {...p}>
    <path d="M7 17 17 7M8 7h9v9" />
  </Icon>
)
export const ChatIcon = (p: IconProps) => (
  <Icon {...p}>
    <path d="M21 12a8.5 8.5 0 0 1-12.6 7.4L3 21l1.6-5.2A8.5 8.5 0 1 1 21 12Z" />
  </Icon>
)

export function Container({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`mx-auto w-full max-w-7xl px-5 lg:px-10 ${className}`}>{children}</div>
}

const CITY = portraitScene()

/**
 * Intisar's photo in an arched window, with a city sketched in behind her.
 *
 * The photo file itself is untouched: never cropped into her, never retouched.
 * The arch only trims empty backdrop at the top corners. The drawing sits on a
 * separate layer and a mask of her outline keeps every line off her.
 */
export function Portrait({
  eager = false,
  sizes = '100vw',
  className = '',
}: {
  eager?: boolean
  sizes?: string
  className?: string
}) {
  const { t } = useLang()
  return (
    <div className={`portrait ${className}`}>
      <span className="portrait-ring" aria-hidden="true" />
      <div className="portrait-arch">
        <picture>
          <source type="image/webp" srcSet="/intisar-720.webp 720w, /intisar-1080.webp 1080w" sizes={sizes} />
          <img
            src="/intisar-1080.jpg"
            width={1080}
            height={1080}
            alt={t(hero.photoAlt)}
            className="block h-full w-full"
            loading={eager ? 'eager' : 'lazy'}
            decoding="async"
            fetchPriority={eager ? 'high' : undefined}
          />
        </picture>
        <div className="portrait-city" aria-hidden="true">
          <Sketch scene={CITY} className="h-full w-full" />
        </div>
      </div>
    </div>
  )
}

/**
 * Intisar on the home page, standing in front of the sunset skyline.
 *
 * This is her photo with the studio backdrop made transparent (tools/cutout.py).
 * She herself is untouched: same pixels, same framing, nothing retouched.
 */
export function HeroPortrait({ sizes = '100vw', className = '' }: { sizes?: string; className?: string }) {
  const { t } = useLang()
  return (
    <div className={`hero-portrait ${className}`}>
      <img
        src="/intisar-cut-1080.webp"
        srcSet="/intisar-cut-720.webp 720w, /intisar-cut-1080.webp 1080w"
        sizes={sizes}
        width={1080}
        height={1080}
        alt={t(hero.photoAlt)}
        className="block h-full w-full"
        loading="eager"
        decoding="async"
        fetchPriority="high"
      />
    </div>
  )
}

export const formatNumber = (n: number) => n.toLocaleString('en-US')
