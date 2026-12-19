# Mining results

Raw `run_sql` aggregate output behind `../hirist-findings.md`. Each file is the tool's own JSON
response, one query per file, pulled 2026-12-19 between 09:45Z and 09:47Z from the hirist MCP.

| file | the query it answers |
| --- | --- |
| apps_distribution, p90_apps, p99_apps, median_apps | how many applications a posting gets |
| lifetime, zero_app_postings | how long postings stay live, and which get nothing |
| outcomes_by_volume, outcomes_by_city, outcomes_by_company_size | what happens to those applications |
| pay_by_experience_jobs, pay_by_experience_candidates | the band against the ask |
| skills_demand, skills_supply, skills_demand_exact, skills_supply_exact | demand and supply per skill |
| skill_outcomes, skill_outcomes_worst | shortlist rate by skill |
| seniority_title, experience_mismatch, company_concentration, salary_hidden, apply_delay, candidates_with_applications, company_shortlist_share | the rest of the findings |

`apply_delay` is kept on purpose even though its number is impossible (applications dated before the
posting). It is the evidence for not building on those two date fields.
