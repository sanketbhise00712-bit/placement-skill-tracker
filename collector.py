# collector.py - Step 2: fetch India job posts from official public job APIs
# Three job-board services: Greenhouse, Ashby, SmartRecruiters.
# Output: jobs.json (one entry per job, same 5 fields for every service)

import json
import re
import html
import time
import urllib.request
import urllib.error

# ---------- Settings: which companies to read (tested in Step 1) ----------
GREENHOUSE_COMPANIES = ["tenstorrent", "sambanovasystems", "asteralabs", "netradyne"]
ASHBY_COMPANIES = ["quadric"]
SMARTRECRUITERS_COMPANIES = ["BoschGroup"]

# We keep only jobs in India
INDIA_WORDS = ["india", "bengaluru", "bangalore", "hyderabad", "pune", "noida", "chennai",
               "ahmedabad", "gurgaon", "gurugram", "coimbatore", "kochi"]

# Bosch has 600+ India jobs, most not hardware. Opening each one is slow,
# so for SmartRecruiters we first keep only titles with these whole words.
HARDWARE_TITLE_WORDS = ["hardware", "embedded", "firmware", "electronics", "circuit", "pcb",
                        "asic", "fpga", "vlsi", "soc", "rtl", "verification", "validation",
                        "analog", "power electronics", "silicon", "semiconductor", "sensor"]


# ---------- Small helper functions ----------
def get_json(url):
    """Download a URL and turn the JSON reply into Python data.
    If the server says 429 (Too Many Requests), wait and try again."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research-script)"})
    for wait in [10, 30, 60]:
        try:
            with urllib.request.urlopen(req, timeout=30) as reply:
                return json.loads(reply.read())
        except urllib.error.HTTPError as error:
            if error.code != 429:
                raise                         # any other error: give up
            print(f"  server says slow down, waiting {wait} s...")
            time.sleep(wait)
    raise RuntimeError("server kept saying Too Many Requests")


def clean_text(raw_html):
    """Job descriptions come as HTML. Remove the tags and keep plain text."""
    text = html.unescape(raw_html or "")      # &lt;p&gt;  ->  <p>
    text = re.sub(r"<[^>]+>", " ", text)      # <p>      ->  space
    return re.sub(r"\s+", " ", text).strip()  # many spaces -> one space


def is_india(text):
    """True if the location text mentions India or an Indian city."""
    return any(word in text.lower() for word in INDIA_WORDS)


def has_whole_word(text, words):
    """True if any word appears as a WHOLE word. \\b means 'word edge',
    so 'sta' would NOT match inside 'Staff' (the bug we saw in Step 1)."""
    return any(re.search(rf"\b{re.escape(w)}\b", text.lower()) for w in words)


def make_job(company, title, location, url, description):
    """Every service names its fields differently; we store them the same way."""
    return {"company": company, "title": title.strip(), "location": location,
            "url": url, "description": clean_text(description)}


# ---------- One function per job-board service ----------
def fetch_greenhouse(company):
    """Greenhouse: one request gives all jobs with descriptions."""
    data = get_json(f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs?content=true")
    jobs = []
    for job in data["jobs"]:
        location = job["location"]["name"]
        if is_india(location):
            jobs.append(make_job(company, job["title"], location,
                                 job["absolute_url"], job["content"]))
    return jobs


def fetch_ashby(company):
    """Ashby: one request gives all jobs. A job can have extra (secondary) locations."""
    data = get_json(f"https://api.ashbyhq.com/posting-api/job-board/{company}")
    jobs = []
    for job in data["jobs"]:
        places = [job.get("location", "")]
        places += [extra.get("location", "") for extra in job.get("secondaryLocations", [])]
        if is_india(" ".join(places)):
            jobs.append(make_job(company, job["title"], ", ".join(places),
                                 job["jobUrl"], job.get("descriptionHtml", "")))
    return jobs


def fetch_smartrecruiters(company):
    """SmartRecruiters: (1) the list gives titles only, 100 per page;
    (2) we open each hardware-looking job to get its description."""
    base = f"https://api.smartrecruiters.com/v1/companies/{company}/postings"
    jobs = []
    offset = 0
    while True:
        page = get_json(f"{base}?country=in&limit=100&offset={offset}")
        if not page["content"]:
            break                             # no more pages
        for post in page["content"]:
            if not has_whole_word(post["name"], HARDWARE_TITLE_WORDS):
                continue                      # skip non-hardware titles
            detail = get_json(f"{base}/{post['id']}")
            sections = detail["jobAd"]["sections"]
            description = (sections.get("jobDescription", {}).get("text", "") + " " +
                           sections.get("qualifications", {}).get("text", ""))
            jobs.append(make_job(company, post["name"], post["location"]["fullLocation"],
                                 detail.get("postingUrl", ""), description))
            time.sleep(0.5)                   # be polite
        offset += 100
    return jobs


# ---------- Main part: run everything and save ----------
if __name__ == "__main__":
    # Pair each service's function with its company list
    services = [(fetch_greenhouse, GREENHOUSE_COMPANIES),
                (fetch_ashby, ASHBY_COMPANIES),
                (fetch_smartrecruiters, SMARTRECRUITERS_COMPANIES)]

    all_jobs = []
    for fetch, companies in services:
        for company in companies:
            try:
                jobs = fetch(company)
                print(f"{company}: {len(jobs)} India jobs")
                all_jobs.extend(jobs)
            except Exception as error:        # one broken site should not stop the rest
                print(f"{company}: failed ({error})")

    # Safety check: if most sites failed this week, keep last week's file
    # instead of replacing it with a nearly empty one.
    if len(all_jobs) < 20:
        raise SystemExit(f"Only {len(all_jobs)} jobs found - something is wrong, not saving.")

    with open("jobs.json", "w", encoding="utf-8") as f:
        json.dump(all_jobs, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(all_jobs)} jobs to jobs.json")
