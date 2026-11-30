
/* ---------- теория ---------- */
const TOPIC_NAMES={f:"Фонетика және орфоэпия",l:"Лексика және фразеология",m:"Сөз құрамы және морфология",s:"Синтаксис және тыныс белгілері",e:"Емле",w:"Қазақ жазуының тарихы",x:"Мәтінмен жұмыс",a:"Ауыз әдебиеті және ежелгі әдебиет",k:"Ақын-жазушылар және шығармалар",t:"Әдебиет теориясы"};
const TOPIC_BY_NAME=Object.fromEntries(Object.entries(TOPIC_NAMES).map(([k,v])=>[v,k]));
const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>");
let TH_CACHE=null;
async function thList(){if(!TH_CACHE)TH_CACHE=await rpc("theory_list",{p_token:S.token,p_grade:null});return TH_CACHE}
function gradeOfTest(id){const m=String(id||"").match(/(\d+)$/);return m?+m[1]:null}
function theoryLinks(grade,topicNames){ // әлсіз тақырыптарға сілтеме
  const codes=[...new Set(topicNames.map(n=>TOPIC_BY_NAME[n]).filter(Boolean))];
  if(!grade||!codes.length)return "";
  return `<div class="th-links">${codes.map(c=>`<a class="btn ghost small" href="#theory-${grade}-${c}">Теория: ${esc(TOPIC_NAMES[c])}</a>`).join("")}</div>`;
}
async function viewTheory(arg){
  $("#view").innerHTML=`<p class="muted">Жүктелуде…</p>`;
  const all=await thList();
  const grades=[...new Set(all.map(x=>x.grade))].sort((a,b)=>a-b);
  let [g,t]=String(arg||"").split("-");g=+g||0;
  if(!grades.includes(g)){let def=null;if(S.role==="student"){const m=await rpc("me",{p_token:S.token}).catch(()=>({}));def=m.grade}g=grades.includes(def)?def:grades[0]}
  const items=all.filter(x=>x.grade===g), rules=items.filter(x=>x.kind==="rule"), auth=items.filter(x=>x.kind==="author");
  const topics=[...new Set(rules.map(r=>r.topic))];
  const back=S.role==="teacher"?"teacher":S.role==="admin"?"admin":"dash";
  $("#view").innerHTML=`<div class="stack">
    <div class="row"><a class="btn ghost small" href="#${back}">Кабинетке қайту</a></div>
    <div><h1 style="font-size:clamp(26px,4vw,38px)">Теория</h1><p class="muted" style="margin-top:6px;max-width:60ch">Олимпиадаға керек ережелер мен ақын-жазушылар туралы деректер. Әр парақтың соңында өзіңді тексеретін шағын тест бар.</p></div>
    ${grades.length>1?`<div class="gtabs">${grades.map(x=>`<a class="gtab" style="text-decoration:none" href="#theory-${x}" aria-pressed="${x===g}">${x}-сынып</a>`).join("")}</div>`:""}
    ${grades.length?"":`<div class="card"><p class="muted">Теория бөлімі толтырылып жатыр. Алғашқы парақтар жақында қосылады.</p></div>`}
    ${rules.length?`<section class="th-sec"><div class="row" style="align-items:baseline"><h2 style="font-size:22px">Білгіш парақтар</h2><span class="muted">${rules.length} тақырып</span></div>
      <div class="gtabs" id="thTop" style="margin-top:12px"><button class="gtab" data-t="" aria-pressed="${!t}">Барлығы</button>${topics.map(c=>`<button class="gtab" data-t="${c}" aria-pressed="${t===c}">${esc(TOPIC_NAMES[c]||c)}</button>`).join("")}</div>
      <ol class="th-list" id="thRules"></ol></section>`:""}
    ${auth.length?`<section class="th-sec"><h2 style="font-size:22px">Ақын-жазушылар</h2><p class="muted" style="margin-top:4px">Сызықтағы орны — туған жылы. Атын басып, картасын ашыңыз.</p>
      ${timeline(auth)}</section>`:""}
  </div>`;
  const drawRules=()=>{const box=$("#thRules");if(!box)return;
    box.innerHTML=rules.filter(r=>!t||r.topic===t).map(r=>`<li><a href="#th-${r.id}"><b>${esc(r.title)}${r.video?` <span class="chip blue">видео</span>`:""}</b><span>${esc(r.sub||"")}</span><em>${esc(TOPIC_NAMES[r.topic]||"")}</em></a></li>`).join("");
    document.querySelectorAll("#thTop .gtab").forEach(b=>b.setAttribute("aria-pressed",String((b.dataset.t||"")===(t||""))))};
  document.querySelectorAll("#thTop .gtab").forEach(b=>b.onclick=()=>{t=b.dataset.t||"";history.replaceState(null,"","#theory-"+g+(t?"-"+t:""));drawRules()});
  drawRules();
}
function timeline(auth){
  const ys=auth.map(a=>a.born).filter(Boolean);const lo=Math.floor(Math.min(...ys)/10)*10, hi=Math.ceil(Math.max(...ys)/10)*10+10;
  const x=y=>((y-lo)/(hi-lo)*100).toFixed(2);
  const ticks=[];for(let y=Math.ceil(lo/50)*50;y<=hi;y+=50)ticks.push(y);
  const sorted=auth.slice().sort((a,b)=>a.born-b.born);
  return `<div class="tl" aria-hidden="true"><div class="tl-axis">${ticks.map(y=>`<span style="left:${x(y)}%">${y}</span>`).join("")}</div>
     ${sorted.map((a,i)=>`<a class="tl-dot" href="#th-${a.id}" style="left:${x(a.born)}%;top:${30+(i%4)*34}px"><i></i><span>${esc((w=>/ұлы$|Жабаев/.test(w[w.length-1])?w[0]:w[w.length-1])(a.title.split(" ")))}</span></a>`).join("")}</div>
   <ol class="th-list th-auth">${sorted.map(a=>`<li><a href="#th-${a.id}"><b>${esc(a.title)}${a.video?` <span class="chip blue">видео</span>`:""}</b><span>${esc(a.sub||"")}</span></a></li>`).join("")}</ol>`;
}
function renderBlocks(arr){return arr.map(b=>{
  if(typeof b==="string")return `<p>${md(b)}</p>`;
  if(Array.isArray(b))return `<ul class="th-ul">${b.map(x=>`<li>${md(x)}</li>`).join("")}</ul>`;
  if(b.table){const [h,...rows]=b.table;return `<div class="scroll"><table class="table th-table"><thead><tr>${h.map(c=>`<th>${md(c)}</th>`).join("")}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(c=>`<td>${md(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`}
  return ""}).join("")}
function ytId(u){u=String(u||"").trim();if(/^[A-Za-z0-9_-]{11}$/.test(u))return u;
  const m=u.match(/(?:youtu\.be\/|[?&]v=|\/shorts\/|\/embed\/|\/live\/)([A-Za-z0-9_-]{11})/);return m?m[1]:null}
function videoBlock(p){
  const v=p.video?`<div class="th-video"><iframe src="https://www.youtube-nocookie.com/embed/${esc(p.video)}?rel=0" title="${esc(p.title)}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe></div>`:"";
  const ed=S.role==="admin"?`<form class="th-vedit row" id="vEd"><input id="vUrl" placeholder="YouTube сілтемесі" value="${p.video?"https://youtu.be/"+esc(p.video):""}" style="flex:1;min-width:220px"><button class="btn small" type="submit">Видеоны сақтау</button>${p.video?`<button class="btn danger small" type="button" id="vDel">Алып тастау</button>`:""}<span class="err" id="vErr"></span></form>`:"";
  return v+ed;
}
function bindVideo(p){const f=$("#vEd");if(!f)return;
  const save=async v=>{try{await rpc("admin_set_theory_video",{p_token:S.token,p_id:p.id,p_video:v});TH_CACHE=null;toast(v?"Видео сақталды":"Видео алынды");viewTheoryPage(p.id)}catch(e){$("#vErr").textContent=e.message}};
  f.onsubmit=e=>{e.preventDefault();const v=ytId($("#vUrl").value);if(!v){$("#vErr").textContent="YouTube сілтемесі танылмады.";return}save(v)};
  if($("#vDel"))$("#vDel").onclick=()=>save(null);
}
function quizBlock(qs){
  return `<section class="th-quiz"><h2 style="font-size:20px">Өзіңді тексер</h2>${qs.map((q,i)=>`<div class="tq" data-i="${i}"><p class="tq-q">${i+1}. ${md(q.q)}</p><div class="tq-o">${q.o.map((o,k)=>`<button class="opt" data-k="${k}"><span class="k">${"ABCDE"[k]}</span><span>${md(o)}</span></button>`).join("")}</div><p class="tq-e" hidden></p></div>`).join("")}
    <p class="muted" id="tqScore" style="margin-top:10px"></p></section>`;
}
function bindQuiz(qs){let done=0,ok=0;
  document.querySelectorAll(".tq").forEach(el=>{const q=qs[+el.dataset.i];
    el.querySelectorAll(".opt").forEach(b=>b.onclick=()=>{const k=+b.dataset.k;
      el.querySelectorAll(".opt").forEach((x,j)=>{x.disabled=true;if(j===q.a)x.classList.add("ok");else if(j===k)x.classList.add("bad")});
      const e=el.querySelector(".tq-e");e.hidden=false;e.innerHTML=`<b>${k===q.a?"Дұрыс.":"Қате."}</b> ${md(q.e||"")}`;
      done++;if(k===q.a)ok++;if(done===qs.length)$("#tqScore").textContent=`Нәтиже: ${ok} / ${qs.length}. ${ok===qs.length?"Тамаша, бұл тақырып меңгерілді.":"Қате кеткен сұрақтың ережесін тағы бір рет оқып шық."}`})})}
async function viewTheoryPage(id){
  $("#view").innerHTML=`<p class="muted">Жүктелуде…</p>`;
  const [p,all]=await Promise.all([rpc("theory_get",{p_token:S.token,p_id:id}),thList()]);
  const b=p.body, sib=all.filter(x=>x.grade===p.grade&&x.kind===p.kind), i=sib.findIndex(x=>x.id===id), prev=sib[i-1], next=sib[i+1];
  const nav=`<div class="th-nav">${prev?`<a href="#th-${prev.id}"><small>Алдыңғы</small>${esc(prev.title)}</a>`:"<span></span>"}${next?`<a href="#th-${next.id}" style="text-align:right"><small>Келесі</small>${esc(next.title)}</a>`:"<span></span>"}</div>`;
  let main;
  if(p.kind==="rule"){
    main=`<header class="th-head"><div class="eyebrow">${p.grade}-сынып, ${esc(TOPIC_NAMES[p.topic]||"")}</div><h1>${esc(p.title)}</h1><p class="th-lead">${md(b.lead)}</p></header>
      <section class="th-body">${renderBlocks(b.rule)}</section>
      <section class="th-olymp"><h2>Олимпиадада қалай келеді</h2><ul class="th-ul">${b.olymp.map(x=>`<li>${md(x)}</li>`).join("")}</ul></section>
      <section class="th-trap"><h2>Тұзақ</h2><ul class="th-ul">${b.trap.map(x=>`<li>${md(x)}</li>`).join("")}</ul></section>`;
  }else{
    main=`<header class="th-head"><div class="eyebrow">${p.grade}-сынып, ақын-жазушылар</div><h1>${esc(p.title)}</h1><p class="th-years">${esc(b.years||"")}${b.role?`<span>${esc(b.role)}</span>`:""}</p><p class="th-lead">${md(b.lead)}</p></header>
      ${b.facts&&b.facts.length?`<section><h2>Өмір жолы</h2><ol class="th-facts">${b.facts.map(([y,t])=>`<li><b>${esc(y||"")}</b><span>${md(t)}</span></li>`).join("")}</ol></section>`:""}
      ${b.works&&b.works.length?`<section><h2>Шығармалары</h2><dl class="th-works">${b.works.map(([w,n])=>`<dt>${esc(w)}</dt><dd>${md(n)}</dd>`).join("")}</dl></section>`:""}
      ${b.heroes&&b.heroes.length?`<section><h2>Кейіпкерлер</h2><ul class="th-ul">${b.heroes.map(([h,n])=>`<li><b>${esc(h)}</b> — ${md(n)}</li>`).join("")}</ul></section>`:""}
      ${b.quote?`<blockquote class="th-quote">${esc(b.quote[0])}<cite>${esc(b.quote[1])}</cite></blockquote>`:""}
      ${b.know?`<section class="th-olymp"><h2>Білесің бе?</h2><p>${md(b.know)}</p></section>`:""}`;
  }
  $("#view").innerHTML=`<article class="th-page"><div class="row"><a class="btn ghost small" href="#theory-${p.grade}">Теория тізімі</a></div>${main}${quizBlock(b.quiz||[])}${nav}</article>`;
  $(".th-head").insertAdjacentHTML("afterend",videoBlock(p));bindVideo(p);
  bindQuiz(b.quiz||[]);
}
