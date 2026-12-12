# recommend.py - suggest IITB courses that teach the skills the job market wants
# Input:  results.json (from compare.py), courses.py
# Output: printed ranking + adds "courses" to results.json (for the web page)

import json
import os
from courses import (COURSES, MY_COURSES, TAKEN, CURRENT, MAX_PER_SEM,
                     CORES_NEEDED, ELECTIVES_NEEDED, NEXT_CORE_LIST)
from skills import SKILLS
from compare import my_level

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
    if code in TAKEN or code in CURRENT:
        continue                              # already done or doing it now
    # Course score = sum of the priorities of the skills it teaches
    score = sum(priority.get(s, 0) for s in skills)
    # Keep the useful skills, biggest first, to explain the score
    useful = sorted((s for s in skills if priority.get(s, 0) > 0),
                    key=lambda s: priority[s], reverse=True)
    # Link to the course page on the EE website (only for EE courses)
    url = f"https://www.ee.iitb.ac.in/academics/courses/{code}/" if code.startswith("EE") else ""
    ranking.append({"code": code, "name": name, "group": group, "core": "core" in group,
                    "score": round(score, 1), "skills": useful, "url": url})

ranking.sort(key=lambda c: c["score"], reverse=True)

# EE5 rule: any CORES_NEEDED courses from the Sem 1 + Sem 2 core lists.
core_codes = [code for code, (_, group, _) in COURSES.items() if "core" in group]
cores_done = [c for c, (status, tag) in MY_COURSES.items() if tag == "core"]
cores_left = max(0, CORES_NEEDED - len(cores_done))

# Next semester: at most MAX_PER_SEM courses. Cores still needed come first,
# then the best other courses fill any free places. The rest = "Additional learning".
# (only cores from the list offered next semester)
best_cores = [c for c in ranking if c["group"] == NEXT_CORE_LIST][:min(cores_left, MAX_PER_SEM)]
best_other = [c for c in ranking if c not in best_cores and c["score"] > 0]
take_next = best_cores + best_other[:MAX_PER_SEM - len(best_cores)]
for c in ranking:
    if c in take_next:
        c["label"] = "Suggested"
    elif c["score"] == 0:
        c["label"] = "Low match now"
    else:
        c["label"] = "Additional learning"
# Keep the suggested ones at the top of the list
ranking.sort(key=lambda c: (c["label"] != "Suggested", -c["score"]))

core_plan = {"done": cores_done, "needed": CORES_NEEDED, "left": cores_left,
             "best_cores": [c["code"] for c in ranking if c["core"]][:cores_left]}
print(f"Core courses: {len(cores_done)} of {CORES_NEEDED} done ({', '.join(cores_done)}); "
      f"{cores_left} left. Best cores to finish the rule: {', '.join(core_plan['best_cores'])}\n")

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
results["core_plan"] = core_plan

# ---------- Score card: 6 core + 4 electives (seminar and project are separate) ----------
electives_done = [c for c, (status, tag) in MY_COURSES.items() if tag == "elective"]
extra_done = [f"{c} ({tag})" for c, (status, tag) in MY_COURSES.items() if tag in ("additional", "audit")]
electives_left = max(0, ELECTIVES_NEEDED - len(electives_done))
best_electives = [c["code"] for c in ranking if not c["core"] and c["score"] > 0][:electives_left]
results["coursework"] = {
    "core": {"done": cores_done, "needed": CORES_NEEDED, "best_next": core_plan["best_cores"]},
    "elective": {"done": electives_done, "needed": ELECTIVES_NEEDED, "best_next": best_electives},
    "extra": extra_done,
}
print(f"Electives: {len(electives_done)} of {ELECTIVES_NEEDED} done; best next: {', '.join(best_electives)}")

# ---------- Profile paths: one entry per profile (area), all treated equally ----------
# For each profile: jobs found, my match, my average level in its skills,
# the skills I miss most, and the courses that would build it most.
area_info = {a["area"]: a for a in results["areas"]}
profiles = []
for area in sorted({a for a, _ in SKILLS.values()} - {"Programming"}):
    area_skills = [s for s, (a, _) in SKILLS.items() if a == area]
    avg_level = sum(my_level(s) for s in area_skills) / len(area_skills)
    missing = sorted(area_skills, key=my_level)[:4]                  # lowest levels first
    # course value for THIS profile = how much it would lift my weak skills here
    course_value = []
    for code, (name, group, skills) in all_courses.items():
        if code in TAKEN or code in CURRENT:
            continue
        gain = sum(3 - my_level(s) for s in skills if s in area_skills)
        if gain > 0:
            course_value.append((gain, code, name, group))
    course_value.sort(reverse=True)
    profiles.append({
        "profile": area,
        "jobs": area_info.get(area, {}).get("jobs", 0),
        "match": area_info.get(area, {}).get("avg_match"),
        "readiness": round(100 * avg_level / 3),                     # my skills in this profile, 0-100
        "missing": missing,
        "courses": [{"code": c, "name": n, "group": g} for _, c, n, g in course_value[:3]],
    })
profiles.sort(key=lambda p: p["readiness"], reverse=True)
results["profiles"] = profiles
print("\nProfile paths (readiness = my average level in the profile's skills):")
for p in profiles:
    print(f"  {p['profile']:18s} ready {p['readiness']:3d}%  jobs {p['jobs']:3d}  "
          f"courses: {', '.join(c['code'] for c in p['courses'])}")
with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
