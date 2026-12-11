# extractor.py - Step 3: find which skills each job asks for (keyword matching)
# Input:  jobs.json         (from collector.py)
# Output: jobs_tagged.json  (same jobs + "skills" + "is_hardware")

import json
import re
from collections import Counter
from skills import SKILLS
from collector import has_whole_word, HARDWARE_TITLE_WORDS   # reuse, don't rewrite


def make_pattern(word):
    """Build a search pattern for one keyword.
    (?<![a-z0-9]) = no letter/digit just before it
    (?![a-z0-9])  = no letter/digit just after it
    So "sta" matches "STA" but not "staff". re.escape makes "c++" safe to search."""
    return re.compile(r"(?<![a-z0-9])" + re.escape(word) + r"(?![a-z0-9])")


# Build all patterns once at the start (faster than building them for every job)
PATTERNS = {name: [make_pattern(w) for w in words] for name, (area, words) in SKILLS.items()}


def find_skills(text):
    """Return the list of skill names found in the text."""
    text = text.lower()
    return [name for name, patterns in PATTERNS.items()
            if any(p.search(text) for p in patterns)]


def is_hardware_job(title, skills):
    """A job counts as hardware if it asks for 2+ skills outside 'Programming'
    (Python or C++ alone could be any software job),
    or if the title itself says hardware and it asks for at least 1 such skill."""
    hw = [s for s in skills if SKILLS[s][0] != "Programming"]
    title_says_hw = has_whole_word(title, HARDWARE_TITLE_WORDS)
    return len(hw) >= 2 or (title_says_hw and len(hw) >= 1)


if __name__ == "__main__":
    with open("jobs.json", encoding="utf-8") as f:
        jobs = json.load(f)

    for job in jobs:
        job["skills"] = find_skills(job["title"] + " " + job["description"])
        job["is_hardware"] = is_hardware_job(job["title"], job["skills"])

    with open("jobs_tagged.json", "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

    # Short report: how many hardware jobs, and the most wanted skills among them
    hw_jobs = [j for j in jobs if j["is_hardware"]]
    print(f"{len(hw_jobs)} of {len(jobs)} jobs look like hardware jobs\n")
    counts = Counter(skill for j in hw_jobs for skill in j["skills"])
    print("Most asked skills (in hardware jobs):")
    for skill, n in counts.most_common(15):
        print(f"  {skill:28s} {n:3d} jobs  ({100 * n // len(hw_jobs)}%)")
