"""Build every labs page from the committed JSON in data/.

No network, no model, no key. Run: python3 tools/build.py
"""

import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"


def esc(v):
    return html.escape(str("" if v is None else v))


CSS = """
  :root { --bg:#0b0d10; --panel:#12161b; --line:#232a33; --text:#e6edf3; --muted:#8b96a5;
          --green:#3fb950; --amber:#d29922; --red:#f85149; --accent:#58a6ff; --violet:#a371f7; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
         font:15px/1.62 ui-sans-serif,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
  .wrap { max-width:900px; margin:0 auto; padding:40px 22px 80px; }
  .eyebrow { font:600 12px/1 ui-monospace,Menlo,monospace; letter-spacing:.16em;
             text-transform:uppercase; color:var(--violet); }
  h1 { font-size:30px; line-height:1.16; margin:14px 0 8px; letter-spacing:-.02em; }
  h2 { font-size:17px; margin:34px 0 10px; }
  p { margin:0 0 10px; }
  a { color:var(--accent); text-decoration:none; } a:hover { text-decoration:underline; }
  .sub { color:var(--muted); max-width:700px; }
  .prov { border:1px solid #2b2140; background:#161022; color:#c0aee8; border-radius:10px;
          padding:10px 14px; font:12px/1.6 ui-monospace,Menlo,monospace; margin:16px 0 24px; }
  .big { display:flex; gap:14px; flex-wrap:wrap; margin:18px 0 8px; }
  .stat { border:1px solid var(--line); background:var(--panel); border-radius:10px; padding:12px 16px; min-width:150px; }
  .stat b { display:block; font:700 26px/1.1 ui-monospace,Menlo,monospace; }
  .stat span { color:var(--muted); font-size:12px; }
  .card { border:1px solid var(--line); background:var(--panel); border-radius:12px;
          padding:14px 16px; margin-bottom:10px; }
  .card .t { font-weight:600; }
  .card .m { color:var(--muted); font-size:12px; margin-top:2px; }
  .row { display:flex; gap:18px; flex-wrap:wrap; margin-top:8px;
         font:12px/1.6 ui-monospace,Menlo,monospace; color:#aab4c0; }
  .row b { color:var(--text); }
  .flag { font:600 11px/1 ui-monospace,Menlo,monospace; padding:3px 7px; border-radius:999px; }
  .flag.no { background:#3d1418; color:#ff8b86; }
  .flag.yes { background:#132b1a; color:#5fd47a; }
  .quote { border-left:2px solid var(--line); padding-left:12px; color:#9aa5b1;
           font:12px/1.6 ui-monospace,Menlo,monospace; margin:8px 0; }
  .fix { border:1px solid #1b3557; background:#0f1c2e; border-radius:8px; padding:10px 12px;
         color:#cfe3fb; margin:8px 0; }
  details { border:1px solid var(--line); background:var(--panel); border-radius:10px;
            padding:12px 14px; margin-bottom:8px; }
  summary { cursor:pointer; font-weight:600; }
  ol { margin:8px 0 0 18px; padding:0; } li { margin-bottom:8px; }
  .listen { color:var(--muted); font-size:12px; }
  .bars { margin:6px 0 4px; }
  .barrow { display:grid; grid-template-columns:230px 1fr 44px; gap:10px; align-items:center;
            font:12px/1.9 ui-monospace,Menlo,monospace; color:#aab4c0; }
  .bt { background:#1a1f26; border-radius:4px; height:9px; display:block; overflow:hidden; }
  .bf { display:block; height:9px; background:linear-gradient(90deg,#a371f7,#58a6ff); }
  .bn { text-align:right; color:var(--text); }
  footer { margin-top:40px; padding-top:18px; border-top:1px solid var(--line);
           font:12px/1.7 ui-monospace,Menlo,monospace; color:#6f7b8a; }
"""

NAV = ('<a href="index.html">labs</a> / <a href="https://bytetrooper.github.io/builds/">the five builds</a>')


def page(title, eyebrow, body, prov):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="eyebrow">{esc(eyebrow)}</div>
  {body}
  <div class="prov">{prov}</div>
  <footer>{NAV}<br>Built by <a href="https://github.com/ByteTrooper/labs">labs</a>.
  Jobs, skills, salaries and application outcomes are real hirist data. Company and institute names in that
  dataset are fictional and are shown as they came back.</footer>
</div>
</body>
</html>
"""


def load(name):
    return json.loads((DATA / name).read_text())


def prov_line(d, tools):
    return (f"Real hirist MCP data, pulled {esc(d['pulled_at'])}. {tools}. "
            "Saved as JSON in <code>data/</code> and rendered by <code>tools/build.py</code>. "
            "No model call and no key at page load.")


def build_ghost():
    d = load("ghost.json")
    jobs = sorted(d["jobs"], key=lambda j: -(j["days_listed"] or 0))
    moved = sum(1 for j in jobs if j["moved"])
    never = [j for j in jobs if not j["moved"]]
    oldest = max(jobs, key=lambda j: j["days_listed"] or 0)
    cards = []
    for j in jobs:
        flag = ('<span class="flag yes">moved someone</span>' if j["moved"]
                else '<span class="flag no">never moved anyone</span>')
        days = f'{j["days_listed"]} days' if j["days_listed"] is not None else "unknown"
        cards.append(f"""
  <div class="card">
    <div class="t">{esc(j['title'])}</div>
    <div class="m">{esc(j['company'])} / listed {esc(days)} / posted {esc(j['posted_on'])} / {esc(j['status'])}</div>
    <div class="row"><span><b>{j['applied']:,}</b> applied</span><span><b>{j['opened']:,}</b> opened</span>
      <span><b>{j['shortlisted']:,}</b> shortlisted</span><span><b>{j['rejected']:,}</b> rejected</span>
      <span><b>{j['untouched']:,}</b> untouched</span>{flag}</div>
  </div>""")
    body = f"""
  <h1>A ghost posting is one that takes your resume and never looks.</h1>
  <p class="sub">For the eight hirist postings with the most applications: how long each has been listed, how many people applied, how many were ever opened, and whether the employer moved a single person forward. A posting that collected 1,805 resumes and opened none is not a long shot. It is a listing that was left running.</p>
  <div class="big">
    <div class="stat"><b>{len(jobs)}</b><span>postings checked</span></div>
    <div class="stat"><b>{moved}</b><span>moved at least one person</span></div>
    <div class="stat"><b>{len(never)}</b><span>never moved anyone</span></div>
    <div class="stat"><b>{sum(j['applied'] for j in jobs):,}</b><span>applications in these eight</span></div>
  </div>
  <p class="sub">The oldest posting still taking applications has been listed {oldest['days_listed']} days and has collected {oldest['applied']:,} applications, of which {oldest['opened']:,} were ever opened.</p>
  {''.join(cards)}
  <p class="sub">Moved means shortlisted or rejected after being opened. A posting where every application sits on Applied has not been triaged at all, so the queue is the employer's, not the candidate's.</p>"""
    (DOCS / "ghost.html").write_text(page(
        "Ghost check", "labs / ghost check", body,
        prov_line(d, "Tools: <code>run_sql</code> on the applications table for the funnel, <code>get_job</code> for the posting dates")))


def build_fixline():
    d = load("fixline.json")
    jobs = sorted(d["jobs"], key=lambda j: j["score"])
    cards = []
    for j in jobs:
        cards.append(f"""
  <div class="card">
    <div class="t">{j['score']} / 100 &nbsp; {esc(j['title'])}</div>
    <div class="m">{esc(j['company'])} / {j['findings']} rules fired / biggest costs {j['penalty']} points</div>
    <p style="margin:10px 0 4px"><b>{esc(j['reason'])}</b></p>
    <div class="quote">from the posting: {esc(j['jd_quote'])}</div>
    <div class="fix">The fix: {esc(j['fix'])}</div>
    <div class="m">On this resume: {esc(j['resume_evidence'])} Applying it moves the score to {j['score_after']}.</div>
  </div>""")
    body = f"""
  <h1>One line, and the rule it removes.</h1>
  <p class="sub">For each posting, the single highest-cost rule that fired against this resume, the exact line in the posting that caused it, and the one line to add to the resume. No rewriting, no padding. If the honest answer is that he has not used the thing, the card says so.</p>
  {''.join(cards)}"""
    (DOCS / "fixline.html").write_text(page(
        "The one-line fix", "labs / the one-line fix", body,
        prov_line(d, "Tools: <code>get_job</code> for the posting text, then rejectme's nine deterministic rules run offline over <code>fixtures/resume.txt</code>")))


def build_fit():
    d = load("fit.json")
    s = d["summary"]
    ex = d["examples_hidden"]
    cards = []
    for j in ex:
        cards.append(f"""
  <div class="card">
    <div class="t">{esc(j['title'])}</div>
    <div class="m">{esc(j['company'])} / asks {esc(j['min_experience_yrs'])} to {esc(j['max_experience_yrs'])} years / {esc(j['min_salary_lpa'])} to {esc(j['max_salary_lpa'])} LPA / {j['applications_count']:,} applications</div>
  </div>""")
    words = ", ".join(f"{w} {n}" for w, n in s["words"])
    body = f"""
  <h1>The title is doing the filtering, not the work.</h1>
  <p class="sub">A search for jobs requiring both Python and FastAPI returned {s['total']} postings. A plain keyword filter on the title, the one most candidates apply by accident, would hide {s['hidden']} of them, {s['hidden_pct']}% of the market for skills he has. Some of what it hides asks for three years or less.</p>
  <div class="big">
    <div class="stat"><b>{s['total']}</b><span>Python and FastAPI postings</span></div>
    <div class="stat"><b>{s['hidden']}</b><span>hidden by a title filter</span></div>
    <div class="stat"><b>{s['hidden_pct']}%</b><span>of the market</span></div>
    <div class="stat"><b>{s['hidden_within_reach']}</b><span>hidden but asking 3 years or less</span></div>
  </div>
  <p class="sub">The words that do the hiding: {esc(words)}. The hidden roles average a {s['hidden_avg_max_lpa']} LPA ceiling against {s['kept_avg_max_lpa']} for the ones a filter keeps, so the filter removes money as well as titles.</p>
  <h2>The ones within reach that the title filter hides</h2>
  {''.join(cards)}
  <p class="sub">Match on requirements, not titles: the posting says what it needs, and a title is the employer's word for the person they picture, not a requirement.</p>"""
    (DOCS / "fit.html").write_text(page(
        "Fit without the title", "labs / fit without the title", body,
        prov_line(d, "Tool: <code>search_jobs</code> with skills Python and FastAPI, all cities, 5 pages of 50, every row kept")))


def build_counter():
    d = load("counter.json")
    c = d["counter"]
    body = f"""
  <h1>What to ask, against what the band pays.</h1>
  <p class="sub">{esc(c['skill'])} in {esc(c['city'])}: {c['active_jobs']:,} active postings publishing an average band of {c['band_min_lpa']} to {c['band_max_lpa']} LPA, against {c['candidates']:,} candidates whose 75th percentile ask is {c['candidate_p75_lpa']} LPA. The top of the band sits {c['band_headroom_lpa']} LPA above what three quarters of the candidate pool asks.</p>
  <div class="big">
    <div class="stat"><b>{c['band_min_lpa']} to {c['band_max_lpa']}</b><span>published band, LPA</span></div>
    <div class="stat"><b>{c['candidate_median_lpa']}</b><span>median candidate ask, LPA</span></div>
    <div class="stat"><b>{c['candidate_p75_lpa']}</b><span>75th percentile ask, LPA</span></div>
    <div class="stat"><b>{c['ask_lpa']}</b><span>the number to ask for, LPA</span></div>
  </div>
  <h2>How the ask is set</h2>
  <p class="sub">Ask <b>{c['ask_lpa']} LPA</b>: {esc(c['ask_rule'])}. That is {round(c['ask_lpa'] / c['candidate_median_lpa'], 1)} times the median candidate ask and still {round(c['band_max_lpa'] - c['ask_lpa'], 1)} LPA below the top of the band, so the number is inside the range the employer already published and above where most of the pool sits.</p>
  <h2>Why this is not a guess</h2>
  <p class="sub">All four numbers come from the platform's own tables: the band is the average of what these postings publish, the asks are what candidates with this skill in this city recorded, and the counts are how many of each exist. {c['applications']:,} applications against {c['active_jobs']:,} active jobs, {c['candidates_per_job']} candidates per job. Thin supply on a wide band is the argument.</p>"""
    (DOCS / "counter.html").write_text(page(
        "The counter-offer card", "labs / counter-offer", body,
        prov_line(d, "Tool: <code>skill_market_insights</code> for Python in Bengaluru, demand and supply sides in one call")))


def build_testme():
    d = load("testme.json")
    blocks = []
    for p in d["postings"]:
        items = "".join(
            f'<li>{esc(q["question"])}<div class="listen">from the posting: {esc(q["jd_line"][:180])}<br>'
            f'listen for: {esc(q["listen_for"])}</div></li>' for q in p["questions"])
        blocks.append(f"""
  <details>
    <summary>{esc(p['title'])} <span class="m">/ {esc(p['company'])} / {p['applied']:,} applied</span></summary>
    <ol>{items}</ol>
  </details>""")
    body = f"""
  <h1>Questions from the posting itself.</h1>
  <p class="sub">Five questions per posting, each built from a line that posting actually contains, with what a strong answer names. No model writes these: a fixed set of keyword rules picks the line and the question shape, so the same posting always produces the same five. Pick the posting you are interviewing for.</p>
  {''.join(blocks)}
  <p class="sub">Score an answer on three things: did it name the technology from the line, did it give a number, did it name a tradeoff. Two of three is a pass, and the third is what you press on.</p>"""
    (DOCS / "testme.html").write_text(page(
        "Test me on the real job", "labs / test me on the real job", body,
        prov_line(d, "Tools: <code>get_job</code> for each posting's own text, then deterministic keyword rules in <code>tools/questions.py</code>")))



def build_notice():
    d = load("notice.json")
    b = {x["key"]: x["count"] for x in d["buckets"]}
    total = d["postings_read"]
    said = total - b["not_stated"]
    sixty_plus = [x for x in d["postings"] if x["bucket"] in ("60", "90")]
    plat = d["platform"]
    two_plus_months = (plat["candidates_2_months"] or 0) + (plat["candidates_3_months"] or 0)

    bars = []
    for x in d["buckets"]:
        pct = round(100 * x["count"] / total, 1)
        bars.append(f"""
  <div class="barrow">
    <span class="bl">{esc(x['label'])}</span>
    <span class="bt"><span class="bf" style="width:{max(pct, 0.6)}%"></span></span>
    <span class="bn">{x['count']}</span>
  </div>""")

    def card(x):
        band = (f"{x['min_salary_lpa']} to {x['max_salary_lpa']} LPA"
                if x["min_salary_lpa"] is not None else "no band published")
        return f"""
  <div class="card">
    <div class="t">{esc(x['title'])}</div>
    <div class="m">{esc(x['company'])} / {esc(band)} / {esc(x['min_experience_yrs'])} to {esc(x['max_experience_yrs'])} yrs / {x['applications_count']:,} applied</div>
    <div class="quote">the posting says: {esc(x['evidence'])}</div>
  </div>"""

    waiting = "".join(card(x) for x in sixty_plus) if sixty_plus else (
        '<div class="card"><div class="m">None of the postings read says it will wait 60 days.</div></div>')
    thirty = "".join(card(x) for x in d["postings"] if x["bucket"] == "30")
    fifteen = "".join(card(x) for x in d["postings"] if x["bucket"] == "15")
    negotiable = "".join(card(x) for x in d["postings"] if x["bucket"] == "negotiable")
    immediate = "".join(card(x) for x in d["postings"] if x["bucket"] == "immediate")

    body = f"""
  <h1>Who will actually wait out your notice period.</h1>
  <p class="sub">A candidate on 60 or 90 days of notice has no way to search for employers who will wait. No job board carries the field. The postings sometimes say it in their own words, so this page reads the words: {total} real postings for {esc(d['role'])} roles in {esc(d['city'])}, each one classified by a fixed lexicon, never by a model.</p>
  <div class="big">
    <div class="stat"><b>{total}</b><span>postings read</span></div>
    <div class="stat"><b>{said}</b><span>said anything about joining</span></div>
    <div class="stat"><b>{b['60'] + b['90']}</b><span>will wait 60 days or more</span></div>
    <div class="stat"><b>{b['not_stated']}</b><span>said nothing at all</span></div>
  </div>
  <p class="sub">{b['not_stated']} of {total} postings never mention notice, joining date or availability. Silence is not a promise to wait: those are counted as "no constraint stated", not as flexible, because the whole point of this page is that it does not flatter the candidate.</p>
  <h2>How long each posting will wait</h2>
  <div class="bars">{''.join(bars)}</div>
  <h2>Will wait 60 days or more</h2>
  {waiting}
  <h2>Will wait up to 30 days</h2>
  {thirty}
  <h2>Will wait up to 15 days</h2>
  {fifteen}
  <h2>Negotiable, or already serving notice</h2>
  {negotiable}
  <h2>Immediate joiners only</h2>
  {immediate}
  <h2>The market on both sides of the filter</h2>
  <div class="big">
    <div class="stat"><b>{plat['active_jobs']:,}</b><span>active postings on the platform</span></div>
    <div class="stat"><b>{plat['says_immediate']:,}</b><span>say immediate</span></div>
    <div class="stat"><b>{plat['says_60'] + plat['says_90']:,}</b><span>mention 60 or 90 days</span></div>
    <div class="stat"><b>{two_plus_months:,}</b><span>candidates on 2 or 3 months notice</span></div>
  </div>
  <p class="sub">{round(100 * plat['says_immediate'] / plat['active_jobs'], 1)}% of active postings say the word immediate, and {plat['says_60'] + plat['says_90']} of {plat['active_jobs']:,} mention a 60 or 90 day wait. On the other side, {two_plus_months:,} candidates record a notice period of two or three months. The candidates who need the filter most are the ones the boards give no way to find it.</p>
  <p class="sub">The lexicon is deliberately strict. A posting only gets a bucket when it talks about joining at all, the longest wait it names wins, and every call shows the line it came from so you can disagree with it. {d['candidates_found'] - d['postings_read']} postings from the candidate set were rate limited and not read, so this is a sample of {d['postings_read']}, not the whole market.</p>"""
    (DOCS / "notice.html").write_text(page(
        "The notice-period filter", "labs / notice-period filter", body,
        prov_line(d, "Tools: <code>search_jobs</code> for the candidate set, <code>get_job</code> for each posting's own text, <code>run_sql</code> for the platform totals on both sides")))



def build_index():
    ghost = load("ghost.json"); fit = load("fit.json"); counter = load("counter.json"); fix = load("fixline.json")
    notice = load("notice.json")
    never = sum(1 for j in ghost["jobs"] if not j["moved"])
    cards = [
        ("notice.html", "The notice-period filter", f"{notice['buckets'][-1]['count']} of {notice['postings_read']} postings never mention a joining date, and only {notice['buckets'][0]['count'] + notice['buckets'][1]['count']} will wait 60 days or more. The field no board carries.", "bet"),
        ("ghost.html", "Ghost check", f"{never} of 8 real postings never moved a single applicant. Days listed, applications, opened, shortlisted, rejected, on one screen.", ""),
        ("fixline.html", "The one-line fix", "The highest-cost rule against his resume, the posting line that caused it, and the one line to add. The score after, in points.", ""),
        ("fit.html", "Fit without the title", f"{fit['summary']['hidden_pct']}% of Python and FastAPI postings are hidden by a title filter, and {fit['summary']['hidden_within_reach']} of the hidden ones ask for three years or less.", ""),
        ("counter.html", "The counter-offer card", f"Band {counter['counter']['band_min_lpa']} to {counter['counter']['band_max_lpa']} LPA, 75th percentile ask {counter['counter']['candidate_p75_lpa']}, and the number to say out loud.", ""),
        ("testme.html", "Test me on the real job", "Five interview questions built from a posting's own requirement lines, with what a strong answer names. No model involved.", ""),
    ]
    html_cards = "".join(f"""
  <div class="card">
    <div class="t"><a href="{f}">{esc(t)}</a>{' <span class="flag yes">start here</span>' if tag else ''}</div>
    <p style="margin:6px 0 0" class="sub">{esc(d)}</p>
  </div>""" for f, t, d, tag in cards)
    body = f"""
  <h1>Labs: five ideas, one screen each.</h1>
  <p class="sub">These are separate from the five main builds. Each one is a single page over data already pulled from the hirist MCP, no server, no model call, no key. Any of them can be cut without touching the others.</p>
  {html_cards}"""
    (DOCS / "index.html").write_text(page(
        "Labs", "labs", body,
        "Real hirist MCP data, pulled 2026-12-19 and committed in <code>data/</code>. Every page is rendered by <code>tools/build.py</code> from those files. No model call and no key at page load."))


def main():
    DOCS.mkdir(exist_ok=True)
    build_index(); build_ghost(); build_fixline(); build_fit(); build_counter(); build_testme(); build_notice()
    print("built", len(list(DOCS.glob("*.html"))), "pages")


if __name__ == "__main__":
    main()
