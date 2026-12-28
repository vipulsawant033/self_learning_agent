// Dashboard client: load planner data, render it, and submit user actions to the API.

// DOM helpers and shared date-formatting utilities.
const $ = id => document.getElementById(id);
const dialog = document.querySelector("dialog");
const form = document.querySelector("form");
const escapeText = value => String(value).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
const fmt = (d, options) => d.toLocaleDateString("en-US",options);
const short = d => fmt(d,{month:"short",day:"numeric"});
const key = d => [d.getFullYear(),String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");
const shift = (d,n) => new Date(d.getFullYear(),d.getMonth(),d.getDate()+n);
const questions = {plan:"When should I study?", lectures:"Which lectures are scheduled?", deadlines:"What’s due soon?", revision:"What should I revise?", progress:"How much have I completed?"};
let selectedDemo = false;
let data, selected, pending, action;

// Render a compact first-versus-latest comparison with labelled progress bars.
function trend(target, sample, labels, unit, group) {
  if (!sample) {
    $(target).textContent = "Compare changes after at least two "+group+".";
    return;
  }
  const max = unit==="%" ? 100 : Math.max(1,...sample.first,...sample.latest);
  $(target).innerHTML = ["first","latest"].map(period => {
    const heading = (period==="first"?"First":"Latest")+" "+sample.size;
    return `<div><b>${heading}</b>${labels.map((label,i) => {
      const value = sample[period][i];
      return `<label>${label} · ${value}${unit}<progress aria-label="${heading} ${label}" value="${value}" max="${max}"></progress></label>`;
    }).join("")}</div>`;
  }).join("");
}

// Fetch the latest dashboard state and re-render the page.
async function load() {
  try {
    const response = await fetch("/api");
    if(!response.ok) throw Error(await response.text());
    data = await response.json();
    selected ??= new Date(data.now);
    render();
    $("error").hidden = true;
  } catch(e) {
    $("error").hidden = false;
    $("error").textContent = "Unable to refresh. " + e.message;
  }
}

// Render task summaries, forecasts, analytics, evaluations, and briefings.
function render() {
  $("demo").hidden = !data.demo;
  if (!selectedDemo && data.demo) {
    selected = shift(new Date(data.now), 1);
    selectedDemo = true;
  }
  const now = new Date(data.now);
  pending = data.tasks.filter(t=>t.remaining);
  const done = data.tasks.length-pending.length;
  const risk = pending.filter(t=>t.missing).length;
  $("date").textContent = fmt(now,{weekday:"long",month:"long",day:"numeric"});
  $("hello").textContent = "Good " + (now.getHours()<12?"morning":now.getHours()<17?"afternoon":"evening") + (data.name?", "+data.name:"");
  $("profile").textContent = data.name ? data.name.slice(0,2).toUpperCase() : "Me";
  $("summary").textContent = !pending.length ? (done?"All tasks complete.":"Add your first task and set aside time to study.") :
    pending.length+" open task"+(pending.length===1?"":"s")+" · "+(risk?risk+(risk===1?" needs":" need")+" more study time":"All work fits your schedule");
  $("count").textContent = pending.length;
  $("progress").textContent = done+" of "+data.tasks.length+" tasks complete · "+pending.reduce((s,t)=>s+t.remaining,0)+" min left";
  $("bar").max = data.tasks.length||1;
  $("bar").value = done;
  $("log").disabled = !pending.length;
  $("tasks").innerHTML = pending.map(t=>`<div class="entry" id="task-${Number(t.id)}" tabindex="-1"
    role="group" aria-labelledby="task-title-${Number(t.id)}"><div><b id="task-title-${Number(t.id)}">${escapeText(t.title)}</b>
    <span>${escapeText(t.subject||t.kind)} · ${short(new Date(t.due))}, ${t.due.slice(11,16)}</span>
    ${t.due<data.now?"<em>Overdue</em>":t.missing?"<em>"+t.missing+" min unscheduled</em>":""}
    <details><summary>Why this plan?</summary>
    ${t.why.map(line=>`<p>${escapeText(line)}</p>`).join("")}
    <p>Earlier deadlines come first. Recent ratings can adjust priority by up to 15 minutes for similar work when capacity allows. Imminent deadlines and low spare capacity remain protected.</p></details>
    ${t.deferred_until ? "<p>Deferred until "+escapeText(t.deferred_until)+"</p>" : ""}
    <details><summary>Give feedback or change timing</summary><div class="decision-actions">
    ${t.scheduled ? `<button data-choice="helpful" data-task="${Number(t.id)}">Helpful</button>
    <button data-choice="incorrect" data-task="${Number(t.id)}">Incorrect</button>` : ""}
    <button data-choice="reschedule" data-task="${Number(t.id)}">Reschedule</button>
    <button data-choice="skip" data-task="${Number(t.id)}">Skip today</button>
    ${t.deferred_until ? `<button data-choice="restore" data-task="${Number(t.id)}">Restore schedule</button>` : ""}
    </div></details></div>
    <button data-log="${Number(t.id)}" title="Log work">${Number(t.remaining)} min</button></div>`).join("") || "<p>No pending assignments or quizzes.</p>";
  $("forecast").innerHTML = data.forecasts.map(f=>`<details><summary>${questions[f.topic]}</summary>
    <p>${escapeText(f.reason)}</p>${f.lines.map(l=>"<div>"+escapeText(l)+"</div>").join("")}</details>`).join("") ||
    "<p>Add upcoming work or record questions with the planner CLI to start seeing suggestions.</p>";
  const info = data.forecast_info;
  $("forecastInfo").textContent = data.forecasts.length ?
    `Candidate confidence · ${info.confidence} (${info.confidence_score}/100 heuristic) · ${info.observed_days} active days.`+
    (info.routine_changed ? " Recent routine changed." : "")+
    (info.fallback ? " Previous ranking used · "+info.reason+"." : "") :
    "No suggestions yet.";
  $("saveForecast").disabled = !data.forecasts.length;
  $("saveForecast").textContent = data.forecast_saved.length ? "Update suggestions" : "Save forecast";
  $("forecastStatus").textContent = data.forecast_saved.length ? "First forecast saved for evaluation." : "";
  document.querySelectorAll("[data-rate-topic]").forEach(button => button.remove());
  for (const f of data.forecasts) {
    if (!data.forecast_saved.includes(f.topic)) continue;
    const row = document.createElement("div");
    row.dataset.rateTopic = f.topic;
    for (const [label, vote] of [["Helpful",1],["Unhelpful",-1]]) {
      const button = document.createElement("button");
      button.textContent = label+" · "+questions[f.topic];
      button.onclick = () => forecastAction({action:"forecast-feedback",topic:f.topic,vote});
      row.append(button);
    }
    $("forecast").append(row);
  }
  const {days, count, errors, effort, questions:history, observed, matches} = data.analytics;
  $("learningSource").textContent = data.demo ? "Synthetic demo results" : "Your recorded outcomes";
  trend("effortTrend",effort,["Original","Predicted"]," min","completed tasks with saved predictions");
  $("matchRate").textContent = observed ?
    `First topic matched on ${matches} of ${observed} observed days · ${Math.round(matches*1000/observed)/10}%` :
    "Save a forecast with the tomorrow command and record next-day questions with ask.";
  trend("questionTrend",history,["Matched"],"%","observed forecast days");
  const values = Object.values(days);
  $("studyTotal").textContent = values.reduce((a,b)=>a+b,0)+" minutes logged";
  $("activity").innerHTML = Object.entries(days).map(([date,value]) =>
    `<div><b>${value}</b><progress aria-label="${date} minutes" value="${value}" max="${Math.max(1,...values)}"></progress>${fmt(new Date(date+"T12:00"),{weekday:"short"})}</div>`
  ).join("");
  $("samples").textContent = count ? "Average miss across "+count+" completed tasks · lower is better" :
    "Complete a task with a saved prediction to compare estimates.";
  $("errors").innerHTML = errors.map((v,i) =>
    `<label>${i?"Predicted":"Original"} · ${v} min<progress value="${v}" max="${Math.max(1,...errors)}"></progress></label>`
  ).join("");
  const metrics = $("evaluation");
  metrics.replaceChildren();
  for (const [label, description] of Object.entries(data.evaluation)) {
    const term = document.createElement("dt");
    const detail = document.createElement("dd");
    term.textContent = label;
    detail.textContent = description;
    metrics.append(term, detail);
  }
  renderBriefings();
  renderDecisions();
  week();
}

function renderDecisions() {
  const report = data.decisions, box = $("decisionHistory");
  $("decisionSummary").textContent = report.rated_tasks+" rated tasks · "+report.worked+
    " with later work · "+report.finished+" completed later · "+report.minutes+" min logged later.";
  box.replaceChildren();
  if (!report.rows.length) {
    box.textContent = "Save a plan or give feedback on a task to start the history.";
    return;
  }
  for (const row of report.rows) {
    const panel = document.createElement("details"), title = document.createElement("summary");
    title.textContent = row.time.slice(0,19)+" · "+row.action+" · "+row.title;
    panel.append(title);
    const note = document.createElement("p");
    note.textContent = (row.block ? row.block.start+"–"+row.block.end+" · "+row.block.reason :
      "No scheduled block at the time.")+(row.until ? " · Deferred until "+row.until : "")+
      " · "+row.later_minutes+" min logged later"+(row.completed_later ? " · Completed later" : "");
    panel.append(note);
    box.append(panel);
  }
  if (report.total > report.rows.length) {
    const note = document.createElement("p");
    note.textContent = "Showing the latest "+report.rows.length+" of "+report.total+
      " entries. Run planner.py decisions for the full history.";
    box.append(note);
  }
}

async function decisionAction(body) {
  $("decisionStatus").textContent = "Saving…";
  try {
    const response = await fetch("/api",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(body)});
    if (!response.ok) throw Error(await response.text());
    await load();
    $("decisionStatus").textContent = "Decision saved.";
    if (body.task_id) $("task-"+body.task_id)?.focus({preventScroll:true});
  } catch (err) {
    $("decisionStatus").textContent = err.message;
  }
}
$("savePlan").onclick = () => decisionAction({action:"save-plan"});

async function forecastAction(body) {
  try {
    const response = await fetch("/api",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(body)});
    if (!response.ok) throw Error(await response.text());
    await load();
    if (body.action==="forecast-feedback") {
      $("forecastStatus").textContent = "Feedback saved.";
      $("forecastStatus").focus({preventScroll:true});
    }
  } catch (err) {
    $("forecastStatus").textContent = err.message;
  }
}
$("saveForecast").onclick = () => forecastAction({action:"forecast"});

// Return calendar events that overlap the requested day.
function events(day) {
  return data.events.filter(e=>e.start<key(shift(day,1))+"T00:00" && e.end>key(day)+"T00:00");
}

// Render the selected week and its availability and agenda entries.
function week() {
  const monday = shift(selected,-((selected.getDay()+6)%7));
  $("month").textContent = short(monday)+" – "+short(shift(monday,6))+", "+shift(monday,6).getFullYear();
  $("days").innerHTML = Array.from({length:7},(_,i)=>{
    const d=shift(monday,i), on=key(d)===key(selected);
    return `<button data-day="${key(d)}" class="${on?"selected":""}" aria-pressed="${on}"
      aria-label="${fmt(d,{weekday:"long",month:"long",day:"numeric",year:"numeric"})}">${fmt(d,{weekday:"short"})}<b>${d.getDate()}</b><i aria-hidden="true" class="${events(d).length?"active":""}"></i></button>`;
  }).join("");
  const day=key(selected);
  const windows=data.availability.filter(w=>w.start<key(shift(selected,1))+"T00:00" && w.end>day+"T00:00");
  const times=e=>[e.start.slice(0,10)<day?"00:00":e.start.slice(11,16),e.end.slice(0,10)>day?"24:00":e.end.slice(11,16)];
  $("agenda").innerHTML = (windows.length?"<p>Availability · "+windows.map(w=>times(w).join("–")).join(", ")+"</p>":"")+
    (events(selected).map(e=>`<div class="entry ${e.kind}"><time>${times(e).join("<br>")}</time><div><b>${escapeText(e.title)}</b><span>${{study:"Study session",lecture:"Lecture",busy:"Reserved time"}[e.kind]}</span></div>
    ${e.kind==="study"?'<button data-log="'+Number(e.id)+'">Log work</button>':""}</div>`).join("") ||
    "<p>No sessions scheduled for "+short(selected)+".</p>");
}

// Navigation controls move by one week or return to the server's current date.
$("next").onclick=()=>{selected=shift(selected,7);week()};
$("prev").onclick=()=>{selected=shift(selected,-7);week()};
$("today").onclick=()=>{selected=new Date(data.now);week()};
$("profile").onclick=()=>openForm("name");

// Delegate button actions for day selection and opening task, time, or log forms.
document.addEventListener("click",e=>{
  const button=e.target.closest("button");
  if(!button||!data)return;
  const {day,open,log,choice,task}=button.dataset;
  if(day){
    selected=new Date(day+"T12:00");
    week();
    $("days").querySelector(`[data-day="${day}"]`)?.focus();
  }
  if(open)openForm(open);
  if(log)openForm("log",log);
  if(choice==="reschedule")openForm("decision-time",task);
  else if(choice)decisionAction({action:"decision",choice,task_id:Number(task)});
});

// Build and display the appropriate modal form for the requested action.
function openForm(mode,id) {
  if(!data)return;
  action=mode;
  $("warning").textContent="";
  $("heading").textContent={task:"Add task or lecture",availability:"Add time",name:"Personalize dashboard",log:"Log study time",
    "decision-time":"Reschedule study"}[mode];
  const date=key(selected);
  const minutes='<label>Minutes<input required name="minutes" type="number" min="1" max="10080" value="30"></label>';
  const time=(label,name,hour)=>`<label>${label}<input required name="${name}" type="datetime-local" value="${date}T${hour}:00"></label>`;
  $("fields").innerHTML={
    "decision-time":'<input type="hidden" name="task_id" value="'+Number(id)+'">'+
      '<label>Earliest start<input required type="datetime-local" name="until"></label>',
    name:'<label>Display name<input name="name" maxlength="40"></label>',
    task:'<label>Title<input name="title" required maxlength="120"></label><label>Subject<input name="subject" maxlength="80"></label><label>Type<select name="kind"><option>assignment</option><option>quiz</option><option>lecture</option></select></label>'+time("Deadline or lecture start","due",21)+minutes,
    availability:'<label>Type<select name="window"><option value="availability">Available to study</option><option value="busy">Busy</option></select></label>'+time("Start","start",18)+time("End","end",20),
    log:'<label>Task<select name="id">'+pending.map(t=>`<option value="${Number(t.id)}" ${String(t.id)===id?"selected":""}>${escapeText(t.title)} (#${Number(t.id)}) · ${t.remaining} min left</option>`).join("")+'</select></label>'+minutes+'<label><input type="checkbox" name="done"> Finished early</label><span>Logging all remaining minutes completes the task.</span>'
  }[mode];
  if (mode==="decision-time") {
    const next = new Date(new Date(data.now).getTime()+60*60000);
    form.elements.until.value = key(next)+"T"+String(next.getHours()).padStart(2,"0")+":"+String(next.getMinutes()).padStart(2,"0");
  }
  if(mode==="name")form.elements.namedItem("name").value=data.name;
  if(mode==="log"){
    const picker=form.elements.namedItem("id");
    picker.onchange=()=>form.elements.minutes.value=Math.min(30,pending[picker.selectedIndex].remaining);
    picker.onchange();
  }
  dialog.showModal();
}

// Close the modal and submit form data as a JSON API action.
$("close").onclick=()=>dialog.close();
form.onsubmit=async e=>{
  e.preventDefault();
  const body=Object.fromEntries(new FormData(form));
  body.action=body.window||action;
  if (action==="decision-time") {
    body.action="decision";
    body.choice="reschedule";
  }
  body.done=body.done==="on";
  $("submit").disabled=true;
  try {
    const res=await fetch("/api",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
    if(!res.ok)throw Error(await res.text());
    dialog.close();
    await load();
    if (body.task_id || (body.action==="log" && body.id)) {
      const taskId = body.task_id || body.id;
      ($("task-"+taskId) || $("taskProgressTitle")).focus({preventScroll:true});
    }
  }catch(err){$("warning").textContent=err.message}
  finally{$("submit").disabled=false}
};
load();

// Render today's and tomorrow's briefing status, actions, and saved content.
function renderBriefings() {
  const box = $("briefings");
  box.replaceChildren();
  data.briefings.forEach((record, index) => {
    const day = index ? "Tomorrow" : "Today";
    const row = document.createElement("div");
    row.className = "entry";
    const info = document.createElement("div");
    const title = document.createElement("b");
    title.textContent = day;
    const status = document.createElement("span");
    status.textContent = !record ? "Not prepared" : record.stale ? "Planner changed · refresh needed" :
      "Prepared " + record.prepared.replace("T", " at ");
    info.append(title, status);
    const button = document.createElement("button");
    button.textContent = record ? "Refresh" : "Prepare";
    button.setAttribute("aria-label", button.textContent + " briefing for " + day);
    // Prepare or refresh the briefing for today or tomorrow.
    button.onclick = async () => {
      button.disabled = true;
      try {
        const res = await fetch("/api", {method:"POST", headers:{"Content-Type":"application/json"},
          body:JSON.stringify({action:"prepare-" + day.toLowerCase()})});
        if (!res.ok) throw Error(await res.text());
        await load();
      } catch (err) {
        status.textContent = err.message;
      } finally {
        button.disabled = false;
      }
    };
    row.append(info, button);
    box.append(row);
    if (!record || record.stale) return;
    // Expand saved briefing details into a readable details panel.
    const panel = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = "Read briefing · " + record.day;
    panel.append(summary);
    function line(tag, text) {
      const el = document.createElement(tag);
      el.textContent = text;
      panel.append(el);
    }
    for (const risk of record.risks) line("p", "Shortfall · " + risk);
    for (const section of record.sections) {
      line("b", section.question);
      if (section.reason) line("span", section.reason);
      line("p", section.lines.join(" · ") || "No matching entries.");
    }
    if (!record.sections.length && !record.risks.length) line("p", "No upcoming work yet.");
    box.append(panel);
  });
}

// Refresh stale dashboard data when the tab becomes visible again.
document.addEventListener("visibilitychange", () => {
  if (!document.hidden && !dialog.open) load();
});
