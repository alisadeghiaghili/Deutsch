<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { downloadText, todayStamp, verbsTsv, wordsTsv } from './anki.js'

const props = defineProps({
  // 'words' = vocabulary trainer (article/plural drills), 'verbs' = form trainer
  kind: { type: String, default: 'words' },
})

const LEVELS = ['A1', 'A2', 'B1', 'B2']
const STORE_KEY = 'deutsch-trainer-v1'

const loaders = import.meta.glob('../data/*.json')

const level = ref('A1')
const deck = ref(null)
const mode = ref(props.kind === 'words' ? 'article' : 'praeteritum')
const queue = ref([])
const input = ref('')
const verdict = ref(null)
const session = reactive({ seen: 0, correct: 0 })
const progress = reactive(loadProgress())
const reviewMissed = ref(false)

function loadProgress() {
  try {
    return JSON.parse(localStorage.getItem(STORE_KEY)) ?? {}
  } catch {
    return {}
  }
}

function saveProgress() {
  localStorage.setItem(STORE_KEY, JSON.stringify(progress))
}

function cardKey(card) {
  return `${level.value}|${card.de}`
}

function recordFor(card) {
  return progress[cardKey(card)] ?? null
}

function sourceCards() {
  if (!deck.value) return []
  const all = props.kind === 'words' ? deck.value.words : deck.value.verbs
  if (!reviewMissed.value) return all
  // review mode: only cards with at least one recorded miss
  return all.filter((card) => {
    const rec = recordFor(card)
    return rec && rec.wrong > 0
  })
}

function eligible(card) {
  if (props.kind === 'words') {
    if (mode.value === 'article') {
      return ['der', 'die', 'das'].includes((card.article || '').toLowerCase())
    }
    return !!card.plural && card.plural !== '—'
  }
  if (mode.value === 'praeteritum') return !!card.praeteritum
  return !!card.perfekt
}

const eligibleCount = computed(() => sourceCards().filter(eligible).length)

function shuffle(cards) {
  const out = cards.slice()
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[out[i], out[j]] = [out[j], out[i]]
  }
  return out
}

function rebuildQueue() {
  queue.value = shuffle(sourceCards().filter(eligible))
  verdict.value = null
  input.value = ''
  session.seen = 0
  session.correct = 0
}

async function loadDeck() {
  const loader = loaders[`../data/${level.value}.json`]
  deck.value = loader ? await loader() : null
  rebuildQueue()
}

watch(level, loadDeck)
watch(mode, rebuildQueue)
watch(reviewMissed, rebuildQueue)
onMounted(loadDeck)

function resetProgress() {
  if (!window.confirm('Delete all saved trainer progress in this browser?')) return
  for (const key of Object.keys(progress)) delete progress[key]
  saveProgress()
  rebuildQueue()
}

function expectedFor(card) {
  if (props.kind === 'words') {
    return mode.value === 'article' ? card.article : card.plural
  }
  return mode.value === 'praeteritum' ? card.praeteritum : card.perfekt
}

function normalize(text) {
  return String(text)
    .toLowerCase()
    .replace(/ä/g, 'ae')
    .replace(/ö/g, 'oe')
    .replace(/ü/g, 'ue')
    .replace(/ß/g, 'ss')
    .replace(/\s+/g, ' ')
    .trim()
}

function isCorrect(given, expected) {
  const a = normalize(given)
  return a.length > 0 && a === normalize(expected)
}

function check() {
  const card = queue.value[0]
  if (!card || (verdict.value && verdict.value.ok)) return
  const expected = expectedFor(card)
  const ok = isCorrect(input.value, expected)
  const key = cardKey(card)
  const rec = progress[key] ?? (progress[key] = { seen: 0, wrong: 0, last: '', ts: '' })
  rec.seen += 1
  rec.ts = new Date().toISOString()
  session.seen += 1
  if (ok) {
    rec.last = 'ok'
    session.correct += 1
    verdict.value = { ok: true }
    saveProgress()
    window.setTimeout(() => {
      if (verdict.value && verdict.value.ok) advance()
    }, 650)
  } else {
    rec.wrong += 1
    rec.last = 'bad'
    verdict.value = { ok: false, expected }
    saveProgress()
  }
}

function advance() {
  queue.value.shift()
  input.value = ''
  verdict.value = null
}

function nextAfterWrong() {
  if (verdict.value && !verdict.value.ok) {
    queue.value.push(queue.value.shift()) // re-drill the missed card later
    advance()
  }
}

function skip() {
  if (!queue.value.length) return
  queue.value.push(queue.value.shift())
  input.value = ''
  verdict.value = null
}

const stats = computed(() => {
  let practiced = 0
  let missed = 0
  for (const card of sourceCards()) {
    const rec = recordFor(card)
    if (rec && rec.seen > 0) {
      practiced += 1
      if (rec.wrong > 0) missed += 1
    }
  }
  return { practiced, missed }
})

function exportAnki(scope) {
  const entries = sourceCards()
    .map((card) => ({ card, rec: recordFor(card) }))
    .filter(({ rec }) => rec && rec.seen > 0 && (scope === 'all' || rec.wrong > 0))
  if (!entries.length) return
  const kindLabel = props.kind === 'words' ? 'vocabulary' : 'verbs'
  const text =
    props.kind === 'words' ? wordsTsv(level.value, entries) : verbsTsv(level.value, entries)
  downloadText(`deutsch-${level.value}-${kindLabel}-${scope}-${todayStamp()}.tsv`, text)
}

function onEnter() {
  if (verdict.value && !verdict.value.ok) nextAfterWrong()
  else check()
}
</script>

<template>
  <div class="trainer">
    <div class="controls">
      <label>
        Level
        <select v-model="level">
          <option v-for="l in LEVELS" :key="l" :value="l">{{ l }}</option>
        </select>
      </label>
      <label>
        Drill
        <select v-model="mode">
          <template v-if="kind === 'words'">
            <option value="article">Article — type der/die/das</option>
            <option value="plural">Plural — type the full plural</option>
          </template>
          <template v-else>
            <option value="praeteritum">Präteritum</option>
            <option value="perfekt">Perfekt (full form)</option>
          </template>
        </select>
      </label>
      <label class="check">
        <input v-model="reviewMissed" type="checkbox" />
        Review missed only
      </label>
      <button type="button" class="ghost" @click="rebuildQueue">New session</button>
      <button type="button" class="ghost" @click="resetProgress">Reset progress</button>
    </div>

    <p v-if="!deck" class="muted">Loading deck…</p>

    <div v-else-if="!queue.length" class="done">
      <p v-if="reviewMissed && !stats.missed">
        <strong>No missed cards yet.</strong>
        Practice a session first — cards you miss are re-queued here automatically.
      </p>
      <p v-else>
        <strong>Session complete.</strong>
        {{ session.seen }} answers, {{ session.correct }} correct.
      </p>
      <div class="export-row">
        <button type="button" @click="exportAnki('all')">
          Export practiced cards → Anki TSV
        </button>
        <button type="button" @click="exportAnki('missed')">
          Export missed cards → Anki TSV
        </button>
      </div>
      <p class="muted">
        Practiced so far: {{ stats.practiced }} · Missed at least once: {{ stats.missed }}
      </p>
    </div>

    <div v-else class="card-area">
      <p class="prompt">{{ queue[0].de }}</p>
      <p class="gloss">
        <span>{{ queue[0].en }}</span>
        <span class="sep">·</span>
        <span dir="rtl" lang="fa">{{ queue[0].fa }}</span>
      </p>
      <p v-if="kind === 'verbs'" class="hint">
        {{ queue[0]['class'] }}<template
          v-if="queue[0].frame && queue[0].frame !== '—'"
        >
          · {{ queue[0].frame }}</template
        >
      </p>

      <input
        v-model="input"
        class="answer"
        type="text"
        autocomplete="off"
        spellcheck="false"
        placeholder="Type the answer, then press Enter"
        @keyup.enter="onEnter"
      />

      <p v-if="verdict" class="verdict" :class="verdict.ok ? 'ok' : 'bad'">
        <template v-if="verdict.ok">Richtig ✓</template>
        <template v-else>Expected: <strong>{{ verdict.expected }}</strong></template>
      </p>
      <p v-if="verdict && kind === 'verbs' && queue[0].example" class="example">
        {{ queue[0].example }}
      </p>

      <div class="actions">
        <button v-if="!(verdict && !verdict.ok)" type="button" @click="check">Check</button>
        <button v-else type="button" @click="nextAfterWrong">Next (card re-queued)</button>
        <button type="button" class="ghost" @click="skip">Skip</button>
      </div>

      <p class="stats-line">
        Session: {{ session.correct }}/{{ session.seen }} ·
        Drilled: {{ stats.practiced }}/{{ eligibleCount }} ·
        Missed: {{ stats.missed }}
      </p>
    </div>

    <details class="import-help">
      <summary>How to import the TSV into Anki</summary>
      <ol>
        <li>
          Create (or reuse) an Anki note type whose fields match the export columns in order —
          for vocabulary: German, English, Persian, Gender, Article, Plural, Cases.
        </li>
        <li>
          In Anki: <em>File → Import</em>, pick the exported <code>.tsv</code> file.
        </li>
        <li>
          Anki 2.1.54+ reads the file headers and presets the deck
          (<code>Deutsch::&lt;level&gt;::…</code>) and per-card tags
          (<code>missed</code>, <code>wrong:N</code>, <code>seen:YYYY-MM-DD</code>).
        </li>
        <li>
          Check the field-mapping preview, then import. Filter with <code>tag:missed</code> to
          study your personal error deck.
        </li>
      </ol>
    </details>
  </div>
</template>

<style scoped>
.trainer {
  max-width: 42rem;
}
.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: end;
  margin-bottom: 1rem;
}
.controls label {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  font-size: 0.85rem;
}
.controls label.check {
  flex-direction: row;
  align-items: center;
  gap: 0.4rem;
  padding-bottom: 0.4rem;
  cursor: pointer;
}
.controls select {
  padding: 0.3rem 0.4rem;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  background: var(--vp-c-bg);
  color: inherit;
}
.card-area {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  padding: 1.25rem;
}
.prompt {
  font-size: 1.6rem;
  font-weight: 600;
  margin: 0 0 0.25rem;
}
.gloss {
  margin: 0 0 0.5rem;
  color: var(--vp-c-text-2);
}
.gloss .sep {
  margin: 0 0.4rem;
}
.hint {
  font-size: 0.8rem;
  color: var(--vp-c-text-3);
  margin: 0 0 0.75rem;
}
.answer {
  width: 100%;
  padding: 0.5rem 0.65rem;
  font-size: 1rem;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  background: var(--vp-c-bg);
  color: inherit;
}
.verdict {
  margin: 0.6rem 0 0;
  font-weight: 600;
}
.verdict.ok {
  color: var(--vp-c-green-1);
}
.verdict.bad {
  color: var(--vp-c-red-1);
}
.example {
  font-style: italic;
  color: var(--vp-c-text-2);
  margin: 0.35rem 0 0;
}
.actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.9rem;
}
.actions button,
.done button {
  padding: 0.4rem 0.9rem;
  border-radius: 6px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-brand-1);
  color: #fff;
  cursor: pointer;
}
button.ghost {
  background: transparent;
  color: inherit;
}
.stats-line {
  font-size: 0.8rem;
  color: var(--vp-c-text-3);
  margin-top: 0.9rem;
}
.muted {
  color: var(--vp-c-text-2);
}
.done .export-row {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin: 0.75rem 0;
}
.import-help {
  margin-top: 1.5rem;
  font-size: 0.85rem;
}
</style>