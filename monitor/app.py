from flask import Flask, jsonify
import psutil

app = Flask(__name__)


@app.get("/")
def panel():
    return PAGE


@app.get("/datos")
def datos():
    cpu = psutil.cpu_percent(interval=0.2)
    processes = []
    fields = ["pid", "name", "status", "num_threads", "memory_info"]
    for process in psutil.process_iter(fields):
        try:
            info = process.info
            memory = info["memory_info"]
            processes.append({
                "pid": info["pid"],
                "name": info["name"] or "Desconocido",
                "status": info["status"] or "—",
                "threads": info["num_threads"],
                "rss": memory.rss if memory is not None else None,
            })
        except psutil.NoSuchProcess:
            continue

    return jsonify(
        cpu=cpu,
        memory=psutil.virtual_memory().percent,
        disk=psutil.disk_usage("/").percent,
        processes=processes,
    )


@app.get("/datos/procesos/<int:pid>/hilos")
def hilos(pid):
    try:
        threads = psutil.Process(pid).threads()
    except psutil.NoSuchProcess:
        return jsonify(error="El proceso ya terminó."), 404
    except psutil.AccessDenied:
        return jsonify(error="El usuario del monitor no puede leer estos hilos."), 403

    return jsonify(hilos=[
        {"tid": thread.id, "usuario": thread.user_time, "sistema": thread.system_time}
        for thread in sorted(threads, key=lambda thread: thread.id)
    ])


PAGE = """
<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Monitor de recursos</title><style>:root{--ink:#161a19;--muted:#576057;--paper:#f3f2e9;--line:#c5c9bc;--lime:#d5f88a;--mono:"IBM Plex Mono",Consolas,monospace}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 Inter,Arial,sans-serif}.wrap{width:min(1280px,92%);margin:auto}header{background:var(--ink);color:var(--paper)}nav{min-height:74px;display:flex;align-items:center;gap:25px;border-bottom:1px solid #454a43}a{color:inherit}.word{margin-right:auto;text-decoration:none;font-weight:850;letter-spacing:-.055em;font-size:1.38rem}.word i{color:var(--lime);font-style:normal}nav a:not(.word){text-decoration:none;font-size:.91rem}nav a[aria-current]{color:var(--lime);border-bottom:2px solid}
h1,h2,h3,p{margin:0}h1,h2{letter-spacing:-.065em;line-height:1.03}h2{font-size:clamp(1.8rem,4vw,3.1rem)}p{color:var(--muted)}.hero{background:#141818;color:var(--paper)}.hero-in{display:grid;grid-template-columns:1fr 1fr;align-items:center;min-height:460px}.hero h1{font-size:clamp(3.1rem,6.8vw,6.9rem);font-weight:580}.hero h1 em{font-family:Georgia,serif;font-weight:normal;color:var(--lime)}.hero .copy{padding-block:40px;z-index:1}.hero img{width:111%;margin-left:-7%;display:block}.cta{background:var(--lime);color:var(--ink);display:inline-flex;gap:28px;align-items:center;font-weight:700;padding:12px 22px;border-radius:99px;text-decoration:none;margin-top:28px}.cta:hover{background:white}.services,.team,.dashboard{padding:clamp(28px,5vw,65px) 0}.rows{margin-top:25px;border-top:1px solid var(--ink)}.linkrow{display:grid;grid-template-columns:1fr 1fr auto;align-items:center;gap:16px;padding:18px 10px;text-decoration:none;border-bottom:1px solid var(--line)}.linkrow:hover{background:#e3ebd3}.linkrow b{font-size:clamp(1.25rem,2.3vw,1.9rem);letter-spacing:-.04em}.linkrow span{color:var(--muted)}.linkrow i{font-style:normal;font-size:1.6rem}.team{padding-top:0}.members{display:flex;flex-wrap:wrap;gap:12px 32px;list-style:none;padding:18px 0;margin:0}.members li{border-left:3px solid #648449;padding-left:10px}
.dashboard h1{font-size:clamp(2.7rem,6vw,5.4rem)}.intro{margin:10px 0 28px}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-bottom:38px}.card{background:#1b2521;color:#f3f2e9;padding:clamp(16px,2.4vw,30px);border-radius:4px;--tone:#d4f889}.card:nth-child(2){--tone:#a0d7dd}.card:nth-child(3){--tone:#f4b293}.card strong{display:block;color:var(--tone);font:500 clamp(1.8rem,3.65vw,3.8rem)/1.15 var(--mono);margin:8px 0;letter-spacing:-.08em}.card small{color:#c7d1c7;font: .76rem var(--mono)}progress{width:100%;height:5px;accent-color:var(--tone);display:block}.history{display:flex;gap:3px;align-items:end;height:56px;margin:13px 0 7px;background:repeating-linear-gradient(to top,#425046 0 1px,transparent 1px 18px)}.history i{min-height:2px;width:calc(100% / 24);background:var(--tone)}
.panel{background:#fafaf4;border:1px solid var(--line);border-radius:6px;padding:clamp(14px,3vw,34px)}.panel h2{font-size:clamp(1.55rem,3vw,2.45rem)}.panel p{margin-top:7px}.toolbar{display:flex;align-items:end;flex-wrap:wrap;gap:12px;margin:23px 0 14px}label small{display:block;font-weight:600}.toolbar input,.toolbar select,button{padding:9px 12px;font:inherit;border:1px solid #9ca79a;border-radius:5px;background:white;color:var(--ink)}button{cursor:pointer}.toolbar button,.selected button{background:var(--ink);color:white}.scroller{overflow:auto}table{border-collapse:collapse;width:100%;white-space:nowrap;text-align:left;font: .94rem var(--mono)}th,td{border-bottom:1px solid var(--line);padding:10px}th{font:600 .83rem Inter,Arial,sans-serif;color:var(--muted);background:#eaede2}td button{font:inherit;padding:4px 9px}.status{padding:6px 0;font-size:.88rem}.selected{background:#e4efd3}.detail{margin-top:24px;padding-left:14px;border-left:3px solid #6c9341}.error{color:#9c301b}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #519ab5;outline-offset:3px}
@media(max-width:700px){nav{min-height:58px;gap:14px}.hero-in{grid-template-columns:1fr}.hero .copy{padding-bottom:0}.hero img{width:100%;margin:0;max-height:270px;object-fit:contain}.linkrow{grid-template-columns:1fr auto;gap:2px}.linkrow span{grid-row:2}.linkrow i{grid-area:1/2/3/3}.grid{grid-template-columns:1fr}.card{display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:2px 16px}.card strong{grid-column:1}.card .history{grid-column:2;grid-row:1/3;margin:0}.card small{grid-column:2}.toolbar input{max-width:100%}.members{flex-direction:column}}
:root{--paper:#f1f5f3;--ink:#122721;--muted:#465f58;--line:#bdd0c8;--lime:#aff7a0}
header{background:#10231d}.hero{background:#141818;overflow:hidden}.cta,.linkrow,.linkrow i,button{transition:background .18s,transform .18s,box-shadow .18s}.cta:hover{transform:translateY(-2px);box-shadow:0 6px 24px #a1f49836}.linkrow:hover{background:#ddeee4}.linkrow:hover i{transform:translate(3px,-3px)}.hero img{animation:drift 7s ease-in-out infinite alternate}.hero h1,.dashboard h1{animation:enter .55s ease-out both}.linkrow{animation:enter .4s backwards}.linkrow:nth-child(2){animation-delay:.08s}.linkrow:nth-child(3){animation-delay:.13s}.linkrow:nth-child(4){animation-delay:.18s}
@keyframes drift{from{transform:translateY(4px) rotate(-2deg)}to{transform:translateY(-7px) rotate(2deg)}}@keyframes enter{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
.live-strip{background:#21332e;color:#eef8f0;border-top:1px solid #40584d}.live-inner{display:flex;align-items:center;flex-wrap:wrap;gap:10px 26px;padding-block:13px;font-size:.9rem}.live-inner b{font-family:var(--mono);margin-left:5px}.indicator{display:inline-block;width:8px;height:8px;border-radius:50%;background:#97ef98;margin-right:7px}.indicator.pending{background:#afb8b3}.live-inner time{margin-left:auto;color:#c3d6ca}
.card{background:#112b24;--tone:#a6f39a;border-radius:12px}.card:nth-child(2){background:#102b39;--tone:#88ddf9}.card:nth-child(3){background:#33253a;--tone:#f4b7e8}.card canvas{display:block;width:100%;height:94px;grid-column:1/-1;outline-offset:2px}.card small{display:block;grid-column:1/-1}.card .caption{color:white;margin-top:8px;min-height:1.6em}.card progress{display:none}.selected{background:#d1eddf}.selected td:first-child{box-shadow:inset 3px 0 #247858}.detail{border-color:#248469}.toolbar button:hover{background:#285441}.live-tools{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:15px 0}.live-tools output{color:var(--muted);font-size:.9rem}.hero.paused img{animation-play-state:paused}.art-control{display:block;margin:12px 0 0;color:#d6ddd5;font-size:.8rem;padding:4px 0;border:0;border-bottom:1px solid #687568;background:transparent}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}.art-control{display:none}}
:root{color-scheme:dark;--paper:#090c18;--ink:#f3f1ff;--muted:#afb5cf;--line:#303651;--lime:#c6afff;--mono:"IBM Plex Mono",Consolas,monospace}
body{background:radial-gradient(ellipse at 75% 6%,#231c44 0,transparent 40%),#090c18;color:var(--ink);font-family:Inter,"Segoe UI",sans-serif}.wrap{max-width:1220px}header{background:#0d1020;border-bottom:1px solid #2a2c45}nav{border:0;min-height:67px}.word{font-weight:750;letter-spacing:-.055em}.word i{color:#c197ff}nav a[aria-current]{color:#d3b9ff}.hero{background:transparent;color:var(--ink);overflow:hidden}.hero-in{min-height:410px;grid-template-columns:1fr 1.06fr}.hero .copy{padding-block:35px}.hero h1{font-size:clamp(3.2rem,6.5vw,6.3rem);font-weight:650;line-height:.95;letter-spacing:-.075em}.hero h1 em{font-family:inherit;font-weight:650;font-style:normal;background:linear-gradient(95deg,#d1acff,#9aabff 62%,#79e7f0);color:transparent;background-clip:text}.cta{background:#cbb2ff;color:#181226;border-radius:8px;box-shadow:0 4px 30px #b987ff26}.cta:hover{background:#e3d3ff;color:#171224}.stage{min-width:0;position:relative;isolation:isolate;background:radial-gradient(ellipse at 55% 50%,#6549a537,transparent 65%);overflow:hidden}.stage canvas{display:block;width:100%;aspect-ratio:600/440}.art-control{position:absolute;right:4%;bottom:5%;margin:0;padding:5px 11px;background:#14172b;color:#e9e5ff;border:1px solid #464362;border-radius:99px}.live-strip{background:#111528;border-block:1px solid var(--line)}.live-inner{gap:16px 32px}.live-inner b{color:#d9d4ff}.indicator{background:#69e5dc;box-shadow:0 0 10px #69e5dc99}.live-inner time{color:#adbad2}.services,.team{padding-block:32px}.team{padding-top:4px}h2{font-size:clamp(1.6rem,3vw,2.3rem)}.rows{display:grid;grid-template-columns:repeat(4,1fr);border:0;gap:12px;margin-top:18px}.linkrow{display:flex;flex-direction:column;align-items:flex-start;position:relative;gap:12px;padding:20px 17px;min-height:152px;background:linear-gradient(140deg,#21223d,#111629);border:1px solid #363955;border-radius:14px;--accent:#c19bff}.linkrow:nth-child(2){--accent:#75dbed}.linkrow:nth-child(3){--accent:#ffac99}.linkrow:nth-child(4){--accent:#f6d075}.linkrow::before{content:"";width:28px;height:5px;background:var(--accent);box-shadow:0 0 15px color-mix(in srgb,var(--accent) 45%,transparent);border-radius:5px}.linkrow:hover{background:#242640;transform:translateY(-4px);border-color:var(--accent)}.linkrow b{font-size:1.24rem}.linkrow span{font-size:.9rem;color:#b9c2d7}.linkrow i{position:absolute;right:16px;top:8px;color:var(--accent)}.members li{border-color:#7f67aa}.dashboard{padding-top:34px}.dashboard h1{font-size:clamp(2.8rem,5.5vw,5.4rem)}.card,.card:nth-child(2),.card:nth-child(3){background:linear-gradient(130deg,#1b2039,#12172a);position:relative;overflow:hidden;border:1px solid #383c5a;border-top:2px solid var(--tone);border-radius:12px}.card{--tone:#c4a3ff}.card:nth-child(2){--tone:#7de2ef}.card:nth-child(3){--tone:#ffa994}.card canvas{height:115px}.card small{color:#b9bdd3}.panel{background:#111525;border:1px solid #34394e;border-radius:15px}.toolbar input,.toolbar select,button{color:var(--ink);border-color:#414761;background:#1b2036}.toolbar button,.selected button{background:#c8acff;color:#130e22}.toolbar button:hover{background:#eadcff}.selected{background:#302943}.selected td:first-child{box-shadow:inset 3px 0 #bf95ff}.detail{border-color:#b594ef}th{color:#c5cce0;background:#1c2134}.error{color:#ffb4ac}.live-tools button{background:#23273e}.grid{margin-bottom:24px}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,canvas:focus-visible{outline:3px solid #82eaf2}.intro{margin-bottom:15px}
@media(max-width:850px){.rows{grid-template-columns:repeat(2,1fr)}}@media(max-width:700px){.hero-in{grid-template-columns:1fr}.stage{max-width:420px;width:100%;margin:auto}.hero .copy{padding-bottom:0}.live-inner{gap:8px 15px}.live-inner time{margin:0}.card canvas{height:80px}}@media(max-width:460px){.linkrow{min-height:145px;padding:16px 12px}.linkrow b{font-size:1.08rem}.live-inner time{width:100%}}
@media(prefers-reduced-motion:reduce){.art-control{display:none}}
header{color:#eeeaff}.linkrow i,.cta span{font-size:0;display:inline-block;width:13px;height:13px;position:relative;border-top:1.6px solid currentColor;border-right:1.6px solid currentColor}.linkrow i{position:absolute;top:18px}.linkrow i:after,.cta span:after{content:"";position:absolute;width:16px;height:1.6px;background:currentColor;right:0;top:0;transform-origin:right center;transform:rotate(-45deg)}
</style></head><body><header><nav class="wrap" aria-label="Navegación"><a class="word" href="/">Docker<i> / </i>Lab</a><a href="/" >Inicio</a><a href="/monitor/" aria-current="page">Monitor</a></nav></header><main class="wrap dashboard">
<h1>Monitor de recursos</h1>
<p class="intro">CPU y memoria visibles desde Linux en Docker. Disco del sistema de archivos del monitor.</p>
<div class="live-tools"><button id="pause" aria-pressed="false">Pausar lecturas</button><output id="stamp">Esperando la primera lectura…</output></div><section class="grid" aria-label="Uso de recursos">
<div class="card">CPU<strong id="cpu-value">—</strong><progress id="cpu" max="100" aria-label="Uso de CPU"></progress><canvas tabindex="0" role="img" id="cpu-chart"></canvas><small class="caption" id="cpu-caption"></small><small>Historial · últimas 24 lecturas</small></div>
<div class="card">Memoria<strong id="memory-value">—</strong><progress id="memory" max="100" aria-label="Uso de memoria"></progress><canvas tabindex="0" role="img" id="memory-chart"></canvas><small class="caption" id="memory-caption"></small><small>Historial · últimas 24 lecturas</small></div>
<div class="card">Disco<strong id="disk-value">—</strong><progress id="disk" max="100" aria-label="Uso de disco"></progress><canvas tabindex="0" role="img" id="disk-chart"></canvas><small class="caption" id="disk-caption"></small><small>Historial · últimas 24 lecturas</small></div>
</section>
<section class="panel" aria-labelledby="process-heading">
<h2 id="process-heading">Procesos del contenedor</h2>
<p>Selecciona un PID para ver sus hilos. La lista se actualiza cada cinco segundos.</p>
<div class="toolbar">
<label><small>Nombre o PID</small><input id="filter" type="search" placeholder="Buscar proceso"></label>
<label><small>Ordenar por</small><select id="sort"><option value="pid">PID</option><option value="name">Nombre</option><option value="threads">Más hilos</option><option value="rss">Más memoria</option></select></label>
<button id="reload" type="button">Actualizar</button>
</div>
<p id="status" class="status" role="status">Cargando procesos…</p>
<div class="scroller"><table><thead><tr><th scope="col">PID</th><th scope="col">Proceso</th><th scope="col">Estado</th><th scope="col">Hilos</th><th scope="col">RAM (MiB)</th></tr></thead><tbody id="processes"></tbody></table></div>
<section class="detail" id="detail" hidden aria-labelledby="thread-heading">
<h2 id="thread-heading">Hilos</h2><p id="thread-status" class="status" role="status"></p>
<div class="scroller"><table><thead><tr><th scope="col">TID</th><th scope="col">CPU usuario (s)</th><th scope="col">CPU sistema (s)</th></tr></thead><tbody id="threads"></tbody></table></div>
</section>
</section>
</main>
<script>
const byId = id => document.getElementById(id);
let processes = [], selected = null, fetching = false, threadRequest = 0;
const states = {running:"En ejecución", sleeping:"En espera", "disk-sleep":"Espera de disco", stopped:"Detenido", zombie:"Zombi", idle:"Inactivo"};

function cell(row, value) {
  row.insertCell().textContent = value;
}
function renderProcesses() {
  const search = byId("filter").value.trim().toLowerCase();
  const key = byId("sort").value;
  const visible = processes.filter(p => p.name.toLowerCase().includes(search) || String(p.pid).includes(search));
  visible.sort((a,b) => key === "name" ? a.name.localeCompare(b.name) :
    key === "pid" ? a.pid-b.pid : (b[key] ?? -1)-(a[key] ?? -1));
  const table = byId("processes");
  const focus = table.contains(document.activeElement) ? document.activeElement.dataset.pid : null;
  table.replaceChildren();
  for (const process of visible) {
    const row = table.insertRow();
    const button = document.createElement("button");
    button.textContent = process.pid;
    button.type = "button";
    button.dataset.pid = process.pid;
    button.setAttribute("aria-label", "Ver hilos del PID " + process.pid);
    button.setAttribute("aria-pressed", String(process.pid === selected));
    row.classList.toggle("selected", process.pid === selected);
    button.onclick = () => {
      selected = process.pid;
      renderProcesses();
      loadThreads();
    };
    row.insertCell().append(button);
    cell(row, process.name);
    cell(row, states[process.status] ?? process.status);
    cell(row, process.threads ?? "—");
    cell(row, process.rss === null ? "—" : (process.rss/1048576).toFixed(1));
    if (focus === String(process.pid)) button.focus({preventScroll:true});
  }
  byId("status").classList.remove("error");
  byId("status").textContent = visible.length + " de " + processes.length + " procesos visibles · " + processes.reduce((total, p) => total + (p.threads ?? 0), 0) + " hilos observados";
}

async function loadThreads() {
  if (selected === null) return;
  const request = ++threadRequest;
  const pid = selected;
  const process = processes.find(p => p.pid === pid);
  const title = "Hilos · " + (process?.name ?? "Proceso") + " · PID " + pid;
  byId("detail").hidden = false;
  if (byId("thread-heading").textContent !== title) {
    byId("thread-heading").textContent = title;
    byId("threads").replaceChildren();
    byId("thread-status").textContent = "Cargando hilos…";
  }
  try {
    const response = await fetch("datos/procesos/" + pid + "/hilos", {cache:"no-store"});
    const data = await response.json();
    if (request !== threadRequest) return;
    if (!response.ok) throw new Error(data.error);
    const table = byId("threads");
    table.replaceChildren();
    for (const thread of data.hilos) {
      const row = table.insertRow();
      cell(row, thread.tid);
      cell(row, thread.usuario.toFixed(2));
      cell(row, thread.sistema.toFixed(2));
    }
    byId("thread-status").textContent = data.hilos.length + " hilos · tiempo de CPU acumulado";
  } catch (error) {
    if (request !== threadRequest) return;
    byId("threads").replaceChildren();
    byId("thread-status").textContent = error.message;
  }
}

const samples = [];
const metricNames = {cpu:"CPU", memory:"Memoria", disk:"Disco"};
let paused = false;
function drawChart(key, index = null) {
  const canvas = byId(key+"-chart");
  const box = canvas.getBoundingClientRect();
  if (!box.width || !samples.length) return;
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.round(box.width*dpr);
  canvas.height = Math.round(box.height*dpr);
  const ctx = canvas.getContext("2d");
  ctx.scale(dpr,dpr);
  const left=31, right=box.width-7, top=8, bottom=box.height-10;
  const first=samples[0].time, last=samples.at(-1).time;
  const x = sample => samples.length === 1 ? right : left+(sample.time-first)/Math.max(1,last-first)*(right-left);
  const y = sample => bottom-sample[key]/100*(bottom-top);
  ctx.font="10px monospace";
  ctx.fillStyle="#c2d4cd";
  ctx.strokeStyle="#ffffff29";
  for(const level of [0,50,100]) {
    const py=bottom-level/100*(bottom-top);
    ctx.fillText(level+"",2,py+3);
    ctx.beginPath();ctx.moveTo(left,py);ctx.lineTo(right,py);ctx.stroke();
  }
  const color=getComputedStyle(canvas.parentElement).getPropertyValue("--tone").trim();
  ctx.strokeStyle=color;ctx.lineWidth=2.5;ctx.shadowColor=color;ctx.shadowBlur=6;
  ctx.beginPath();
  samples.forEach((s,i)=> i ? ctx.lineTo(x(s),y(s)) : ctx.moveTo(x(s),y(s)));
  ctx.stroke();
  ctx.shadowBlur=0;ctx.lineTo(right,bottom);ctx.lineTo(x(samples[0]),bottom);ctx.closePath();
  const gradient=ctx.createLinearGradient(0,top,0,bottom);
  gradient.addColorStop(0,color+"66");gradient.addColorStop(1,color+"09");
  ctx.fillStyle=gradient;ctx.fill();
  const active=samples[index ?? samples.length-1];
  ctx.beginPath();ctx.arc(x(active),y(active),4,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();
  const label=new Date(active.time).toLocaleTimeString("es-CO")+" · "+active[key].toFixed(1)+" %";
  byId(key+"-caption").textContent=label;
  canvas.setAttribute("aria-label",metricNames[key]+", "+label+". Flechas para explorar.");
}
for(const key of Object.keys(metricNames)){
  const canvas=byId(key+"-chart");
  let cursor=null;
  canvas.onpointermove=e=>{
    if(!samples.length)return;
    const fraction=Math.min(1,Math.max(0,(e.clientX-canvas.getBoundingClientRect().left-31)/Math.max(1,canvas.clientWidth-38)));
    const time=samples[0].time+fraction*(samples.at(-1).time-samples[0].time);
    cursor=samples.reduce((best,s,i)=>Math.abs(s.time-time)<Math.abs(samples[best].time-time)?i:best,0);
    drawChart(key,cursor);
  };
  canvas.onkeydown=e=>{
    if(!samples.length || !["ArrowLeft","ArrowRight"].includes(e.key))return;
    e.preventDefault();
    cursor=Math.max(0,Math.min(samples.length-1,(cursor ?? samples.length-1)+(e.key==="ArrowLeft"?-1:1)));
    drawChart(key,cursor);
  };
  canvas.onpointerleave=canvas.onblur=()=>{cursor=null;drawChart(key)};
  new ResizeObserver(()=>drawChart(key)).observe(canvas);
}
byId("pause").onclick=()=>{
  paused=!paused;
  byId("pause").textContent=paused?"Reanudar lecturas":"Pausar lecturas";
  byId("pause").setAttribute("aria-pressed",String(paused));
  if(!paused)refresh();
};

async function refresh() {
  if (fetching) return;
  fetching = true;
  try {
    const response = await fetch("datos", {cache:"no-store"});
    if (!response.ok) throw new Error("El monitor no pudo actualizar los datos.");
    const data = await response.json();
    samples.push({...data, processes:undefined, time:Date.now()});
    if(samples.length>24)samples.shift();
    byId("stamp").textContent="Última lectura · "+new Date().toLocaleTimeString("es-CO");
    for (const metric of ["cpu","memory","disk"]) {
      drawChart(metric);
      byId(metric).value = data[metric];
      byId(metric+"-value").textContent = data[metric].toFixed(1) + " %";
    }
    processes = data.processes;
    renderProcesses();
    await loadThreads();
  } catch {
    byId("status").classList.add("error");
    byId("status").textContent = "No se pudo actualizar. Usa el botón Actualizar para reintentar.";
  } finally {
    fetching = false;
  }
}

byId("filter").addEventListener("input", renderProcesses);
byId("sort").addEventListener("change", renderProcesses);
byId("reload").addEventListener("click", refresh);
refresh();
setInterval(()=>{if(!paused)refresh()}, 5000);
</script>
</body>
</html>
"""
