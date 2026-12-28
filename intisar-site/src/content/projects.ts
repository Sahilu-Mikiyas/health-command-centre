import type { L } from '../lib/lang'

/**
 * PROJECT FACTS
 * Source: Mikiyas's notes. Emarosh still has to confirm them, so nothing here
 * goes live before Mikiyas has seen each project page.
 * Rule: never add a number, size, date or claim that is not in the notes.
 */

export type Tone = 'peach' | 'sage' | 'forest' | 'paper'

export interface Offer {
  label: L
  /** Short form for the cards. */
  size?: L
  price: L
  /** Shown as one compact line on the cards (shops). */
  minor?: boolean
}

export interface FactGroup {
  title: L
  rows: { k: L; v: L }[]
}

export interface FloorBand {
  from: number
  to: number
  /** Birr per square metre. */
  price: number
}

export interface Project {
  slug: string
  no: string
  name: L
  tone: Tone
  soon?: boolean
  where?: L
  /** Building status shown as a chip. */
  status?: L
  /** 0 to 1. Only set when the notes say how far the building is. */
  progress?: number
  timeline?: L
  offers: Offer[]
  groups: FactGroup[]
  payment?: { downPct: number; years: number; basePrice: number }
  ladder?: FloorBand[]
  note?: L
}

const halfBuilt: L = { en: 'Half built', am: 'ግንባታው ግማሽ ደርሷል' }

export const projects: Project[] = [
  {
    slug: 'piassa',
    no: '01',
    name: { en: 'Piassa', am: 'ፒያሳ' },
    tone: 'peach',
    where: {
      en: 'In front of Beni Mosque, where five roads meet',
      am: 'በኒ መስጊድ ፊት ለፊት፣ አምስቱ መንገዶች በሚገናኙበት',
    },
    status: halfBuilt,
    progress: 0.5,
    timeline: {
      en: 'Handover in about 1.5 years',
      am: 'ርክክብ በግምት በአንድ ዓመት ተኩል ውስጥ',
    },
    offers: [
      {
        label: { en: '3-bedroom homes', am: 'ባለ 3 መኝታ ቤቶች' },
        size: { en: '116–140 m²', am: '116–140 ካሬ' },
        price: { en: 'from 11.6M birr', am: 'ከ11.6 ሚሊዮን ብር' },
      },
      {
        label: { en: 'Shops', am: 'ሱቆች' },
        size: { en: '12–500 m²', am: '12–500 ካሬ' },
        price: { en: 'from 4M birr', am: 'ከ4 ሚሊዮን ብር' },
        minor: true,
      },
    ],
    groups: [
      {
        title: { en: 'Homes', am: 'ቤቶች' },
        rows: [
          { k: { en: 'Bedrooms', am: 'መኝታ ክፍል' }, v: { en: '3', am: '3' } },
          {
            k: { en: 'Size', am: 'ስፋት' },
            v: { en: '116 to 140 m²', am: 'ከ116 እስከ 140 ካሬ ሜትር' },
          },
          {
            k: { en: 'Floors', am: 'ፎቅ' },
            v: { en: '5 to 18', am: 'ከ5ኛ እስከ 18ኛ' },
          },
          {
            k: { en: 'Price', am: 'ዋጋ' },
            v: { en: 'from 11.6 million birr', am: 'ከ11.6 ሚሊዮን ብር ጀምሮ' },
          },
        ],
      },
      {
        title: { en: 'Shops', am: 'ሱቆች' },
        rows: [
          {
            k: { en: 'Size', am: 'ስፋት' },
            v: { en: '12 to 500 m²', am: 'ከ12 እስከ 500 ካሬ ሜትር' },
          },
          {
            k: { en: 'Price', am: 'ዋጋ' },
            v: { en: 'from 4 million birr', am: 'ከ4 ሚሊዮን ብር ጀምሮ' },
          },
        ],
      },
    ],
    payment: { downPct: 20, years: 3, basePrice: 11_600_000 },
  },
  {
    slug: 'sebara-babur',
    no: '02',
    name: { en: 'Sebara Babur', am: 'ሰባራ ባቡር' },
    tone: 'sage',
    status: halfBuilt,
    progress: 0.5,
    timeline: { en: 'About 2 years left', am: 'በግምት 2 ዓመት ይቀራል' },
    offers: [
      {
        label: { en: '2-bedroom homes', am: 'ባለ 2 መኝታ ቤቶች' },
        size: { en: '78–91 m²', am: '78–91 ካሬ' },
        price: { en: '7,488,000 birr', am: '7,488,000 ብር' },
      },
      {
        label: { en: '3-bedroom homes', am: 'ባለ 3 መኝታ ቤቶች' },
        size: { en: '124–140 m²', am: '124–140 ካሬ' },
        price: { en: '11,904,000 birr', am: '11,904,000 ብር' },
      },
      {
        label: { en: 'Shops', am: 'ሱቆች' },
        size: { en: 'from 18 m²', am: 'ከ18 ካሬ' },
        price: { en: 'from 4M birr', am: 'ከ4 ሚሊዮን ብር' },
        minor: true,
      },
    ],
    groups: [
      {
        title: { en: '2-bedroom homes', am: 'ባለ 2 መኝታ ቤቶች' },
        rows: [
          {
            k: { en: 'Size', am: 'ስፋት' },
            v: { en: '78 to 91 m²', am: 'ከ78 እስከ 91 ካሬ ሜትር' },
          },
          {
            k: { en: 'Price', am: 'ዋጋ' },
            v: { en: '7,488,000 birr', am: '7,488,000 ብር' },
          },
        ],
      },
      {
        title: { en: '3-bedroom homes', am: 'ባለ 3 መኝታ ቤቶች' },
        rows: [
          {
            k: { en: 'Size', am: 'ስፋት' },
            v: { en: '124 to 140 m²', am: 'ከ124 እስከ 140 ካሬ ሜትር' },
          },
          {
            k: { en: 'Price', am: 'ዋጋ' },
            v: { en: '11,904,000 birr', am: '11,904,000 ብር' },
          },
        ],
      },
      {
        title: { en: 'Shops', am: 'ሱቆች' },
        rows: [
          {
            k: { en: 'Size', am: 'ስፋት' },
            v: { en: 'from 18 m²', am: 'ከ18 ካሬ ሜትር ጀምሮ' },
          },
          {
            k: { en: 'Price', am: 'ዋጋ' },
            v: { en: 'from 4 million birr', am: 'ከ4 ሚሊዮን ብር ጀምሮ' },
          },
        ],
      },
    ],
  },
  {
    slug: 'bethel',
    no: '03',
    name: { en: 'Bethel', am: 'ቤቴል' },
    tone: 'forest',
    offers: [
      {
        label: { en: 'Floors 1 to 4', am: 'ከ1ኛ እስከ 4ኛ ፎቅ' },
        price: { en: '105,000 birr per m²', am: 'በካሬ 105,000 ብር' },
      },
      {
        label: { en: 'Floors 5 to 7', am: 'ከ5ኛ እስከ 7ኛ ፎቅ' },
        price: { en: '101,500 birr per m²', am: 'በካሬ 101,500 ብር' },
      },
      {
        label: { en: 'Floors 8 to 10', am: 'ከ8ኛ እስከ 10ኛ ፎቅ' },
        price: { en: '98,000 birr per m²', am: 'በካሬ 98,000 ብር' },
      },
    ],
    groups: [],
    ladder: [
      { from: 8, to: 10, price: 98_000 },
      { from: 5, to: 7, price: 101_500 },
      { from: 1, to: 4, price: 105_000 },
    ],
  },
  {
    slug: 'merkato',
    no: '04',
    name: { en: 'Merkato', am: 'መርካቶ' },
    tone: 'paper',
    soon: true,
    status: { en: 'Coming soon', am: 'በቅርብ ቀን' },
    offers: [],
    groups: [],
    note: {
      en: 'Details are not out yet. Call to ask.',
      am: 'ዝርዝር መረጃው ገና አልወጣም። ለመጠየቅ ይደውሉ።',
    },
  },
]

export const getProject = (slug?: string) => projects.find((p) => p.slug === slug)
