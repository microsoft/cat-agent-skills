#!/usr/bin/env python3
"""Batch job health analysis for Dynamics 365 Finance & Operations.

Reads a Batch job history export (CSV or Excel) and writes:
  findings.json               structured results to narrate from
  batch_health_report.html    self-contained report
  batch_health_workbook.xlsx  detail tables (written when openpyxl is installed)

Usage:
  python batch_health.py history.csv --out results
  python batch_health.py history.xlsx --out results --threads 40 \
      --exclude-window "2026-11-03 14:00" "2026-11-03 16:30"
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

COLUMN_ALIASES = {
    "job_id": ["batch job id", "batch job", "job id", "batchjobid", "batch job recid", "recid"],
    "status": ["status", "batch status", "job status"],
    "description": ["job description", "batch job description", "description", "caption"],
    "start": ["actual start date/time", "actual start", "start date/time", "start date time",
              "start time", "started", "startdatetime"],
    "end": ["end date/time", "end date time", "end time", "ended", "enddatetime", "finished"],
    "company": ["company", "company accounts", "legal entity", "dataareaid"],
    "created_by": ["created by", "createdby"],
    "executed_by": ["executed by", "executedby", "run by"],
    "batch_group": ["batch group", "group id", "groupid"],
    "server": ["server", "server id", "aos"],
}
REQUIRED = ("description", "start", "end")

STATUS_MAP = {
    "ended": "Ended", "finished": "Ended", "completed": "Ended", "success": "Ended",
    "error": "Error", "failed": "Error",
    "canceled": "Canceled", "cancelled": "Canceled", "canceling": "Canceled", "cancelling": "Canceled",
    "executing": "Executing", "running": "Executing",
    "waiting": "Waiting", "ready": "Waiting", "scheduled": "Waiting", "withhold": "Withhold",
}
SEVERITY_ORDER = {"High": 0, "Medium": 1, "Low": 2, "Info": 3}
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MAX_MINUTES = 5_000_000
DELIMITERS = ",;\t|"


# --------------------------------------------------------------------------- loading

def norm(text) -> str:
    return re.sub(r"\s+", " ", str(text).replace("\ufeff", "")).strip().lower()


def sniff_delimiter(text: str) -> str:
    """Sniff the delimiter, skipping leading title rows that would otherwise defeat detection."""
    lines = text[:20000].splitlines(keepends=True)
    for skip in range(min(15, len(lines))):
        try:
            return csv.Sniffer().sniff("".join(lines[skip:]), delimiters=DELIMITERS).delimiter
        except csv.Error:
            continue
    return ","


def read_tables(path: Path):
    """Yield the file as rows, once per candidate delimiter (best guess first)."""
    if path.suffix.lower() in (".xlsx", ".xlsm", ".xls"):
        raw = pd.read_excel(path, header=None, dtype=object)
        yield [["" if pd.isna(v) else v for v in row] for row in raw.itertuples(index=False)]
        return
    text = None
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            text = path.read_text(encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        raise SystemExit(f"Could not decode {path}")
    first = sniff_delimiter(text)
    for delim in [first] + [d for d in DELIMITERS if d != first]:
        yield [row for row in csv.reader(io.StringIO(text), delimiter=delim) if any(str(c).strip() for c in row)]


def match_columns(header: list, overrides: dict) -> dict:
    names = [norm(h) for h in header]
    mapping, used = {}, set()
    for key, wanted in overrides.items():
        if norm(wanted) in names:
            idx = names.index(norm(wanted))
            mapping[key] = idx
            used.add(idx)
    # Exact matches for every key first, so a prefix alias of an optional column can't claim a required one.
    for key, aliases in COLUMN_ALIASES.items():
        if key in mapping:
            continue
        hit = next((names.index(a) for a in aliases if a in names and names.index(a) not in used), None)
        if hit is not None:
            mapping[key] = hit
            used.add(hit)
    by_priority = sorted(COLUMN_ALIASES, key=lambda k: k not in REQUIRED)
    for key in by_priority:
        if key in mapping:
            continue
        hit = next((i for a in COLUMN_ALIASES[key] for i, n in enumerate(names)
                    if i not in used and n.startswith(a)), None)
        if hit is not None:
            mapping[key] = hit
            used.add(hit)
    return mapping


def find_header(rows: list[list], overrides: dict):
    for i, row in enumerate(rows[:15]):
        mapping = match_columns(row, overrides)
        if all(k in mapping for k in REQUIRED):
            return i, mapping
    return None, None


def detect_dayfirst(values) -> tuple[bool, str]:
    pat = re.compile(r"^\s*(\d{1,2})[/.\-](\d{1,2})[/.\-]\d{2,4}")
    first_gt = second_gt = matched = False
    for v in list(values)[:20000]:
        m = pat.match(str(v))
        if not m:
            continue
        matched = True
        first_gt |= int(m.group(1)) > 12
        second_gt |= int(m.group(2)) > 12
    if first_gt and not second_gt:
        return True, "day/month order detected"
    if second_gt and not first_gt:
        return False, "month/day order detected"
    if matched:
        return False, "date order is ambiguous (no day above 12); assumed month/day"
    return False, "dates are not in d/m or m/d form"


def parse_dt(series: pd.Series, dayfirst: bool) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(series):
        out = series
    else:
        s = series.map(lambda v: None if v is None or str(v).strip() in ("", "nan", "NaT", "None") else v)
        s = s.map(lambda v: v.isoformat(sep=" ") if hasattr(v, "isoformat") else str(v).strip() if v else None)
        try:
            out = pd.to_datetime(s, dayfirst=dayfirst, errors="coerce", format="mixed")
        except (TypeError, ValueError):
            out = pd.to_datetime(s, dayfirst=dayfirst, errors="coerce")
    if getattr(out.dt, "tz", None) is not None:
        out = out.dt.tz_localize(None)
    return out


def load_runs(path: Path, overrides: dict, dayfirst_opt: str, exclude: list, notes: list) -> tuple[pd.DataFrame, dict]:
    first_rows, hdr_idx, mapping = None, None, None
    for rows in read_tables(path):
        first_rows = first_rows if first_rows is not None else rows
        hdr_idx, mapping = find_header(rows, overrides)
        if hdr_idx is not None:
            break
    if hdr_idx is None:
        seen = first_rows[0] if first_rows else []
        raise SystemExit(
            "Could not find the job description, start and end columns. "
            f"First row seen: {seen}. Use --column key=Header to map them, e.g. --column start=\"Started\".")
    header = rows[hdr_idx]
    width = len(header)
    body = [list(r[:width]) + [""] * (width - len(r)) for r in rows[hdr_idx + 1:]]
    raw = pd.DataFrame(body)
    df = pd.DataFrame({key: raw[idx] if idx in raw.columns else "" for key, idx in mapping.items()})
    meta = {
        "header_row": hdr_idx + 1,
        "columns_mapped": {k: str(header[i]) for k, i in mapping.items()},
        "rows_read": int(len(df)),
    }
    if hdr_idx:
        notes.append(f"Skipped {hdr_idx} title row(s) above the column headers.")

    df["description"] = df["description"].astype(str).str.strip()
    df = df[df["description"].ne("") & df["description"].ne("nan")]
    df["company"] = df["company"].astype(str).str.strip().str.upper() if "company" in df else "(none)"
    df.loc[df["company"].isin(["", "NAN"]), "company"] = "(none)"
    if "status" in df:
        df["status"] = df["status"].map(lambda s: STATUS_MAP.get(norm(s), str(s).strip() or "Unknown"))
    else:
        df["status"] = "Unknown"
        notes.append("No status column found, so error and cancellation checks were skipped.")

    if dayfirst_opt == "auto":
        dayfirst, why = detect_dayfirst(df["start"])
    else:
        dayfirst, why = dayfirst_opt == "yes", f"date order set to {'day/month' if dayfirst_opt == 'yes' else 'month/day'}"
    notes.append(f"Dates: {why}.")
    df["start"] = parse_dt(df["start"], dayfirst)
    df["end"] = parse_dt(df["end"], dayfirst)

    bad_start = int(df["start"].isna().sum())
    if bad_start:
        notes.append(f"Dropped {bad_start} row(s) with a missing or unreadable start time.")
    df = df[df["start"].notna()].copy()

    starts_whole = (df["start"].dt.second == 0).all()
    ends_whole = (df["end"].dropna().dt.second == 0).all()
    minute_res = bool(starts_whole and ends_whole)
    if minute_res:
        notes.append("Timestamps are recorded to the minute, so a run shown as 0 minutes took under a minute "
                     "and overlap figures are upper bounds.")

    df["duration_s"] = (df["end"] - df["start"]).dt.total_seconds()
    negative = int((df["duration_s"] < 0).sum())
    if negative:
        notes.append(f"Dropped {negative} row(s) whose end time is before the start time.")
        df = df[~(df["duration_s"] < 0)].copy()

    for ws_raw, we_raw in exclude:
        ws = parse_dt(pd.Series([ws_raw]), dayfirst).iloc[0]
        we = parse_dt(pd.Series([we_raw]), dayfirst).iloc[0]
        if pd.isna(ws) or pd.isna(we):
            raise SystemExit(f"Could not read exclusion window {ws_raw!r} to {we_raw!r}.")
        end_or_start = df["end"].fillna(df["start"])
        starts_inside = (df["start"] >= ws) & (df["start"] < we)
        hit = starts_inside | ((df["start"] < we) & (end_or_start > ws))
        notes.append(f"Excluded {int(hit.sum())} run(s) overlapping {ws} to {we}.")
        df = df[~hit].copy()

    if df.empty:
        raise SystemExit("No usable rows remain after parsing.")
    meta["rows_used"] = int(len(df))
    meta["minute_resolution"] = minute_res
    meta["dayfirst"] = dayfirst
    return df.sort_values("start").reset_index(drop=True), meta


# --------------------------------------------------------------------------- formatting

def fmt_dur(seconds, minute_res: bool = False) -> str:
    if seconds is None or (isinstance(seconds, float) and math.isnan(seconds)):
        return "-"
    s = float(seconds)
    if minute_res and s < 60:
        return "<1m"
    if s < 60:
        return f"{s:.0f}s"
    if s < 3600:
        return f"{s / 60:.0f}m" if s >= 600 or minute_res else f"{s / 60:.1f}m"
    h, m = divmod(int(round(s / 60)), 60)
    if h >= 48:
        return f"{h / 24:.1f}d"
    return f"{h}h {m:02d}m"


def fmt_ts(ts) -> str:
    return "-" if ts is None or pd.isna(ts) else pd.Timestamp(ts).strftime("%Y-%m-%d %H:%M")


def pct(x: float) -> str:
    return f"{x * 100:.0f}%" if x >= 0.095 else f"{x * 100:.1f}%"


# --------------------------------------------------------------------------- analysis

def job_stats(df: pd.DataFrame, window_days: float) -> pd.DataFrame:
    g = df.groupby("description")
    stats = pd.DataFrame({
        "runs": g.size(),
        "companies": g["company"].nunique(),
        "company_list": g["company"].agg(lambda s: ", ".join(sorted(s.unique())[:6]) + (" ..." if s.nunique() > 6 else "")),
        "errors": g["status"].agg(lambda s: int((s == "Error").sum())),
        "canceled": g["status"].agg(lambda s: int((s == "Canceled").sum())),
        "total_s": g["duration_s"].sum(),
        "mean_s": g["duration_s"].mean(),
        "median_s": g["duration_s"].median(),
        "p95_s": g["duration_s"].quantile(0.95),
        "max_s": g["duration_s"].max(),
        "first_start": g["start"].min(),
        "last_start": g["start"].max(),
    })
    gaps = defaultdict(list)
    for (desc, _), sub in df.groupby(["description", "company"]):
        d = sub["start"].diff().dt.total_seconds().dropna()
        gaps[desc].extend(d[d > 0].tolist())
    stats["median_gap_s"] = [float(np.median(gaps[d])) if len(gaps[d]) >= 4 else np.nan for d in stats.index]
    stats["busy_ratio"] = stats["p95_s"] / stats["median_gap_s"]
    stats["runs_per_day"] = stats["runs"] / window_days
    stats["error_rate"] = stats["errors"] / stats["runs"]
    total = stats["total_s"].sum()
    stats["share"] = stats["total_s"] / total if total > 0 else 0.0
    return stats.sort_values("total_s", ascending=False)


def open_runs(df: pd.DataFrame) -> pd.Series:
    return df["end"].isna() & df["status"].isin(["Executing", "Unknown"])


def concurrency(df: pd.DataFrame, minute_res: bool, window_start: pd.Timestamp,
                window_end: pd.Timestamp) -> pd.Series:
    """Jobs running per minute. Open runs extend to the window end; finished runs with no end time are left out.

    Minute-resolution exports count a run in every minute it touches, since the seconds are unknown. Otherwise
    each minute holds the most runs that were active at the same instant within it.
    """
    base = window_start.floor("min")
    n = int(math.ceil((window_end - base).total_seconds() / 60)) + 2
    if n > MAX_MINUTES:
        raise SystemExit("The export spans too long a period for minute-level analysis; filter it to a shorter range.")
    index = pd.date_range(base, periods=n, freq="min")
    df = df[df["end"].notna() | open_runs(df)]
    if df.empty:
        return pd.Series(0, index=index, dtype=np.int64)
    start_s = (df["start"] - base).dt.total_seconds().to_numpy()
    end_s = np.maximum((df["end"].fillna(window_end) - base).dt.total_seconds().to_numpy(), start_s)
    if minute_res:
        s_idx = (start_s // 60).astype(int)
        e_idx = np.maximum((np.floor(end_s / 60) + 1).astype(int), s_idx + 1)
        diff = np.zeros(n + 1, dtype=np.int64)
        np.add.at(diff, s_idx, 1)
        np.add.at(diff, np.minimum(e_idx, n), -1)
        return pd.Series(np.cumsum(diff)[:n], index=index)

    times = np.concatenate([end_s, start_s])
    steps = np.concatenate([np.full(len(end_s), -1, np.int64), np.ones(len(start_s), np.int64)])
    order = np.lexsort((steps, times))  # ends before starts at the same instant
    times, level = times[order], np.cumsum(steps[order])
    at_start = np.searchsorted(times, np.arange(n) * 60.0, side="right") - 1
    conc = np.where(at_start >= 0, level[np.maximum(at_start, 0)], 0)
    held = np.diff(times, append=np.inf) > 0
    np.maximum.at(conc, np.minimum((times[held] // 60).astype(int), n - 1), level[held])
    return pd.Series(conc, index=index)


def collisions(df: pd.DataFrame, minute_res: bool, min_seconds: float) -> dict:
    runs = df[df["end"].notna() & (df["duration_s"] >= min_seconds)].sort_values("start")
    pad = pd.Timedelta(seconds=59) if minute_res else pd.Timedelta(0)
    stats = defaultdict(lambda: [0, 0.0])
    active = []
    for desc, comp, start, end in zip(runs["description"], runs["company"], runs["start"], runs["end"] + pad):
        active = [a for a in active if a[3] > start]
        key = (desc, comp)
        for a in active:
            if (a[0], a[1]) == key:
                continue
            overlap = (min(a[3], end) - start).total_seconds()
            if overlap <= 0:
                continue
            pair = tuple(sorted([(a[0], a[1]), key]))
            stats[pair][0] += 1
            stats[pair][1] += overlap
        active.append((desc, comp, start, end))
    return stats


def summarize_collisions(stats: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    cross = defaultdict(lambda: [0, 0.0])
    same = defaultdict(lambda: [0, 0.0, set()])
    for ((d1, c1), (d2, c2)), (count, secs) in stats.items():
        if d1 == d2:
            same[d1][0] += count
            same[d1][1] += secs
            same[d1][2].update([c1, c2])
        else:
            pair = tuple(sorted([d1, d2]))
            cross[pair][0] += count
            cross[pair][1] += secs
    cross_df = pd.DataFrame(
        [{"job_a": a, "job_b": b, "overlaps": c, "overlap_s": s} for (a, b), (c, s) in cross.items()],
        columns=["job_a", "job_b", "overlaps", "overlap_s"]).sort_values("overlap_s", ascending=False)
    same_df = pd.DataFrame(
        [{"job": d, "overlaps": c, "overlap_s": s, "companies": len(cs)} for d, (c, s, cs) in same.items()],
        columns=["job", "overlaps", "overlap_s", "companies"]).sort_values("overlap_s", ascending=False)
    return cross_df, same_df


def outliers(df: pd.DataFrame, min_seconds: float) -> pd.DataFrame:
    rows = []
    for desc, sub in df[df["end"].notna()].groupby("description"):
        if len(sub) < 5:
            continue
        med = sub["duration_s"].median()
        mad = (sub["duration_s"] - med).abs().median()
        threshold = max(3 * med, med + 5 * 1.4826 * mad, min_seconds)
        for _, r in sub[sub["duration_s"] > threshold].iterrows():
            rows.append({"job": desc, "company": r["company"], "start": r["start"], "duration_s": r["duration_s"],
                         "median_s": med, "times_median": r["duration_s"] / med if med > 0 else np.nan,
                         "status": r["status"]})
    out = pd.DataFrame(rows, columns=["job", "company", "start", "duration_s", "median_s", "times_median", "status"])
    return out.sort_values("duration_s", ascending=False)


def error_bursts(df: pd.DataFrame, minutes: int, min_jobs: int) -> tuple[pd.DataFrame, pd.Index]:
    """Group failures by when they failed (end time); failures without an end time stay in per-job stats."""
    errs = df[(df["status"] == "Error") & df["end"].notna()].copy()
    cols = ["window_start", "jobs", "errors", "job_names"]
    if errs.empty:
        return pd.DataFrame(columns=cols), pd.Index([])
    errs["bucket"] = errs["end"].dt.floor(f"{minutes}min")
    rows, members = [], []
    for bucket, sub in errs.groupby("bucket"):
        names = sorted(sub["description"].unique())
        if len(names) >= min_jobs:
            members.extend(sub.index)
            rows.append({"window_start": bucket, "jobs": len(names), "errors": len(sub),
                         "job_names": "; ".join(names[:10]) + (" ..." if len(names) > 10 else "")})
    return pd.DataFrame(rows, columns=cols).sort_values("jobs", ascending=False), pd.Index(members)


def error_stats(df: pd.DataFrame, burst_rows: pd.Index) -> pd.DataFrame:
    """Error counts per job and company, leaving out failures already explained by an error burst."""
    work = df.drop(index=burst_rows, errors="ignore")
    g = work.groupby(["description", "company"])["status"]
    out = pd.DataFrame({"runs": g.size(), "errors": g.agg(lambda s: int((s == "Error").sum()))})
    out = out[out["errors"] > 0].copy()
    out["error_rate"] = out["errors"] / out["runs"]
    multi = df.groupby("description")["company"].nunique()
    out["label"] = [d if multi.get(d, 1) == 1 else f"{d} ({c})" for d, c in out.index]
    return out.sort_values(["errors", "error_rate"], ascending=False)


def simultaneous_companies(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    multi = df.groupby("description")["company"].nunique()
    for desc in multi[multi >= 2].index:
        sub = df[df["description"] == desc]
        per_minute = sub.groupby(sub["start"].dt.floor("min"))["company"].agg(["nunique", "size"])
        together = int(per_minute.loc[per_minute["nunique"] >= 2, "size"].sum())
        rows.append({"job": desc, "companies": int(multi[desc]), "runs": len(sub),
                     "simultaneous_starts": together, "simultaneous_share": together / len(sub)})
    out = pd.DataFrame(rows, columns=["job", "companies", "runs", "simultaneous_starts", "simultaneous_share"])
    return out.sort_values(["simultaneous_starts"], ascending=False)


# --------------------------------------------------------------------------- findings

def build_findings(ctx: dict) -> list[dict]:
    a = ctx["args"]
    mr = ctx["minute_res"]
    stats: pd.DataFrame = ctx["stats"]
    findings = []

    def add(severity, category, title, evidence, recommendation, jobs=()):
        findings.append({"severity": severity, "category": category, "title": title,
                         "evidence": evidence, "recommendation": recommendation, "jobs": list(jobs)})

    conc: pd.Series = ctx["conc"]
    active = conc[conc > 0]
    if a.threads and len(active):
        over = active[active > a.threads]
        share = len(over) / len(active)
        if share > 0.02:
            add("High" if share > 0.10 else "Medium", "Capacity",
                f"Concurrent jobs exceed {a.threads} batch threads {pct(share)} of the time",
                f"{len(over):,} of {len(active):,} active minutes had more than {a.threads} jobs running; "
                f"peak {int(conc.max())} at {fmt_ts(conc.idxmax())}.",
                "Stagger the heaviest jobs out of the busiest hours, give lower-priority work a lower scheduling "
                "priority on its batch group, cap noisy jobs with the batch group's Max concurrency setting, or "
                "review the batch thread count per server. One job can run many tasks at once, so real thread "
                "demand can be higher than this job count.")

    hourly = ctx["hourly"]
    if len(hourly):
        top = hourly.sort_values("mean", ascending=False).head(3)
        add("Info", "Capacity", "Busiest hours",
            "; ".join(f"{fmt_ts(ts)} averaged {r['mean']:.1f} concurrent jobs (peak {int(r['max'])})"
                      for ts, r in top.iterrows()) + ".",
            "Use the weekday-by-hour heat map to find quieter windows for jobs whose timing is flexible.")

    top5 = stats.head(5)
    top5_share = float(top5["share"].sum())
    if len(stats) > 10 and top5_share >= 0.5:
        add("Medium", "Concentration", f"Five jobs use {pct(top5_share)} of all batch runtime",
            "; ".join(f"{d} ({pct(r['share'])}, {int(r['runs'])} runs, median {fmt_dur(r['median_s'], mr)})"
                      for d, r in top5.iterrows()) + ".",
            "Tuning, rescheduling or splitting these jobs gives the largest return. Start with the first one.",
            top5.index)

    recurring = stats[(stats["runs"] >= 5) & stats["median_gap_s"].notna() & (stats["p95_s"] >= 60)]
    for sev, lo, hi in (("High", 0.8, np.inf), ("Medium", 0.5, 0.8)):
        busy = recurring[(recurring["busy_ratio"] >= lo) & (recurring["busy_ratio"] < hi)]
        if len(busy):
            add(sev, "Schedule", f"{len(busy)} recurring job(s) run for most of their interval",
                "; ".join(f"{d}: p95 runtime {fmt_dur(r['p95_s'], mr)} vs typical gap between starts "
                          f"{fmt_dur(r['median_gap_s'])} (ratio {r['busy_ratio']:.2f})"
                          for d, r in busy.head(a.top).iterrows()) + ".",
                "These jobs hold a batch thread almost continuously, and any slowdown delays the next run. "
                "Lengthen the recurrence, make the job process only new or changed records, split it into "
                "parallel tasks, or give it a batch group whose scheduling priority matches how urgent it is.",
                busy.index)

    long_s = a.long_run_minutes * 60
    long_jobs = stats[stats["p95_s"] >= long_s]
    if len(long_jobs):
        sev = "High" if (long_jobs["p95_s"] >= 4 * long_s).any() else "Medium"
        add(sev, "Runtime", f"{len(long_jobs)} job(s) usually run longer than {fmt_dur(long_s)}",
            "; ".join(f"{d}: median {fmt_dur(r['median_s'], mr)}, p95 {fmt_dur(r['p95_s'], mr)}, "
                      f"max {fmt_dur(r['max_s'], mr)} over {int(r['runs'])} runs"
                      for d, r in long_jobs.sort_values("p95_s", ascending=False).head(a.top).iterrows()) + ".",
            "Check whether runtime is growing with data volume (compare early and late runs in the workbook). "
            "Microsoft recommends breaking large workloads into batch tasks that finish in about 10 minutes or "
            "less, and keeping transactions short to avoid blocking. Use an Active period to keep the job "
            "outside business hours if it can't be shortened.", long_jobs.index)

    erring: pd.DataFrame = ctx["errors"]
    high = (erring["errors"] >= 3) & (erring["error_rate"] >= 0.2)
    medium = (erring["errors"] >= 2) & (erring["error_rate"] >= 0.05) & ~high
    burst_note = (f" Failures inside the {len(ctx['burst_rows'])}-run error burst(s) are reported separately."
                  if len(ctx["burst_rows"]) else "")
    for sev, subset in (("High", erring[high]), ("Medium", erring[medium])):
        if len(subset):
            add(sev, "Errors", f"{len(subset)} job(s) fail often",
                "; ".join(f"{r['label']}: {int(r['errors'])} of {int(r['runs'])} runs failed ({pct(r['error_rate'])})"
                          for _, r in subset.head(a.top).iterrows()) + "." + burst_note,
                "Review the batch job log (infolog) for the failed runs. If failures are transient, such as "
                "deadlocks, SQL timeouts or an unavailable endpoint, check whether the batch class implements "
                "BatchRetryable and set Maximum retries above 0 on the batch task. Otherwise fix the underlying "
                "data or setup error.",
                subset.index.get_level_values(0).unique())
    rest = erring[~(high | medium)]
    if len(rest):
        add("Low", "Errors", f"{len(rest)} job(s) failed occasionally",
            "; ".join(f"{r['label']}: {int(r['errors'])} of {int(r['runs'])} runs"
                      for _, r in rest.head(a.top).iterrows()) + "." + burst_note,
            "Check the logs for these runs when convenient; isolated failures often line up with collisions "
            "or data loads on the same day.", rest.index.get_level_values(0).unique())

    bursts: pd.DataFrame = ctx["bursts"]
    for _, b in bursts.head(5).iterrows():
        add("High" if b["jobs"] >= 5 else "Medium", "Errors",
            f"{int(b['jobs'])} different jobs failed in the same {a.burst_minutes}-minute window",
            f"Starting {fmt_ts(b['window_start'])}: {int(b['errors'])} failed runs across {b['job_names']}.",
            "Failures across unrelated jobs at the same time usually share one cause, such as a service "
            "interruption, deployment or maintenance window, database contention, or an integration endpoint "
            "being down. Check service health and deployment history for that time, then consider re-running "
            "with --exclude-window so the incident does not skew runtime baselines.")

    cross: pd.DataFrame = ctx["cross"]
    heavy = cross[(cross["overlap_s"] >= 3600) & (cross["overlaps"] >= 3)]
    if len(heavy):
        shown = heavy.head(min(a.top, 5))
        more = f" Plus {len(heavy) - len(shown)} more in the workbook." if len(heavy) > len(shown) else ""
        add("Medium", "Contention", f"{len(heavy)} job pair(s) repeatedly run at the same time",
            "; ".join(f"{r['job_a']} + {r['job_b']}: {int(r['overlaps'])} overlaps, "
                      f"{fmt_dur(r['overlap_s'])} combined" for _, r in shown.iterrows()) + "." + more,
            "Overlap alone does not prove contention. Check for blocking or deadlocks during these windows (for "
            "example in Lifecycle Services environment monitoring). If the jobs touch the same data, stagger "
            "them, restrict one with an Active period, or lower one job's scheduling priority.",
            sorted(set(heavy["job_a"]) | set(heavy["job_b"])))

    outs: pd.DataFrame = ctx["outliers"]
    if len(outs):
        worst = outs.groupby("job").agg(n=("duration_s", "size"), max_s=("duration_s", "max"),
                                        med=("median_s", "first")).sort_values("max_s", ascending=False)
        ratio = (worst["max_s"] / worst["med"].replace(0, np.nan)).max()
        add("Medium" if (pd.notna(ratio) and ratio >= 10) or worst["max_s"].max() >= long_s else "Low",
            "Runtime", f"{len(worst)} job(s) had runs far slower than usual",
            "; ".join(f"{d}: {int(r['n'])} slow run(s), longest {fmt_dur(r['max_s'], mr)} vs median "
                      f"{fmt_dur(r['med'], mr)}" for d, r in worst.head(a.top).iterrows()) + ".",
            "Compare these runs with errors, collisions and data loads on the same day. One-off spikes often "
            "line up with large imports, period-end processing or blocking.", worst.index)

    sim: pd.DataFrame = ctx["simultaneous"]
    sim_hits = sim[(sim["companies"] >= 3) & (sim["simultaneous_share"] >= 0.5) & (sim["runs"] >= 10)]
    if len(sim_hits):
        add("Low", "Schedule", f"{len(sim_hits)} job(s) start in several companies at the same minute",
            "; ".join(f"{r['job']}: {int(r['companies'])} companies, {pct(r['simultaneous_share'])} of starts "
                      f"shared a minute with another company" for _, r in sim_hits.head(a.top).iterrows()) + ".",
            "Offset each company's schedule by a few minutes to spread the load. Where the job supports it, one "
            "cross-company run can replace several.", sim_hits["job"])

    polling = stats[(stats["runs_per_day"] >= 96) & (stats["median_s"] < 60)]
    if len(polling):
        runs_share = polling["runs"].sum() / stats["runs"].sum()
        add("Low", "Schedule", f"{len(polling)} high-frequency job(s) make up {pct(runs_share)} of all runs",
            "; ".join(f"{d}: about {r['runs_per_day']:.0f} runs a day, median {fmt_dur(r['median_s'], mr)}"
                      for d, r in polling.sort_values("runs", ascending=False).head(a.top).iterrows()) + ".",
            "Many Microsoft system jobs are designed to run this often, so check Microsoft's guidance before "
            "changing those. For custom jobs, confirm the frequency is needed or switch to an event-driven "
            "trigger such as business events.", polling.index)

    df: pd.DataFrame = ctx["df"]
    stuck = df[open_runs(df)]
    stuck = stuck[(ctx["window_end"] - stuck["start"]).dt.total_seconds() >= a.stuck_hours * 3600]
    if len(stuck):
        add("High", "Runtime", f"{len(stuck)} run(s) have been executing for over {a.stuck_hours} hours",
            "; ".join(f"{r['description']} ({r['company']}) started {fmt_ts(r['start'])}"
                      for _, r in stuck.head(a.top).iterrows()) + ".",
            "Confirm whether these runs are still progressing. A stuck run can hold batch threads and block "
            "its own next recurrence.", stuck["description"].unique())

    canceled_share = float((df["status"] == "Canceled").mean())
    if canceled_share >= 0.05:
        add("Low", "Errors", f"{pct(canceled_share)} of runs were canceled",
            f"{int((df['status'] == 'Canceled').sum()):,} canceled runs.",
            "Find out who or what is canceling these runs. Frequent cancellations can hide failures or leave "
            "work half done.")

    findings.sort(key=lambda f: SEVERITY_ORDER[f["severity"]])
    for i, f in enumerate(findings, 1):
        f["id"] = f"F{i:02d}"
    return findings


# --------------------------------------------------------------------------- output

def jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, (pd.Timestamp,)):
        return None if pd.isna(obj) else obj.isoformat()
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        return None if math.isnan(obj) else round(float(obj), 3)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    return obj


def frame_records(df: pd.DataFrame, limit: int | None = None) -> list[dict]:
    sub = df.head(limit) if limit else df
    return [jsonable(r) for r in sub.reset_index().to_dict(orient="records")] if sub.index.name else \
        [jsonable(r) for r in sub.to_dict(orient="records")]


def render_html(result: dict, ctx: dict) -> str:
    e = html.escape
    mr = ctx["minute_res"]
    s = result["summary"]
    sev_color = {"High": "#a4262c", "Medium": "#ca5010", "Low": "#8a8886", "Info": "#0078d4"}

    cards = "".join(
        f'<div class="card"><div class="v">{e(str(v))}</div><div class="k">{e(k)}</div></div>' for k, v in [
            ("Runs analyzed", f"{s['runs']:,}"), ("Distinct jobs", f"{s['jobs']:,}"),
            ("Companies", s["companies"]), ("Error rate", pct(s["error_rate"])),
            ("Peak concurrent jobs", s["peak_concurrency"]), ("Period", f"{s['window_days']:.1f} days"),
        ])
    findings_rows = "".join(
        f'<tr><td><span class="sev" style="background:{sev_color[f["severity"]]}">{e(f["severity"])}</span></td>'
        f'<td>{e(f["category"])}</td><td><b>{e(f["title"])}</b><div class="ev">{e(f["evidence"])}</div></td>'
        f'<td>{e(f["recommendation"])}</td></tr>' for f in result["findings"])
    stats: pd.DataFrame = ctx["stats"]
    job_rows = "".join(
        f"<tr><td>{e(d)}</td><td>{int(r['runs']):,}</td><td>{e(r['company_list'])}</td><td>{pct(r['share'])}</td>"
        f"<td>{fmt_dur(r['median_s'], mr)}</td><td>{fmt_dur(r['p95_s'], mr)}</td><td>{fmt_dur(r['max_s'], mr)}</td>"
        f"<td>{fmt_dur(r['median_gap_s'])}</td><td>{int(r['errors'])}</td></tr>"
        for d, r in stats.head(25).iterrows())

    heat: pd.DataFrame = ctx["heat"]
    vmax = float(heat.to_numpy().max()) or 1.0
    heat_rows = ""
    for wd in heat.index:
        cells = "".join(
            f'<td style="background:rgba(0,120,212,{0.08 + 0.92 * v / vmax:.2f});color:{"#fff" if v / vmax > 0.55 else "#201f1e"}">'
            f"{v:.1f}</td>" for v in heat.loc[wd])
        heat_rows += f"<tr><th>{WEEKDAYS[wd]}</th>{cells}</tr>"
    heat_head = "".join(f"<th>{h:02d}</th>" for h in heat.columns)

    cross: pd.DataFrame = ctx["cross"]
    cross_rows = "".join(
        f"<tr><td>{e(r['job_a'])}</td><td>{e(r['job_b'])}</td><td>{int(r['overlaps']):,}</td>"
        f"<td>{fmt_dur(r['overlap_s'])}</td></tr>" for _, r in cross.head(15).iterrows())
    notes = "".join(f"<li>{e(n)}</li>" for n in result["data_quality"]["notes"])

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Batch job health report</title>
<style>
body{{font-family:'Segoe UI',system-ui,sans-serif;color:#201f1e;margin:32px auto;max-width:1200px;padding:0 16px}}
h1{{font-weight:600;margin-bottom:4px}} h2{{margin-top:36px;border-bottom:1px solid #edebe9;padding-bottom:6px}}
.sub{{color:#605e5c}} .cards{{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}}
.card{{border:1px solid #edebe9;border-radius:8px;padding:12px 18px;min-width:150px}}
.card .v{{font-size:24px;font-weight:600}} .card .k{{color:#605e5c;font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:13px}} th,td{{border-bottom:1px solid #edebe9;padding:6px 8px;text-align:left;vertical-align:top}}
th{{background:#faf9f8}} .sev{{color:#fff;border-radius:4px;padding:2px 8px;font-size:12px}}
.ev{{color:#605e5c;margin-top:4px}} .heat td,.heat th{{text-align:center;padding:4px;font-size:11px;border:1px solid #fff}}
</style></head><body>
<h1>Batch job health report</h1>
<div class="sub">{e(result['source'])} &middot; {fmt_ts(s['window_start'])} to {fmt_ts(s['window_end'])} &middot; times as exported</div>
<div class="cards">{cards}</div>
<h2>Findings</h2>
<table><tr><th>Severity</th><th>Area</th><th>Finding and evidence</th><th>Recommendation</th></tr>{findings_rows}</table>
<h2>Jobs by share of batch runtime</h2>
<table><tr><th>Job</th><th>Runs</th><th>Companies</th><th>Share</th><th>Median</th><th>p95</th><th>Max</th><th>Typical gap</th><th>Errors</th></tr>{job_rows}</table>
<h2>Average concurrent jobs by weekday and hour</h2>
<table class="heat"><tr><th></th>{heat_head}</tr>{heat_rows}</table>
<h2>Jobs that most often run at the same time</h2>
<table><tr><th>Job A</th><th>Job B</th><th>Overlaps</th><th>Combined overlap</th></tr>{cross_rows}</table>
<h2>Data notes</h2><ul>{notes}</ul>
</body></html>"""


def write_workbook(path: Path, ctx: dict, result: dict) -> bool:
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        return False
    mr = ctx["minute_res"]
    stats = ctx["stats"].copy()
    for col in ("total_s", "mean_s", "median_s", "p95_s", "max_s", "median_gap_s"):
        stats[col.replace("_s", "")] = stats[col].map(lambda v: fmt_dur(v, mr))
    sheets = {
        "Findings": pd.DataFrame(result["findings"]).assign(jobs=lambda d: d["jobs"].map(lambda j: "; ".join(j)))
        if result["findings"] else pd.DataFrame(columns=["id"]),
        "Job stats": stats.reset_index(),
        "Collisions": ctx["cross"].head(500),
        "Multi-company": ctx["simultaneous"],
        "Slow runs": ctx["outliers"].head(1000),
        "Errors by company": ctx["errors"].drop(columns=["label"]).reset_index(),
        "Error bursts": ctx["bursts"],
        "Heat map": ctx["heat"].rename(index=dict(enumerate(WEEKDAYS))),
        "Busiest hours": ctx["hourly"].sort_values("mean", ascending=False).head(48),
        "Data notes": pd.DataFrame({"note": result["data_quality"]["notes"]}),
    }
    with pd.ExcelWriter(path, engine="openpyxl") as xl:
        for name, frame in sheets.items():
            keep_index = name in ("Heat map", "Busiest hours")
            frame.to_excel(xl, sheet_name=name, index=keep_index)
            ws = xl.sheets[name]
            for row in ws.iter_rows():
                for cell in row:
                    if cell.data_type == "f":
                        cell.data_type = "s"
            for col in ws.columns:
                width = max((len(str(c.value)) for c in col[:200] if c.value is not None), default=8)
                ws.column_dimensions[col[0].column_letter].width = min(max(width + 2, 8), 60)
    return True


# --------------------------------------------------------------------------- main

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Analyze a D365 F&O batch job history export.")
    p.add_argument("input", type=Path, help="Batch job history export (.csv or .xlsx)")
    p.add_argument("--out", type=Path, default=Path("batch_health_output"), help="Output folder")
    p.add_argument("--threads", type=int, help="Total batch threads across all batch servers, if known")
    p.add_argument("--dayfirst", choices=["auto", "yes", "no"], default="auto", help="Date order in the export")
    p.add_argument("--long-run-minutes", type=float, default=60, help="p95 runtime that counts as long-running")
    p.add_argument("--stuck-hours", type=float, default=6, help="Open runs older than this are flagged")
    p.add_argument("--as-of", metavar="DATETIME",
                   help="When the export was taken, in the export's time zone; used to age still-executing runs")
    p.add_argument("--burst-minutes", type=int, default=15, help="Window size for error bursts")
    p.add_argument("--burst-min-jobs", type=int, default=3, help="Distinct failing jobs that make a burst")
    p.add_argument("--min-collision-seconds", type=float, default=60, help="Ignore shorter runs in collisions")
    p.add_argument("--top", type=int, default=10, help="Max jobs listed per finding")
    p.add_argument("--exclude-window", nargs=2, action="append", default=[], metavar=("START", "END"),
                   help="Drop runs overlapping a known incident window; repeatable")
    p.add_argument("--column", action="append", default=[], metavar="KEY=HEADER",
                   help=f"Map a column explicitly; keys: {', '.join(COLUMN_ALIASES)}")
    args = p.parse_args(argv)

    overrides = {}
    for item in args.column:
        key, _, header = item.partition("=")
        if key not in COLUMN_ALIASES or not header:
            p.error(f"--column expects KEY=HEADER with KEY in {list(COLUMN_ALIASES)}")
        overrides[key] = header

    notes: list[str] = []
    df, meta = load_runs(args.input, overrides, args.dayfirst, args.exclude_window, notes)
    minute_res = meta["minute_resolution"]
    window_start = df["start"].min()
    window_end = df[["start", "end"]].max().max()
    n_open = int(open_runs(df).sum())
    if args.as_of:
        as_of = parse_dt(pd.Series([args.as_of]), meta["dayfirst"]).iloc[0]
        if pd.isna(as_of):
            p.error(f"Could not read --as-of {args.as_of!r}.")
        if as_of < window_end:
            p.error(f"--as-of {fmt_ts(as_of)} is earlier than the latest timestamp in the export ({fmt_ts(window_end)}).")
        if n_open:
            window_end = as_of
            notes.append(f"{n_open} still-executing run(s) were aged up to the export time {fmt_ts(as_of)}.")
        else:
            notes.append("--as-of was not used because the export has no still-executing runs to age.")
    elif n_open:
        notes.append(f"{n_open} still-executing run(s) were aged only up to the latest timestamp in the export "
                     f"({fmt_ts(window_end)}), so their real age may be longer and the stuck-run check may miss "
                     "them. Re-run with --as-of set to when the export was taken.")
    no_end = int((df["end"].isna() & ~open_runs(df)).sum())
    if no_end:
        notes.append(f"{no_end} finished, waiting or failed run(s) have no end time and were left out of the "
                     "concurrency figures.")
    window_days = max((window_end - window_start).total_seconds() / 86400, 1 / 24)

    stats = job_stats(df, window_days)
    conc = concurrency(df, minute_res, window_start, window_end)
    frame = conc.to_frame("c")
    heat = frame.groupby([frame.index.day_of_week, frame.index.hour])["c"].mean().unstack(fill_value=0.0)
    heat = heat.reindex(index=range(7), columns=range(24), fill_value=0.0)
    hourly = conc.resample("h").agg(["mean", "max"])
    cross, same = summarize_collisions(collisions(df, minute_res, args.min_collision_seconds))
    sim = simultaneous_companies(df)
    if len(same):
        sim = sim.merge(same[["job", "overlaps", "overlap_s"]], on="job", how="left")
    outs = outliers(df, max(300.0, args.min_collision_seconds))
    bursts, burst_rows = error_bursts(df, args.burst_minutes, args.burst_min_jobs)
    errors = error_stats(df, burst_rows)
    if window_days < 3:
        notes.append(f"The export covers only {window_days:.1f} days; recurrence and outlier checks are more "
                     "reliable with at least a week of history.")
    notes.append("Times are shown as they appear in the export. Confirm which time zone the export used before "
                 "acting on schedule findings.")
    notes.append("Concurrency counts batch jobs, not batch tasks or threads; a single job can run many tasks.")

    ctx = dict(args=args, df=df, stats=stats, conc=conc, heat=heat, hourly=hourly, cross=cross,
               simultaneous=sim, outliers=outs, bursts=bursts, burst_rows=burst_rows, errors=errors,
               minute_res=minute_res, window_end=window_end)
    findings = build_findings(ctx)

    result = {
        "source": args.input.name,
        "summary": {
            "runs": int(len(df)), "jobs": int(stats.shape[0]), "companies": int(df["company"].nunique()),
            "errors": int((df["status"] == "Error").sum()), "error_rate": float((df["status"] == "Error").mean()),
            "window_start": window_start, "window_end": window_end, "window_days": window_days,
            "total_runtime_s": float(stats["total_s"].sum()), "peak_concurrency": int(conc.max()),
            "peak_at": conc.idxmax(), "threads": args.threads,
            "findings_by_severity": {k: sum(f["severity"] == k for f in findings) for k in SEVERITY_ORDER},
        },
        "data_quality": {**meta, "notes": notes},
        "findings": findings,
        "top_jobs": frame_records(stats.drop(columns=["company_list"]).head(25)),
        "busiest_hours": [{"hour": ts, "mean": r["mean"], "max": r["max"]}
                          for ts, r in hourly.sort_values("mean", ascending=False).head(10).iterrows()],
        "collisions": frame_records(cross, 15),
        "error_bursts": frame_records(bursts, 10),
    }
    result = jsonable(result)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "findings.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (args.out / "batch_health_report.html").write_text(render_html(result, ctx), encoding="utf-8")
    wrote_xlsx = write_workbook(args.out / "batch_health_workbook.xlsx", ctx, result)

    counts = result["summary"]["findings_by_severity"]
    print(f"Analyzed {result['summary']['runs']:,} runs of {result['summary']['jobs']} jobs "
          f"over {window_days:.1f} days.")
    print("Findings: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    print(f"Wrote {args.out / 'findings.json'}")
    print(f"Wrote {args.out / 'batch_health_report.html'}")
    print(f"Wrote {args.out / 'batch_health_workbook.xlsx'}" if wrote_xlsx
          else "Skipped the Excel workbook because openpyxl is not installed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
