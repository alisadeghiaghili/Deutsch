<script setup>
import { computed, onMounted, ref, watch } from 'vue'

const LEVELS = ['A1', 'A2', 'B1', 'B2']
const PAGE_SIZE = 50

const loaders = import.meta.glob('../data/*.json')

const level = ref('A1')
const deck = ref(null)
const query = ref('')
const shown = ref(PAGE_SIZE)

async function loadDeck() {
  const loader = loaders[`../data/${level.value}.json`]
  deck.value = loader ? await loader() : null
  shown.value = PAGE_SIZE
}

// Flexible umlaut matching: ue/oe/ae/ss accepted for ü/ö/ä/ß both ways.
function normalize(text) {
  return String(text ?? '')
    .toLowerCase()
    .replace(/ä/g, 'ae')
    .replace(/ö/g, 'oe')
    .replace(/ü/g, 'ue')
    .replace(/ß/g, 'ss')
}

const cards = computed(() => {
  if (!deck.value) return []
  const words = (deck.value.words ?? []).map((w) => ({
    kind: 'word',
    de: w.de,
    article: w.article && w.article !== '—' ? w.article : '',
    en: w.en,
    fa: w.fa,
    extra: w.plural && w.plural !== '—' ? w.plural : '',
  }))
  const verbs = (deck.value.verbs ?? []).map((v) => ({
    kind: 'verb',
    de: v.de,
    article: '',
    en: v.en,
    fa: v.fa,
    extra: v['class'] && v['class'] !== '—' ? v['class'] : '',
  }))
  return [...words, ...verbs]
})

const q = computed(() => normalize(query.value.trim()))

const filtered = computed(() => {
  if (!q.value || q.value.length < 2) return cards.value
  return cards.value.filter(
    (c) =>
      q.value.split(/\s+/).every((part) =>
        normalize(c.de).includes(part) ||
        normalize(c.en).includes(part) ||
        normalize(c.fa).includes(part),
      ),
  )
})

const visible = computed(() => filtered.value.slice(0, shown.value))

watch(level, loadDeck)
watch(query, () => {
  shown.value = PAGE_SIZE
})
onMounted(loadDeck)
</script>

<template>
  <div class="browser">
    <div class="controls">
      <label>
        Level
        <select v-model="level">
          <option v-for="l in LEVELS" :key="l" :value="l">{{ l }}</option>
        </select>
      </label>
      <label class="grow">
        Search
        <input
          v-model="query"
          type="search"
          placeholder="German, English, or Persian — e.g. Hund, dog, سگ"
          autocomplete="off"
        />
      </label>
    </div>

    <p v-if="!deck" class="muted">Loading corpus…</p>

    <template v-else>
      <p class="count muted">
        {{ filtered.length }} of {{ cards.length }} {{ level }} cards match<span
          v-if="q && q.length < 2"
        >
          (type at least two characters to filter)</span
        >.
      </p>

      <table v-if="visible.length">
        <thead>
          <tr>
            <th>German</th>
            <th>Type</th>
            <th>English</th>
            <th>Persian</th>
            <th>Plural / Class</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="card in visible" :key="card.kind + card.de">
            <td>
              <strong v-if="card.article">{{ card.article }} </strong>{{ card.de }}
            </td>
            <td class="kind">{{ card.kind }}</td>
            <td>{{ card.en }}</td>
            <td dir="rtl" lang="fa">{{ card.fa }}</td>
            <td>{{ card.extra || '—' }}</td>
          </tr>
        </tbody>
      </table>
      <p v-else class="muted">No matches. Try a shorter or different query.</p>

      <button v-if="filtered.length > shown" type="button" class="ghost" @click="shown += PAGE_SIZE">
        Show more ({{ filtered.length - shown }} remaining)
      </button>
    </template>
  </div>
</template>

<style scoped>
.browser {
  max-width: 60rem;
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
.controls label.grow {
  flex: 1;
  min-width: 16rem;
}
.controls select,
.controls input {
  padding: 0.35rem 0.5rem;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  background: var(--vp-c-bg);
  color: inherit;
  font-size: 0.95rem;
}
.count {
  font-size: 0.85rem;
  margin-bottom: 0.75rem;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}
th,
td {
  text-align: left;
  padding: 0.4rem 0.55rem;
  border-bottom: 1px solid var(--vp-c-divider);
  vertical-align: top;
}
th {
  color: var(--vp-c-text-2);
  font-weight: 600;
}
td[dir='rtl'] {
  text-align: right;
}
.kind {
  color: var(--vp-c-text-3);
  font-size: 0.8rem;
}
.muted {
  color: var(--vp-c-text-2);
}
button.ghost {
  margin-top: 0.75rem;
  padding: 0.4rem 0.9rem;
  border-radius: 6px;
  border: 1px solid var(--vp-c-divider);
  background: transparent;
  color: inherit;
  cursor: pointer;
}
</style>