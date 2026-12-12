# projects.py - suggest MTP, seminar and side project topics
# Each idea is linked to a news topic (from trends.py) and to the skills it builds.
# Score = how hot the topic is in the news  +  how much the skills help my job gaps.
# Input:  trends.json, results.json      Output: projects.json (shown on projects.html)

import json
from datetime import date

# ---- Add your own ideas here ----
# "kind": "MTP" (year-long), "Seminar" (reading + talk), "Side project" (few weeks)
# "skills": names from skills.py;  "unconventional": True keeps it on the list even with no news
PROJECT_IDEAS = [
    {"title": "Die-to-die link (UCIe-style) in RTL with a verification testbench",
     "topic": "Chiplets / advanced packaging", "kind": "MTP",
     "skills": ["RTL design", "SystemVerilog", "Testbench", "High-speed interfaces"]},
    {"title": "Chiplets and advanced packaging: what changes for test and DFT",
     "topic": "Chiplets / advanced packaging", "kind": "Seminar",
     "skills": ["DFT (general)", "JTAG", "Post-silicon validation"]},
    {"title": "Small CNN / matrix-multiply accelerator on FPGA, compared with a CPU",
     "topic": "AI chips / accelerators", "kind": "MTP",
     "skills": ["ML / AI accelerators", "FPGA", "Verilog", "Computer architecture"]},
    {"title": "How AI accelerators are built: systolic arrays, memory, dataflow",
     "topic": "AI chips / accelerators", "kind": "Seminar",
     "skills": ["ML / AI accelerators", "Computer architecture"]},
    {"title": "Pipelined RISC-V core in Verilog, checked with assertions",
     "topic": "RISC-V", "kind": "Side project",
     "skills": ["Verilog", "RTL design", "Computer architecture", "Formal verification"]},
    {"title": "UVM testbench for a RISC-V core or a UART/SPI block",
     "topic": "RISC-V", "kind": "Side project",
     "skills": ["UVM", "SystemVerilog", "Coverage", "Testbench"]},
    {"title": "GaN / SiC DC-DC converter with efficiency and EMI measurements",
     "topic": "SiC / GaN power devices", "kind": "MTP",
     "skills": ["Power electronics", "PCB design", "EMI / EMC", "Lab equipment"]},
    {"title": "Battery management system board with cell balancing and CAN output",
     "topic": "EV / automotive electronics", "kind": "MTP",
     "skills": ["Embedded C", "Microcontrollers", "Automotive (CAN / AUTOSAR)", "Analog circuits"]},
    {"title": "Motor controller on a microcontroller with an RTOS",
     "topic": "EV / automotive electronics", "kind": "Side project",
     "skills": ["RTOS", "Embedded C", "Power electronics"]},
    {"title": "Silicon photonics for chip-to-chip links (survey)",
     "topic": "Photonics", "kind": "Seminar",
     "skills": ["High-speed interfaces", "Signal integrity"]},
    {"title": "SRAM / memory controller design with timing analysis",
     "topic": "Memory", "kind": "Side project",
     "skills": ["RTL design", "STA (timing)", "MBIST"]},
    {"title": "India's semiconductor mission: which skills new fabs and OSATs need",
     "topic": "India fabs / ISM", "kind": "Seminar",
     "skills": ["Post-silicon validation", "DFT (general)"]},
    {"title": "Low-power IoT sensor node with on-device ML (TinyML)",
     "topic": "Edge AI / IoT", "kind": "Side project",
     "skills": ["Microcontrollers", "Embedded C", "ML / AI accelerators", "Python"]},
    {"title": "RF front-end or PLL study with phase-noise simulation",
     "topic": "RF / 5G / 6G", "kind": "Seminar",
     "skills": ["Analog IC design", "Circuit simulation", "DSP"]},
    {"title": "Open-source RTL-to-GDS flow (OpenLANE) on a small design",
     "topic": "EDA / design tools", "kind": "Side project",
     "skills": ["Synthesis", "STA (timing)", "TCL", "Low power (UPF)"]},
    {"title": "Wearable ECG / PPG front-end with filtering on a microcontroller",
     "topic": "Biomedical electronics", "kind": "MTP", "unconventional": True,
     "skills": ["Analog circuits", "DSP", "Microcontrollers", "PCB design"]},
    {"title": "Low-power analog front-ends for biomedical sensing (survey)",
     "topic": "Biomedical electronics", "kind": "Seminar", "unconventional": True,
     "skills": ["Analog IC design", "Analog circuits", "DSP"]},
    {"title": "Cryo-CMOS control electronics for quantum computers (survey)",
     "topic": "Quantum", "kind": "Seminar", "unconventional": True,
     "skills": ["Analog IC design", "High-speed interfaces"]},
]

WEEKS_TO_COUNT = 4      # news "hotness" = topic mentions in the last 4 weeks


def load(name):
    with open(name, encoding="utf-8") as f:
        return json.load(f)


def rank_projects(results, trends):
    # 1) How hot each topic is: mentions over the last few weeks
    weeks = sorted(trends["weekly_topics"])[-WEEKS_TO_COUNT:]
    hot = {}
    for w in weeks:
        for topic, n in trends["weekly_topics"][w].items():
            hot[topic] = hot.get(topic, 0) + n
    # 2) How useful each skill is for me: learn-next priority (jobs asking x my gap)
    priority = {i["skill"]: i["priority"] for i in results["learn_next"]}
    # 3) Two recent headlines per topic, as proof
    news = {}
    for a in trends["articles"]:
        for topic in a.get("topics", []):
            news.setdefault(topic, [])
            if len(news[topic]) < 2:
                news[topic].append({"title": a["title"], "link": a["link"]})

    rows = []
    for idea in PROJECT_IDEAS:
        useful = sum(priority.get(s, 0) for s in idea["skills"])
        rows.append({**idea, "unconventional": idea.get("unconventional", False),
                     "news_count": hot.get(idea["topic"], 0), "skill_value": round(useful, 1),
                     "gap_skills": [s for s in idea["skills"] if priority.get(s, 0) > 0],
                     "news": news.get(idea["topic"], [])})

    # Score 0-100: half from news (compared with the hottest idea), half from skill value
    max_hot = max(r["news_count"] for r in rows) or 1
    max_use = max(r["skill_value"] for r in rows) or 1
    for r in rows:
        r["score"] = round(50 * r["news_count"] / max_hot + 50 * r["skill_value"] / max_use)
    rows.sort(key=lambda r: r["score"], reverse=True)
    return rows


if __name__ == "__main__":
    rows = rank_projects(load("results.json"), load("trends.json"))
    with open("projects.json", "w", encoding="utf-8") as f:
        json.dump({"updated": date.today().isoformat(), "ideas": rows}, f, indent=2, ensure_ascii=False)
    print("Project ideas (score = news hotness + skill value for my gaps)\n")
    for r in rows:
        print(f"  {r['score']:3d}  {r['kind']:12s} {r['title'][:60]:60s} news {r['news_count']}")
