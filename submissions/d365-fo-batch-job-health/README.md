# D365 F&O Batch Job Health

Batch jobs are where many Dynamics 365 Finance & Operations performance problems start. Jobs pile up
in the same hour, recurring jobs quietly grow until they run all the time, and one bad night of
failures gets lost in thousands of history rows. This skill turns a standard **Batch job history**
export into a prioritized health report so you can see what to fix first.

Give the agent the export and it runs a bundled Python analyzer, then explains the results in plain
language. Every number in the answer comes from the script, not from the model.

## What it checks

- **Capacity:** busiest hours, peak concurrent jobs, and (if you give it your thread count) how
  often demand exceeds your batch threads
- **Concentration:** which few jobs use most of your batch runtime
- **Schedule pressure:** recurring jobs that run for most of their interval, high-frequency
  polling jobs, and the same job starting in several companies at the same minute
- **Runtime:** long-running jobs, unusually slow runs, and runs that look stuck
- **Failures:** failure rates per job *and company*, plus error bursts where several unrelated jobs
  fail together (usually one shared incident, reported separately)
- **Contention:** pairs of jobs that repeatedly run at the same time

Each finding comes with the evidence behind it and a concrete next step tied to F&O settings such as
batch group scheduling priority, Max concurrency, Active periods and task retries.

## How to use it

1. In F&O, open **Batch job history**, filter to the period you care about (a week or more works
   best), and use **Open in Microsoft Office > Export to Excel**.
2. Attach the file and ask something like *"How healthy is our batch schedule?"* or *"Why are our
   batch jobs slow in the mornings?"*
3. Optionally tell the agent your total batch threads and any known outage windows so they can be
   excluded.

You get a written summary plus two files:

- `batch_health_report.html`, a shareable report with findings, top jobs, a weekday-by-hour heat
  map and the most frequent collisions
- `batch_health_workbook.xlsx`, detail tables for every check

To try it without your own data, use `assets/sample_batch_job_history.csv`, a synthetic week of
history for the Contoso demo companies.

## Requirements and limits

- Python with `pandas` and `numpy`; `openpyxl` for the Excel workbook. Runs fully offline.
- The standard export records times to the minute, so very short runs show as under a minute and
  overlaps are upper bounds.
- Concurrency counts batch jobs, not individual tasks or threads.
- Findings are signals to investigate. Confirm blocking, incidents and time zones before changing
  production schedules, and check Microsoft's guidance before changing system jobs.

## Author

Built by [Brandon Ward](https://github.com/bwardhitachi), drawing on batch performance tuning work
for a multi-company D365 F&O and Commerce implementation.
