// 用法：node verify.mjs （Node.js 18+；无外部依赖）
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const report = JSON.parse(readFileSync(new URL('./records.json', import.meta.url), 'utf8'));
const sum = xs => xs.reduce((a,b) => a+b,0);
const runs = report.tasks.flatMap(task=>task.runs);
assert.equal(new Set(runs.map(r=>r.id)).size, 12);
assert.equal(report.tasks.length, 6);
const seen = [];
for (const task of report.tasks) {
  assert.deepEqual(task.runs.map(r=>r.method), ['现行','改进']);
  for (const r of task.runs) {
    assert.equal(r.draft.claims.length, 2);
    for (const x of [r.draft, r.review]) {
      assert.equal(Date.parse(x.end) - Date.parse(x.start), x.ms);
      assert(x.ms > 0);
    }
    assert(Date.parse(r.review.start) >= Date.parse(r.draft.end));
    assert.equal(r.totalMs, r.draft.ms + r.review.ms);
    for (const v of [r.review, r.secondReview]) {
      assert.equal(v.keep.length, 2);
      assert(v.keep.concat(v.actionOK).every(k=>typeof k === 'boolean'));
    }
    assert(r.review.actionOK && r.review.keep.every(Boolean) && !r.review.major, '若初审未通过，必须增计初审返修及复审时长。');
    if (!r.secondReview.actionOK) assert(r.revision?.accepted && r.revision.action);
  }
  const [a,b] = task.runs.map(r=>r.totalMs);
  seen.push(b<a);
  console.log(task.name, a, '→', b, 'ms，变化', b-a, 'ms');
}
const totals = [0,1].map(index=>{
  const g=report.tasks.map(t=>t.runs[index]);
  const ms=sum(g.map(r=>r.totalMs));
  console.log(g[0].method, {
    draftMs: sum(g.map(r=>r.draft.ms)), reviewMs:sum(g.map(r=>r.review.ms)),
    totalMs:ms, meanSeconds:ms/6000,
    claimsRetained:sum(g.map(r=>r.review.keep.filter(Boolean).length)),
    actionsAccepted:g.filter(r=>r.review.actionOK).length, major:g.filter(r=>r.review.major).length,
    claimsRechecked:sum(g.map(r=>r.secondReview.keep.filter(Boolean).length)),
    actionsRechecked:g.filter(r=>r.secondReview.actionOK).length,
    fixes:g.filter(r=>r.revision).map(r=>r.id)
  });
  return ms;
});
console.log('改进更快',seen.filter(Boolean).length,'/ 6；处理时间变化',((totals[1]/totals[0]-1)*100).toFixed(2)+'%');
