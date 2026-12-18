// node scripts/check-quiz-corrections.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const root = path.join(__dirname, '..');
const corrections = JSON.parse(fs.readFileSync(path.join(root, 'assets/data/quiz-corrections.json'), 'utf8'));
const source = fs.readFileSync(path.join(root, 'assets/js/unit-firebase.js'), 'utf8');
const tick = () => new Promise(resolve => setImmediate(resolve));

async function render(unit, fail = false, teacher = false) {
  const ids = Object.keys(corrections.questions).filter(id => id.startsWith('u' + unit) && /^u\d+[qe]\d+$/.test(id));
  const fixture = { mcq: [], essay: [] };
  ids.forEach(id => fixture[id.includes('e') ? 'essay' : 'mcq'].push({
    id, q: '舊題幹 ' + id, options: ['A. 原選項', 'B. 原選項', 'C. 原選項', 'D. 原選項'], answer: 'B', explain: '舊解析'
  }));
  fixture.mcq.push({ id: 'unreviewed', q: '待釐清題保持原文', options: ['A. 不變', 'B. 不變'], answer: 'A' });
  const before = JSON.stringify(fixture);
  const box = { innerHTML: '' };
  const slots = fixture.essay.map(e => ({ innerHTML: '', textContent: '', dataset: { revised: String(!!corrections.questions[e.id]) } }));
  const ordinarySlot = { innerHTML: '', dataset: { revised: 'false' } };
  slots.push(ordinarySlot);
  let ready, auth;
  const context = {
    console, Promise, fetch: () => Promise.resolve({ ok: !fail, json: () => Promise.resolve(corrections) }),
    FL_COL_QUIZ_PUBLIC: 'public', FL_COL_ESSAYS: 'essays',
    document: {
      addEventListener: (event, cb) => { ready = cb; },
      getElementById: id => id === 'fl-quiz' ? box : null,
      querySelectorAll: () => slots
    },
    window: { UNIT_ID: unit, flOnAuth: cb => { auth = cb; }, fbDb: {
      collection: name => ({ doc: () => ({ get: () => Promise.resolve({ exists: true, data: () => name === 'public' ? fixture : {
        blocks: slots.map(() => ({ points: ['尚未校訂的教師要點'] }))
      } }) }) })
    } }
  };
  vm.runInNewContext(source, context);
  ready();
  if (teacher) auth({ teacher: true });
  await tick(); await tick(); await tick();
  assert.equal(JSON.stringify(fixture), before, '不可修改Firestore原始物件');
  return { html: box.innerHTML, slots, ordinarySlot };
}
(async () => {
  assert.equal(Object.keys(corrections.questions).length, 12);
  assert.equal(corrections.questions.u5q1.answer, 'D');
  assert.equal(corrections.questions.u5q1.options[3], 'D. 114年8月18日');
  assert.equal(corrections.questions.u6q2, undefined, '待釐清題不套用修正');
  for (const unit of [1, 2, 3, 4, 5, 6, 8]) {
    const { html } = await render(unit);
    for (const [id, patch] of Object.entries(corrections.questions)) {
      if (!id.startsWith('u' + unit)) continue;
      if (patch.q) assert(html.includes(patch.q), id + ' 題幹未套用');
      if (patch.explain) assert(html.includes(patch.explain), id + ' 解析未套用');
      if (patch.answer) {
        assert.equal(patch.options.length, 4);
        assert(html.includes("'" + patch.answer + "')"), id + ' 批改答案未套用');
      }
    }
    assert(html.includes('待釐清題保持原文'));
  }
  const failed = await render(3, true);
  assert(failed.html.includes('練習題載入失敗'));
  assert(!failed.html.includes('舊題幹'));
  const teacher = await render(6, false, true);
  assert(teacher.slots[0].textContent.includes('待同步複核'));
  assert(!teacher.slots[0].innerHTML.includes('尚未校訂'));
  assert(teacher.ordinarySlot.innerHTML.includes('尚未校訂的教師要點'));
  console.log('PASS: 12題修正、造林日期與答案一致、待釐清題保留、載入失敗不呈現舊題、教師新舊題隔離、原始資料不變');
})().catch(e => { console.error(e); process.exitCode = 1; });
