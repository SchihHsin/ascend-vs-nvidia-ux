// Local demonstration only: each example is readable without running it.
for (const demo of document.querySelectorAll('.proposal-demo')) {
  const output = demo.querySelector('.demo-response');
  const current = demo.querySelector('.demo-current');
  const progress = demo.querySelector('.demo-progress');
  const state = demo.querySelector('[data-step-state]');
  const start = state?.textContent;
  const initialProgress = progress.textContent;
  const initial = output.textContent;
  const cases = Array.from(demo.querySelectorAll('.demo-cases > li'));
  const defaults = Array.from(current.querySelectorAll('dl > div'));
  function preview(selected) {
    for (const item of cases) item.classList.toggle('is-previewed', item === selected);
    const result = selected?.querySelector('.demo-result') || selected?.querySelector('.demo-expected');
    // Each case starts from the same example: a different branch must not inherit its fields.
    const fields = new Map();
    for (const row of [...defaults, ...(selected?.querySelectorAll('dl > div') || [])]) {
      fields.set(row.querySelector('dt').textContent, row);
    }
    current.replaceChildren();
    if (fields.size) {
      const list = document.createElement('dl');
      for (const row of fields.values()) list.append(row.cloneNode(true));
      current.append(list);
    }
    if (state) state.textContent = selected ? selected.querySelector('.demo-state').textContent : start;
    progress.textContent = selected ? (cases.indexOf(selected) + 1) + ' / ' + cases.length + '　' +
      selected.querySelector('.demo-action').textContent : initialProgress;
    output.textContent = result ? result.textContent.trim() : initial;
    output.parentElement.classList.toggle('is-previewed', Boolean(selected));
  }
  for (const item of cases) {
    item.querySelector('.demo-action').addEventListener('click', () => preview(item));
  }
  demo.querySelector('.demo-reset').addEventListener('click', () => preview(null));
}
