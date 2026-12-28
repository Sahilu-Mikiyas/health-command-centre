import { ArtCredits, ProjectCard } from '../components/ProjectCard'
import { Container } from '../components/ui'
import { projectsCopy } from '../content/copy'
import { projects } from '../content/projects'
import { useLang } from '../lib/lang'
import { Headline, Reveal } from '../lib/motion'

export default function Projects() {
  const { t } = useLang()
  return (
    <section className="pb-20 pt-[104px] lg:pb-28 lg:pt-44">
      <Container>
        <Headline as="h1" lines={t(projectsCopy.title)} className="text-[clamp(2.8rem,13vw,6rem)]" delay={100} />
        <Reveal as="p" delay={250} className="mt-4 max-w-md text-[1.125rem] leading-[1.5] text-soft">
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
  )
}
