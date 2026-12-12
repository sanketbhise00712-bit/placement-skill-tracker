# recommend.py - suggest IITB courses that teach the skills the job market wants
# Input:  results.json (from compare.py), courses.py
# Output: printed ranking + adds "courses" to results.json (for the web page)

import json
import os
from courses import COURSES, TAKEN, MAX_PER_SEM

# Real course content from the EE website (made by ee_courses.py), if it exists.
# Skills = hand-written ones in courses.py + skills found in the real content.
# EE courses not in courses.py are added too, as "Other EE (PG)".
all_courses = {code: (name, group, list(skills)) for code, (name, group, skills) in COURSES.items()}
if os.path.exists("ee_courses.json"):
    with open("ee_courses.json", encoding="utf-8") as f:
        for c in json.load(f):
            if c["code"] in all_courses:
                name, group, skills = all_courses[c["code"]]
                skills += [s for s in c["skills"] if s not in skills]
            else:
                all_courses[c["code"]] = (c["name"], "Other EE (PG)", c["skills"])

with open("results.json", encoding="utf-8") as f:
    results = json.load(f)

# priority of each skill = (jobs asking for it) x (how far you are from level 3)
# compare.py already worked this out in the "learn_next" list
priority = {item["skill"]: item["priority"] for item in results["learn_next"]}

ranking = []
for code, (name, group, skills) in all_courses.items():
    if code in TAKEN:
        continue                              # already done
    # Course score = sum of the priorities of the skills it teaches
    score = sum(priority.get(s, 0) for s in skills)
    # Keep the useful skills, biggest first, to explain the score
    useful = sorted((s for s in skills if priority.get(s, 0) > 0),
                    key=lambda s: priority[s], reverse=True)
    # Link to the course page on the EE website (only for EE courses)
    url = f"https://www.ee.iitb.ac.in/academics/courses/{code}/" if code.startswith("EE") else ""
    ranking.append({"code": code, "name": name, "group": group,
                    "score": round(score, 1), "skills": useful, "url": url})

ranking.sort(key=lambda c: c["score"], reverse=True)

# You can take at most MAX_PER_SEM courses a semester: the top ones are "Suggested",
# the other useful ones are "Additional learning" (audit, NPTEL, self-study)
for i, c in enumerate(ranking):
    if c["score"] == 0:
        c["label"] = "Low match now"
    elif i < MAX_PER_SEM:
        c["label"] = "Suggested"
    else:
        c["label"] = "Additional learning"

print("Course suggestions (higher score = teaches more in-demand skills you lack)\n")
for c in ranking:
    print(f"  {c['score']:5.1f}  {c['code']:7s} {c['name'][:45]:45s} [{c['group']}] {c['label']}")
    print(f"         teaches: {', '.join(c['skills'][:4]) or '-'}")

# Skills with high priority that NO course teaches -> learn them yourself
taught = {s for _, _, skills in all_courses.values() for s in skills}
self_learn = [i["skill"] for i in results["learn_next"][:10] if i["skill"] not in taught]
print("\nIn-demand skills no course covers (self-study or project):", ", ".join(self_learn))

results["courses"] = ranking
results["self_learn"] = self_learn
with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
