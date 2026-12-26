// node replay.cjs <输出目录>；仅操作两份报告内的我方模拟拓扑，不连接设备。
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const runtime = path.join(require('node:os').homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const { chromium } = require(process.env.PLAYWRIGHT_PATH || (fs.existsSync(runtime) ? runtime : 'playwright'));
const root = path.resolve(__dirname, '../../..');
const chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const labels = ['B→H2 出口', 'B→S', 'S→A', 'A→H1'];
const cases = [
  {
    name: 'A', file: 'a-v1.html', hash: 'start', panel: '#start > .box',
    detail: '#port', attr: 'data-id', keys: ['bh', 'bs', 'sa', 'ah'],
    titles: ['B → H2 出口', 'B → S', 'S → A', 'A → H1'],
    readings: [/队列峰值 88%.*PFC 未给/s, /B 发 \+32.*S 收 \+32/s, /S 发 \+9.*A 收 \+9/s, /A 发 \+5.*H1 未采/s],
    links: ['联看 B → S 发暂停口 ↗', '继续核对 S → A ↗', '查 A → H1 缺口 ↗', '回看 S → A ↗'],
    destinations: [1, 2, 3, 2]
  },
  {
    name: 'B', file: 'b-v2.html', hash: 'example', panel: '#example',
    detail: '#detail', attr: 'data-hop', keys: ['q', 'b', 's', 'a'],
    titles: ['叶 B · 面向 H2 的出口', '叶 B · 面向 S 的口', '脊 S · 面向 A 的口', '叶 A · 面向 H1 的口'],
    readings: [/出口队列占用峰值 88%/, /B Tx \+32.*Rx \+32/s, /S Tx \+9.*Rx \+9/s, /A Tx \+5.*H1 的 Rx 未采/s],
    links: ['核对 B 面向 S 的口 →', '查看 B 面向 H2 的出口 →', '回看 B 向 S 发送的帧 →', '回看 S 向 A 发送的帧 →'],
    destinations: [1, 0, 1, 2]
  }
];

async function replay(browser, spec, output) {
  const context = await browser.newContext({ offline: true, viewport: { width: 1440, height: 960 }, deviceScaleFactor: 1 });
  try {
    const page = await context.newPage();
    const source = 'reports/ict-competitive-analysis-compute-ops/' + spec.file;
    const errors = [];
    page.on('pageerror', err => errors.push(err.message));
    await page.goto(pathToFileURL(path.join(root, source)).href + '#' + spec.hash);
    const panel = page.locator(spec.panel);
    const detail = panel.locator(spec.detail);
    const nextButton = spec.detail + ' button';
    const selected = panel.locator('[' + spec.attr + '][aria-pressed="true"]');
    assert.equal(await panel.locator('[' + spec.attr + ']').count(), 4);
    assert.match(await panel.innerText(), /同一分钟.*优先级 3/);

    async function inspect(step) {
      assert.equal(await selected.count(), 1);
      assert.equal(await selected.getAttribute(spec.attr), spec.keys[step]);
      const title = await detail.locator('h3').innerText();
      const text = await detail.innerText();
      assert.equal(await detail.locator('button, a, [role="button"]').count(), 1);
      const next = await panel.locator(nextButton).innerText();
      assert.ok(title.endsWith(spec.titles[step]), title);
      assert.match(text, spec.readings[step]);
      assert.equal(next, spec.links[step]);
      return { hop: labels[step], title, text, next };
    }

    const rows = [];
    for (let i = 0; i < 4; i++) {
      const before = await inspect(i);
      const target = (i + 1) % 4;
      const direct = spec.destinations[i] === target;
      const selector = direct ? nextButton : '[' + spec.attr + '="' + spec.keys[target] + '"]';
      const button = panel.locator(selector);
      const buttonText = await button.innerText();
      await button.click();
      const after = await inspect(target);
      const id = spec.name + (i + 1);
      const screenshot = id + '.png';
      await panel.screenshot({ path: path.join(output, screenshot) });
      rows.push({
        id, source: source + '#' + spec.hash, before: before.hop, beforeNext: before.next,
        action: '点击' + (direct ? '详情' : '拓扑') + '「' + buttonText.replace(/\s+/g, ' ') + '」',
        selector: spec.panel + ' ' + selector, buttonText,
        feedback: '拓扑选中' + after.hop + '，详情显示「' + after.title + '」。',
        after: after.hop, detail: after.text, next: after.next, screenshot
      });
    }
    assert.deepEqual(errors, []);
    return rows;
  } finally {
    await context.close();
  }
}

async function main() {
  assert.ok(process.argv[2], '用法：node replay.cjs <输出目录>');
  const output = path.resolve(process.argv[2]);
  fs.mkdirSync(output, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || (fs.existsSync(chrome) ? chrome : undefined) });
  try {
    const rows = [];
    for (const spec of cases) rows.push(...await replay(browser, spec, output));
    fs.writeFileSync(path.join(output, 'trace.json'), JSON.stringify(rows, null, 2) + '\n');
    for (const row of rows) console.log(row.id, row.before, row.action, row.after);
  } finally {
    await browser.close();
  }
}
main().catch(err => { console.error(err); process.exitCode = 1; });
