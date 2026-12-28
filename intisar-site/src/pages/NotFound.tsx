import { Link } from 'react-router-dom'
import { ArrowLeft, Container } from '../components/ui'
import { cta, notFound } from '../content/copy'
import { useLang } from '../lib/lang'
import { Headline } from '../lib/motion'

export default function NotFound() {
  const { t } = useLang()
  return (
    <section className="pb-24 pt-[120px] lg:pt-48">
      <Container>
        <Headline as="h1" lines={t(notFound.lines)} className="text-[clamp(2.6rem,12vw,5rem)]" />
        <Link to="/" className="btn btn-primary mt-10">
          <ArrowLeft size={20} /> {t(cta.home)}
        </Link>
      </Container>
    </section>
  )
}
