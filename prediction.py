"""Rank tomorrow's study topics using only observations available today."""
from collections import defaultdict
from datetime import datetime, timedelta


def observations(data, now, topics):
    days = defaultdict(set)
    for event in data.get("interactions", []):
        when = datetime.fromisoformat(event["time"])
        if now.date() - timedelta(days=55) <= when.date() and when <= now and event["topic"] in topics:
            days[when.date()].add(event["topic"])
    return days


def distribution(days, topics):
    # Each active day contributes one vote, shared across its topics.
    return {topic: sum((topic in seen) / len(seen) for seen in days) / len(days)
            for topic in topics} if days else dict.fromkeys(topics, 0.0)


def changed_routine(days, today, topics):
    recent = [seen for day, seen in days.items() if 0 <= (today-day).days < 7]
    prior = [seen for day, seen in days.items() if 7 <= (today-day).days < 21]
    if len(recent) < 4 or len(prior) < 6:
        return False
    a, b = distribution(recent, topics), distribution(prior, topics)
    if sum(abs(a[t]-b[t]) for t in topics) / 2 >= 0.4:
        return True
    # A weekly routine can change while its overall topic mix stays the same.
    comparable = []
    for day, seen in days.items():
        if 0 <= (today-day).days < 7:
            earlier = [s for d, s in days.items() if 7 <= (today-d).days < 21
                       and d.weekday() == day.weekday()]
            if len(earlier) >= 2:
                common = set.intersection(*earlier)
                if common:
                    comparable.append(bool(common.intersection(seen)))
    return len(comparable) >= 5 and sum(comparable)/len(comparable) <= 0.4


def paired_results(data, now):
    """Compare frozen candidate and baseline first choices on observed past days."""
    observed = defaultdict(set)
    for event in data.get("interactions", []):
        if datetime.fromisoformat(event["time"]) <= now:
            observed[event["time"][:10]].add(event["topic"])
    records = {f["day"]: f for f in data.get("forecasts", [])
               if f["day"] < now.date().isoformat() and f.get("candidate_topics")
               and f.get("baseline_topics") and observed[f["day"]]}
    return [(f["candidate_topics"][0] in observed[day], f["baseline_topics"][0] in observed[day])
            for day, f in sorted(records.items())[-8:]]


def rank(data, now, details, topics, legacy):
    days = observations(data, now, topics)
    tomorrow = now.date() + timedelta(days=1)
    shifted = changed_routine(days, now.date(), topics)
    half_life = 3 if shifted else 7
    weights = {day: 0.5 ** ((now.date()-day).days / half_life) for day in days}
    total = sum(weights.values()) or 1
    same_day = [day for day in days if day.weekday() == tomorrow.weekday()]
    today_topics = days.get(now.date(), set())
    followups = [days[day+timedelta(days=1)] for day, seen in days.items()
                 if day < now.date() and seen.intersection(today_topics)
                 and day+timedelta(days=1) in days]
    ranked = []
    support = {}
    for topic in topics:
        recent = sum(w / len(days[d]) for d, w in weights.items() if topic in days[d]) / total
        weekday = (sum(weights[d] * (topic in days[d]) for d in same_day) /
                   sum(weights[d] for d in same_day)) if same_day else 0
        follow = sum(topic in seen for seen in followups) / len(followups) if len(followups) >= 2 else 0
        votes = [f["votes"][topic] for f in sorted(data.get("forecasts", []), key=lambda f: f["day"])
                 if topic in f.get("votes", {}) and
                 (tomorrow-timedelta(days=56)).isoformat() < f["day"] <= tomorrow.isoformat()][-5:]
        weekday_strength = len(same_day)/(len(same_day)+2)
        score = (0.6*recent + (0.45 if shifted else 1.2)*weekday_strength*weekday
                 + 0.12*follow + 0.20*bool(details[topic]))
        if votes:
            score += 0.08 * sum(votes)/len(votes)
        if any(topic in seen for seen in days.values()) or details[topic]:
            count = sum(topic in seen for seen in days.values())
            support[topic] = count
            reasons = [f"{count} active days", f"recent weight {recent:.2f}"]
            if shifted:
                reasons.append("recent routine change")
            if same_day:
                reasons.append(f"{sum(topic in days[d] for d in same_day)}/{len(same_day)} matching weekdays")
            if details[topic]:
                reasons.append("planner context")
            if votes:
                reasons.append(f"feedback {sum(votes):+d}")
            ranked.append((score, topic, ", ".join(reasons)))
    ranked.sort(key=lambda row: (-row[0], row[1]))
    candidate = ranked[:3]
    margin = (candidate[0][0] - candidate[1][0] if len(candidate) > 1 else
              candidate[0][0] if candidate else 0)
    count = support.get(candidate[0][1], 0) if candidate else 0
    confidence = ("high" if count >= 7 and margin >= 0.15 else
                  "medium" if count >= 3 and margin >= 0.06 else "low")
    confidence_score = round(100 * min(1, count/7) * min(1, margin/0.15))
    paired = paired_results(data, now)
    worse = len(paired) >= 5 and sum(b for _, b in paired) - sum(a for a, _ in paired) >= 2
    reason = ("recent candidate errors exceeded baseline" if worse else
              "limited evidence or close scores" if confidence == "low" else "")
    fallback = bool(reason and legacy)
    chosen = legacy if fallback else candidate
    return chosen, dict(confidence=confidence, confidence_score=confidence_score,
                        routine_changed=shifted, fallback=fallback,
                        reason=reason if fallback else "", observed_days=len(days),
                        candidate_topics=[t for _, t, _ in candidate],
                        baseline_topics=[t for _, t, _ in legacy],
                        compared=len(paired))
