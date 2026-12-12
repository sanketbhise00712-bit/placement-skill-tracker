# summary.py - weekly summary, written by fixed rules (no AI needed, always free)
# It reads this week's numbers and fills sentence templates with them.
# (We first used GitHub Models for this, but GitHub shut that service down on 2026-07-30.)
# Input:  results.json, trends.json     Output: summary.json

import json
from datetime import date

# Project / seminar ideas for each news topic (topic names from trends.py).
# Edit or add your own ideas here.
TOPIC_IDEAS = {
    "Chiplets / advanced packaging": "a die-to-die link (UCIe-style) in RTL with a small verification testbench",
    "AI chips / accelerators": "a small CNN or matrix-multiply accelerator on FPGA, compared with a CPU",
    "RISC-V": "a pipelined RISC-V core in Verilog, verified with simple assertions",
    "SiC / GaN power devices": "a GaN or SiC based DC-DC converter design with efficiency measurements",
    "EV / automotive electronics": "a battery management system (BMS) board with cell balancing and CAN output",
    "RF / 5G / 6G": "an RF front-end or PLL study with simulation of phase noise",
    "Photonics": "a survey seminar on silicon photonics for chip-to-chip links",
    "Memory": "an SRAM or memory controller design with timing analysis",
    "India fabs / ISM": "a seminar on India's semiconductor mission and which skills new fabs and OSATs need",
    "Edge AI / IoT": "a low-power IoT sensor node with on-device ML (TinyML) on a microcontroller",
    "Biomedical electronics": "a wearable ECG or PPG front-end with filtering and a microcontroller",
    "Quantum": "a seminar on cryo-CMOS control electronics for quantum computers",
    "EDA / design tools": "an open-source flow study (OpenLANE) on a small design, from RTL to GDS",
}


def load(name):
    with open(name, encoding="utf-8") as f:
        return json.load(f)


def make_bullets(r, t):
    bullets = []

    # 1) Courses: score card progress and next semester's picks
    cw = r.get("coursework")
    take = [c for c in r.get("courses", []) if c["label"] == "Suggested"]
    if cw and take:
        core = cw["core"]
        names = ", ".join(f"{c['code']} ({c['name']})" for c in take)
        bullets.append(f"Core courses: {len(core['done'])} of {core['needed']} done. "
                       f"Best picks for next semester: {names}.")

    # 2) The top skill to start, and where to learn it
    skill = r["learn_next"][0]
    course = next((c for c in r.get("courses", []) if skill["skill"] in c["skills"]), None)
    where = (f"{course['code']} teaches it" if course
             else "no course teaches it, so learn it through self-study or a project")
    bullets.append(f"Skill to start now: {skill['skill']}. It is asked in {skill['jobs']} jobs "
                   f"and your level is {skill['my_level']} of 3; {where}.")

    # 3) Where you fit best right now
    areas = [a for a in r["areas"] if a["jobs"] >= 5]
    best_area = max(areas, key=lambda a: a["avg_match"])
    best_job = max(r["jobs"], key=lambda j: j["match"])
    bullets.append(f"You fit best in {best_area['area']} now ({best_area['avg_match']}% match). "
                   f"Top job match: {best_job['title']} at {best_job['company']} ({best_job['match']}%).")

    # 4) Biggest gap where real jobs exist: many jobs but low readiness
    profiles = [p for p in r.get("profiles", []) if p["jobs"] >= 5]
    if profiles:
        gap = min(profiles, key=lambda p: p["readiness"])
        first = gap["courses"][0]["code"] if gap["courses"] else "self-study"
        bullets.append(f"Biggest gap with real demand: {gap['profile']} ({gap['jobs']} jobs, "
                       f"you are {gap['readiness']}% ready). Start with {first} and "
                       f"{', '.join(gap['missing'][:2])}.")

    # 5) News trend and a seminar / project idea from it
    weeks = sorted(t["weekly_topics"])
    now = t["weekly_topics"][weeks[-1]]
    if now:
        top = max(now, key=now.get)
        text = f"Hottest news topic this week: {top} ({now[top]} mentions"
        if len(weeks) > 1:
            change = now[top] - t["weekly_topics"][weeks[-2]].get(top, 0)
            text += f", {change:+d} from last week"
        text += ")."
        if top in TOPIC_IDEAS:
            text += f" Seminar or project idea: {TOPIC_IDEAS[top]}."
        bullets.append(text)

    return bullets


if __name__ == "__main__":
    bullets = make_bullets(load("results.json"), load("trends.json"))
    text = "\n".join("- " + b for b in bullets)
    with open("summary.json", "w", encoding="utf-8") as f:
        json.dump({"date": date.today().isoformat(), "model": "rule-based", "text": text},
                  f, indent=2, ensure_ascii=False)
    print(text)
