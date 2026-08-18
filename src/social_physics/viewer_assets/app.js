"use strict";

const $ = (selector) => document.querySelector(selector);
const state = { runs: [], selected: null, filter: "all", query: "", frames: [], metrics: [], frame: 0, playTime: 0, playing: false, lastTick: 0, animation: null, loadToken: 0 };
const colors = ["#1d7465", "#e6814f", "#5b6d9d", "#c3993c", "#8a5c88"];

function titleCase(value) { return String(value || "Unknown").replaceAll("_", " ").replace(/\b\w/g, c => c.toUpperCase()); }
function compactName(run) { const parts = run.name.match(/^(\d{8})T\d+Z_(.*)$/); return parts ? `${titleCase(parts[2])} · ${parts[1].slice(4,6)}/${parts[1].slice(6,8)}` : titleCase(run.name); }
function formatValue(value, digits = 2) { if (value === null || value === undefined) return "—"; if (typeof value === "boolean") return value ? "Yes" : "No"; if (typeof value === "number") return Number.isInteger(value) ? String(value) : value.toFixed(digits); return String(value); }
function escapeHtml(value) { return String(value).replace(/[&<>'"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"})[c]); }

async function loadRuns(preserve = true) {
  const prior = preserve && state.selected ? state.selected.id : null;
  const response = await fetch("/api/runs", { cache: "no-store" });
  if (!response.ok) throw new Error("Could not read output directory");
  const data = await response.json(); state.runs = data.runs; $("#root-path").textContent = data.root; $("#root-path").title = data.root;
  renderFilters(); renderRuns();
  const selected = state.runs.find(run => run.id === prior) || state.runs.find(run => run.trajectory_url) || state.runs[0];
  if (selected) selectRun(selected);
}

function renderFilters() {
  const values = ["all", ...new Set(state.runs.map(run => run.experiment))];
  $("#filters").innerHTML = values.map(value => `<button class="${state.filter === value ? "active" : ""}" data-filter="${escapeHtml(value)}">${value === "all" ? "All" : titleCase(value)}</button>`).join("");
  $("#filters").querySelectorAll("button").forEach(button => button.onclick = () => { state.filter = button.dataset.filter; renderFilters(); renderRuns(); });
}

function visibleRuns() { const q = state.query.toLowerCase(); return state.runs.filter(run => (state.filter === "all" || run.experiment === state.filter) && (!q || `${run.name} ${run.path} ${run.experiment} ${run.seed}`.toLowerCase().includes(q))); }
function renderRuns() {
  const runs = visibleRuns(); $("#run-count").textContent = `${runs.length} run${runs.length === 1 ? "" : "s"}`;
  $("#run-list").innerHTML = runs.map(run => `<button class="run-item ${state.selected?.id === run.id ? "active" : ""}" data-id="${escapeHtml(run.id)}"><em>${run.trajectory_url ? "VIDEO" : `${run.figures.length} FIG`}</em><strong>${escapeHtml(compactName(run))}</strong><span>${escapeHtml(titleCase(run.experiment))}${run.seed !== null && run.seed !== undefined ? ` · seed ${run.seed}` : ""}</span></button>`).join("");
  $("#run-list").querySelectorAll("button").forEach(button => button.onclick = () => selectRun(state.runs.find(run => run.id === button.dataset.id)));
}

async function selectRun(run) {
  if (!run) return; state.selected = run; state.playing = false; state.frame = 0; state.playTime = 0; state.frames = []; state.metrics = []; state.loadToken += 1; const token = state.loadToken;
  cancelAnimationFrame(state.animation); renderRuns(); $("#empty").hidden = true; $("#workspace").hidden = false; $("#run-title").textContent = titleCase(run.experiment); $("#run-path").textContent = run.path; $("#stage-title").textContent = titleCase(run.experiment); $("#figure-count").textContent = run.figures.length; $("#play").textContent = "▶";
  renderSummary(run); renderNotice(run); renderFigures(run); renderDetails(run); activateTab(run.trajectory_url ? "simulation" : run.figures.length ? "figures" : "details");
  $("#no-simulation").hidden = Boolean(run.trajectory_url); $("#player").hidden = !run.trajectory_url;
  if (window.innerWidth <= 760) $(".sidebar").classList.remove("open");
  if (run.trajectory_url) {
    $("#loading-simulation").hidden = false;
    try {
      const [trajectoryText, metricText] = await Promise.all([fetch(run.trajectory_url).then(r => r.text()), run.metrics_url ? fetch(run.metrics_url).then(r => r.text()) : Promise.resolve("")]);
      if (token !== state.loadToken) return;
      state.frames = groupFrames(parseCsv(trajectoryText)); state.metrics = parseCsv(metricText); setupPlayer();
    } catch (error) { $("#loading-simulation").textContent = error.message; }
  }
}

function renderSummary(run) {
  const geometry = run.geometry || {}; const audit = run.audit || {};
  const items = [["Experiment", titleCase(run.experiment)], ["Seed", run.seed ?? "—"], ["Duration", run.duration_s != null ? `${run.duration_s} s` : "—"], ["Space", geometry.length_m ? `${geometry.length_m} × ${geometry.width_m} m` : "—"], ["Max speed", audit.maximum_realized_speed_m_s != null ? `${audit.maximum_realized_speed_m_s.toFixed(2)} m/s` : "—"]];
  $("#summary").innerHTML = items.map(([label,value]) => `<div class="summary-item"><span>${label}</span><strong>${escapeHtml(value)}</strong></div>`).join("");
}
function renderNotice(run) {
  const audit = run.audit || {}; const warnings = [];
  if (audit.near_overlap_warning) warnings.push("near-overlapping agents sampled"); if (audit.near_wall_warning) warnings.push("agents sampled very close to a wall"); if (audit.sampled_barrier_crossings > 0) warnings.push(`${audit.sampled_barrier_crossings} sampled barrier crossings`);
  $("#notice").innerHTML = warnings.length ? `<div class="notice"><strong>Review:</strong> This run has ${escapeHtml(warnings.join(", "))}.</div>` : "";
}
function renderFigures(run) {
  $("#figure-grid").innerHTML = run.figures.length ? run.figures.map((fig, index) => `<figure class="card figure-card" data-index="${index}" tabindex="0"><img src="${fig.url}" alt="${escapeHtml(fig.description || fig.name)}" loading="lazy"><figcaption><h3>${escapeHtml(fig.name)}</h3><p>${escapeHtml(fig.description || "Saved experiment figure")}</p></figcaption></figure>`).join("") : `<div class="panel-message">No saved figures were found for this output.</div>`;
  $("#figure-grid").querySelectorAll(".figure-card").forEach(card => { const open = () => openFigure(run.figures[Number(card.dataset.index)]); card.onclick = open; card.onkeydown = event => { if (event.key === "Enter") open(); }; });
}
function renderDetails(run) {
  $("#manifest").textContent = JSON.stringify(run.manifest, null, 2); const assumptions = run.manifest.assumptions || []; $("#assumptions").innerHTML = assumptions.length ? assumptions.map(value => `<li>${escapeHtml(value)}</li>`).join("") : "<li>No assumptions recorded.</li>";
  const audit = run.audit || {}; const entries = Object.entries(audit).filter(([key,value]) => key !== "note" && ["string","number","boolean"].includes(typeof value)); $("#audit").innerHTML = entries.length ? entries.map(([key,value]) => { const warning = key.includes("warning") || key.includes("crossing"); const cls = typeof value === "boolean" ? (warning ? (value ? "warn" : "good") : (value ? "good" : "warn")) : ""; return `<div class="audit-row"><span>${escapeHtml(titleCase(key))}</span><strong class="${cls}">${escapeHtml(formatValue(value, 4))}</strong></div>`; }).join("") : "<p>No audit saved.</p>";
}

function parseCsv(text) {
  const lines = text.trim().split(/\r?\n/); if (!text.trim() || lines.length < 2) return []; const headers = lines[0].split(",");
  return lines.slice(1).filter(Boolean).map(line => { const values = line.split(","); return Object.fromEntries(headers.map((header,index) => { const raw = values[index] ?? ""; const numeric = Number(raw); return [header, raw !== "" && Number.isFinite(numeric) ? numeric : raw]; })); });
}
function groupFrames(rows) { const groups = []; let frame = null; for (const row of rows) { if (!frame || frame.time !== row.time_s) { frame = { time: row.time_s, agents: [] }; groups.push(frame); } frame.agents.push(row); } return groups; }
function setupPlayer() { $("#loading-simulation").hidden = true; state.playTime = state.frames[0]?.time || 0; $("#scrubber").max = Math.max(0, state.frames.length - 1); $("#scrubber").value = 0; $("#end-time").textContent = `${state.frames.at(-1)?.time.toFixed(1) ?? "0.0"} s`; drawAll(); }
function activateTab(name) { document.querySelectorAll(".tabs button").forEach(button => button.classList.toggle("active", button.dataset.tab === name)); document.querySelectorAll(".tab-panel").forEach(panel => panel.hidden = panel.id !== `${name}-panel`); if (name === "simulation") requestAnimationFrame(drawAll); }

function canvasContext(canvas) { const ratio = window.devicePixelRatio || 1; const rect = canvas.getBoundingClientRect(); const width = Math.max(10, rect.width), height = Math.max(10, rect.height); if (canvas.width !== Math.round(width * ratio) || canvas.height !== Math.round(height * ratio)) { canvas.width = Math.round(width * ratio); canvas.height = Math.round(height * ratio); } const context = canvas.getContext("2d"); context.setTransform(ratio,0,0,ratio,0,0); return { context, width, height }; }
function simulationBounds() { const geometry = state.selected.geometry; return state.selected.experiment === "alternating_doorway" ? { xmin: -geometry.length_m/2, xmax: geometry.length_m/2, ymin: -geometry.width_m/2, ymax: geometry.width_m/2 } : { xmin: 0, xmax: geometry.length_m, ymin: 0, ymax: geometry.width_m }; }
function displayAgents() {
  const current = state.frames[state.frame]; const next = state.frames[state.frame + 1];
  if (!next || state.playTime <= current.time) return current.agents;
  const alpha = Math.min(1, (state.playTime - current.time) / (next.time - current.time));
  const length = state.selected.geometry.length_m; const periodic = state.selected.experiment === "lane_formation" && state.selected.geometry.periodic_x;
  return current.agents.map((agent, index) => { const target = next.agents[index]; let dx = target.x_m - agent.x_m; if (periodic && Math.abs(dx) > length / 2) dx -= Math.sign(dx) * length; let x = agent.x_m + dx * alpha; if (periodic) x = (x + length) % length; return {...agent, x_m: x, y_m: agent.y_m + (target.y_m - agent.y_m) * alpha, vx_m_s: agent.vx_m_s + (target.vx_m_s - agent.vx_m_s) * alpha, vy_m_s: agent.vy_m_s + (target.vy_m_s - agent.vy_m_s) * alpha}; });
}
function drawSimulation() {
  if (!state.frames.length) return; const canvas = $("#simulation-canvas"); const {context:ctx,width,height} = canvasContext(canvas); const bounds = simulationBounds(); const pad = {l:44,r:20,t:22,b:35}; const sx = (width-pad.l-pad.r)/(bounds.xmax-bounds.xmin), sy = (height-pad.t-pad.b)/(bounds.ymax-bounds.ymin); const scale = Math.min(sx,sy); const plotW=(bounds.xmax-bounds.xmin)*scale, plotH=(bounds.ymax-bounds.ymin)*scale, ox=pad.l+(width-pad.l-pad.r-plotW)/2, oy=pad.t+(height-pad.t-pad.b-plotH)/2; const xy=(x,y)=>[ox+(x-bounds.xmin)*scale,oy+plotH-(y-bounds.ymin)*scale];
  ctx.clearRect(0,0,width,height); ctx.fillStyle="#f1f0e9"; ctx.fillRect(0,0,width,height); ctx.strokeStyle="#d8dbd4"; ctx.lineWidth=1; ctx.strokeRect(ox,oy,plotW,plotH); ctx.fillStyle="#7a8581"; ctx.font="10px system-ui"; ctx.textAlign="center";
  for(let i=0;i<=4;i++){const x=bounds.xmin+(bounds.xmax-bounds.xmin)*i/4,[px]=xy(x,bounds.ymin);ctx.strokeStyle="#e2e3dd";ctx.beginPath();ctx.moveTo(px,oy);ctx.lineTo(px,oy+plotH);ctx.stroke();ctx.fillText(x.toFixed(0),px,oy+plotH+17);} ctx.textAlign="right"; for(let i=0;i<=4;i++){const y=bounds.ymin+(bounds.ymax-bounds.ymin)*i/4,[,py]=xy(bounds.xmin,y);ctx.fillText(y.toFixed(1),ox-7,py+3);}
  if(state.selected.experiment === "alternating_doorway"){const g=state.selected.geometry, [,top]=xy(0,g.door_width_m/2),[x,bottom]=xy(0,-g.door_width_m/2);ctx.strokeStyle="#26312e";ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(x,oy);ctx.lineTo(x,top);ctx.moveTo(x,bottom);ctx.lineTo(x,oy+plotH);ctx.stroke();}
  if($("#trails").checked && state.frame>0){const start=Math.max(0,state.frame-20);const byId=new Map();for(let f=start;f<=state.frame;f++)for(const a of state.frames[f].agents){if(!byId.has(a.agent_id))byId.set(a.agent_id,[]);byId.get(a.agent_id).push(a);}ctx.lineWidth=1;for(const agents of byId.values()){ctx.strokeStyle=agents[0].desired_vx_m_s>=0?"rgba(29,116,101,.25)":"rgba(230,129,79,.25)";ctx.beginPath();agents.forEach((a,i)=>{const p=xy(a.x_m,a.y_m);i?ctx.lineTo(...p):ctx.moveTo(...p)});ctx.stroke();}}
  for(const agent of displayAgents()){const [x,y]=xy(agent.x_m,agent.y_m);const positive=agent.desired_vx_m_s>=0;ctx.beginPath();ctx.arc(x,y,Math.max(3.2,Math.min(6,scale*.1)),0,Math.PI*2);ctx.fillStyle=positive?"#1d7465":"#f1f0e9";ctx.fill();ctx.strokeStyle=positive?"#12594d":"#e06f3a";ctx.lineWidth=1.8;ctx.stroke();}
  ctx.fillStyle="#7a8581";ctx.textAlign="center";ctx.fillText("x (m)",ox+plotW/2,height-7);ctx.save();ctx.translate(11,oy+plotH/2);ctx.rotate(-Math.PI/2);ctx.fillText("y (m)",0,0);ctx.restore();
}
function numericMetricKeys() { if (!state.metrics.length) return []; return Object.keys(state.metrics[0]).filter(key => key !== "time_s" && typeof state.metrics[0][key] === "number").slice(0,4); }
function drawMetrics() {
  const canvas=$("#metric-canvas"),{context:ctx,width,height}=canvasContext(canvas);ctx.clearRect(0,0,width,height);ctx.fillStyle="#fffefa";ctx.fillRect(0,0,width,height);if(!state.metrics.length){ctx.fillStyle="#89928f";ctx.font="11px system-ui";ctx.fillText("No time-series metrics",20,30);return;}const keys=numericMetricKeys(),pad={l:39,r:12,t:10,b:25},xmax=state.metrics.at(-1).time_s||1;let values=keys.flatMap(k=>state.metrics.map(r=>r[k]).filter(Number.isFinite)),ymin=Math.min(0,...values),ymax=Math.max(1,...values);if(ymax===ymin)ymax+=1;const x=t=>pad.l+t/xmax*(width-pad.l-pad.r),y=v=>height-pad.b-(v-ymin)/(ymax-ymin)*(height-pad.t-pad.b);ctx.strokeStyle="#e2e3dd";ctx.lineWidth=1;for(let i=0;i<4;i++){const py=pad.t+i*(height-pad.t-pad.b)/3;ctx.beginPath();ctx.moveTo(pad.l,py);ctx.lineTo(width-pad.r,py);ctx.stroke();}keys.forEach((key,index)=>{ctx.strokeStyle=colors[index];ctx.lineWidth=1.6;ctx.beginPath();state.metrics.forEach((row,i)=>i?ctx.lineTo(x(row.time_s),y(row[key])):ctx.moveTo(x(row.time_s),y(row[key])));ctx.stroke();});ctx.strokeStyle="#17211f";ctx.setLineDash([3,3]);ctx.beginPath();ctx.moveTo(x(state.playTime),pad.t);ctx.lineTo(x(state.playTime),height-pad.b);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle="#78827f";ctx.font="9px system-ui";ctx.textAlign="right";ctx.fillText(ymax.toFixed(1),pad.l-5,pad.t+3);ctx.fillText(ymin.toFixed(1),pad.l-5,height-pad.b);ctx.textAlign="center";ctx.fillText(`${xmax.toFixed(0)} s`,width-pad.r,height-7);$("#metric-legend").innerHTML=keys.map((key,i)=>`<span><i style="background:${colors[i]}"></i>${escapeHtml(titleCase(key))}</span>`).join("");
}
function updateReadout() { const frame=state.frames[state.frame];if(!frame)return;const agents=displayAgents();const right=agents.filter(a=>a.desired_vx_m_s>=0).length;const speeds=agents.map(a=>Math.hypot(a.vx_m_s||0,a.vy_m_s||0));const metric=state.metrics.reduce((best,row)=>Math.abs(row.time_s-state.playTime)<Math.abs((best?.time_s??Infinity)-state.playTime)?row:best,null);const metricKey=numericMetricKeys()[0];$("#frame-readout").innerHTML=[["Agents",agents.length],["Right / left",`${right} / ${agents.length-right}`],["Mean speed",`${(speeds.reduce((a,b)=>a+b,0)/speeds.length).toFixed(2)} m/s`],[metricKey?titleCase(metricKey):"Sample",metricKey?formatValue(metric?.[metricKey]):state.frame+1]].map(([label,value])=>`<div><small>${escapeHtml(label)}</small><span class="value">${escapeHtml(value)}</span></div>`).join("");$("#current-time").textContent=`${state.playTime.toFixed(1)} s`;$("#scrubber").value=state.frame; }
function drawAll(){drawSimulation();drawMetrics();updateReadout();}
function tick(timestamp){if(!state.playing)return;if(!state.lastTick)state.lastTick=timestamp;const speed=Number($("#speed").value);state.playTime+=Math.min(.1,(timestamp-state.lastTick)/1000)*speed;state.lastTick=timestamp;const finalTime=state.frames.at(-1).time;state.playTime=Math.min(finalTime,state.playTime);while(state.frame<state.frames.length-1&&state.frames[state.frame+1].time<=state.playTime)state.frame+=1;drawAll();if(state.playTime>=finalTime){state.playing=false;$("#play").textContent="▶";return;}state.animation=requestAnimationFrame(tick);}
function openFigure(figure){const dialog=$("#lightbox");dialog.querySelector("img").src=figure.url;dialog.querySelector("img").alt=figure.description||figure.name;dialog.querySelector("h2").textContent=figure.name;dialog.querySelector("p").textContent=figure.description||"Saved experiment figure";dialog.showModal();}

document.querySelectorAll(".tabs button").forEach(button=>button.onclick=()=>activateTab(button.dataset.tab));
$("#search").oninput=event=>{state.query=event.target.value;renderRuns();};$("#refresh").onclick=()=>loadRuns();$("#sidebar-toggle").onclick=()=>$(".sidebar").classList.toggle("open");
$("#play").onclick=()=>{if(!state.frames.length)return;if(state.frame>=state.frames.length-1){state.frame=0;state.playTime=state.frames[0].time;}state.playing=!state.playing;$("#play").textContent=state.playing?"❚❚":"▶";state.lastTick=0;if(state.playing)state.animation=requestAnimationFrame(tick);};
$("#scrubber").oninput=event=>{state.frame=Number(event.target.value);state.playTime=state.frames[state.frame].time;drawAll();};$("#trails").onchange=drawSimulation;$("#copy-manifest").onclick=async()=>{await navigator.clipboard.writeText($("#manifest").textContent);$("#copy-manifest").textContent="Copied";setTimeout(()=>$("#copy-manifest").textContent="Copy JSON",1200);};
$("#lightbox > button").onclick=()=>$("#lightbox").close();$("#lightbox").onclick=event=>{if(event.target===$("#lightbox"))$("#lightbox").close();};window.onresize=()=>{if(state.frames.length)drawAll();};document.onkeydown=event=>{if(event.code==="Space"&&!event.target.matches("input,select,button")){event.preventDefault();$("#play").click();}if(event.key==="ArrowRight"&&state.frames.length){state.frame=Math.min(state.frames.length-1,state.frame+1);state.playTime=state.frames[state.frame].time;drawAll();}if(event.key==="ArrowLeft"&&state.frames.length){state.frame=Math.max(0,state.frame-1);state.playTime=state.frames[state.frame].time;drawAll();}};
loadRuns().catch(error=>{$("#empty h2").textContent="Viewer could not start";$("#empty p").textContent=error.message;});
