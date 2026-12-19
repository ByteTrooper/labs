# What the hirist data actually says

Ten findings from the MCP, ranked by how new they are to a room of people who build job tools, how provable they are from this data, and how cheaply they become a static page. Every number below came from a `run_sql` aggregate over the hirist platform on 19 December 2026, not from a sample of postings. Rows behind each finding are stated.

Platform totals these rest on: 95,715 active postings, 1,413,004 applications, 100,000 candidates, 70,134 companies, 9,618 companies with at least one active posting.

---

## 1. Half of all active postings get four applications or fewer

The median active posting has **4 applications**. The 90th percentile is **25**, the 99th is **116**, and the mean is 11.65. The 2,376-application posting everybody quotes is roughly a one-in-seven-thousand event.

- Query: `SELECT applications_count FROM jobs WHERE status='active' ORDER BY applications_count LIMIT 1 OFFSET 47857` (and the same at 9571 and 957 for p90 and p99). Distribution from a `CASE` bucket `GROUP BY`.
- Rows: 95,715 postings.
- Product: give every posting its own percentile and say "this one is quieter than 78% of the market" instead of showing the same 2,376 number on every page. It is the same query shape as the ghost check and it is a static page.
- Note: this does not contradict the 11.65 average we already published. Mean and median differ by a factor of three because the distribution is a long tail.

## 2. 12,575 active postings have never received a single application

And 8,337 of those have been live for more than a year. Another 57,406 have 1 to 10 applications. The empty and near-empty half of the market is where a candidate's application is most likely to be the only one.

- Query: `SELECT CASE ... DATEDIFF(CURDATE(), posted_at) ... END, COUNT(*) FROM jobs WHERE status='active' AND applications_count = 0 GROUP BY 1`.
- Rows: 95,715 postings, 12,575 with zero.
- Product: the inverse of the ghost check. Instead of "nobody will read you", it is "nobody else applied here", ranked by fit. Same page, opposite sort.

## 3. The crowded postings shortlist far more, not less

Shortlist rate by applications received on that posting:

| applications on the posting | applications | shortlisted | shortlist rate |
| --- | --- | --- | --- |
| 1 to 50 | 858,294 | 7,963 | 0.93% |
| 51 to 200 | 366,554 | 4,170 | 1.14% |
| 201 to 1,000 | 159,772 | 4,507 | 2.82% |
| 1,000 or more | 28,384 | 5,504 | 19.39% |

- Query: `applications a JOIN jobs j ON j.id=a.job_id`, bucketed on `j.applications_count`, counting `SUM(a.status='Shortlisted')`.
- Rows: 1,413,004 applications.
- Product: a ranking that deliberately sends a candidate to the busy postings, with the honest caveat printed next to it.
- Proxy warning: volume is probably standing in for employer type. The 1,000-plus postings are likely mass-hiring and BPO-style funnels where shortlisting is a screening step, not a selection step. This is a correlation worth showing, not a causal claim.

## 4. 68.6% of companies that received 50 or more applications never shortlisted one person

Of 5,472 companies with at least 50 applications each, **3,756 shortlisted nobody**, and another 668 shortlisted under 1%. Four out of five companies with a real queue moved almost nobody.

- Query: subquery per company (`GROUP BY company_id HAVING COUNT(*) >= 50`), then `SUM(shortlisted = 0)`.
- Rows: 5,472 companies.
- Product: a company's own shortlist record, shown before a candidate applies. This is the strongest thing on the list and it needs no model at all.

## 5. The under-ask is at the bottom of the market, not the top

| experience band | postings with a published band | published band, LPA | candidates | average expected CTC, LPA |
| --- | --- | --- | --- | --- |
| 0 to 1 yrs | 2,090 | 10.1 to 17.0 | 31,789 | 6.1 |
| 2 to 3 yrs | 17,137 | 12.6 to 20.9 | 21,898 | 9.5 |
| 4 to 5 yrs | 32,011 | 16.5 to 26.8 | 19,595 | 13.7 |
| 6 to 8 yrs | 27,416 | 23.0 to 34.3 | 11,149 | 20.5 |
| 9+ yrs | 13,829 | 34.8 to 48.8 | 15,569 | 35.0 |

Juniors ask 6.1 against a floor of 10.1. 2,090 of the 2,205 postings at this level publish a band, so the floor is computed over those 2,090 and not over all 2,205; the same holds for every row here. Seniors ask 35.0 against a floor of 34.8. The gap closes with experience, so the negotiation problem is a junior problem.

- Query: two aggregates, `jobs` by `min_experience_yrs` band and `candidates` by `total_experience_yrs` band, both averaging the salary columns.
- Rows: 92,483 postings with a disclosed band, 100,000 candidates.
- Product: a junior ask calibrator. "You are asking 6.1. The postings you are applying to start at 10.1."
- Proxy warning: expected CTC is self-reported and is not the same as an offer.

## 6. There are 2.5 juniors for every junior job

50,062 candidates have under three years of experience. 19,909 active postings ask for three years or less. Meanwhile the average posting asks for a minimum of 5.9 years while the average candidate has 4.1.

- Query: `AVG(total_experience_yrs)` over candidates against `AVG(min_experience_yrs)` over active jobs, plus the two conditional counts.
- Rows: 100,000 candidates, 95,715 postings.
- Product: an experience-honesty card. For any posting, show the years it asks for against the years the applicant pool actually has.

## 7. The thinnest skills are architecture words, the most crowded is MySQL

| skill | active jobs | candidates listing it | jobs per candidate |
| --- | --- | --- | --- |
| Backend Architecture | 5,662 | 100 | 56.6 |
| RESTful API | 8,352 | 397 | 21.0 |
| Microservices Architecture | 9,415 | 478 | 19.7 |
| Data Engineering | 5,171 | 268 | 19.3 |
| Full Stack | 8,578 | 1,382 | 6.2 |
| LLM | 5,275 | 899 | 5.9 |
| Generative AI | 4,351 | 795 | 5.5 |
| Python | 23,262 | 28,690 | 0.81 |
| MySQL | 3,876 | 18,529 | 0.21 |

- Query: `job_skills` joined to active jobs, against `candidate_skills` grouped by skill, both for the same explicit skill strings.
- Rows: 95,715 postings, 100,000 candidates.
- Product: a skill gap table that says "add this one line and you move from the crowded column to the thin one".
- Proxy warning, and this one matters: skills are exact strings on both sides. A candidate who does microservices work may simply not have typed "Microservices Architecture" into their profile. Treat the ratios as a vocabulary gap as much as a skills gap, and say so on the page.

## 8. The highest shortlist rate is ORM at 24.75%, the lowest is SAP ERP at 0.05%

Shortlist rate among postings that list the skill, with at least 300 such postings:

- Highest: ORM 24.75%, C 19.24%, Database Design 15.47%, C++ 14.77%, Ruby on Rails 14.39%, Hibernate 9.13%.
- Lowest: SAP ERP 0.05%, Oracle Integration 0.10%, Windows Server 0.11%, MuleSoft 0.12%, ServiceNow 0.13%, ITIL 0.22%.

- Query: per-job application aggregate as a subquery, joined to `job_skills`, `GROUP BY skill HAVING COUNT(*) >= 300`, ordered both ways.
- Rows: 1,413,004 applications across 95,715 postings.
- Product: "where your skills actually get answered", a table no job board shows because job boards rank by demand, not by response.

## 9. Shortlist rates vary by an order of magnitude across cities, and it is mostly which employers hire there

| city | applications | shortlist rate | recruiter touched |
| --- | --- | --- | --- |
| Pune | 161,825 | 5.75% | 25.3% |
| Mumbai | 148,849 | 4.60% | 30.8% |
| Delhi NCR | 52,384 | 3.92% | 27.2% |
| Hyderabad | 179,711 | 2.08% | 19.1% |
| Bengaluru | 543,149 | 1.71% | 16.7% |
| Gurgaon | 185,725 | 1.04% | 15.1% |
| Chennai | 103,190 | 0.53% | 22.8% |
| Kolkata | 23,921 | 0.31% | 61.9% |

This is a correlation with employer mix, not a claim that a city changes your odds. Supply is just as lopsided: Delhi has 1,218 active jobs for 19,577 candidates who want Delhi, while Bengaluru has 31,942 jobs for 49,694 candidates.

- Query: `applications` to `jobs` to `job_locations` to `cities`, `HAVING COUNT(*) > 20000`; supply side from `candidate_preferred_cities` against active `job_locations`.
- Rows: 1,413,004 applications, 100,000 candidates.
- Product: "your city is the filter", a page that ranks cities by outcome rather than by job count.

## 10. Half the market is more than a year old and gets half the attention

| posting age | active postings | average applications | average band top, LPA |
| --- | --- | --- | --- |
| 0 to 7 days | 443 | 15.5 | 41.1 |
| 8 to 30 days | 3,954 | 19.8 | 37.7 |
| 31 to 90 days | 7,254 | 20.1 | 38.7 |
| 91 to 180 days | 12,617 | 14.5 | 38.3 |
| 181 to 365 days | 19,673 | 12.8 | 33.7 |
| over 365 days | 51,774 | 8.7 | 26.9 |

- Query: `CASE` bucket on `DATEDIFF(CURDATE(), posted_at)` over active jobs, averaging `applications_count` and `max_salary_lpa`.
- Rows: 95,715 postings.
- Product: a freshness score on every listing, with the pay decay printed beside it.

## The notice finding, reused

318 postings read in Bengaluru, 294 say nothing about joining, 9 want an immediate joiner, 7 will wait up to 30 days, exactly 1 will wait 60, none says 90. Platform-wide, 322 of 95,715 postings mention 60 or 90 days at all, against 17,485 candidates on two or three months of notice. Already live at /labs/notice.html.

---

## What I would not build on

- **Timing between posting and application.** `AVG(DATEDIFF(applied_on, posted_at))` comes back at -32.9 days, which is impossible. The two date fields are on different scales or one is synthetic, so any "apply within X days" product would be built on noise. Flagged rather than fixed.
- **Company size as headcount.** `employees_in_data` is how many people from that company appear in this dataset, not how many it employs. The finding that 1-10 employee companies shortlist at 1.74% against 0.5% for 11-100 is a real pattern in this data, but do not call it company size in a pitch.
- **Shortlist rate as a quality signal.** `applications.status` is the recruiter's latest action, so a posting whose candidates were shortlisted and later rejected may not show it. Rates are a floor, not a ceiling.

## Checked against what we already published

No contradictions found. The 81.8% untouched, the 18.2% heard back, the 1.6% shortlisted, the 11.65 average applications and the 2,185 senior or lead titles asking for three years or less all stand. The only number that needs care in the pitch is applications per posting: **average 11.65, median 4**. Say which one you mean.
