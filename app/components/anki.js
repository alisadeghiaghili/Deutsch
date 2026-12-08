// Anki TSV export helpers (Anki 2.1.54+ file headers).
//
// Headers used: #separator, #html, #deck, #columns (names separated by the
// field separator), #tags column (per-note tags live in the last column).

function clean(value) {
  return String(value ?? '')
    .replace(/[\t\r\n]+/g, ' ')
    .trim()
}

function tagsFor(level, kind, rec) {
  const tags = [`deutsch::${level}::${kind}`]
  if (rec && rec.wrong > 0) {
    tags.push('missed', `wrong:${rec.wrong}`)
  }
  if (rec && rec.ts) {
    tags.push(`seen:${rec.ts.slice(0, 10)}`)
  }
  return tags.join(' ')
}

function buildTsv({ deck, columns, rows }) {
  const lines = [
    '#separator:tab',
    '#html:false',
    `#deck:${deck}`,
    `#columns:${columns.join('\t')}`,
    `#tags column:${columns.length}`,
  ]
  for (const row of rows) {
    lines.push([...row.fields.map(clean), clean(row.tags)].join('\t'))
  }
  return lines.join('\n') + '\n'
}

// entries: [{ card, rec }] where rec is the localStorage progress record
export function wordsTsv(level, entries) {
  const columns = [
    'German',
    'English',
    'Persian',
    'Gender',
    'Article',
    'Plural',
    'Cases',
    'Tags',
  ]
  const rows = entries.map(({ card, rec }) => ({
    fields: [card.de, card.en, card.fa, card.gender, card.article, card.plural, card.cases],
    tags: tagsFor(level, 'vocabulary', rec),
  }))
  return buildTsv({ deck: `Deutsch::${level}::Vocabulary`, columns, rows })
}

export function verbsTsv(level, entries) {
  const columns = [
    'German',
    'English',
    'Persian',
    'Präteritum',
    'Perfekt',
    'Auxiliary',
    'Class',
    'Frame',
    'Example',
    'Tags',
  ]
  const rows = entries.map(({ card, rec }) => ({
    fields: [
      card.de,
      card.en,
      card.fa,
      card.praeteritum,
      card.perfekt,
      card.aux,
      card['class'],
      card.frame,
      card.example,
    ],
    tags: tagsFor(level, 'verbs', rec),
  }))
  return buildTsv({ deck: `Deutsch::${level}::Verbs`, columns, rows })
}

export function downloadText(filename, text) {
  const blob = new Blob([text], { type: 'text/tab-separated-values;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  document.body.appendChild(anchor)
  anchor.click()
  anchor.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export function todayStamp() {
  return new Date().toISOString().slice(0, 10)
}