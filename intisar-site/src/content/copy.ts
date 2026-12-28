import type { L } from '../lib/lang'

/**
 * All the words on the site, English and Amharic side by side.
 * In headline lines, [[word]] gets the orange marker.
 * The Amharic is written to be read aloud, not translated word for word.
 */

export const nav = {
  home: { en: 'Home', am: 'መነሻ' },
  projects: { en: 'Projects', am: 'ፕሮጀክቶች' },
  about: { en: 'About', am: 'ስለ እኔ' },
  contact: { en: 'Contact', am: 'ያግኙኝ' },
  menu: { en: 'Menu', am: 'ማውጫ' },
  close: { en: 'Close', am: 'ዝጋ' },
} satisfies Record<string, L>

export const cta = {
  call: { en: 'Call Intisar', am: 'ለኢንቲሳር ይደውሉ' },
  callShort: { en: 'Call', am: 'ይደውሉ' },
  projects: { en: 'See the projects', am: 'ፕሮጀክቶቹን ይመልከቱ' },
  details: { en: 'See details', am: 'ዝርዝሩን ይመልከቱ' },
  tiktok: { en: 'Open TikTok', am: 'ቲክቶክን ይክፈቱ' },
  whatsapp: { en: 'WhatsApp', am: 'ዋትስአፕ' },
  allProjects: { en: 'All projects', am: 'ሁሉም ፕሮጀክቶች' },
  next: { en: 'Next project', am: 'ቀጣይ ፕሮጀክት' },
  home: { en: 'Back to home', am: 'ወደ መነሻ ይመለሱ' },
} satisfies Record<string, L>

/** "Call about Piassa": the word order differs between the two languages. */
export const callAbout = {
  en: (name: string) => `Call about ${name}`,
  am: (name: string) => `ስለ ${name} ለመጠየቅ ይደውሉ`,
}

export const hero = {
  eyebrow: { en: 'Real estate · Addis Ababa', am: 'ሪል እስቴት · አዲስ አበባ' },
  lines: {
    en: ['Talk to me', '[[before you buy.]]'],
    am: ['ከመግዛትዎ በፊት', '[[ያናግሩኝ።]]'],
  },
  statLabel: {
    en: 'homes sold with Emarosh Real Estate',
    am: 'ቤቶችን ከ Emarosh ሪል እስቴት ጋር ሸጫለሁ',
  },
  photoAlt: {
    en: 'Intisar, a real estate agent in Addis Ababa, smiling',
    am: 'ኢንቲሳር፣ በአዲስ አበባ የሪል እስቴት አማካሪ',
  },
}

export const projectsCopy = {
  title: { en: ['The [[projects.]]'], am: ['[[ፕሮጀክቶች]]'] },
  lead: {
    en: 'Sizes, prices and payment terms, in plain numbers.',
    am: 'ስፋት፣ ዋጋ እና የክፍያ ሁኔታ በግልጽ ቁጥር።',
  },
  disclaimer: {
    en: 'Prices and details can change. Call to confirm before you decide.',
    am: 'ዋጋና ዝርዝር መረጃ ሊለወጥ ይችላል። ከመወሰንዎ በፊት ደውለው ያረጋግጡ።',
  },
  where: { en: 'Where', am: 'አድራሻ' },
  building: { en: 'Building', am: 'ግንባታ' },
  payment: { en: 'Payment', am: 'ክፍያ' },
  down: { en: 'down payment', am: 'ቅድመ ክፍያ' },
  rest: { en: 'the rest, over 3 years', am: 'ቀሪው፣ በ3 ዓመት ውስጥ' },
  restShort: { en: 'the rest over 3 years', am: 'ቀሪው በ3 ዓመት ውስጥ' },
  example: { en: 'Example on the starting price', am: 'በመነሻ ዋጋው ላይ ምሳሌ' },
  exampleDown: { en: 'birr down', am: 'ብር ቅድመ ክፍያ' },
  exampleRest: { en: 'birr over 3 years', am: 'ብር በ3 ዓመት ውስጥ' },
  ladderTitle: { en: 'Price by floor', am: 'ዋጋ እንደ ፎቁ' },
  floor: { en: 'Floor', am: 'ፎቅ' },
  floors: { en: 'Floors', am: 'ፎቅ' },
  calcTitle: { en: 'Work out a price', am: 'ዋጋውን ያስሉ' },
  calcSize: { en: 'Size in m²', am: 'ስፋት በካሬ ሜትር' },
  calcResult: { en: 'Estimate', am: 'ግምታዊ ዋጋ' },
  calcNote: {
    en: 'Size × price per m². Call to confirm.',
    am: 'ስፋት × የካሬ ሜትር ዋጋ። ለማረጋገጥ ይደውሉ።',
  },
  birr: { en: 'birr', am: 'ብር' },
  perM2: { en: 'birr per m²', am: 'ብር በካሬ ሜትር' },
  sketchNote: { en: 'Drawing · not the real building', am: 'ንድፍ ሥዕል · እውነተኛው ሕንፃ አይደለም' },
  photoSlot: { en: 'A real photo goes here', am: 'A real photo goes here' },
  photoSlotNote: {
    en: 'Draft note for Mikiyas. Visitors will not see this box.',
    am: 'Draft note for Mikiyas. Visitors will not see this box.',
  },
}

export const ask = {
  title: { en: ['Before you buy,', '[[ask.]]'], am: ['ከመግዛትዎ በፊት', '[[ይጠይቁ።]]'] },
  items: [
    {
      q: { en: 'What is the full price?', am: 'ሙሉ ዋጋው ስንት ነው?' },
      a: {
        en: 'Per square metre, and for the whole home.',
        am: 'በካሬ ሜትር፣ እና ለሙሉ ቤቱ።',
      },
    },
    {
      q: { en: 'How do I pay?', am: 'ክፍያው እንዴት ነው?' },
      a: {
        en: 'The down payment, and how long you have for the rest.',
        am: 'ቅድመ ክፍያው፣ እና ቀሪውን ለመክፈል ያለዎት ጊዜ።',
      },
    },
    {
      q: { en: 'How far is the building?', am: 'ግንባታው የት ደርሷል?' },
      a: {
        en: 'What is built today, and when you get the keys.',
        am: 'ዛሬ ያለበት ደረጃ፣ እና ቁልፍ የሚረከቡበት ጊዜ።',
      },
    },
    {
      q: { en: 'Which floor, what size?', am: 'የትኛው ፎቅ፣ ስንት ካሬ?' },
      a: {
        en: 'The price changes with the floor and the size.',
        am: 'ዋጋው እንደ ፎቁ እና እንደ ስፋቱ ይለያያል።',
      },
    },
  ],
  close: {
    en: 'I answer all four on one call.',
    am: 'አራቱንም በአንድ ስልክ እመልስልዎታለሁ።',
  },
}

export const tiktok = {
  title: { en: ['Follow me', 'on [[TikTok.]]'], am: ['በቲክቶክ', '[[ይከተሉኝ።]]'] },
}

/**
 * The drawings on the project cards. Three are made from photographs published under
 * Creative Commons licences, which ask for these credits. Names and licences stay in
 * Latin letters in both languages.
 */
export const artCredits = {
  title: { en: 'Picture credits', am: 'የሥዕሎቹ ምንጭ' },
  lead: {
    en: 'The drawings on the cards are made from these photographs:',
    am: 'በካርዶቹ ላይ ያሉት ሥዕሎች ከእነዚህ ፎቶግራፎች የተሠሩ ናቸው፦',
  },
  items: [
    {
      what: { en: 'Menelik II statue', am: 'የዳግማዊ ምኒልክ ሐውልት' },
      by: 'VBzi',
      photo: 'https://en.wikipedia.org/wiki/File:Menelik_II_Addis_Abeba.jpg',
      licence: 'CC BY 2.0',
      licenceUrl: 'https://creativecommons.org/licenses/by/2.0/',
    },
    {
      what: { en: 'Steam engine', am: 'የእንፋሎት ሞተር' },
      by: 'Geni',
      photo: 'https://en.wikipedia.org/wiki/File:General_Purpose_Engine_BJ_7155_GDSF.JPG',
      licence: 'CC BY-SA 4.0',
      licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0/',
    },
    {
      what: { en: 'Grand Anwar Mosque', am: 'ታላቁ አንዋር መስጊድ' },
      by: 'Gangaddis',
      photo: 'https://en.wikipedia.org/wiki/File:Anwar_Grand_Mosque.jpg',
      licence: 'CC BY-SA 4.0',
      licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0/',
    },
  ],
  same: {
    en: 'The drawings are shared under the same licences.',
    am: 'ሥዕሎቹም በተመሳሳይ ፈቃድ ቀርበዋል።',
  },
  own: {
    en: 'The steam engine is not the one Sebara Babur is named after. The Bethel signpost is our own drawing, not a real sign.',
    am: 'የእንፋሎት ሞተሩ ሰባራ ባቡር የተሰየመበት አይደለም። የቤቴል ምልክት ሰሌዳ የራሳችን ሥዕል ነው፤ እውነተኛ ሰሌዳ አይደለም።',
  },
}

export const footer = {
  lines: {
    en: ['Thinking of buying?', '[[Call me first.]]'],
    am: ['ለመግዛት እያሰቡ ነው?', '[[መጀመሪያ ይደውሉልኝ።]]'],
  },
  works: {
    en: 'Intisar works with Emarosh Real Estate.',
    am: 'ኢንቲሳር ከ Emarosh ሪል እስቴት ጋር ትሠራለች።',
  },
  city: { en: 'Addis Ababa', am: 'አዲስ አበባ' },
}

export const about = {
  lines: {
    en: ['I help people', '[[buy homes]]', 'in Addis Ababa.'],
    am: ['በአዲስ አበባ', '[[ቤት እንዲገዙ]]', 'አግዝዎታለሁ።'],
  },
  body: {
    en: 'I’m Intisar. I work with Emarosh Real Estate, and I have sold 50+ homes with them. If you are thinking about buying, talk to me first.',
    am: 'ኢንቲሳር እባላለሁ። ከ Emarosh ሪል እስቴት ጋር እሠራለሁ፤ ከ50 በላይ ቤቶችንም ሸጫለሁ። ቤት ለመግዛት እያሰቡ ከሆነ መጀመሪያ እኔን ያናግሩኝ።',
  },
  facts: [
    {
      k: { en: 'Works with', am: 'አብሬ የምሠራው' },
      v: { en: 'Emarosh Real Estate', am: 'Emarosh ሪል እስቴት' },
    },
    { k: { en: 'Homes sold', am: 'የሸጥኳቸው ቤቶች' }, v: { en: '50+', am: '50+' } },
    { k: { en: 'City', am: 'ከተማ' }, v: { en: 'Addis Ababa', am: 'አዲስ አበባ' } },
  ],
}

export const contact = {
  lines: {
    en: ['Call me.', '[[Ask anything.]]'],
    am: ['ይደውሉልኝ።', '[[የፈለጉትን ይጠይቁ።]]'],
  },
  phone: { en: 'Phone', am: 'ስልክ' },
  tiktok: { en: 'TikTok', am: 'ቲክቶክ' },
  whatsapp: { en: 'WhatsApp', am: 'ዋትስአፕ' },
  whatsappCta: { en: 'Send a message', am: 'መልእክት ይላኩ' },
}

export const notFound = {
  lines: { en: ['This page', 'is [[not here.]]'], am: ['ይህ ገጽ', '[[የለም።]]'] },
}
