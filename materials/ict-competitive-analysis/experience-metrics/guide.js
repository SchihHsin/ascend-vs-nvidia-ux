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
  let key="ops", index=1, point=0, pool="task", current, picked;
  const group=()=>domains[key];
  const stage=()=>group().stages[index];
  const task=()=>stage().touchpoints[point];
  function selection(i,j){
    const id=key+":"+i+":"+j;
    if(!choices.has(id))choices.set(id,new Set(group().stages[i].touchpoints[j].metrics));
    return choices.get(id);
  }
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
      key=k;
      index=Math.max(0,group().stages.findIndex(s=>s.touchpoints.length>1));
      point=0;route();
    },k===key)));
    for(const id of ["role","goal","status"]) text(id,group()[id]);
    $("route").replaceChildren(...group().stages.map((step,i)=>{
      const b=button(undefined,()=>{index=i;point=0;route()},i===index);
      b.append(element("span",String(i+1).padStart(2,"0")),element("b",step.name));
      return b;
    }));
    const children=stage().touchpoints;
    $("subroute").hidden=children.length===1;
    $("subroute").replaceChildren(element("strong","子旅程"),...children.map((item,j)=>
      button((index+1)+"."+(j+1)+"　"+item.name,()=>{point=j;route()},j===point)));
    text("taskName","触点 "+String(index+1).padStart(2,"0")+(children.length>1?"."+(point+1):"")+"　/　"+task().name);
    text("question",task().question);
    picked=selection(index,point);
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
    text("routeFeedback","");
    $("brief").hidden=true;
    $("routeBrief").hidden=true;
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
  function describe(set){
    if(!set.size)return "仅定性记录，不评分";
    return Array.from(set,id=>id+" "+catalog[id].name+"（"+proof[catalog[id].evidence]+"）").join("、");
  }
  function instruction(full){
    const lines=["$competitive-analysis 请按 AI 可观测体验指标体系 v"+$("bank").dataset.version+" 进行竞品分析。",
      group().name+"（"+key+"） · "+group().role+"。"+group().goal,
      "先核对产品、权限、起止状态及取证范围。"];
    if(full){
      lines.push("按以下旅程逐个产品从相同起点连续操作。保留上一步的状态，逐触点记录前态、动作、反馈、后态和证据。遇阻时标明中断位置，不拼接截图冒充实操；高风险动作先停下确认。");
      group().stages.forEach((s,i)=>{
        const nested=s.touchpoints.length>1;
        if(nested)lines.push((i+1)+" · "+s.name+"（子旅程）");
        s.touchpoints.forEach((item,j)=>{
          const number=nested?(i+1)+"."+(j+1):(i+1)+" ·";
          lines.push(number+" "+item.name+"："+item.question+" "+describe(selection(i,j))+"。");
        });
      });
      lines.push("按检查点引用证据，未知不计零分。用 scripts/journey.py --record 复算，交付 HTML：主旅程、阶段曲线、触点热力图、子旅程及各触点的操作路径、原图、指标明细与设计建议。分数不足处留空，不估算用户感受。");
    }else{
      lines.push("本次只看「"+task().name+"」："+task().question,
        "选用："+describe(picked)+"。",
        "按检查点提取并引用原始证据，未知不计零分。用脚本复算，在 HTML 中附图、覆盖率和改进建议。");
    }
    return lines.join("\n");
  }
  async function copyText(brief,area,feedback,success){
    area.value=brief;area.hidden=true;
    try{
      await navigator.clipboard.writeText(brief);
      text(feedback,success);
    }catch{
      area.hidden=false;area.select();text(feedback,"请手动复制下方文字。");
    }
  }
  function copy(full){
    copyText(instruction(full),$(full?"routeBrief":"brief"),full?"routeFeedback":"feedback",
      full?"已复制整条旅程，粘贴到项目对话即可。":"已复制本步，粘贴到项目对话即可。");
  }
  $("copy").onclick=()=>copy(false);
  $("copyRoute").onclick=()=>copy(true);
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
  // 通用任务按动作和完成标准组织，不读取案例库的勾选状态。
  const inputs=["actor","start","objective","products","limits"];
  const fields=()=>Array.from($("planner").querySelectorAll("input"));
  const steps=() => Array.from($("steps").children);
  function edited(){
    $("planBrief").hidden=true;
    text("planFeedback","仅复制指令，不上传内容。");
    text("fillExample","填入知识库示例");
    $("fillExample").disabled=fields().some(input=>input.value.trim());
  }
  function renumber(){
    steps().forEach((row,i)=>{
      const [num,action,success,remove]=row.children;
      num.textContent=String(i+1).padStart(2,"0");
      action.setAttribute("aria-label","第 "+(i+1)+" 步的用户动作");
      success.setAttribute("aria-label","第 "+(i+1)+" 步的完成标准");
      remove.setAttribute("aria-label","删除第 "+(i+1)+" 步");
      remove.disabled=$("steps").childElementCount===1;
    });
    edited();
  }
  function addStep(action="",success=""){
    const row=element("div",undefined,"stepRow");
    row.append(element("span"));
    for(const [hint,value] of [["用户动作",action],["能观察到什么结果？",success]]){
      const input=element("input");
      input.placeholder=hint;input.value=value;input.required=true;row.append(input);
    }
    row.append(button("×",()=>{row.remove();renumber()}));
    $("steps").append(row);
    renumber();
    return row.querySelector("input");
  }
  $("fillExample").onclick=()=>{
    if($("fillExample").textContent==="清除示例"){
      inputs.forEach(id=>$(id).value="");
      $("steps").replaceChildren();
      addStep();addStep();return;
    }
    const example=["一线客服","帮助中心首页","找到适用的换货流程并分享给客户","知识库 A、知识库 B","同一订单类型，客服只读权限"];
    inputs.forEach((id,i)=>$(id).value=example[i]);
    $("steps").replaceChildren();
    addStep("搜索换货流程","找到与订单类型匹配的条目");
    addStep("核对适用条件","确认换货时限和所需凭证");
    addStep("复制公开链接","未登录也能打开同一条目");
    $("fillExample").disabled=false;
    text("fillExample","清除示例");
  };
  $("planner").oninput=edited;
  $("addStep").onclick=()=>addStep().focus();
  addStep();addStep();
  $("copyPlan").onclick=()=>{
    const missing=fields().find(el=>el.required&&!el.value.trim());
    if(missing){
      text("planFeedback","请补全角色、起点、目标和每步的动作与完成标准。");
      missing.focus();return;
    }
    const lines=["$competitive-analysis 请按通用旅程评估 v"+$("bank").dataset.method+" 做竞品分析。",
      "角色、起点和任务如下，未指定的业务条件先和我核对。"];
    inputs.forEach((id,i)=>{
      const value=$(id).value.trim();
      if(value)lines.push(["角色","起点","任务","对比对象","共同条件"][i]+"："+value);
    });
    steps().forEach((row,i)=>{
      const [action,success]=row.querySelectorAll("input");
      lines.push((i+1)+" · "+action.value.trim()+"；完成标准："+success.value.trim());
    });
    lines.push("先按每步目标选择适用维度，提出具体检查点、统一判定标准和证据要求，不套用领域案例。用 scripts/journey.py --plan 预检计划，等我确认后再走查。",
      "按相同初态逐家连续操作，记录前态、动作、反馈、后态与原图。受阻或只有资料时如实标明，未知不填零，不执行未授权变更。按确认的计划用 scripts/journey.py --record 配合 --plan 复核，交付含旅程、触点分、原图和建议的 HTML。");
    copyText(lines.join("\n"),$("planBrief"),"planFeedback","已复制。粘贴到装有 Skill 的项目对话中。");
  };
  route();
})();
