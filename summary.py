# summary.py - the "agent" part: an AI model reads this week's data and writes a short summary
# Uses GitHub Models (free, small limits). On GitHub Actions the built-in GITHUB_TOKEN
# is allowed to call it because weekly.yml asks for "models: read" permission.
# Input:  results.json, trends.json     Output: summary.json

import json
import os
import urllib.error
import urllib.request
from datetime import date

MODEL = "openai/gpt-4o-mini"      # small, fast model; change here if GitHub changes the list
URL = "https://models.github.ai/inference/chat/completions"


def build_facts():
    """Collect the important numbers into a short text. The model only sees this,
    so it can't make up jobs or courses that are not in our data."""
    with open("results.json", encoding="utf-8") as f:
        r = json.load(f)
    with open("trends.json", encoding="utf-8") as f:
        t = json.load(f)

    weeks = sorted(t["weekly_topics"])
    now = t["weekly_topics"][weeks[-1]]
    before = t["weekly_topics"][weeks[-2]] if len(weeks) > 1 else {}

    lines = ["MATCH BY AREA (jobs found, my average match %):"]
    lines += [f"- {a['area']}: {a['jobs']} jobs, {a['avg_match']}%" for a in r["areas"]]
    lines.append("SKILLS TO LEARN (jobs asking, my level out of 3):")
    lines += [f"- {s['skill']}: {s['jobs']} jobs, level {s['my_level']}" for s in r["learn_next"][:8]]
    lines.append("TOP COURSES (code, name, label, main skills):")
    lines += [f"- {c['code']} {c['name']} ({c['label']}): {', '.join(c['skills'][:4])}"
              for c in r.get("courses", [])[:6]]
    lines.append("BEST JOB MATCHES:")
    jobs = sorted(r["jobs"], key=lambda j: j["match"], reverse=True)[:5]
    lines += [f"- {j['title']} at {j['company']}: {j['match']}%" for j in jobs]
    lines.append("NEWS TOPICS THIS WEEK (mentions, change from last week):")
    lines += [f"- {tp}: {n} ({n - before.get(tp, 0):+d})" if before else f"- {tp}: {n}"
              for tp, n in list(now.items())[:8]]
    lines.append("PLACEMENT HEADLINES:")
    lines += [f"- {a['title']}" for a in t.get("placement_news", [])[:5]]
    return "\n".join(lines)


def ask_model(facts, token):
    """Send one chat request to GitHub Models and return the reply text."""
    instructions = (
        "You help an M.Tech Electrical Engineering student at IIT Bombay (Electronic Systems) "
        "choose skills, courses and placement roles in hardware/VLSI. "
        "Using ONLY the facts given, write 5 short bullet points in simple English, "
        "speaking to the student as 'you': what to focus on this week, which course looks best, "
        "which skill to start, what the news trend means, and one seminar or MTP topic idea "
        "based on the news topics. Do not invent numbers, companies or courses. "
        "Each bullet starts with '- ' and is one or two sentences."
    )
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": instructions},
                     {"role": "user", "content": facts}],
        "temperature": 0.3,          # low = steadier, less creative answers
        "max_tokens": 500,
    }
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=60) as reply:
        data = json.loads(reply.read())
    return data["choices"][0]["message"]["content"].strip()


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        # On your PC there is no token, so we just show what the model would get
        print("No GITHUB_TOKEN (normal on your PC). Facts the model would get:\n")
        print(build_facts())
        raise SystemExit(0)

    facts = build_facts()
    try:
        text = ask_model(facts, token)
    except Exception as error:
        # Save the reason so we can read it later with "git pull" (logs need a login to see)
        reason = str(error)
        if isinstance(error, urllib.error.HTTPError):      # the server's own message helps most
            reason += " | " + error.read().decode(errors="ignore")[:500]
        print("Model call failed:", reason)
        with open("summary.json", "w", encoding="utf-8") as f:
            json.dump({"date": date.today().isoformat(), "model": MODEL, "error": reason}, f, indent=2)
        raise SystemExit(1)
    with open("summary.json", "w", encoding="utf-8") as f:
        json.dump({"date": date.today().isoformat(), "model": MODEL, "text": text},
                  f, indent=2, ensure_ascii=False)
    print(text)
