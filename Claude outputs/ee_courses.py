# ee_courses.py - download the EE department course list (IITB) with course content
# Source: https://www.ee.iitb.ac.in/academics/courses/  (one detail page per course)
# Output: ee_courses.json (code, name, level, credits, content, skills found in content)
#
# Each detail page looks like this (as plain text):
#   EE739 Postgraduate
#   Processor Design
#   Credits 6  Type Theory  Half sem No
#   Course Content
#   ...topics...
#   Text / References
#   ...books...
# Run it rarely (course content changes once a year), not every week.
#   python ee_courses.py          -> download all pages again and tag skills
#   python ee_courses.py retag    -> only tag skills again (after editing skills.py), no download

import json
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser
from skills import SKILLS, COURSE_WORDS, COURSE_IGNORE_WORDS
from extractor import make_pattern           # same whole-word matching as for job posts

LIST_URL = "https://www.ee.iitb.ac.in/academics/courses/"
ONLY_PG = True                               # M.Tech: skip UG courses


# Skill words for courses = job-post words (minus confusing ones) + extra course words
COURSE_PATTERNS = {
    name: [make_pattern(w) for w in words + COURSE_WORDS.get(name, [])
           if w not in COURSE_IGNORE_WORDS]
    for name, (area, words) in SKILLS.items()
}


def find_course_skills(text):
    """Return the skill names found in a course name + content."""
    text = text.lower()
    return [name for name, patterns in COURSE_PATTERNS.items()
            if any(p.search(text) for p in patterns)]


def get_html(url):
    """Download a page and return its HTML as text."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research-script)"})
    with urllib.request.urlopen(req, timeout=30) as reply:
        return reply.read().decode("utf-8", errors="replace")


class TextLines(HTMLParser):
    """Turn HTML into a list of text lines. Skips scripts, styles and menus."""
    SKIP = {"script", "style", "nav", "header", "footer", "noscript"}

    def __init__(self):
        super().__init__()
        self.lines, self.skip_depth = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip_depth += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip_depth > 0:
            self.skip_depth -= 1

    def handle_data(self, data):
        text = re.sub(r"\s+", " ", data).strip()
        if text and self.skip_depth == 0:
            self.lines.append(text)


def page_lines(raw_html):
    parser = TextLines()
    parser.feed(raw_html)
    return parser.lines


def course_codes(list_html):
    """Find all course links like /academics/courses/EE739/ on the list page."""
    codes = re.findall(r'/academics/courses/([A-Za-z]{2}\s?\d{3,4}[A-Za-z]?)/', list_html)
    return sorted(set(c.upper().replace(" ", "") for c in codes))


def parse_course(code, lines):
    """Pick the fields out of the text lines of one detail page."""
    course = {"code": code, "name": "", "level": "", "credits": "", "content": ""}
    for i, line in enumerate(lines):
        # Header: "EE739 Postgraduate" (on one line, or split in two) -> then the name
        two = line + " " + (lines[i + 1] if i + 1 < len(lines) else "")
        m = re.match(re.escape(code) + r"\s+(Postgraduate|Undergraduate)", two, re.I)
        if m and not course["level"]:
            course["level"] = "PG" if m.group(1).lower().startswith("post") else "UG"
            skip = 1 if re.match(re.escape(code) + r"\s+(Post|Under)", line, re.I) else 2
            course["name"] = lines[i + skip] if i + skip < len(lines) else ""
        if line == "Credits" and i + 1 < len(lines) and not course["credits"]:
            course["credits"] = lines[i + 1]
    # Course content = lines between "Course Content" and "Text / References"
    if "Course Content" in lines:
        start = lines.index("Course Content") + 1
        end = next((j for j in range(start, len(lines))
                    if lines[j].lower().startswith(("text / references", "text/references",
                                                    "back to course list"))), len(lines))
        course["content"] = " ".join(lines[start:end])
    return course


if __name__ == "__main__" and "retag" in sys.argv:
    with open("ee_courses.json", encoding="utf-8") as f:
        courses = json.load(f)
    for c in courses:
        c["skills"] = find_course_skills(c["name"] + " " + c["content"])
    with open("ee_courses.json", "w", encoding="utf-8") as f:
        json.dump(courses, f, indent=2, ensure_ascii=False)
    print(f"Tagged again: {sum(1 for c in courses if c['skills'])} of {len(courses)} courses have skills")

elif __name__ == "__main__":
    codes = course_codes(get_html(LIST_URL))
    print(f"{len(codes)} course links found on the list page")

    courses = []
    for n, code in enumerate(codes, 1):
        try:
            c = parse_course(code, page_lines(get_html(LIST_URL + code + "/")))
        except Exception as error:            # one bad page should not stop the run
            print(f"  {code}: could not read ({error})")
            continue
        if ONLY_PG and c["level"] == "UG":
            continue
        c["skills"] = find_course_skills(c["name"] + " " + c["content"])
        courses.append(c)
        print(f"  [{n}/{len(codes)}] {code} {c['name'][:40]:40s} skills: {len(c['skills'])}")
        time.sleep(1)                          # be polite to the department server

    with open("ee_courses.json", "w", encoding="utf-8") as f:
        json.dump(courses, f, indent=2, ensure_ascii=False)
    no_content = [c["code"] for c in courses if not c["content"]]
    print(f"\nSaved {len(courses)} courses to ee_courses.json")
    if no_content:
        print("No 'Course Content' found for:", ", ".join(no_content))
