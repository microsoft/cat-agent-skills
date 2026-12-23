---
name: D365 F&O Batch Job Health
description: "Turn a Dynamics 365 Finance & Operations batch job history export into a prioritized health report: busiest hours, overloaded and long-running jobs, failure hot spots, error bursts, colliding jobs and schedule fixes, with every finding backed by the numbers."
agentDescription: "Use this skill whenever the user shares a Dynamics 365 Finance & Operations (or Supply Chain Management / Commerce) batch job history export, or asks why batch jobs are slow, failing, colliding, or overloading the system, which jobs to reschedule, or how healthy their batch schedule is. Run the bundled analyzer on the file BEFORE drawing any conclusions about batch performance."
platforms: [Copilot Studio, Cowork, Scout]
category: finance
tags: [dynamics-365, finance-and-operations, erp, batch-jobs, performance, monitoring, diagnostics, operations, python, scripts]
author: Brandon Ward
authorUrl: "https://github.com/bwardhitachi"
authorGithub: bwardhitachi
version: 1.0.0
createdAt: 2026-12-04
updatedAt: 2026-12-04
bundle: bundles/d365-fo-batch-job-health.zip
---
Analyze a Batch job history export with the bundled `scripts/batch_health.py`, then explain the
findings and recommend changes. The script does all counting and timing; your job is to run it,
read its output, and turn it into a clear, prioritized answer.

## Instructions

1. **Get the export.** Ask for a CSV or Excel export of the **Batch job history** page if the user
   hasn't attached one (in F&O, open Batch job history, filter to the period of interest, then use
   *Open in Microsoft Office > Export to Excel*). A week or more of history gives the most reliable
   results. Expected columns: Batch job ID, Status, Job description, Actual start date/time, End
   date/time, Company, Created by, Executed by. Extra columns are ignored; title rows above the
   headers are skipped automatically.
2. **Ask three optional questions in one message**, and proceed with defaults if the user skips them:
   - How many batch threads the environment has in total (servers × threads per server). Pass it as
     `--threads` to enable the capacity check.
   - Any known outage or deployment windows in the period. Pass each as
     `--exclude-window "START" "END"` so incidents don't distort runtime baselines.
   - Roughly when the export was taken, in the same time zone as the export. Pass it as
     `--as-of "DATETIME"` so still-executing runs are aged correctly by the stuck-run check.
3. **Run the analyzer** (one command line, so it works in any shell):
   ```
   python scripts/batch_health.py <export file> --out batch_health_output --threads 40 --exclude-window "2026-11-11 14:00" "2026-11-11 15:00" --as-of "2026-11-16 09:30"
   ```
   Drop `--threads`, `--exclude-window` and `--as-of` when the user didn't provide them. The script needs
   `pandas` and `numpy`, plus `openpyxl` for Excel input and the workbook output. If an import
   fails, install them with `python -m pip install pandas numpy openpyxl` and run it again.
   If it reports that it couldn't find the description, start and end columns, look at the header
   it printed and map columns with `--column key=Header` (keys: `job_id`, `status`, `description`,
   `start`, `end`, `company`, `created_by`, `executed_by`, `batch_group`, `server`). Use
   `--dayfirst yes` if dates are day/month and the script couldn't detect it.
4. **Read `batch_health_output/findings.json`.** It contains `summary`, `data_quality.notes`,
   `findings` (sorted High → Medium → Low → Info, each with `evidence` and `recommendation`),
   `top_jobs`, `busiest_hours`, `collisions` and `error_bursts`.
5. **Write the answer** in this order:
   - One or two sentences on overall health: runs, jobs, period, error rate, peak concurrency.
   - The High and Medium findings, each in plain language with the numbers from `evidence` and the
     concrete next step from `recommendation`. Combine related findings (for example, a long-running
     job that also collides with others) instead of repeating the same job.
   - Low and Info findings as a short list.
   - Data notes that affect how far the user can trust the results (minute-level timestamps, short
     period, ambiguous date order, time zone).
6. **Hand over the files:** `batch_health_report.html` (shareable report with a weekday-by-hour heat
   map) and `batch_health_workbook.xlsx` (detail tables per check). If the workbook was skipped
   because `openpyxl` is missing, say so and offer the HTML and JSON instead.
7. For follow-up questions about a specific job, use the workbook sheets (`Job stats`, `Collisions`,
   `Slow runs`, `Errors by company`, `Error bursts`) rather than re-deriving numbers yourself.

See `references/batch-tuning-guide.md` for what each check means and the F&O settings behind the
recommendations.

## Guardrails

- Every number you state must come from the script output. Never estimate runtimes, counts or
  percentages yourself.
- Present findings as signals to investigate, not proven root causes. Overlap does not prove
  blocking; an error burst does not identify the incident.
- Don't recommend disabling, deleting or changing the recurrence of Microsoft system jobs (for
  example process automation, Commerce scheduler or cleanup jobs) without pointing the user to
  Microsoft's guidance for that job first.
- Never suggest direct database updates in production. Recommend changes through the batch job,
  batch group and feature management pages.
- Treat the export as confidential customer data. Don't quote user IDs from *Created by* or
  *Executed by* unless the user asks.
- If the export covers less than a day, say clearly that recurrence, outlier and high-frequency
  results are rough.

## Tone

Write like an experienced F&O technical architect briefing an operations team: direct, specific,
numbers first, no filler. Use the job descriptions exactly as they appear in the export.
