(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const domains = JSON.parse($("bank").textContent);
  const catalog = Object.fromEntries(Object.values(domains).flatMap(g=>g.metrics.map(m=>[m.id,m])));
  const proof = {画面:"截图或关键帧",路径:"完整实操或连续录像",文档:"完整文档章节"};
  const choices = new Map();
  const needs = new Map();
  for(const m of Object.values(catalog)){
    if(!needs.has(m.dimension))needs.set(m.dimension,{q:m.question,ids:[]});
    needs.get(m.dimension).ids.push(m.id);
  }
  for(const [name,{q,ids}] of needs){
    const line=element("div",undefined,"dimension");
    line.append(element("b",name),element("span",q),element("small",ids.sort().join(" · ")));
    $("dimensions").append(line);
  }
  let key="ops", index=1, pool="task", current, picked;
  const group=()=>domains[key];
  const task=()=>group().steps[index];
  const keyOf=()=>key+":"+index;
  function element(tag, text, cls="") {
    const el=document.createElement(tag);
    if(cls) el.className=cls;
    if(text!==undefined) el.textContent=text;
    return el;
  }
  function button(label, fn, active, cls) {
    const b=element("button",label,cls);
    if(active!==undefined) b.setAttribute("aria-pressed",String(active));
    b.onclick=fn;
    return b;
  }
  function text(id,value){$(id).textContent=value;}
  function clearFilters(){
    for(const id of ["proof","layer","query"]) $(id).value="";
  }
  function route(){
    const keys=Object.keys(domains).filter(x=>x!=="general");
    $("domains").replaceChildren(...keys.map(k=>button(domains[k].name,()=>{
      if(k===key)return;
      key=k; index=0; route();
    },k===key)));
    for(const id of ["role","goal","status"]) text(id,group()[id]);
    $("route").replaceChildren(...group().steps.map((step,i)=>{
      const b=button(undefined,()=>{index=i;route()},i===index);
      b.append(element("span",String(i+1).padStart(2,"0")),element("b",step.name));
      return b;
    }));
    text("taskName","任务 "+String(index+1).padStart(2,"0")+"　/　"+task().name);
    text("question",task().question);
    if(!choices.has(keyOf()))choices.set(keyOf(),new Set(task().metrics));
    picked=choices.get(keyOf());
    pool="task";current=null;clearFilters();list();basket();
  }
  function list(){
    const ranges = {task:["本步推荐",task().metrics],domain:["领域指标",group().metrics.map(m=>m.id)],
                    general:["通用指标",domains.general.metrics.map(m=>m.id)]};
    $("pool").replaceChildren(...Object.entries(ranges).map(([k,[name,ids]])=>
      button(name+" "+ids.length,()=>{pool=k;current=null;clearFilters();list();},pool===k)));
    const q=$("query").value.trim().toLowerCase();
    const ids=ranges[pool][1].filter(id=>{
      const m=catalog[id];
      return (!$("layer").value||m.layer===$("layer").value)
        &&(!$("proof").value||m.evidence===$("proof").value)
        &&JSON.stringify(m).toLowerCase().includes(q);
    });
    const rows=$("candidates");
    rows.replaceChildren();
    if(!ids.length){
      rows.append(element("p","当前范围没有匹配项。"),button("清除筛选",()=>{clearFilters();list()},undefined,"link"));
    }
    for(const id of ids){
      const spec=catalog[id], item=element("div",undefined,"candidate");
      const box=element("input");
      box.type="checkbox";box.value=id;box.checked=picked.has(id);
      box.setAttribute("aria-label","选取 "+spec.name);
      box.onchange=()=>{
        if(box.checked&&picked.size>=5){
          box.checked=false;text("feedback","每个任务最多 5 项，请先移除一项。");return;
        }
        if(box.checked)picked.add(id);else picked.delete(id);
        basket();
      };
      const detail=button(undefined,()=>{
        inspect(id);
        if(matchMedia("(max-width:760px)").matches) $("inspector").scrollIntoView();
      },false,"openMetric");
      detail.dataset.id=id;
      detail.append(element("small",id),element("b",spec.name),element("small",spec.layer+" · "+spec.evidence));
      item.append(box,detail);rows.append(item);
    }
    inspect(ids.includes(current)?current:ids[0]);
    rows.scrollTop=0;
  }
  function basket(){
    text("picked","本步已选 "+picked.size+" / 5");
    text("feedback","");
    $("brief").hidden=true;
    $("copy").disabled=!picked.size;
    $("basket").replaceChildren(...Array.from(picked,id=>{
      const b=button(id+" ×",()=>{picked.delete(id);basket()});
      b.title="移除 "+catalog[id].name;
      b.setAttribute("aria-label",b.title);
      return b;
    }));
    for(const box of $("candidates").querySelectorAll("input"))box.checked=picked.has(box.value);
  }
  $("restore").onclick=()=>{
    picked.clear();task().metrics.forEach(id=>picked.add(id));basket();
  };
  $("copy").onclick=async()=>{
    const selected=Array.from(picked,id=>id+" "+catalog[id].name+"（"+proof[catalog[id].evidence]+"）").join("、");
    const brief=["$competitive-analysis 请按 AI 可观测体验指标体系 v0.1 进行竞品分析。",
      group().name+"（"+key+"） · "+group().role+"。"+group().goal,
      "本次只看「"+task().name+"」："+task().question,
      "选用："+selected+"。",
      "先核对产品、角色权限、初态、终态及证据范围；按检查点提取并引用原始证据，未知不计零分。用脚本复算，在 HTML 中附图、覆盖率和改进建议。"].join("\n");
    $("brief").value=brief;
    try{
      await navigator.clipboard.writeText(brief);
      text("feedback","已复制，粘贴到项目对话即可。");
    }catch{
      $("brief").hidden=false;$("brief").select();text("feedback","请手动复制下方文字。");
    }
  };
  for(const id of ["proof","layer","query"]) $(id).oninput=list;

  function inspect(id){
    current=id;
    const panel=$("inspector");
    panel.replaceChildren();
    for(const b of document.querySelectorAll(".openMetric"))b.setAttribute("aria-pressed",String(id===b.dataset.id));
    if(!id){
      panel.append(element("p","可调整筛选条件，或切换到领域指标和通用指标。"));return;
    }
    const m=catalog[id];
    panel.append(element("div",id+"　/　"+m.layer+"　/　"+m.dimension+"　/　"+proof[m.evidence],"tagline"),
      element("h2",m.name),element("p",m.need,"need"));
    function line(label,value){
      const item=element("div",undefined,"spec");
      item.append(element("b",label),element("span",value));panel.append(item);
    }
    line("适用条件",m.when);line("如何取证",m.check);
    const lab=element("div",undefined,"lab");
    const top=element("div",undefined,"labtop");
    const result=element("output"),note=element("small");
    const caption=element("div");
    caption.append(element("b","试算 · 不影响案例得分"),element("small",m.rule));
    top.append(caption,result);lab.append(top);
    const value=n=>{result.textContent=n===null?"—":Number(n.toFixed(1))+" 分";};
    if(m.items){
      const values=m.items.map(()=>null);
      function update(){
        const left=values.filter(v=>v===null).length;
        const yes=values.filter(v=>v===true).length;
        value(left?null:100*yes/values.length);
        note.textContent=left?"还有 "+left+" 项未知，暂不计分。":"满足 "+yes+" / "+values.length+" 项。";
      }
      m.items.forEach((point,i)=>{
        const row=element("div",undefined,"point");
        const controls=element("div",undefined,"choices");
        controls.setAttribute("role","group");controls.setAttribute("aria-label",point);
        for(const [label,v] of [["是",true],["否",false],["未知",null]]){
          const opt=button(label,()=>{
            values[i]=v;
            for(const el of controls.children)el.setAttribute("aria-pressed",String(el===opt));
            update();
          },v===null);
          controls.append(opt);
        }
        row.append(element("span",point),controls);lab.append(row);
      });
      update();
    }else{
      const row=element("label",undefined,"point"),input=element("input");
      input.type="number";input.min=m.best;input.step=1;input.placeholder="未知";
      row.append("实测数量（"+m.unit+"）",input);lab.append(row);
      input.oninput=()=>{
        const n=input.valueAsNumber;
        const ok=Number.isSafeInteger(n)&&n>=m.best;
        value(ok?Math.max(0,100*(m.worst-n)/(m.worst-m.best)):null);
        note.textContent=ok?"按实际动作清单计数，不代表用户耗时。":"请输入不小于 "+m.best+" 的整数；未知请留空。";
      };
      input.oninput();
    }
    lab.append(note);panel.append(lab);
    line("避免误判",m.trap);line("设计建议",m.action);
  }
  route();
})();
