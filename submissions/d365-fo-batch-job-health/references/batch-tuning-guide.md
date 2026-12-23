# Batch tuning guide

What each check in `batch_health.py` measures, how to read it, and the Dynamics 365 Finance &
Operations settings behind the recommendations.

## How the checks work

| Check | What it measures | Default threshold |
| --- | --- | --- |
| Capacity | Minutes where concurrent jobs exceed `--threads` (the most jobs running at the same instant in that minute; minute-resolution exports count a run in every minute it touches) | Medium above 2% of active minutes, High above 10% |
| Busiest hours | Average and peak concurrent jobs per clock hour | Always reported (Info) |
| Concentration | Share of total runtime used by the five heaviest jobs | Medium at 50% or more |
| Busy recurring jobs | p95 runtime ÷ median gap between starts, per job | Medium at 0.5, High at 0.8 |
| Long-running jobs | p95 runtime | Medium at `--long-run-minutes` (60), High at 4× that |
| Frequent failures | Failed runs per job and company, excluding error bursts | High: 3+ failures and 20%+; Medium: 2+ and 5%+ |
| Error bursts | Distinct jobs failing in the same window | `--burst-min-jobs` (3) in `--burst-minutes` (15) |
| Contention | Pairs of different jobs running at the same time | 3+ overlaps and 1 hour+ combined overlap |
| Slow runs | Runs above max(3× median, median + 5 × scaled MAD, 5 minutes) | Jobs with 5+ runs |
| Multi-company starts | Same job starting in several companies in the same minute | 3+ companies, 50%+ of starts |
| High-frequency jobs | Jobs averaging 96+ runs a day with a median under 1 minute | Low |
| Stuck runs | Executing runs with no end time older than `--stuck-hours` (6), aged to `--as-of` or else the latest timestamp in the export | High |

A job is identified by its **Job description**. The same description in several companies is
treated as one job for runtime statistics, and split by company for failure rates.

## Reading the numbers

- **Minute-level exports.** The standard Batch job history export records times to the minute. A run
  shown as `<1m` finished within the same minute, and overlap figures are upper bounds.
- **Concurrency counts jobs, not threads.** One batch job can run many tasks in parallel, so thread
  demand can be higher than the job count.
- **Time zone.** The script uses the times exactly as exported. Confirm the export's time zone before
  moving schedules.

## Settings behind the recommendations

- **Scheduling priority on batch groups.** With priority-based batch scheduling (required from
  version 10.0.38), batch groups no longer pin jobs to servers. Each group has a scheduling priority
  (Low, Normal, High, Critical, Reserved capacity), and a job can override it. Spread jobs across
  priorities rather than marking everything High.
  ([Priority-based batch scheduling](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/sysadmin/priority-based-batch-scheduling))
- **Max concurrency.** The batch group's *Max concurrency* setting caps how many tasks of each job in
  that group run at once. It's useful for keeping a heavy, low-priority job from crowding out others.
- **Active period.** Restricts the hours when a batch job may run, which keeps heavy work out of
  business hours.
- **Maximum retries and BatchRetryable.** Set *Maximum retries* above 0 on batch tasks and implement
  the `BatchRetryable` interface in custom batch classes so transient SQL errors don't fail the job.
  Tasks should be idempotent.
- **Task size.** Microsoft recommends breaking large workloads into tasks that finish in about 10
  minutes or less and keeping SQL transactions short to avoid blocking.
- **Batch processing overview.**
  ([Batch processing overview](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/sysadmin/batch-processing-overview))

## Investigating further

- **Contention.** Check blocking and deadlocks for the overlap windows in Lifecycle Services
  environment monitoring before moving schedules.
- **Error bursts.** Compare the window with service health notices, deployment history and
  integration endpoint outages. Then re-run with `--exclude-window` to get clean baselines.
- **Growing runtimes.** Compare early and late runs of a job in the workbook's `Job stats` and
  `Slow runs` sheets. Steady growth usually points to data volume, missing cleanup or a
  non-incremental query.
