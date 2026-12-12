# trends.py - Step 4: which skills the tech news talks about, week by week
# Reads RSS news feeds (official feeds, made for programs to read),
# counts skill mentions with the same keyword matching as extractor.py,
# and keeps a history so we can see trends over weeks.
# Output: trends.json

import json
import os
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date
from collector import clean_text
from extractor import find_skills, make_pattern

# News headlines are short and talk about TOPICS more than job skills like "UVM".
# So we also count technology topics. (Useful later for MTP / seminar ideas too.)
TOPICS = {
    "AI chips / accelerators": ["ai chip", "ai chips", "accelerator", "npu", "gpu", "inference chip"],
    "Chiplets / advanced packaging": ["chiplet", "chiplets", "advanced packaging", "packaging", "hbm", "3d ic", "osat"],
    "RISC-V": ["risc-v"],
    "SiC / GaN power devices": ["sic", "silicon carbide", "gan", "gallium nitride", "power semiconductor"],
    "EV / automotive electronics": ["ev", "electric vehicle", "automotive", "adas", "battery"],
    "RF / 5G / 6G": ["rf", "5g", "6g", "mmwave", "wireless"],
    "Photonics": ["photonics", "photonic", "optical interconnect", "silicon photonics"],
    "Memory": ["dram", "nand", "memory chip", "hbm"],
    "India fabs / ISM": ["fab", "fabs", "india semiconductor mission", "ism", "tata electronics", "micron sanand"],
    "Edge AI / IoT": ["edge ai", "iot", "internet of things", "tinyml"],
    "Biomedical electronics": ["biomedical", "medical device", "wearable", "health monitoring", "biosensor"],
    "Quantum": ["quantum"],
    "EDA / design tools": ["eda", "synopsys", "cadence", "siemens eda"],
}
TOPIC_PATTERNS = {t: [make_pattern(w) for w in words] for t, words in TOPICS.items()}


def find_topics(text):
    """Same idea as find_skills, but for the news topics above."""
    text = text.lower()
    return [t for t, pats in TOPIC_PATTERNS.items() if any(p.search(text) for p in pats)]


def google_news(query):
    """Google News gives an RSS feed for any search."""
    return ("https://news.google.com/rss/search?q=" + urllib.parse.quote(query)
            + "&hl=en-IN&gl=IN&ceid=IN:en")


# name: (feed address, kind)   kind "tech" = skill trends, "placement" = placement news
FEEDS = {
    "Google News: semiconductor India": (google_news("semiconductor India hiring"), "tech"),
    "Google News: VLSI jobs India":     (google_news("VLSI chip design jobs India"), "tech"),
    "SemiWiki":                         ("https://semiwiki.com/feed/", "tech"),
    "EE Times":                         ("https://www.eetimes.com/feed/", "tech"),
    "Electronics For You":              ("https://www.electronicsforu.com/feed", "tech"),
    "AnySilicon":                       ("https://anysilicon.com/feed/", "tech"),
    "SemiEngineering":                  ("https://semiengineering.com/feed/", "tech"),
    "VLSI System Design":               ("https://www.vlsisystemdesign.com/feed/", "tech"),
    # Student media of IITs (they post placement and internship reports).
    # Listed before Google News so their items are not cut off by the 15-item limit.
    "Insight IITB":                     ("https://insightiitb.org/feed/", "placement"),
    "The Fifth Estate, IIT Madras":     ("https://t5eiitm.org/feed/", "placement"),
    "Vox Populi, IIT Kanpur":           ("https://voxiitk.com/feed/", "placement"),
    "Scholars' Avenue, IIT Kharagpur":  ("https://www.scholarsavenue.org/feed/", "placement"),
    "Google News: IIT placements":      (google_news("IIT placements 2026 companies"), "placement"),
}

# A placement-feed item is kept only if its title has one of these words
# (student media also post about hostels, fests, etc.)
PLACEMENT_WORDS = ["placement", "placements", "intern", "internship", "recruit", "recruitment",
                   "job", "jobs", "offers", "ppo", "package"]
PLACEMENT_PATTERNS = [make_pattern(w) for w in PLACEMENT_WORDS]   # whole words only


def read_feed(url):
    """Download one RSS feed and return its items as small dictionaries."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research-script)"})
    with urllib.request.urlopen(req, timeout=30) as reply:
        root = ET.fromstring(reply.read())   # RSS is XML: <rss><channel><item>...</item>
    items = []
    for item in root.iter("item"):
        items.append({
            "title": clean_text(item.findtext("title", "")),
            "link": item.findtext("link", ""),
            "date": item.findtext("pubDate", "")[:16],          # e.g. "Fri, 11 Dec 2026"
            "text": clean_text(item.findtext("description", "")),
        })
    return items


if __name__ == "__main__":
    # Load old history if we have it, so trends build up week after week
    history = {"weekly": {}}
    if os.path.exists("trends.json"):
        with open("trends.json", encoding="utf-8") as f:
            history = json.load(f)

    year, week, _ = date.today().isocalendar()
    this_week = f"{year}-W{week:02d}"                           # e.g. "2026-W50"

    counts = Counter()
    topic_counts = Counter()
    articles, placement_news, seen = [], [], set()
    for name, (url, kind) in FEEDS.items():
        try:
            items = read_feed(url)
        except Exception as error:                              # one bad feed should not stop the rest
            print(f"{name}: failed ({error})")
            continue
        print(f"{name}: {len(items)} items")
        for it in items:
            if it["link"] in seen:
                continue                                        # same article in two feeds
            seen.add(it["link"])
            it["source"] = name
            if kind == "placement":
                if any(p.search(it["title"].lower()) for p in PLACEMENT_PATTERNS):
                    placement_news.append(it)
                continue
            text = it["title"] + " " + it["text"]
            it["skills"] = find_skills(text)
            it["topics"] = find_topics(text)
            counts.update(it["skills"])
            topic_counts.update(it["topics"])
            if it["skills"] or it["topics"]:
                articles.append(it)

    history["weekly"][this_week] = dict(counts.most_common())
    history.setdefault("weekly_topics", {})[this_week] = dict(topic_counts.most_common())
    history["updated"] = date.today().isoformat()
    history["articles"] = [{k: a[k] for k in ["title", "link", "date", "source", "skills", "topics"]}
                           for a in articles[:30]]
    history["placement_news"] = [{k: a[k] for k in ["title", "link", "date", "source"]}
                                 for a in placement_news[:15]]

    with open("trends.json", "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

    print(f"\nMost mentioned topics in news, {this_week}:")
    for topic, n in topic_counts.most_common(10):
        print(f"  {topic:30s} {n}")
    print(f"\nMost mentioned skills in news, {this_week}:")
    for skill, n in counts.most_common(10):
        print(f"  {skill:28s} {n}")
    print(f"\n{len(placement_news)} placement news items. Saved trends.json")
