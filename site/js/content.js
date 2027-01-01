// Turns the compiled course into words, sentences and the path.
// Word ids never change, because saved progress refers to them. Words that look alike in romaji differ only in their id.
const LEVELS = [
  { name: ['Первые слова', 'First words'], season: ['Весна', 'Spring'], text: ['Снег ещё лежит на ветке, а слива уже цветёт.', 'Snow still lies on the branch, and the plum is already in bloom.'], units: 'u1 u2 u3 u4 u5 u6 u7 u8' }
];
const NEXT_LEVEL = ['Дальше будет лето: цикады, зной, фонари над рекой. Этот уровень ещё не нарисован.', 'Summer comes next: cicadas, heat, lanterns over the river. That level is not painted yet.'];
LEVELS.forEach((l, level) => l.units.split(' ').forEach(id => { UNITS.find(u => u.id === id).level = level; }));

const WORDS = {}, SENTENCES = [], NODES = [];
const plain = s => s.toLowerCase().replace(/[,.?!]/g, '');
const tokensOf = s => s.ro.replace(/[,.?!]/g, '').split(' ');
UNITS.forEach((u, ui) => {
  u.nodes = u.lessons.map((l, li) => {
    for (const w of l.words) WORDS[w.id] = { ...w, unit: ui, level: u.level };
    return { id: `${u.id}-l${li + 1}`, kind: 'lesson', unit: ui, title: l.title, words: l.words.map(w => w.id), sentences: [] };
  });
  u.words = u.nodes.flatMap(n => n.words);
  u.sentences = u.sentences.map(s => SENTENCES.push({ ...s, unit: ui }) - 1);
  // A sentence joins the first lesson by which every word of this unit that it uses has been met.
  for (const i of u.sentences) {
    const used = tokensOf(SENTENCES[i]).map(t => t.toLowerCase());
    u.nodes[u.nodes.reduce((m, n, k) => n.words.some(w => used.includes(plain(WORDS[w].ro))) ? k : m, 0)].sentences.push(i);
  }
  u.nodes.push({ id: `${u.id}-x`, kind: 'exam', unit: ui, title: ['Проверка', 'Quiz'], words: u.words, sentences: u.sentences });
  NODES.push(...u.nodes);
});
const WORD_BY_FORM = {}; // "mizu" -> id, for the single-word entries
for (const w of Object.values(WORDS)) if (!w.ro.includes(' ')) WORD_BY_FORM[plain(w.ro)] ||= w.id;
