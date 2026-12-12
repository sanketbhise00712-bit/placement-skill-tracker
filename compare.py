# compare.py - Step 5: compare job skills with your skills
# Input:  jobs_tagged.json (from extractor.py), my_skills.py
# Output: printed report + results.json (used later by the web page)

import json
from collections import Counter
from datetime import date
from skills import SKILLS
from my_skills import MY_SKILLS
from courses import COURSES, MY_COURSES, COURSE_LEVEL

MAX_LEVEL = 3


def course_skills(code):
    """Skills a course teaches: hand-written list in courses.py
    plus skills found in its real content (ee_courses.json), if we have it."""
    skills = set(COURSES.get(code, ("", "", []))[2])
    try:
        with open("ee_courses.json", encoding="utf-8") as f:
            for c in json.load(f):
                if c["code"] == code:
                    skills.update(c["skills"])
    except FileNotFoundError:
        pass
    return skills


# Levels you get from your courses: finished = COURSE_LEVEL;
# a course you are doing now, or only auditing, gives half of it
FROM_COURSES = {}
for code, (status, tag) in MY_COURSES.items():
    level = COURSE_LEVEL
    if status == "now" or tag == "audit":
        level = COURSE_LEVEL / 2
    for s in course_skills(code):
        FROM_COURSES[s] = max(FROM_COURSES.get(s, 0), level)


def my_level(skill):
    """Your level in a skill: the higher of my_skills.py and what your courses gave you."""
    return max(MY_SKILLS.get(skill, 0), FROM_COURSES.get(skill, 0))


def match_percent(job_skills):
    """How well you fit one job, from 0 to 100.
    Each skill the job asks for gives you (your level / 3) points; we take the average.
    Example: job asks A and B, you are 3 in A and 0 in B -> (1.0 + 0.0) / 2 = 50%."""
    if not job_skills:
        return 0
    points = [my_level(s) / MAX_LEVEL for s in job_skills]
    return round(100 * sum(points) / len(points))


def main_area(job_skills):
    """The area (Digital design, Embedded, ...) that most of the job's skills belong to."""
    areas = Counter(SKILLS[s][0] for s in job_skills if SKILLS[s][0] != "Programming")
    return areas.most_common(1)[0][0] if areas else "Programming"


if __name__ == "__main__":
    with open("jobs_tagged.json", encoding="utf-8") as f:
        jobs = [j for j in json.load(f) if j["is_hardware"]]

    # 1) Match % and main area for every job
    for job in jobs:
        job["match"] = match_percent(job["skills"])
        job["area"] = main_area(job["skills"])

    # 2) Learn-next list. A skill is worth learning if many jobs ask for it
    #    AND your level is low.  priority = (jobs asking) x (how far you are from 3)
    demand = Counter(s for j in jobs for s in j["skills"])
    learn_next = []
    for skill, n_jobs in demand.items():
        gap = (MAX_LEVEL - my_level(skill)) / MAX_LEVEL      # 0 = no gap, 1 = full gap
        learn_next.append({"skill": skill, "area": SKILLS[skill][0], "jobs": n_jobs,
                           "my_level": my_level(skill), "priority": round(n_jobs * gap, 1)})
    learn_next.sort(key=lambda x: x["priority"], reverse=True)

    # 3) Per area: how many jobs, and your average match in them
    areas = {}
    for job in jobs:
        areas.setdefault(job["area"], []).append(job["match"])
    area_summary = [{"area": a, "jobs": len(m), "avg_match": round(sum(m) / len(m))}
                    for a, m in areas.items()]
    area_summary.sort(key=lambda x: x["jobs"], reverse=True)

    # ---------- Print the report ----------
    print(f"Hardware jobs compared: {len(jobs)}\n")
    print("By area:")
    for a in area_summary:
        print(f"  {a['area']:16s} {a['jobs']:3d} jobs   your avg match {a['avg_match']}%")

    print("\nLearn next (most jobs x biggest gap):")
    for x in learn_next[:10]:
        print(f"  {x['skill']:28s} asked in {x['jobs']:2d} jobs, your level {x['my_level']}")

    print("\nYour best-matching jobs:")
    for job in sorted(jobs, key=lambda j: j["match"], reverse=True)[:8]:
        print(f"  {job['match']:3d}%  {job['company']:12s} {job['title'][:55]}")

    # ---------- Save for the web page (Step 6) ----------
    results = {"updated": date.today().isoformat(),   # e.g. "2026-12-11"
               "areas": area_summary, "learn_next": learn_next,
               "jobs": [{k: j[k] for k in ["company", "title", "location", "url",
                                            "skills", "match", "area"]} for j in jobs]}
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\nSaved results.json")
