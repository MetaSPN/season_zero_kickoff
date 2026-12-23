# Production queue and daily freeze

During the day, Leo's requests arrive and are **queued, not run**. Once a day, the **production freeze** runs every queued request in one batch and writes a **daily runbook** for Leo to approve. Nothing airs or is published without that approval.

```bash
python3 -m broadcast.queue add --text "<Leo's words>" --task "<interpreted task>" --task "..."
python3 -m broadcast.queue list --status queued
python3 -m broadcast.queue set <request_id> --status done --note "..."            # whole request
python3 -m broadcast.queue set <request_id> --task-index 0 --status done --note "..."  # one task
```

- **One file per request**, in `requests/R-<yyyymmdd>-<nnn>.json`. Each file holds Leo's own words, the tasks the studio read from them, a status (`queued`, `in_progress`, `done`, `blocked`, `declined`) and an append-only history. Requests are never deleted.
- **This repository is public, so queued request text is public.** Private requests belong in the studio, not here.

## The freeze, in order

**Schedule:** daily at **16:05 America/New_York**, as a scheduled task (Leo, 2026-12-21: "a daily 4:05 freeze that collects the work that has to be completed by the next freeze"). Each run starts from a fresh clone of this repository (branch `goal/request-queue`) and the studio (`leo-guinan/future-radio-studio`, branch `gods-vs-monsters`).

**The window rule.** A freeze collects everything due before the *next* freeze:
- every request queued since the last freeze, plus anything still `queued` or `in_progress`;
- each task is either finished during this freeze or given a `due` time of the next freeze (16:05 tomorrow) with the reason it couldn't finish;
- a task that misses its `due` time twice becomes `blocked` with the reason, and it goes to Leo as a decision rather than rolling forward again.

The runbook lists these carried tasks under **Due by the next freeze**. Record the due time on the task with `python3 -m broadcast.queue set <id> --task-index N --status queued --due <ISO> --note "<reason>"`. A changed due time is kept in `missed_due`, so the second miss is visible.

1. **Observe.** Run `python3 -m broadcast.watch run --root .` (PREREG-001 M1).
2. **Freeze-day checks.** Apply any freeze rules due that day; for example, CTE-001 §4 tags the watcher once M1 passes.
3. **Process the queue.** Run every `queued` request in order of arrival, task by task. Each task is marked `done`, `blocked` (with the reason) or `declined` (with the reason), and its cost is recorded: credits, machine time, dollars. Paid generation follows the current rules: Leo's own episode requests are authorized by the request itself, and station programming waits for his daily cap.
4. **Write the runbook** to `broadcast/runbook/<date>.md` (template in `broadcast/runbook/TEMPLATE.md`). It covers:
   - what was observed;
   - what each request produced;
   - the proposed program for the next broadcast day, with every item's approval status;
   - costs;
   - the decisions waiting for Leo.
5. **Log and commit.** Append the day to the PREREG-001 log. Validate, test, commit and push. Nothing is merged.
6. **Leo's approval.** Leo reviews the runbook and approves, edits or rejects each item. **His prep time is recorded with start and stop times** (PREREG-001 A3).

The freeze is agent-run for now. As each step stabilizes, it is a candidate for compilation into a deterministic tool, measured the CTE-001 way.
