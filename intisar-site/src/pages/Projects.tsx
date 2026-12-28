import { ProjectCard } from '../components/ProjectCard'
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
        <Headline as="h1" lines={t(projectsCopy.title)} className="text-[clamp(4rem,19vw,10rem)]" delay={100} />
        <Reveal as="p" delay={250} className="mt-5 max-w-md text-[1.3rem] font-semibold leading-snug">
          {t(projectsCopy.lead)}
        </Reveal>

        <div className="mt-10 grid gap-5 md:grid-cols-2 lg:mt-14 lg:gap-7">
          {projects.map((p, i) => (
            <ProjectCard key={p.slug} project={p} i={i} />
          ))}
        </div>

        <Reveal as="p" className="mt-8 max-w-xl text-[1.0625rem] font-semibold leading-snug">
          {t(projectsCopy.disclaimer)}
        </Reveal>
      </Container>
    </section>
  )
}
