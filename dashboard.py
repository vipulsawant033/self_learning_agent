"""Build a read-only snapshot for the local dashboard."""
import json
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from threading import Event, Lock, Thread

import briefing
import evaluation
import simulation
import decisions
from web_chat import Chats

from behaviour import forecast_details, outcomes, save_forecast
from learning import baseline, completed, predict
from scheduling import parse_time, study_planner
from storage import read_data, save_data


def comparison(rows):
    """Compare disjoint, equally sized samples of up to seven observations."""
    size = min(7, len(rows) // 2)
    if not size:
        return None
    return dict(size=size, first=averages(rows[:size]), latest=averages(rows[-size:]))


def averages(rows):
    return [round(sum(values) / len(rows), 1) for values in zip(*rows)]


def analytics(data, now):
    days = {(now.date() - timedelta(days=i)).isoformat(): 0 for i in reversed(range(7))}
    for row in data["history"]:
        day = row.get("logged_at", "")[:10]
        if day in days:
            days[day] += row["actual_minutes"]
    order = {h["task_id"]: i for i, h in enumerate(data["history"]) if "task_id" in h}
    saved = sorted(completed(data), key=lambda row: order[row[0]["id"]])
    errors = [(abs(baseline(t)-actual), abs(t["prediction"]["minutes"]-actual))
              for t, actual in saved if t.get("prediction")]
    observed = sorted(outcomes(data, now.date()), key=lambda row: row[0]["day"])
    hits = [(100 if f["topics"][0] in seen else 0,) for f, seen in observed]
    return dict(days=days, count=len(errors), errors=averages(errors),
                effort=comparison(errors), questions=comparison(hits),
                observed=len(hits), matches=sum(hit > 0 for hit, in hits))


def explanation(task, reason):
    lines = [f"At the first study block: {reason}." if reason else
             "No study block fits before this deadline."]
    guess = task.get("prediction")
    if not guess:
        return lines + ["No learned estimate was saved for this task."]
    lines.append(f"Original estimate {baseline(task)} min. Saved recommendation {guess['minutes']} min.")
    if {"count", "actual_total", "original_total", "subject"} <= guess.keys():
        lines.append(f"Based on {guess['count']} earlier {task['kind']} tasks "
                     f"({guess['subject']}), with {guess['actual_total']} min logged "
                     f"against {guess['original_total']} min estimated.")
    if guess.get("fallback"):
        lines.append("Kept the original because the model had more error on recent tasks.")
    return lines


def snapshot(data, now=None):
    now = now or datetime.now()
    plan, left = study_planner(data, now)
    deferred, _ = decisions.policy(data, now)
    reasons = {}
    for block in plan:
        reasons.setdefault(block["task_id"], block["reason"])
    missing = {t["id"]: t["remaining_minutes"] for t in left}
    tasks, events = [], []
    for task in sorted(data["tasks"], key=lambda t: t["due"]):
        title = task["title"]
        if task["kind"] == "lecture":
            if task.get("lecture_status") != "cancelled":
                end = datetime.fromisoformat(task["due"]) + timedelta(minutes=task["estimated_minutes"])
                events.append(dict(start=task["due"], end=end.isoformat(timespec="minutes"),
                                   title=title, kind="lecture", id=task["id"]))
            continue
        why = explanation(task, reasons.get(task["id"])) if task["remaining_minutes"] else []
        if task["id"] in deferred and task["id"] not in reasons:
            why[0] = "Study deferred until " + deferred[task["id"]] + "."
        tasks.append(dict(id=task["id"], title=title, kind=task["kind"], due=task["due"],
                          subject=task.get("subject", ""), remaining=task["remaining_minutes"],
                          missing=missing.get(task["id"], 0),
                          scheduled=task["id"] in reasons,
                          deferred_until=deferred.get(task["id"]),
                          why=why))
    for block in plan:
        if (events and events[-1]["id"] == block["task_id"]
                and events[-1]["end"] == block["start"]):
            events[-1]["end"] = block["end"]
        else:
            events.append(dict(start=block["start"], end=block["end"], title=block["title"],
                               id=block["task_id"], kind="study"))
    for key in ("busy", "calendar_busy"):
        for window in data.get(key, []):
            events.append(dict(start=window["start"], end=window["end"], kind="busy", title="Busy"))
    ranked, details, confidence = forecast_details(data, now)
    tomorrow = (now.date() + timedelta(days=1)).isoformat()
    saved = next((f for f in data.get("forecasts", []) if f["day"] == tomorrow), {})
    return dict(demo=data.get("demo", False), now=now.isoformat(timespec="minutes"), name=data.get("display_name", ""),
                tasks=tasks, events=sorted(events, key=lambda e: e["start"]),
                forecasts=[dict(topic=t, reason=r, lines=details[t]) for _, t, r in ranked],
                forecast_info=confidence,
                forecast_saved=saved.get("latest", saved.get("topics", [])),
                decisions=decisions.report(data),
                analytics=analytics(data, now),
                evaluation=evaluation.report(data, now, plan),
                briefings=[briefing.cached(data, now.date() + timedelta(days=i)) for i in (0, 1)],
                availability=data["availability"])


WEB = Path(__file__).with_name("web")


def change(body):
    import planner
    action = body["action"]
    if action in ("prepare-today", "prepare-tomorrow"):
        briefing.prepare(today=action == "prepare-today")
        return
    if action in ("availability", "busy"):
        planner.add_window(action, body["start"], body["end"])
        return
    if action == "log":
        planner.log_work(int(body["id"]), int(body["minutes"]), body.get("done") is True)
        return
    data = read_data()
    if action in ("save-plan", "decision"):
        if action == "save-plan":
            decisions.save_plan(data, datetime.now())
        else:
            decisions.record(data, int(body["task_id"]), body["choice"], datetime.now(), body.get("until"))
        planner.save_data(data)
        return
    if action == "forecast":
        ranked, _, _ = save_forecast(data, datetime.now())
        if not ranked:
            raise ValueError("Add study questions or upcoming work first.")
        save_data(data)
        return
    if action == "forecast-feedback":
        tomorrow = (datetime.now().date() + timedelta(days=1)).isoformat()
        record = next((f for f in data.get("forecasts", []) if f["day"] == tomorrow), None)
        topic, vote = body["topic"], body["vote"]
        if (not record or topic not in record.get("latest", record["topics"])
                or type(vote) is not int or vote not in (-1, 1)):
            raise ValueError("Save a forecast before rating its suggestions.")
        record.setdefault("votes", {})[topic] = vote
        save_data(data)
        return
    if action == "name":
        data["display_name"] = body["name"].strip()[:40]
        save_data(data)
        return
    if action != "task" or body["kind"] not in ("lecture", "quiz", "assignment"):
        raise ValueError("Choose a task type")
    minutes = int(body["minutes"])
    title = body["title"].strip()
    if not title or not 1 <= minutes <= 10080:
        raise ValueError("Enter a title and 1 to 10080 minutes")
    task = dict(id=max((t["id"] for t in data["tasks"]), default=0) + 1,
                title=title, subject=body.get("subject", "").strip(), kind=body["kind"],
                due=parse_time(body["due"]).isoformat(timespec="minutes"),
                estimated_minutes=minutes, remaining_minutes=minutes, weight=None, weight_unit=None)
    prediction = predict(data, task)
    if prediction:
        task.update(original_minutes=minutes, prediction=prediction)
    data["tasks"].append(task)
    planner.save_data(data)


class Handler(BaseHTTPRequestHandler):
    write_lock = Lock()

    @property
    def host(self):
        return f"127.0.0.1:{self.server.server_port}"

    def send_content(self, content, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.headers.get("Host") != self.host:
            return self.send_error(403)
        if self.path == "/api":
            try:
                return self.send_content(json.dumps(snapshot(read_data())).encode(), "application/json")
            except (ValueError, OSError, KeyError, TypeError, OverflowError):
                return self.send_content(b"Check study_data.json and reload.", "text/plain", 500)
        assets = {"/simulation": ("simulation.html", "text/html"),
                  "/simulation.js": ("simulation.js", "text/javascript"),
                  "/chat.js": ("chat.js", "text/javascript"), "/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
                  "/app.js": ("app.js", "text/javascript"), "/hills.svg": ("hills.svg", "image/svg+xml")}
        if self.path not in assets:
            return self.send_error(404)
        name, mime = assets[self.path]
        self.send_content((WEB / name).read_bytes(), mime)

    def do_POST(self):
        if (self.headers.get("Host") != self.host or self.headers.get("Origin") != "http://" + self.host
                or self.path not in ("/api", "/chat", "/simulate") or self.headers.get("Content-Type") != "application/json"):
            return self.send_error(403)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= (2800000 if self.path == "/chat" else 16384):
                raise ValueError("Invalid request size")
            body = json.loads(self.rfile.read(length))
            if self.path == "/simulate":
                return self.send_content(json.dumps(simulation.simulate(body)).encode(), "application/json")
            with self.write_lock:
                if self.path == "/chat":
                    result = self.server.chats.respond(body)
                    return self.send_content(json.dumps(result).encode(), "application/json")
                change(body)
        except (ValueError, OSError, KeyError, TypeError, AttributeError, OverflowError) as exc:
            return self.send_content(str(exc).encode(), "text/plain", 400)
        self.send_content(b"{}", "application/json")


def serve(port, brief_at=None):
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.chats = Chats()
        stop = Event()
        if brief_at is not None:
            thread = Thread(target=briefing.worker, args=(brief_at, False, stop), daemon=True)
            thread.start()
        print(f"Open http://127.0.0.1:{server.server_port} (Ctrl+C to stop)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()
            if brief_at is not None:
                thread.join()
