// 只读走查：复用正文已授权的原图，截图序列不等于连续实操。
document.addEventListener("DOMContentLoaded", () => {
  const journey = document.getElementById("journey");
  if (!journey?.querySelector("[data-walk]")) return;
  const stages = new Map();
  for (const node of journey.querySelectorAll("[data-walk]")) {
    stages.set(node.dataset.stage, JSON.parse(node.dataset.walk));
  }

  function make(tag, cls, text = "") {
    const el = document.createElement(tag);
    el.className = cls;
    el.textContent = text;
    return el;
  }
  function button(cls, label, text = "") {
    const el = make("button", cls, text);
    el.type = "button";
    el.setAttribute("aria-label", label);
    el.title = label;
    return el;
  }
  const panel = make("dialog", "walk-panel");
  panel.id = "walk-dialog";
  panel.setAttribute("aria-labelledby", "walk-title");
  const head = make("div", "walk-head");
  const title = make("h2", "walk-title");
  title.id = "walk-title";
  const close = button("walk-close", "返回旅程", "返回旅程 ×");
  close.onclick = () => panel.close();
  head.append(title, close);
  const question = make("p", "walk-question");
  const hint = make("small", "walk-hint", "实线框为操作入口，虚线框为查阅内容。框选仅示意位置，点击查看后续截图。");
  const grid = make("div", "walk-grid");
  panel.append(head, question, hint, grid);
  document.body.append(panel);
  panel.onclick = e => { if (e.target === panel) panel.close(); };
  panel.onclose = () => { if (!panel.open) grid.replaceChildren(); };

  // 用相同的原图像素坐标计算局部与落点。来源不足时只显示完整原图。
  function picture(frame, zoom, advance) {
    const source = zoom.querySelector("img");
    const view = make("span", "walk-image");
    const img = source.cloneNode(false);
    img.removeAttribute("id");
    img.removeAttribute("data-copy");
    img.alt = advance ? source.alt : "";
    view.append(img);
    if (!frame.box) return view;
    const mark = () => {
      const w = img.naturalWidth, h = img.naturalHeight;
      const [l, t, cw, ch] = frame.crop || [0, 0, w, h];
      const inside = ([x, y, width, height]) =>
        [x, y, width, height].every(Number.isFinite) && x >= l && y >= t &&
        width > 0 && height > 0 && x + width <= l + cw && y + height <= t + ch;
      if (!([l,t,cw,ch].every(Number.isFinite) && l >= 0 && t >= 0 &&
            l + cw <= w && t + ch <= h && inside(frame.box) && (!frame.previousBox || inside(frame.previousBox)))) {
        if (advance) view.append(make("small", "walk-warning", "标注越界，已显示原图"));
        return;
      }
      view.style.aspectRatio = cw + "/" + ch;
      Object.assign(img.style, {position: "absolute", width: 100*w/cw+"%", left: -100*l/cw+"%", top: -100*t/ch+"%"});
      const position = ([x,y,width,height]) => ({
        width: 100*width/cw+"%", height: 100*height/ch+"%", left: 100*(x-l)/cw+"%", top: 100*(y-t)/ch+"%"
      });
      // 只标出本张原图上已复核的旧入口。滚动后不能借用上一张图的坐标。
      if (advance && frame.previousBox) {
        const old = make("span", "walk-previous");
        old.setAttribute("role", "img");
        old.setAttribute("aria-label", "先前受阻的入口");
        Object.assign(old.style, position(frame.previousBox));
        view.append(old);
      }
      const target = advance ? button("walk-target", advance.label) : make("i", "walk-target");
      Object.assign(target.style, position(frame.box));
      if (advance) target.onclick = advance.run;
      if (frame.opens) target.classList.add("entry");
      view.append(target);
    };
    if (img.complete) mark();
    else img.addEventListener("load", mark, {once: true});
    return view;
  }

  function player(path, index, start) {
    const col = make("article", "walk-player");
    col.dataset.product = index;
    col.setAttribute("aria-label", path.product);
    const bar = make("div", "walk-toolbar");
    const prev = button("walk-prev", "上一张", "‹"), next = button("walk-next", "下一张", "›");
    const count = make("span", "walk-count");
    bar.append(make("h3", "", path.product), prev, count, next);
    const row = make("div", "walk-action");
    const text = make("b", "");
    text.setAttribute("aria-live", "polite");
    const raw = button("walk-raw", "查看原图");
    raw.setAttribute("aria-haspopup", "dialog");
    row.append(text, raw);
    const pane = make("div", "walk-pane"), note = make("p", "walk-note"), reel = make("div", "walk-reel");
    col.append(bar, row, pane, note, reel);
    const shots = path.frames.map(frame => {
      const finding = document.getElementById(frame.target);
      const item = Array.from(finding.querySelectorAll("[data-ref]")).find(el => el.dataset.ref === frame.ref);
      return item.querySelector(".zoom");
    });
    if (!shots.length) {
      col.replaceChildren(make("h3", "", path.product), make("p", "", "本阶段未附截图"));
      return col;
    }
    let active;
    const thumbs = path.frames.map((frame, i) => {
      const thumb = button("walk-thumb", "第 " + (i+1) + " 张 · " + frame.text);
      thumb.append(picture(frame, shots[i]));
      thumb.onclick = () => show(i);
      reel.append(thumb);
      return thumb;
    });
    function show(i) {
      if (!shots[i]) return;
      active = i;
      const frame = path.frames[i], last = i === shots.length-1;
      count.textContent = (i+1) + " / " + shots.length;
      prev.disabled = i === 0;
      next.disabled = last;
      text.textContent = frame.text;
      raw.dataset.ref = frame.ref;
      raw.textContent = "原图 " + frame.ref + " ↗";
      raw.onclick = () => shots[i].click();
      note.textContent = frame.note || "";
      pane.replaceChildren(picture(frame, shots[i], {
        label: last ? "查看原图" : "下一张 · " + path.frames[i+1].text,
        run: last ? raw.onclick : () => { show(i+1); thumbs[i+1].focus({preventScroll:true}); }
      }));
      thumbs.forEach((thumb, j) => thumb.setAttribute("aria-pressed", String(i === j)));
    }
    prev.onclick = () => show(active-1);
    next.onclick = () => show(active+1);
    col.onkeydown = e => {
      if (!["ArrowLeft","ArrowRight"].includes(e.key)) return;
      e.preventDefault();
      show(active + (e.key === "ArrowLeft" ? -1 : 1));
      thumbs[active].focus({preventScroll:true});
    };
    show(start);
    return col;
  }

  journey.addEventListener("click", e => {
    const trigger = e.target.closest("button.jrn-act[data-stage]");
    if (!trigger) return;
    const stage = stages.get(trigger.dataset.stage);
    const selected = Number(trigger.dataset.product);
    title.textContent = stage.title;
    question.textContent = stage.question;
    hint.hidden = !stage.paths.some(path => path.frames.some(frame => frame.box));
    grid.replaceChildren(...stage.paths.map((path,i) => player(path, i, i === selected ? Number(trigger.dataset.step) : 0)));
    panel.showModal();
    panel.scrollTop = 0;
    const card = grid.children[selected];
    if (card.offsetTop > grid.offsetTop) card.scrollIntoView({block:"start"});
  });
}, {once:true});
