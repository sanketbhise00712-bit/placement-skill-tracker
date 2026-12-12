# Placement skill tracker

A small tool that collects India hardware/VLSI job posts every week, finds which skills they ask for, and compares them with my own skills to show what to learn next.

## How it works
1. `collector.py` - downloads India job posts from official public job APIs (Greenhouse, Ashby, SmartRecruiters) -> `jobs.json`
2. `extractor.py` - finds skills in each post by keyword matching, using the skill list in `skills.py` -> `jobs_tagged.json`
3. `compare.py` - compares job skills with my levels in `my_skills.py` -> `results.json`
4. `recommend.py` - ranks IITB courses by the in-demand skills they teach -> adds courses to `results.json`
5. `ee_courses.py` - downloads all EE PG course pages (course content) from the EE website -> `ee_courses.json`, used by `recommend.py`
6. `index.html` - web page that shows `results.json`

GitHub Actions keeps it up to date: `weekly.yml` runs steps 1-4 every Monday, and `monthly.yml` runs steps 5 and 4 on the 1st of each month.

## Run it on your own PC
```
python collector.py
python extractor.py
python compare.py
python -m http.server 8000
```
Then open http://localhost:8000 in a browser.
