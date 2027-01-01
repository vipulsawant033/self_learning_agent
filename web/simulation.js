// 30-day simulation client: render scenario results and control timeline playback.

// Cache DOM access and define the available scenario events and defaults.
const el = id => document.getElementById(id);
const defaults = {meeting:8, routine:15, urgent:12, feedback:19, vote:-1};
const names = {meeting:"Unexpected meeting", routine:"Change study routine", urgent:"Urgent assignment", feedback:"Rate previous suggestion"};
let result, day = 1, timer = null;

// Build enabled/day controls for each configurable scenario event.
function settings(values) {
  el("settings").replaceChildren();
  for (const [key, name] of Object.entries(names)) {
    const row = document.createElement("label");
    const enabled = document.createElement("input");
    enabled.type = "checkbox";
    enabled.name = key+"Enabled";
    enabled.checked = values[key] !== null;
    const select = document.createElement("select");
    select.name = key;
    select.setAttribute("aria-label", name+" day");
    for (let n=key==="feedback"?2:1; n<=30; n++) {
      select.add(new Option("Day "+n, n));
    }
    select.value = values[key] ?? defaults[key];
    select.disabled = !enabled.checked;
    enabled.onchange = () => { select.disabled = !enabled.checked; };
    row.append(enabled, document.createTextNode(" "+name+" "), select);
    el("settings").append(row);
  }
  el("scenario").elements.vote.value = values.vote;
}

// Append a text element to a named output container.
function line(parent, text, tag="p") {
  const node = document.createElement(tag);
  node.textContent = text;
  el(parent).append(node);
}

// Stop timeline playback and restore the play button state.
function stop() {
  if (timer !== null) clearInterval(timer);
  timer = null;
  el("play").textContent = "Play";
  el("play").setAttribute("aria-pressed","false");
}

// Draw scenario and baseline forecast match rates through the selected day.
function chart(n) {
  const svg = el("accuracyChart"), ns = "http://www.w3.org/2000/svg";
  svg.replaceChildren();
  for (const [series, color, dashed] of [[result.days,"#205d4b",false],[result.baseline,"#426497",true]]) {
    const points = series.slice(0,n).map((row,i) => row.observed ?
      (10+i*280/29)+","+(100-90*row.matches/row.observed) : null).filter(Boolean);
    const path = document.createElementNS(ns,"polyline");
    path.setAttribute("points",points.join(" "));
    path.setAttribute("fill","none");
    path.setAttribute("stroke",color);
    path.setAttribute("stroke-width","3");
    if (dashed) path.setAttribute("stroke-dasharray","6 4");
    svg.append(path);
  }
  svg.setAttribute("aria-label",n===1 ? "No observed forecast days yet" :
    "Through day "+n+", scenario "+result.days[n-1].matches+" of "+result.days[n-1].observed+
    " matches, baseline "+result.baseline[n-1].matches+" of "+result.baseline[n-1].observed);
}

// Render all simulation details for one selected day.
function show(n) {
  if (!result) return;
  day = Math.max(1, Math.min(30,n));
  const row = result.days[day-1], base = result.baseline[day-1];
  el("day").value = day;
  el("day").setAttribute("aria-valuetext","Day "+day+" of 30");
  el("dayLabel").textContent = day+" of 30";
  el("dateLabel").textContent = "Day "+day+" · "+row.date;
  el("previous").disabled = day===1;
  el("following").disabled = day===30;
  for (const id of ["events","blocks","metrics","comparison","timeline","suggestions"]) el(id).replaceChildren();
  chart(day);

  // Rebuild accessible buttons for direct day selection.
  for (let i=1; i<=30; i++) {
    const button = document.createElement("button");
    button.textContent = i;
    button.setAttribute("aria-label", "Day "+i);
    if (i===day) button.setAttribute("aria-current","step");
    button.onclick = () => {stop(); show(i); el("timeline").children[i-1].focus();};
    el("timeline").append(button);
  }

  // List today's scenario events, feedback, and scheduled study blocks.
  if (!row.events.length) line("events","No scenario changes today.");
  for (const event of row.events) line("events",event);
  if (row.feedback) line("events","Feedback recorded · "+(row.feedback.vote>0?"Helpful":"Unhelpful"));
  for (const block of row.blocks) line("blocks",block.start+"–"+block.end+" · "+block.title);
  if (!row.blocks.length) line("blocks","No study blocks fit today.");
  line("metrics","Question today · "+row.topic);
  line("metrics","First saved prediction · "+(row.predicted || "None yet"));
  line("metrics","Tomorrow's first suggestion · "+(row.next_question || "None yet"));
  line("metrics","Candidate confidence · "+row.confidence+
    (row.routine_changed ? " · Routine change detected" : "")+
    (row.fallback ? " · Previous ranking used" : ""));
  for (const item of row.suggestions) line("suggestions",item.question+" · "+item.reason);
  line("metrics","New task estimate · "+row.estimate+" min"+
    (row.recommendation===null?" · No saved prediction":" · Recommended "+row.recommendation+" min"));
  // Compare original and predicted task estimates only when evaluated tasks exist.
  line("metrics","Average error · "+(row.error.length ?
    "Original "+row.error[0]+" min, predicted "+row.error[1]+" min ("+row.evaluated+" tasks)" : "No evaluated tasks yet"));

  // Show scenario-versus-baseline forecasting and overdue-task results.
  line("comparison","Scenario · "+row.matches+"/"+row.observed+" forecast matches · "+row.overdue.length+" overdue tasks");
  line("comparison","Baseline · "+base.matches+"/"+base.observed+" forecast matches · "+base.overdue+" overdue tasks");
  if (row.overdue.length) line("comparison","Overdue · "+row.overdue.join(", "));
}

// Run the server simulation and switch the page to the first day.
async function run(values) {
  stop();
  el("status").textContent = "Running simulation…";
  el("scenario").querySelector("button[type=submit]").disabled = true;
  try {
    const response = await fetch("/simulate",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(values)});
    if (!response.ok) throw Error(await response.text());
    result = await response.json();
    settings(result.settings);
    show(1);
    el("status").textContent = "Simulation ready.";
  } catch (err) {
    el("status").textContent = "Could not run simulation. "+err.message;
  } finally {
    el("scenario").querySelector("button[type=submit]").disabled = false;
  }
}

// Collect form values, including which scenario events are enabled.
el("scenario").onsubmit = event => {
  event.preventDefault();
  const form = event.currentTarget.elements, values = {vote:Number(form.vote.value)};
  for (const key of Object.keys(names)) values[key] = form[key+"Enabled"].checked ? Number(form[key].value) : null;
  run(values);
};

// Wire timeline controls and automatic playback.
el("defaults").onclick = () => run(defaults);
el("day").oninput = event => {stop(); show(Number(event.target.value));};
el("previous").onclick = () => {stop(); show(day-1);};
el("following").onclick = () => {stop(); show(day+1);};
el("reset").onclick = () => {stop(); show(1);};
el("play").onclick = () => {
  if (!result) return;
  if (timer !== null) return stop();
  if (day===30) show(1);
  el("play").textContent = "Pause";
  el("play").setAttribute("aria-pressed","true");
  timer = setInterval(() => {show(day+1); if (day===30) stop();}, 900);
};
settings(defaults);
run(defaults);
