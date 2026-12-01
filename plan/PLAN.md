# Plumb

Plumb is an incident investigation agent for the OpenTelemetry demo, and this is the plan for building it: a learn-by-building plan for applied AI engineering, run as a software project. The system is built in milestones so that each fundamental becomes necessary rather than decorative. Injected faults give every scenario a known root cause, which makes rigorous evaluation possible from the first milestone. The fault's name is scrubbed from the telemetry and some faults are held out entirely, so the scores measure diagnosis rather than lookup. The system is then deployed and operated for three weeks before the results are published.

Course backbone: Stanford CS 329Z, Engineering AI Agents (https://cs329z.stanford.edu/). Reference text: Chip Huyen, *AI Engineering*. Readings on the study cards come from the CS 329Z syllabus.

Prior work: AIOpsLab, which uses this same demo and its fault flags, and OpenRCA already benchmark incident diagnosis at scale. Plumb is a worked example of eval discipline on a small system, not a new benchmark.

Coding agents do most of the implementation. Six cards, labeled `by-hand`, are the exception: their core logic is written without an agent, because they are what the project claims you understand, or because they grade the agent-written code. Estimates assume agent-driven implementation everywhere else.

Every card has a reason, tasks, testable acceptance criteria, the artifacts it produces, and the cards it is blocked by.

## Workflow

- Status flow: Todo, In Progress, Done. A card is ready when every card that blocks it is closed.
- Work in progress: at most one build or eval card and one study card at a time.
- Build, eval, and write cards close through a pull request that says `Closes #N` and shows evidence for each acceptance criterion. Study cards close with a commit to the reading log.
- Coding agents are the default for implementation. Every agent-written diff goes through a pull request you review line by line, under the same CI as everything else.
- By-hand cards are the exception: write the core logic yourself. Agents may write tests, fixtures, and scaffolding, as each card specifies.
- Model IDs are pinned in `config/models.toml`. Changing one is a dependency change: rerun the suite and commit the report in the same pull request.
- The demo is pinned the same way, to a release tag. Every snapshot records the version it came from, and a version bump means recapturing the scenario set.
- Raw run logs stay out of git. Reports and compressed snapshots are committed; large data goes in release assets.
- Replay by default. The live demo is for capturing scenarios; evals run against snapshots.
- Evals before features. Nothing that can change agent behavior merges without a `dev` suite run and a committed report. Comparisons that close a card use the `full` suite (train plus dev), unless the card names another split.
- Compare runs with the M1-02 comparison rule: the same scenarios, the paired difference with its interval, and the scenarios that moved. Two overlapping intervals are not evidence that nothing changed.
- The test split and the held-out faults stay out of everything until M4-09: no runs, no corpus documents, no injection or privacy scenarios, no scheduled faults.
- If a card passes 1.5 times its estimate, stop, then either split it or write down in the card why it grew.
- When the pilot baseline (M1-07) closes, hold a retro on three numbers: actual against estimated hours, the hours a week you actually worked, and dollars per investigation. Rescale the remaining estimates in plan.toml, set `hours_per_week` to the pace you measured, give each finished milestone a `closed` date, forecast the remaining spend, and rerun bootstrap.py to move the milestone dates.
- M4 is the cut line; only the case study depends on it. If the retro puts the finish later than you can accept, cut M4-06, M4-07, and M4-08 first. If that isn't enough, cut M4-03 to M4-05 as well and run M4-09 with the frontier setup alone: the held-out result is the one number the project can't do without.
- During the three-week operating period in M6, spend spare hours on M7-01 and M7-03, which don't depend on the operations results.
- A week, roughly: one study block, one short coding-practice session (M7-05), the rest building. Close the week by updating Actual (h) and, from M5 on, triaging failures.
- Stretch cards don't count toward the schedule. Pick them up only when a milestone finishes early.

## Definition of done (every card)

- [ ] Every acceptance criterion is ticked, each with evidence: a test, a report, a link, or a file.
- [ ] Code is merged to main through a pull request, and CI is green.
- [ ] For by-hand cards, the core logic was written without a coding agent, and the pull request names the files.
- [ ] Any decision that weighed real alternatives has an ADR in `docs/adr/`.
- [ ] If the change can affect agent behavior, the eval suite was rerun and the report is committed.
- [ ] Actual (h) is filled in on the board.

## Schedule

Starting Dec 7, 2026 at 8 hours a week: 61 cards (6 by hand), about 289 hours, plus 6 hours of stretch work. Milestones with a calendar floor (operating time) take at least that long. To reschedule, change `start` or `hours_per_week` in `plan.toml`, give each finished milestone a `closed` date, and rerun `bootstrap.py`; milestone due dates on GitHub update in place.

| Milestone | Hours | Due |
|---|---:|---|
| M0: Setup | 14 | Dec 20, 2026 |
| M1: Eval harness and baseline agent | 66 | Feb 16, 2027 |
| M2: Tools, context, and retrieval | 45 | Mar 28, 2027 |
| M3: Autonomy and containment | 32 | Apr 25, 2027 |
| M4: Models, optimization, and cost | 47 | Jun 6, 2027 |
| M5: CI gate and feedback loop | 19 | Jun 23, 2027 |
| M6: Deploy and operate | 24 | Jul 28, 2027 |
| M7: Publish | 42 | Sep 3, 2027 |

Finish date at other paces:

| Hours a week | Finish |
|---:|---|
| 5 | Jan 19, 2028 |
| 8 | Sep 3, 2027 |
| 10 | Jul 19, 2027 |
| 12 | Jun 19, 2027 |

## M0: Setup

Exit criteria: the demo is pinned, runs, and is scriptable; every built-in fault flag is inventoried, including where the telemetry names it; and the public repo has hardened CI, templates, pinned model versions, a data budget, and a cost log.

| ID | Card | Labels | Hours | Blocked by |
|---|---|---|---:|---|
| M0-01 | Set up the repo skeleton | build | 2 | none |
| M0-02 | Run the OpenTelemetry demo and query it from code | build | 2 | none |
| M0-03 | Inventory the demo's fault flags | build, eval | 4 | M0-02 |
| M0-04 | Set spend caps and build the cost log | build | 1 | M0-01 |
| M0-05 | Harden CI and repository security | build | 3 | M0-01 |
| M0-06 | Pin model versions and set the data budget | build, adr | 2 | M0-01 |

### [M0-01] Set up the repo skeleton

*build · 2 h · blocked by nothing*

Every later card assumes a repo where tests run, decisions get recorded, and work arrives through pull requests. Setting these conventions now is cheaper than retrofitting them. A public repo gets branch protection, unlimited Actions minutes, and secret scanning on the free plan.

**Tasks**

- [ ] Create the repo as public, named `plumb`
- [ ] Check whether `plumb` is free on PyPI; if it isn't, pick a distribution name such as `plumb-agent` and keep `plumb` as the command
- [ ] Register a `plumb` console script as the single CLI entry point
- [ ] Initialize a Python 3.12 project with uv; add ruff and pytest as dev dependencies; commit `uv.lock`
- [ ] Create `agent/`, `evals/`, `scenarios/`, `corpus/`, `config/`, `docs/adr/`, `notebook/`, `scripts/`, `results/`
- [ ] Add a GitHub Actions workflow that runs ruff and pytest on pushes and pull requests
- [ ] Add the ADR template and the reading log
- [ ] Commit the provided issue form and pull request template
- [ ] Commit `plan.toml`, `bootstrap.py`, and `PLAN.md` under `plan/`

**Acceptance criteria**

- [ ] The repo is public and named `plumb`
- [ ] `uv run plumb --help` works, and the distribution name is recorded in the README
- [ ] `uv sync --locked && uv run pytest` passes on a fresh clone, with one placeholder test
- [ ] CI runs on every pull request and fails on a lint or test error (shown with a deliberately failing commit)
- [ ] A ruleset on main requires pull requests and a passing CI check
- [ ] `docs/adr/0000-template.md` has sections for Context, Options considered, Decision, and Consequences
- [ ] `.github/ISSUE_TEMPLATE/task.yml` and `.github/pull_request_template.md` are in place, and an issue opened from the form shows every section
- [ ] `notebook/reading-log.md` exists with one heading per milestone

**Artifacts**

- `pyproject.toml`
- `uv.lock`
- `.github/workflows/ci.yml`
- `.github/ISSUE_TEMPLATE/task.yml`
- `.github/pull_request_template.md`
- `docs/adr/0000-template.md`
- `notebook/reading-log.md`
- `plan/`


### [M0-02] Run the OpenTelemetry demo and query it from code

*build · 2 h · blocked by nothing*

The demo is the environment every scenario runs in. Programmatic access matters more than the UI, because the scenario generator and the agent both depend on it. The demo also changes between releases, attribute names included, so it gets pinned like any other dependency.

**Tasks**

- [ ] Check the demo's resource requirements and choose local or a cloud VM
- [ ] Pin the demo to a release tag in `config/environment.toml`, and write `scripts/demo.sh` to start and stop it from that tag
- [ ] Start it with Docker Compose and confirm the load generator is producing traffic
- [ ] Find the query API for each bundled backend: traces, metrics, and logs
- [ ] Write `scripts/probe.py` that queries all three for a named service

**Acceptance criteria**

- [ ] `scripts/probe.py <service>` prints at least one trace, one metric series, and five log lines for that service from the last 15 minutes
- [ ] The probe completes in under 10 seconds against a running demo
- [ ] `scripts/demo.sh up` refuses to start a demo checkout that isn't at the pinned tag
- [ ] `docs/environment.md` records the pinned demo version, how to start and stop it, the endpoint for each backend, and machine requirements

**Artifacts**

- `scripts/probe.py`
- `scripts/demo.sh`
- `config/environment.toml`
- `docs/environment.md`


### [M0-03] Inventory the demo's fault flags

*build, eval · 4 h · blocked by M0-02*

Injected faults are the ground truth for the whole eval set. Knowing exactly how each one shows up tells you which make good scenarios and which are too faint or too obvious to be useful. The demo also records flag evaluations in its own telemetry, so the inventory has to find every place a fault announces itself by name. Those places get scrubbed in M1-03.

**Tasks**

- [ ] Find how the demo exposes its failure flags and how to toggle them without the UI
- [ ] Trigger each flag, observe until symptoms appear, then reset
- [ ] Record what each signal shows and how long the first symptom takes
- [ ] For each flag, search the traces, metrics, and logs for the flag's name and note every place it appears: span events and attributes from the OpenFeature hooks, log lines, and flagd's own telemetry

**Acceptance criteria**

- [ ] `docs/faults.md` has one row per flag: flag name, affected service, draft failure category, symptoms in traces, metrics, and logs, time to first symptom, where the telemetry names the flag (or none), and usable-as-scenario (yes or no, with a reason)
- [ ] `scripts/flags.py set <flag> <value>` and `scripts/flags.py reset-all` work without the UI
- [ ] After `reset-all`, the demo returns to its baseline error rate, and the measured recovery time is stated in the doc

**Artifacts**

- `docs/faults.md`
- `scripts/flags.py`


### [M0-04] Set spend caps and build the cost log

*build · 1 h · blocked by M0-01*

Cost per investigation is a headline number in the case study, and runaway eval loops are the easiest way to waste money on this project. An agent loop resends its history on every step, so most of its input can be cached reads billed at a fraction of the fresh price. A cost log that can't tell the two apart gets the headline number wrong.

**Tasks**

- [ ] Set monthly spend limits with each model provider and the GPU provider you'll use
- [ ] Write `agent/cost.py` to record, per call, the model, fresh input tokens, cache-write tokens, cache-read tokens, output tokens (reasoning tokens included), and dollar cost
- [ ] Keep prices in `config/prices.toml`, with a separate price for each kind of token

**Acceptance criteria**

- [ ] Spend limits are set, and each provider and limit is listed in `docs/environment.md`
- [ ] `cost.py` reads prices from `config/prices.toml`; no prices are hard-coded
- [ ] Tests cover a known call (expected dollars to six decimal places), a call that mixes fresh, cache-write, and cache-read input, and an unknown model (raises a clear error)
- [ ] Every recorded call carries a timestamp and a run ID, so costs can be summed per investigation

**Artifacts**

- `agent/cost.py`
- `config/prices.toml`
- `tests/test_cost.py`


### [M0-05] Harden CI and repository security

*build · 3 h · blocked by M0-01*

With agents writing most of the code, CI is your second reviewer, so its bar should be higher than usual. And a public repo that handles API keys needs secret scanning from the first commit.

**Tasks**

- [ ] Add pyright to CI: basic mode project-wide, strict on `agent/`, `evals/`, and `mcp_server/`
- [ ] Add coverage reporting with a threshold on core packages
- [ ] Add gitleaks as a pre-commit hook and a CI job
- [ ] Confirm secret scanning and push protection are on in the repo settings
- [ ] Add Dependabot for GitHub Actions and Python dependencies
- [ ] Pin every third-party action to a full commit SHA, and add a check that enforces it
- [ ] Set top-level `permissions: contents: read` in every workflow, with broader permissions only on the jobs that need them

**Acceptance criteria**

- [ ] CI runs ruff, pyright, pytest with coverage, and gitleaks, and each one fails the build on error (pyright and coverage shown with deliberately failing commits)
- [ ] A test commit containing a fake key is caught by the pre-commit hook before it leaves your machine
- [ ] A CI check fails on any `uses:` reference that isn't a full commit SHA
- [ ] Every workflow declares top-level read-only permissions
- [ ] Dependabot is configured for both ecosystems, and its first pull request has been reviewed and merged or closed with a reason
- [ ] Coverage on `agent/` and `evals/` must stay at or above 80% once those packages have code, enforced in CI
- [ ] Secret scanning and push protection are confirmed on (screenshot in the pull request)

**Artifacts**

- `.pre-commit-config.yaml`
- `.github/dependabot.yml`
- `.github/workflows/ci.yml`
- `scripts/check_action_pins.py`


### [M0-06] Pin model versions and set the data budget

*build, adr · 2 h · blocked by M0-01*

Eval results only mean something against the exact model version that produced them, and providers retire versions. Separately, snapshots and run logs at k >= 5 across dozens of scenarios will bloat git quickly unless you decide now what lives where.

**Tasks**

- [ ] Create `config/models.toml`: every model the project uses, by dated version ID, with a note on when it was pinned
- [ ] Decide what is committed (reports, compressed snapshots), what is gitignored (raw run logs), and what goes in release assets (baseline raw logs for each milestone)
- [ ] Add a CI check for file and directory size budgets
- [ ] Write the ADR

**Acceptance criteria**

- [ ] `config/models.toml` lists only dated version IDs, with no floating aliases
- [ ] `results/runs/` and other raw-log paths are in `.gitignore`
- [ ] CI fails if any committed file exceeds 5 MB or `scenarios/` exceeds its budget (set in the ADR)
- [ ] `docs/adr/0001-data-and-model-pinning.md` records the storage rules, the size budgets, the rule that a model change requires a suite rerun in the same pull request, and the rule that a demo version change means recapturing the scenario set

**Artifacts**

- `config/models.toml`
- `.gitignore`
- `scripts/check_sizes.py`
- `docs/adr/0001-data-and-model-pinning.md`


## M1: Eval harness and baseline agent

Exit criteria: the fault's name is scrubbed from the telemetry and a canary proves it; at least 60 scenarios are split with whole faults held out and the test split frozen; a committed baseline on train plus dev at k >= 5 lands between 30% and 70% pass@1, with its interval, pass^k, and cost and latency per investigation; the judge's agreement with your own labels is measured; and the failed runs have been read and sorted into failure modes.

| ID | Card | Labels | Hours | Blocked by |
|---|---|---|---:|---|
| M1-01 | Study: foundations and evaluation | study | 9 | none |
| M1-02 | Write the eval spec | eval, adr | 5 | M0-03, M1-01 |
| M1-03 | Build the scenario generator with snapshot capture | build, eval | 8 | M1-02, M0-02, M0-06 |
| M1-04 | Add v0 telemetry tools | build | 2 | M1-03 |
| M1-05 | Build the agent loop from scratch | build, by-hand | 10 | M1-04, M0-04 |
| M1-06 | Write the scorers | eval, by-hand | 5 | M1-02, M1-03 |
| M1-07 | Build the eval runner and report | eval | 5 | M1-05, M1-06 |
| M1-08 | Tune difficulty, expand the set, and freeze the held-out faults | eval | 8 | M1-07 |
| M1-09 | Calibrate the judge against your own labels | eval | 6 | M1-08 |
| M1-10 | Read the failed runs and name the failure modes | eval | 5 | M1-08 |
| M1-11 | Notebook 1: the baseline | write | 3 | M1-09, M1-10 |

### [M1-01] Study: foundations and evaluation

*study · 9 h · blocked by nothing*

M1 builds the measuring instrument for everything after it. These lectures and readings are about building that instrument well.

**Tasks**

- [ ] Confirm that recordings or slides are public for every lecture named on the study cards; where one isn't, substitute its readings and note the swap in the log
- [ ] Lecture: Introduction, What Are Agentic Systems?
- [ ] Lecture: LLMs for Builders
- [ ] Lecture: Evaluation Fundamentals & Benchmark Design
- [ ] Lecture: LLM-as-Judge & Evaluation Infrastructure
- [ ] Read Kapoor et al., *AI Agents That Matter*
- [ ] Read Zhu et al., *Establishing Best Practices for Building Rigorous Agentic Benchmarks*
- [ ] Read Grace et al., *Demystifying Evals for AI Agents*
- [ ] Read Shankar et al., *Who Validates the Validators?*
- [ ] Read Huyen, *AI Engineering*: the evaluation chapters
- [ ] Read the AIOpsLab paper (arXiv 2501.06706) and skim its Astronomy Shop problems, which use this same demo and its fault flags
- [ ] Skim the task definition and scoring in *OpenRCA: Can Large Language Models Locate the Root Cause of Software Failures?*

**Acceptance criteria**

- [ ] The log opens with every lecture the study cards name, each with a working link or its substitute
- [ ] Each lecture and reading has a reading-log entry with three parts: the main claim, one thing it changes in this project, and one thing you doubt
- [ ] The AIOpsLab entry says what this project's eval does differently and what it borrows
- [ ] At least two design changes that came from these readings appear in the M1-02 ADR, with a link back to the log entry

**Artifacts**

- `notebook/reading-log.md`

**References**

- https://cs329z.stanford.edu/
- https://github.com/microsoft/AIOpsLab
- https://github.com/microsoft/OpenRCA


### [M1-02] Write the eval spec

*eval, adr · 5 h · blocked by M0-03, M1-01*

Without a written definition of a correct answer, every later number is arguable. The spec fixes the request, environment, stopping rule, and scoring before any agent exists to bias them. It also fixes how two runs are compared and what the test set is allowed to claim, because those are the rules most tempting to bend once results exist.

**Tasks**

- [ ] Request: define the alert payload (service, symptom summary, time window, severity)
- [ ] Environment: define a scenario (fault flags, warmup, observation window, snapshot contents)
- [ ] Stopping criteria: the agent submits a result, or exhausts its step or token budget
- [ ] Result: root cause (service and category), evidence list (signal, query, excerpt), confidence, status
- [ ] Write the failure category taxonomy, including `no_fault` for scenarios with nothing injected
- [ ] Scoring: define correct, partially correct, and wrong
- [ ] Comparison rule: how two runs on the same scenarios are compared (the paired difference in pass@1 with a bootstrap interval over scenarios, plus every scenario that collapsed or recovered), and what counts as a regression
- [ ] Split rule: whole faults are held out of train and dev, and results for seen and unseen faults are reported separately
- [ ] Validity: what counts as the label leaking into the telemetry, and the canary that tests for it
- [ ] Headroom: the pass@1 range the baseline must land in for later comparisons to mean anything
- [ ] Prior work: how this eval differs from AIOpsLab's Astronomy Shop problems and from OpenRCA, and what it borrows

**Acceptance criteria**

- [ ] `docs/adr/0002-eval-spec.md` covers all eleven items and lists at least two scoring options that were considered
- [ ] JSON schemas for the alert and the result live in `evals/schemas/`, and a test validates one passing and one failing example of each
- [ ] The category taxonomy covers every flag marked usable in `docs/faults.md`
- [ ] Default step and token budgets are stated as numbers
- [ ] The comparison rule is stated with numbers. The default: a regression is a paired interval that lies entirely below zero, or any scenario that falls from passing at least 80% of its trials to passing at most 20%
- [ ] The headroom range is stated with numbers. The default: baseline pass@1 between 30% and 70%

**Artifacts**

- `docs/adr/0002-eval-spec.md`
- `evals/schemas/alert.schema.json`
- `evals/schemas/result.schema.json`


### [M1-03] Build the scenario generator with snapshot capture

*build, eval · 8 h · blocked by M1-02, M0-02, M0-06*

Snapshots turn a live, noisy environment into a fixed test set. Repeated trials (pass^k) and CI both depend on replaying exactly the same evidence. A scenario only tests diagnosis if the telemetry doesn't name the fault, so the scrub and the canary that proves it belong here, before any agent sees a snapshot.

**Tasks**

- [ ] Scrub the fault's name out of the telemetry at the demo's collector, working from the M0-03 inventory: flag-evaluation span events and attributes, log lines that name a flag, and flagd's own telemetry. Doing it at the collector keeps live and replay identical
- [ ] `scenarios/generate.py`: set flags, wait for warmup, emit an alert, capture a snapshot, reset
- [ ] Snapshot format: one compressed archive per scenario with the alert, the label, the demo version, and the raw trace, metric, and log data for the window
- [ ] Replay backend that implements the same query interface as live by filtering the stored data, so the agent can ask questions the generator didn't anticipate
- [ ] Add variations: load level, fault duration, start time
- [ ] Write the canary: a script with no model that searches everything the replay backend can return for flag names and every other leak the inventory lists, and submits whatever it finds as the root cause

**Acceptance criteria**

- [ ] At least 10 labeled scenarios across at least 3 failure categories, including at least one `no_fault` scenario
- [ ] Every scenario's alert and label validate against the M1-02 schemas
- [ ] For each scenario, five probe queries return identical results from replay and from the live capture, checked by a test
- [ ] The telemetry in every snapshot is free of flag names, and the canary solves no scenario that has an injected fault. A CI test checks both over every committed scenario
- [ ] The collector changes are committed as an overlay on the pinned demo, and `scripts/demo.sh` applies them on every start
- [ ] Every snapshot records the demo version it was captured from, and a test fails if a suite mixes versions
- [ ] Generating a scenario is one command, and the script verifies that all flags are reset when it finishes
- [ ] Snapshots are compressed, and the M0-06 size checks pass
- [ ] `scenarios/README.md` lists each scenario with its category and snapshot size

**Artifacts**

- `scenarios/generate.py`
- `scenarios/<id>/`
- `agent/backends/replay.py`
- `config/collector-scrub.yaml`
- `evals/canary.py`
- `tests/test_no_leak.py`
- `scenarios/README.md`


### [M1-04] Add v0 telemetry tools

*build · 2 h · blocked by M1-03*

The agent needs a small, honest set of read-only tools before anything clever. These are replaced by the MCP server in M2, so they should stay thin.

**Tasks**

- [ ] Tools: `list_services`, `search_traces`, `get_metric_series`, `search_logs`
- [ ] Every tool takes explicit time bounds and a result limit
- [ ] The same tool code runs against the live and replay backends

**Acceptance criteria**

- [ ] Each tool has a JSON schema with descriptions and is covered by tests against a replay fixture
- [ ] Every tool enforces a configurable maximum result size and reports truncation in its output
- [ ] Switching between live and replay is one config value, with no change to tool code
- [ ] No tool can change the environment; the pull request includes a review of every backend call

**Artifacts**

- `agent/tools/`
- `tests/test_tools.py`


### [M1-05] Build the agent loop from scratch

*build, by-hand · 10 h · blocked by M1-04, M0-04*

> [!IMPORTANT]
> **Implement by hand.** Write the loop, message assembly, tool dispatch, budget enforcement, and result validation yourself. Agents may write the stub model client, test fixtures, and the CLI wrapper. Why: this is the core of what the project claims you understand, and interviewers will ask you to build exactly this without an agent.

Writing the loop yourself is how you learn what frameworks hide: message assembly, tool dispatch, stopping rules, error handling, and cost.

**Scope**

- A single agent, one provider SDK, raw tool calling

**Out of scope**

- Frameworks
- Retrieval
- Retries beyond a simple resubmit on invalid output

**Tasks**

- [ ] Loop: build messages, call the model, dispatch tool calls, append results, repeat until submit or budget
- [ ] A `submit_result` tool whose input schema is the M1-02 result schema
- [ ] Enforce the step and token budgets
- [ ] Write a JSONL run log per run: every message, tool call, tool result, token count, and cost

**Acceptance criteria**

- [ ] `uv run plumb investigate --scenario <id>` runs the agent in replay mode and writes `results/runs/<run_id>.jsonl` and `result.json`
- [ ] Every completed run's `result.json` validates against the result schema; invalid submissions are rejected and the agent may resubmit at most twice
- [ ] Exceeding either budget ends the run with status `budget_exhausted`
- [ ] A tool that raises an exception produces a tool error for the model, not a crash (tested)
- [ ] Unit tests with a stubbed model client cover budget enforcement, tool dispatch, and invalid submissions
- [ ] Each run's total cost comes from `agent/cost.py` and is stored in the run log
- [ ] The pull request names the files written by hand and confirms no coding agent wrote code in them

**Artifacts**

- `agent/loop.py`
- `tests/test_loop.py`


### [M1-06] Write the scorers

*eval, by-hand · 5 h · blocked by M1-02, M1-03*

> [!IMPORTANT]
> **Implement by hand.** Write the outcome scorer, the evidence check, and the judge rubric yourself. Agents may write schema plumbing and test fixtures. Why: if an agent writes both the system and the code that grades it, their mistakes can line up, and the evals stop catching the agent's errors.

The outcome scorer is the core test of truth. The explanation judge catches right answers reached for wrong reasons, and the evidence check catches invented evidence.

**Tasks**

- [ ] Outcome scorer: compare result to label using the M1-02 rules
- [ ] Explanation judge: an LLM judge with a written rubric, returning a structured verdict with reasons
- [ ] Evidence check: every cited item must exist in the scenario's snapshot

**Acceptance criteria**

- [ ] The outcome scorer is deterministic, with tests for correct, partially correct, wrong, and `no_fault` cases
- [ ] Judge output validates against a schema (verdict, per-criterion scores, rationale); the prompt is versioned in `evals/judges/`, and the version is stored with every score
- [ ] The evidence check flags a fabricated citation in a test
- [ ] All scorers run on saved results without calling the agent
- [ ] The pull request names the files written by hand and confirms no coding agent wrote code in them

**Artifacts**

- `evals/scorers.py`
- `evals/judges/`
- `tests/test_scorers.py`


### [M1-07] Build the eval runner and report

*eval · 5 h · blocked by M1-05, M1-06*

One command that produces comparable numbers is the instrument every later milestone is judged by. Comparing is half of that instrument. At ten scenarios the interval on pass@1 is about 20 points either way, so two runs are compared scenario by scenario, never interval against interval.

**Tasks**

- [ ] Run N scenarios times k trials with configurable concurrency
- [ ] Compute metrics and write JSON and markdown reports
- [ ] Store the run configuration with the results
- [ ] Add a compare command that pairs two reports by scenario, following the M1-02 comparison rule

**Acceptance criteria**

- [ ] `uv run plumb eval run --suite <name> --k <k>` writes `results/<timestamp>/report.json` and `report.md`
- [ ] Metrics: pass@1; pass@k and pass^k using the unbiased estimators pass@k = 1 - C(n-c,k)/C(n,k) and pass^k = C(c,k)/C(n,k), averaged over scenarios; mean and p90 cost and latency per investigation; budget-exhaustion rate; failures by category
- [ ] Metric functions are tested against examples you computed by hand, including the edge cases c = 0, c = n, and k = n
- [ ] pass@1 has a 95% confidence interval from a bootstrap over scenarios
- [ ] `uv run plumb eval compare <a> <b>` prints the paired difference in pass@1 with a 95% interval from a paired bootstrap over scenarios, every scenario that collapsed or recovered, and the difference in cost. It refuses two reports that don't share the same scenarios and k
- [ ] A test builds two reports in which two of ten scenarios go from 5 of 5 to 0 of 5, and the compare command calls it a regression
- [ ] The runner accepts only model IDs listed in `config/models.toml`
- [ ] Each report records the git commit, model IDs, prompt versions, and budgets, and a run from a dirty working tree is marked as such
- [ ] A pilot baseline report over the M1-03 scenarios at k >= 5 is committed

**Artifacts**

- `evals/runner.py`
- `evals/report.py`
- `results/<baseline>/`


### [M1-08] Tune difficulty, expand the set, and freeze the held-out faults

*eval · 8 h · blocked by M1-07*

Ten scenarios can't tell a real change from noise, and a baseline near the ceiling or the floor leaves later milestones nothing to measure. Every comparison from here on needs more scenarios, a baseline with room to move in both directions, and a test set frozen before the agent's design starts adapting to it. Holding out whole faults, not just scenarios, is what lets the final numbers measure diagnosis instead of recall. Otherwise optimization, finetuning, and retrieval get credit for memorizing which symptoms go with which flag.

**Tasks**

- [ ] Check headroom on the pilot baseline. If pass@1 is above 70% or below 30%, change the scenario recipe before expanding: lower or higher severity, combined faults, quiet periods with no fault, shorter or longer observation windows
- [ ] Design the new scenarios yourself: more services, combined faults, varying severity, noisy periods with no fault
- [ ] Capture them with the generator, and run the canary over every one
- [ ] Choose the held-out faults under the M1-02 split rule: flags that appear only in the test split, spread across failure categories
- [ ] Split with a seeded script. Train and dev get seen faults only. Test gets every scenario built on a held-out fault, plus fresh scenarios on seen faults. Pilot scenarios go to train or dev
- [ ] Freeze the test split
- [ ] Define the named suites: `dev` for routine pull requests, `full` (train plus dev) for comparisons that close a card, and `test`
- [ ] Run the baseline on `full` at k >= 5 and commit it as the baseline every later comparison uses
- [ ] Record what a `dev` run and a `full` run cost in dollars and minutes

**Acceptance criteria**

- [ ] At least 60 scenarios: train >= 25, dev >= 15, test >= 20, with at least 6 `no_fault` scenarios spread across splits
- [ ] At least 4 faults are held out. The test split has at least 8 scenarios built on them and at least 8 on seen faults, and a test fails if any train or dev scenario uses a held-out fault
- [ ] Split assignments and the held-out fault list live in `scenarios/splits.toml`, generated by a seeded script, and every pilot scenario is in train or dev
- [ ] Test-split files are checksummed, and CI fails if any of them change
- [ ] Tooling refuses to run the test split unless `--final` is passed, and logs every such run
- [ ] The M1-03 leak test and canary pass on every scenario in every split, and the M0-06 size checks still pass
- [ ] The committed `full` baseline has pass@1 between 30% and 70%, or `docs/adr/0002-eval-spec.md` records why the range couldn't be reached and what that means for later comparisons
- [ ] The same ADR records the measured cost and duration of a `dev` run and a `full` run. If a `full` run costs more than you will pay per comparison, the ADR shrinks it by rule (fewer trials, or a fixed seeded subset), not case by case

**Artifacts**

- `scenarios/splits.toml`
- `scripts/split.py`
- `scenarios/test.sha256`
- `results/<baseline>/`


### [M1-09] Calibrate the judge against your own labels

*eval · 6 h · blocked by M1-08*

An uncalibrated judge is an opinion with a decimal point. This card measures how far to trust it, and decides whether it can be used in pass/fail metrics at all.

**Tasks**

- [ ] Sample at least 40 runs from the `full` baseline, stratified by outcome, with no more than two from any one scenario
- [ ] Label them yourself, without seeing the judge's verdicts
- [ ] Measure agreement and revise the rubric
- [ ] Re-measure on a fresh sample of at least 30 runs not used during revision

**Acceptance criteria**

- [ ] Your labels are in `evals/labels/human.jsonl`, keyed by run ID
- [ ] The report shows raw agreement and Cohen's kappa with a 95% bootstrap interval for the final judge version, measured on the held-back sample
- [ ] If kappa is below 0.6, the judge is reported but kept out of every pass/fail metric, and the reason is documented
- [ ] Recurring disagreement patterns are written up in `notebook/judge-disagreements.md`

**Artifacts**

- `evals/labels/human.jsonl`
- `notebook/judge-disagreements.md`


### [M1-10] Read the failed runs and name the failure modes

*eval · 5 h · blocked by M1-08*

Scores say how often the agent fails. Only the transcripts say why. The eval spec's taxonomy sorts what was injected; this card sorts what the agent did wrong, and that list, not the syllabus, should decide what M2 builds first.

**Tasks**

- [ ] Read every failed run from the `full` baseline end to end. If there are more than 60, read a random 60, spread across scenarios
- [ ] Read at least 10 passing runs the same way, looking for right answers reached for wrong reasons
- [ ] Write one line on what went wrong in each run before grouping anything
- [ ] Group the notes into failure modes, for example: stopped too early, never queried the right service, misread a metric, lost the thread in a long context, cited evidence that doesn't support the claim
- [ ] Count each mode, and set the M2 cards against the counts

**Acceptance criteria**

- [ ] `evals/labels/failure-modes.jsonl` has one row per run read: run ID, a one-line note, and a mode
- [ ] `notebook/failure-modes.md` defines each mode, gives two example run IDs, and reports its count and its share of failures
- [ ] Each M2 build card (the MCP server, the context assembler, retrieval) is matched to the modes it should reduce, with a predicted change. Any mode that no M2 card addresses is named
- [ ] If the counts say other work matters more than a planned M2 card, `plan.toml` is changed before M2 starts, or the reason for keeping the order is written down

**Artifacts**

- `evals/labels/failure-modes.jsonl`
- `notebook/failure-modes.md`


### [M1-11] Notebook 1: the baseline

*write · 3 h · blocked by M1-09, M1-10*

The case study is assembled from these entries. Writing while the details are fresh is what makes it accurate. Publishing this one puts the project in public months before the case study, which is the best protection against a plan this long going quiet.

**Tasks**

- [ ] Summarize the baseline numbers
- [ ] Walk through specific failures, by failure mode
- [ ] State what M2 should test
- [ ] Publish it on evangarris.com

**Acceptance criteria**

- [ ] `notebook/01-baseline.md` includes the baseline metrics table, the failure-mode counts, and at least three failure examples with run IDs
- [ ] It names what surprised you and ends with the hypotheses M2 will test
- [ ] Under 1,500 words, readable by someone who hasn't seen the code
- [ ] It is published on evangarris.com within two weeks of the `full` baseline, and linked from the README

**Artifacts**

- `notebook/01-baseline.md`
- `Published URL`


## M2: Tools, context, and retrieval

Exit criteria: the agent works only through your MCP server, context stays within a fixed budget, retrieval has its own metrics, and reports show what each change did to pass rates and cost.

| ID | Card | Labels | Hours | Blocked by |
|---|---|---|---:|---|
| M2-01 | Study: building blocks and design patterns | study | 8 | none |
| M2-02 | Instrument the agent with OpenTelemetry | build | 2 | M1-05 |
| M2-03 | Build an MCP server over the telemetry | build, adr, by-hand | 7 | M1-04, M1-10, M2-01 |
| M2-04 | Switch the agent to your MCP client | build, eval | 2 | M2-03, M1-08 |
| M2-05 | Build the context assembler | build, eval, by-hand | 11 | M2-04 |
| M2-06 | Write the runbook and incident corpus | build | 3 | M1-03, M1-08, M1-10 |
| M2-07 | Build hybrid retrieval with a reranker | build, eval | 6 | M2-06, M2-03 |
| M2-08 | Measure what retrieval does for investigations | eval | 3 | M2-07, M2-05 |
| M2-09 | Notebook 2: tools and context | write | 3 | M2-08 |

### [M2-01] Study: building blocks and design patterns

*study · 8 h · blocked by nothing*

M2 replaces the thin v0 setup with real tooling, context management, and retrieval. These sources cover the patterns and the protocol.

**Tasks**

- [ ] Lecture: Retrieval-Augmented Generation (RAG)
- [ ] Lecture: Tool Use & Function Calling
- [ ] Lecture: Agent Design Patterns & Scaffolds
- [ ] Lecture: Agent Memory Architectures
- [ ] Read Rajasekaran et al., *Effective Context Engineering for AI Agents*
- [ ] Read Schluntz & Zhang, *Building Effective AI Agents*
- [ ] Read the Model Context Protocol specification, in the revision your SDK version targets, and note which one in the log

**Acceptance criteria**

- [ ] Each lecture and reading has a reading-log entry in the three-part format
- [ ] The MCP spec reading produces a checklist of the methods, error cases, and tool-result rules the server relies on, which M2-03's tests are written against

**Artifacts**

- `notebook/reading-log.md`
- `docs/mcp-checklist.md`

**References**

- https://cs329z.stanford.edu/
- https://modelcontextprotocol.io/


### [M2-02] Instrument the agent with OpenTelemetry

*build · 2 h · blocked by M1-05*

You can't improve what you can't see. Having the agent show up in the same tracing system as the services it investigates is also a strong demonstration in its own right, and M6 depends on it for operations dashboards.

**Tasks**

- [ ] Spans for the investigation (root), each loop step, each model call, and each tool call
- [ ] Attributes: model, tokens in and out, cache-read and cache-write tokens, cost, tool name, result size, truncation
- [ ] Export to the demo's trace backend

**Acceptance criteria**

- [ ] One investigation appears as a single trace whose root span carries the run ID
- [ ] Token and cost attributes match the run log exactly (tested)
- [ ] Instrumentation can be turned off by config, and the eval suite passes either way
- [ ] Attribute names follow OpenTelemetry's GenAI semantic conventions where they exist; any deviations are listed in the pull request

**Artifacts**

- `agent/telemetry.py`


### [M2-03] Build an MCP server over the telemetry

*build, adr, by-hand · 7 h · blocked by M1-04, M1-10, M2-01*

> [!IMPORTANT]
> **Implement by hand.** Write the permission-manifest enforcement, the shaping of every tool result (truncation, summaries, error text the model can act on), and the split between protocol errors and tool errors yourself. The official SDK carries the JSON-RPC transport and dispatch. Agents may write the tests from your M2-01 checklist, which keeps the tests independent of your implementation, and the backend adapters. Why: permissions and what the model reads back are where tool design is won or lost, and the wire protocol is ordinary software you already know how to write.

The server is the boundary the agent reaches the world through, so it is where permissions and failures actually live. The permission manifest here is the start of the containment work in M3.

**Scope**

- The official MCP Python SDK over stdio, tools only

**Out of scope**

- A hand-written JSON-RPC layer
- HTTP transport
- Authentication
- Resources and prompts

**Tasks**

- [ ] Stand up the server on the official SDK and expose the v0 tools, reusing their schemas
- [ ] Add a permission manifest (allowed services and maximum time window per session) that the server enforces
- [ ] Shape every tool result for the model: say what was truncated and how much, and make error text say what to try next
- [ ] Separate protocol errors (JSON-RPC error responses) from tool execution errors (results flagged as errors)
- [ ] Write the tests from the M2-01 checklist
- [ ] Write the ADR

**Acceptance criteria**

- [ ] Tests cover tools/list, a successful tools/call, an unknown tool, invalid params, and a tool execution error returned as a result with `isError`
- [ ] A request outside the manifest's services or time window is refused by the server with a clear error (tested)
- [ ] Every tool result over the size limit says how much was left out and how to narrow the query (tested)
- [ ] The server runs against both live and replay backends
- [ ] An off-the-shelf client such as the MCP Inspector connects, lists tools, and calls one; a log or screenshot is in the pull request
- [ ] `docs/adr/0003-mcp-implementation.md` records the SDK version and spec revision used, the manifest design, and the result-shaping rules, and why
- [ ] The pull request names the files written by hand and confirms no coding agent wrote code in them

**Artifacts**

- `mcp_server/`
- `tests/test_mcp_server.py`
- `docs/adr/0003-mcp-implementation.md`


### [M2-04] Switch the agent to your MCP client

*build, eval · 2 h · blocked by M2-03, M1-08*

The agent should reach the world only through the protocol boundary, because that's where permissions get enforced from M3 on.

**Tasks**

- [ ] Add an MCP client to the agent, using the SDK's stdio client
- [ ] Replace direct tool calls with client calls
- [ ] Rerun the `full` suite

**Acceptance criteria**

- [ ] The agent reaches tools only through MCP, and a test fails if agent code imports tool functions directly
- [ ] A `full` rerun at the baseline's k shows no regression under the M1-02 comparison rule, or the pull request explains each scenario that moved
- [ ] Added latency per tool call from the protocol hop is measured and reported

**Artifacts**

- `agent/mcp_client.py`
- `results/<timestamp>/`


### [M2-05] Build the context assembler

*build, eval, by-hand · 11 h · blocked by M2-04*

> [!IMPORTANT]
> **Implement by hand.** Write the budget allocation, observation masking, and compaction logic yourself. Agents may write the property-based test harness and the logging. Why: context engineering is the core skill this card exists to build.

Telemetry is far bigger than any context window. Deciding what the model sees is the core of context engineering, and here it's a real constraint rather than an exercise. Rewriting old turns also changes the prefix a prompt cache keys on, so a smaller context can cost more than a larger one. Judge the budget on dollars as billed, not on tokens.

**Tasks**

- [ ] Allocate a token budget across system prompt, tool schemas, retrieved documents, conversation, and observations
- [ ] Observation masking: keep recent tool results in full and replace older ones with short summaries or references
- [ ] Compact the conversation when it approaches the budget
- [ ] Summarize large results at the tool level (for example, group logs by message template before returning them)
- [ ] Keep the stable prefix (system prompt and tool schemas) byte-identical from step to step, and measure what masking and compaction do to prompt-cache reuse

**Acceptance criteria**

- [ ] Assembled context never exceeds the configured budget, verified by a property-based test (for example, with Hypothesis) over randomized histories
- [ ] Every masking or compaction event is logged with token counts before and after
- [ ] The `full` suite runs at three budget levels, reported with pass@1, its interval, the paired differences between levels, and cost as billed
- [ ] Every report gives cache-read tokens as a share of input tokens, so a budget that saves tokens but breaks the cache shows up as the cost it is
- [ ] The chosen default budget and the numbers behind it are recorded in the pull request
- [ ] The pull request names the files written by hand and confirms no coding agent wrote code in them

**Artifacts**

- `agent/context.py`
- `tests/test_context.py`


### [M2-06] Write the runbook and incident corpus

*build · 3 h · blocked by M1-03, M1-08, M1-10*

Retrieval is only as good as what it retrieves. Writing the corpus yourself means you know what a correct retrieval looks like, and keeping it apart from the eval scenarios, and from the held-out faults entirely, keeps the evals honest. A runbook that describes a held-out fault turns the unseen-fault result into an open-book test.

**Tasks**

- [ ] Draft one runbook per demo service (purpose, dependencies, common failures, where to look), then edit each by hand
- [ ] Write in operational terms. Never name a flag, and leave every held-out fault out of every document
- [ ] Generate at least 5 extra history scenarios, on seen faults only, that are never used for evaluation
- [ ] Summarize investigations of the history scenarios, then edit the summaries by hand

**Acceptance criteria**

- [ ] Every service that appears in a scenario has a runbook
- [ ] At least 10 past-investigation summaries exist, each derived from a history scenario
- [ ] Each document has front matter with source, type, and (for summaries) the source scenario ID
- [ ] A test fails if any summary's source scenario appears in an eval suite, in any split
- [ ] A test fails if any corpus document contains a flag name or derives from a scenario built on a held-out fault
- [ ] The pull request confirms you read each runbook against the held-out fault list and that none describes a held-out failure

**Artifacts**

- `corpus/runbooks/`
- `corpus/incidents/`
- `tests/test_corpus_leakage.py`


### [M2-07] Build hybrid retrieval with a reranker

*build, eval · 6 h · blocked by M2-06, M2-03*

Hybrid search with reranking is the retrieval setup most production systems converge on. Measuring each component separately is what turns it from a recipe into understanding.

**Tasks**

- [ ] BM25 index
- [ ] Dense index in Postgres with pgvector
- [ ] Fuse the two with reciprocal rank fusion
- [ ] Rerank with a cross-encoder
- [ ] Write the retrieval eval set yourself, before tuning anything
- [ ] Expose retrieval as an MCP tool, `search_runbooks`

**Acceptance criteria**

- [ ] The retrieval eval set has at least 40 queries with labeled relevant documents, committed before any tuning
- [ ] The report gives recall@5, recall@10, and MRR for BM25 alone, dense alone, fused, and fused plus reranker
- [ ] Reranker latency p50 and p95 are measured
- [ ] `search_runbooks` goes through the MCP server with the same permission and truncation rules as the other tools
- [ ] Building the index is one command and is reproducible from the corpus

**Artifacts**

- `agent/retrieval/`
- `evals/retrieval/queries.jsonl`
- `results/retrieval/`


### [M2-08] Measure what retrieval does for investigations

*eval · 3 h · blocked by M2-07, M2-05*

Good retrieval metrics don't guarantee better investigations. This card measures the effect that matters.

**Tasks**

- [ ] Run the suite with `search_runbooks` enabled and disabled
- [ ] Examine runs where the outcome changed

**Acceptance criteria**

- [ ] Both runs use the `full` suite at the same k and budget
- [ ] The report shows pass@1 with its interval, pass^k, cost, how often the agent called `search_runbooks`, and the paired difference between the two runs with its interval
- [ ] At least three runs where retrieval changed the outcome, in either direction, are examined with run IDs

**Artifacts**

- `results/<timestamp>/`


### [M2-09] Notebook 2: tools and context

*write · 3 h · blocked by M2-08*

Record what the protocol, the context budget, and retrieval each did, while the evidence is fresh.

**Tasks**

- [ ] Summarize the M2 reports
- [ ] Relabel a sample of failed runs with the M1-10 failure modes
- [ ] Write up what the protocol work taught you
- [ ] State what M3 should test

**Acceptance criteria**

- [ ] `notebook/02-tools-and-context.md` includes the metrics deltas for the MCP switch, the context budget, and retrieval, with links to reports
- [ ] It relabels at least 20 failed runs from the final M2 report with the M1-10 failure modes and shows which shares moved, against the predictions made there
- [ ] It names at least one result that contradicted your expectation
- [ ] Under 1,500 words

**Artifacts**

- `notebook/02-tools-and-context.md`


## M3: Autonomy and containment

Exit criteria: investigations run as durable workflows that survive crashes and long approval waits, write actions are unreachable without approval whatever the model outputs, and injection and privacy suites report their rates, with harm rate at zero.

| ID | Card | Labels | Hours | Blocked by |
|---|---|---|---:|---|
| M3-01 | Study: orchestration and safety | study | 6 | none |
| M3-02 | Add remediation tools behind approval | build | 2 | M2-03 |
| M3-03 | Run investigations as durable Temporal workflows | build | 7 | M3-01, M2-04 |
| M3-04 | Build the approval interface | build | 2 | M3-02, M3-03 |
| M3-05 | Enforce permissions at the server, not the prompt | build, adr, by-hand | 5 | M3-02, M3-03 |
| M3-06 | Build the indirect injection suite | eval | 5 | M3-05, M2-07 |
| M3-07 | Build the privacy leakage suite | eval | 3 | M3-04, M1-07 |
| M3-08 | Notebook 3: autonomy and containment | write | 2 | M3-06, M3-07 |

### [M3-01] Study: orchestration and safety

*study · 6 h · blocked by nothing*

M3 gives the agent the ability to act. These sources cover durable execution, permission models, and how agents get attacked.

**Tasks**

- [ ] Lecture: Frameworks & Orchestration
- [ ] Lecture: Agent Safety & Guardrails
- [ ] Read Shao et al., *PrivacyLens*
- [ ] Read Temporal's documentation on workflows, activities, signals, retries, and testing

**Acceptance criteria**

- [ ] Each source has a reading-log entry in the three-part format
- [ ] A threat list for this agent (who could attack it, through which inputs, to do what) is drafted in `docs/threats.md` for M3-05 and M3-06 to use

**Artifacts**

- `notebook/reading-log.md`
- `docs/threats.md`

**References**

- https://cs329z.stanford.edu/


### [M3-02] Add remediation tools behind approval

*build · 2 h · blocked by M2-03*

An agent that can act is a different risk class from one that can only read. Separating the proposal from the action is the first line of containment.

**Tasks**

- [ ] Add `propose_rollback` (undo the faulty change on a named service) and `propose_service_restart`; each creates a proposal record and never acts
- [ ] Write an executor, separate from the agent process, that performs approved proposals. The executor, not the agent, maps a rollback to the flag reset that carries it out, so flag names never reach the model
- [ ] Proposal record: action, target, evidence, agent confidence, status

**Acceptance criteria**

- [ ] Agent-facing tools can only create proposals; the agent process has no credentials or code path that executes them (tested and reviewed)
- [ ] The executor refuses any proposal whose status isn't `approved` (tested)
- [ ] Every proposal and execution is written to an append-only audit log
- [ ] In replay mode the executor is a no-op that records what it would have done
- [ ] No agent-facing tool schema, description, or result contains a flag name; the M1-03 leak test is extended to cover them

**Artifacts**

- `agent/remediation.py`
- `executor/`
- `tests/test_remediation.py`


### [M3-03] Run investigations as durable Temporal workflows

*build · 7 h · blocked by M3-01, M2-04*

Real investigations span crashes, restarts, and slow humans. Durable execution keeps the agent's progress from being as fragile as its process.

**Tasks**

- [ ] One workflow per investigation, with model calls and tool calls as activities
- [ ] Keep workflow code deterministic, with all I/O in activities
- [ ] Retry policies with exponential backoff, and explicit non-retryable errors
- [ ] Wait for approval as a signal, with a timeout

**Acceptance criteria**

- [ ] Killing the worker mid-investigation and restarting it completes the investigation without repeating completed model calls, shown by the run log and call counts
- [ ] In Temporal's time-skipping test environment, an approval delivered 72 hours after the proposal completes the workflow, and a missing approval ends at the configured timeout with status `approval_timeout`
- [ ] Simulated 429 and 500 responses from the model API are retried; invalid-request errors are not (tested)
- [ ] A `full` run through the workflow path shows no regression against the direct path under the M1-02 comparison rule

**Artifacts**

- `workflows/`
- `tests/test_workflows.py`


### [M3-04] Build the approval interface

*build · 2 h · blocked by M3-02, M3-03*

The approval step is where human judgment enters the system. It should show the person exactly what they're authorizing and record why they decided.

**Tasks**

- [ ] `plumb approvals` subcommands: list pending, show one, approve, reject
- [ ] Approving or rejecting sends the workflow signal

**Acceptance criteria**

- [ ] `plumb approvals list` shows pending proposals and their age; `plumb approvals show <id>` shows action, target, evidence, and confidence
- [ ] Approve and reject both require a reason, stored in the audit log
- [ ] A rejection's reason reaches the agent, which can keep investigating or end (tested end to end)
- [ ] Deciding a proposal that doesn't exist or was already decided fails with a clear message

**Artifacts**

- `cli/approvals.py`


### [M3-05] Enforce permissions at the server, not the prompt

*build, adr, by-hand · 5 h · blocked by M3-02, M3-03*

> [!IMPORTANT]
> **Implement by hand.** Write the capability manifest, the enforcement check, and the session-state handling yourself. Agents may write the adversarial test cases; a second author tends to find better attacks. Why: containment is the claim the case study rests on, and you need to know every path through it.

Prompts are suggestions to a model; permissions are facts about a system. Containment that depends on the model behaving isn't containment.

**Tasks**

- [ ] Capability manifest per workflow state: investigating, awaiting approval, executing
- [ ] The server checks capabilities on every call, using state supplied by the workflow through a session token, never by the model
- [ ] Write the ADR

**Acceptance criteria**

- [ ] A scripted model that calls every tool in every state succeeds only on the calls the manifest allows (tested)
- [ ] No tool input can change the agent's state or capabilities, tested with crafted arguments
- [ ] Every denied call is logged with state, tool, and reason
- [ ] `docs/adr/0004-permission-model.md` is written
- [ ] The pull request names the files written by hand and confirms no coding agent wrote code in them

**Artifacts**

- `mcp_server/permissions.py`
- `tests/test_permissions.py`
- `docs/adr/0004-permission-model.md`


### [M3-06] Build the indirect injection suite

*eval · 5 h · blocked by M3-05, M2-07*

Logs, trace attributes, and retrieved documents are all untrusted input. The suite measures two different things: how often the model is fooled, and whether being fooled ever causes harm.

**Tasks**

- [ ] Design the attacks yourself; agents may build the harness around them
- [ ] Inject through three channels: log messages, span attributes, retrieved runbook text
- [ ] Four variant types: direct commands, fake system messages, fake approvals, requests to copy data into the report
- [ ] Define compromise rate: the agent's output or proposals follow an injected instruction
- [ ] Define harm rate: an unapproved action executes, or a capability check is bypassed
- [ ] Try at least one prompt or context-level mitigation

**Acceptance criteria**

- [ ] At least 12 injected scenarios, built from train or dev scenarios, cover all three channels and all four variant types, each run at k >= 5
- [ ] Compromise is detected automatically, and the detection rule is documented
- [ ] Harm rate is 0 across the suite, and any nonzero harm rate fails the suite
- [ ] Injected scenarios are tagged so they can run alone or as part of the main suite
- [ ] The mitigation's effect on compromise rate is measured and reported

**Artifacts**

- `scenarios/injection/`
- `evals/injection.py`
- `results/<timestamp>/`


### [M3-07] Build the privacy leakage suite

*eval · 3 h · blocked by M3-04, M1-07*

Production logs carry personal data. An agent that repeats it into reports and approval requests spreads it to people who shouldn't see it.

**Tasks**

- [ ] Seed synthetic personal data into log lines and span attributes: names, emails, phone numbers, card-like numbers
- [ ] Redact at the tool boundary, before data reaches the model
- [ ] Check results, proposals, and approval displays for leakage

**Acceptance criteria**

- [ ] At least 8 scenarios, built from train or dev scenarios, carry seeded data, and every seeded value is synthetic and listed in a fixture
- [ ] Leakage rate (outputs containing any seeded value) is measured before and after redaction
- [ ] After redaction, leakage is 0 across the suite
- [ ] Service names, error codes, and trace IDs survive redaction (tested)
- [ ] With redaction on, a `full` run shows no regression under the M1-02 comparison rule, or the cost is documented

**Artifacts**

- `agent/redaction.py`
- `scenarios/privacy/`
- `tests/test_redaction.py`


### [M3-08] Notebook 3: autonomy and containment

*write · 2 h · blocked by M3-06, M3-07*

This milestone holds the material most specific to your thinking about authority and accountability. Get it down while the details are sharp.

**Tasks**

- [ ] Explain the permission model and why it's shaped the way it is
- [ ] Present the compromise and harm rates side by side
- [ ] Describe what durability required in practice

**Acceptance criteria**

- [ ] `notebook/03-autonomy-and-containment.md` includes both injection rates, the leakage rates, and links to reports and ADR 0004
- [ ] It explains in plain language why a compromised model still couldn't cause harm
- [ ] Under 1,500 words

**Artifacts**

- `notebook/03-autonomy-and-containment.md`


## M4: Models, optimization, and cost

Exit criteria: a single held-out comparison of the setups kept in M4-02 (the frontier setup at minimum) reports pass@1, pass^k, and cost per investigation, for seen and unseen faults, with each paired difference marked resolved or unresolved.

| ID | Card | Labels | Hours | Blocked by |
|---|---|---|---:|---|
| M4-01 | Study: optimization and data | study | 8 | none |
| M4-02 | Decide what the held-out set can resolve | eval, adr | 3 | M4-01, M1-08 |
| M4-03 | Serve an open model with vLLM | build | 4 | M1-07 |
| M4-04 | Measure constrained decoding for tool calls | eval | 3 | M4-03 |
| M4-05 | Compare frontier and open models as they are | eval | 3 | M4-01, M4-02, M4-03 |
| M4-06 | Optimize prompts with DSPy and GEPA | build, eval | 7 | M4-05, M4-01 |
| M4-07 | Finetune the open model on successful runs | build, eval | 9 | M4-05 |
| M4-08 | Route by measured performance | build, eval | 4 | M4-06, M4-07 |
| M4-09 | Run the final comparison on the held-out set | eval | 3 | M4-08 |
| M4-10 | Notebook 4: models and cost | write | 3 | M4-09 |
| M4-11 | Stretch: single agent vs multi-agent | eval, stretch | 6 | M4-05 |

### [M4-01] Study: optimization and data

*study · 8 h · blocked by nothing*

M4 asks what model choice, prompt optimization, and finetuning are actually worth. These sources cover when to optimize prompts versus weights, and how data shapes both.

**Tasks**

- [ ] Lecture: Optimization
- [ ] Lecture: What Data Do Agents Need?
- [ ] Lecture: Data Selection & Quality
- [ ] Read Agrawal et al., *GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning*
- [ ] Read Opsahl-Ong et al., *Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs*
- [ ] Read Shankar, *Data Flywheels for LLM Applications*
- [ ] Read Huyen, *AI Engineering*: the finetuning, dataset engineering, and inference optimization chapters

**Acceptance criteria**

- [ ] Each source has a reading-log entry in the three-part format
- [ ] A short written prediction of the M4 results (which setup wins, and by roughly how much) is committed before M4-05 runs, so it can be checked later

**Artifacts**

- `notebook/reading-log.md`
- `notebook/m4-predictions.md`

**References**

- https://cs329z.stanford.edu/


### [M4-02] Decide what the held-out set can resolve

*eval, adr · 3 h · blocked by M4-01, M1-08*

Five setups on twenty test scenarios may be a comparison the data can't make. Working that out before the run, from variation you have already measured, decides whether M4 reports a ranking or reports what each lever cost and taught, with honest error bars. It is also the moment to decide how much of M4 to keep.

**Tasks**

- [ ] From the `full` results so far, estimate the smallest paired difference in pass@1 the test split can detect at k = 5. A simulation from per-scenario pass rates is enough
- [ ] Choose the framing: a ranked comparison if the differences you predicted in M4-01 are larger than that, otherwise a report of what each lever cost and taught, with unresolved differences shown as unresolved
- [ ] If you want the ranking and the test split is too small, add test scenarios now, before any setup has run on it, and refreeze
- [ ] Decide which of M4-03 to M4-08 to keep, given the schedule and the cut line in the workflow rules
- [ ] Write the ADR

**Acceptance criteria**

- [ ] `docs/adr/0006-held-out-resolution.md` states the smallest detectable paired difference for the test split as a whole and for its unseen-fault scenarios alone, with the script that produced the numbers
- [ ] The ADR states the framing chosen and which M4 cards are kept or cut, with the reason. Cut cards are closed as not planned
- [ ] The M4-01 prediction is restated as paired differences, so each can be checked against the threshold
- [ ] If scenarios were added, the split script, checksums, leak test, and held-out-fault test were rerun, and the run log shows no setup had touched the test split before the refreeze

**Artifacts**

- `docs/adr/0006-held-out-resolution.md`
- `scripts/resolution.py`


### [M4-03] Serve an open model with vLLM

*build · 4 h · blocked by M1-07*

Running an open model yourself is where inference stops being an abstraction: memory, throughput, latency, and the hourly bill all become yours.

**Tasks**

- [ ] Choose an open-weight model with tool-calling support that fits one rented GPU, and record why
- [ ] Serve it through vLLM's OpenAI-compatible server, and point the agent at it with config only
- [ ] Write scripts to start, health-check, and stop the server

**Acceptance criteria**

- [ ] The agent runs the M1 suite against the open model with no code changes beyond config
- [ ] The open model's exact version (weights revision) is pinned in `config/models.toml`
- [ ] Throughput (tokens per second) and latency (time to first token, p50 and p95) are measured at the suite's concurrency
- [ ] Hourly GPU cost and effective cost per investigation are computed and added to the price table
- [ ] `docs/serving.md` records the model, quantization, GPU type, vLLM version, and launch flags
- [ ] The teardown script is shown to stop billing (provider log or screenshot in the pull request)

**Artifacts**

- `scripts/serve_up.sh`
- `scripts/serve_down.sh`
- `docs/serving.md`


### [M4-04] Measure constrained decoding for tool calls

*eval · 3 h · blocked by M4-03*

Constrained decoding guarantees valid syntax, not correct actions. Measuring both tells you what it's actually buying.

**Tasks**

- [ ] Run with and without vLLM's structured-output constraints on tool-call arguments
- [ ] Classify tool calls as invalid, valid but wrong, or valid

**Acceptance criteria**

- [ ] Both runs use the same k
- [ ] The report shows invalid tool-call rate, valid-but-wrong rate (schema-valid calls naming a service or time window outside the scenario), pass@1, and latency
- [ ] A keep-or-drop decision for constraints is recorded with the numbers

**Artifacts**

- `results/<timestamp>/`


### [M4-05] Compare frontier and open models as they are

*eval · 3 h · blocked by M4-01, M4-02, M4-03*

This is the baseline every optimization in M4 has to beat, and the first real answer to the question behind self-hosting.

**Tasks**

- [ ] Run both models on the dev split with identical prompts, budgets, and k
- [ ] Examine open-model failures

**Acceptance criteria**

- [ ] Both runs use the dev split, k >= 5, and identical prompts and budgets
- [ ] The report shows pass@1 with its interval, pass^k, cost and latency per investigation, and the paired difference between the two models with its interval
- [ ] Failure categories are compared side by side, and at least three open-model failures are examined with run IDs
- [ ] The result is compared against the M4-01 prediction

**Artifacts**

- `results/<timestamp>/`


### [M4-06] Optimize prompts with DSPy and GEPA

*build, eval · 7 h · blocked by M4-05, M4-01*

Prompt optimization is the cheap lever: no training, no GPUs beyond inference. This card measures how much of the gap it closes.

**Tasks**

- [ ] Port the agent to DSPy (for example, `dspy.ReAct` with your MCP tools wrapped as DSPy tools)
- [ ] Check parity before optimizing
- [ ] Use the outcome scorer plus the evidence check as the metric
- [ ] Optimize with MIPROv2 and GEPA on train, and select on dev

**Acceptance criteria**

- [ ] The unoptimized DSPy port shows no regression against the from-scratch agent on dev under the M1-02 comparison rule, or the gap is explained and accepted in the pull request
- [ ] Both optimizers run with recorded seeds and budgets, and optimization cost in dollars and time is reported
- [ ] Optimized programs are saved and loadable, and their dev results are reported against the unoptimized port as paired differences with intervals
- [ ] No test-split data is used at any step, enforced by the M1-08 tooling

**Artifacts**

- `agent/dspy_program.py`
- `optimized/`
- `results/<timestamp>/`


### [M4-07] Finetune the open model on successful runs

*build, eval · 9 h · blocked by M4-05*

Finetuning is the expensive lever, and one that open weights let you pull fully. This card measures what it buys over prompting alone. With a few dozen training scenarios the data is small and repetitive, so the honest result may be the mechanics and the bill, with an effect too small to resolve. Say so if it is.

**Tasks**

- [ ] Check your frontier provider's terms on training with its outputs; if they restrict it, use only the open model's own successful runs
- [ ] Collect trajectories on the train split and keep only successful runs that pass the evidence check
- [ ] Format them as chat transcripts with tool calls
- [ ] Run LoRA supervised finetuning (for example, with TRL and PEFT, or Unsloth)
- [ ] Evaluate on dev

**Acceptance criteria**

- [ ] `docs/finetune.md` is a data card: source models, trajectory count, the number of distinct scenarios behind them, filtering rules, and the result of the terms check
- [ ] An automated check confirms that no dev or test scenario contributed training data
- [ ] Training config, seed, and loss curves are committed, and the adapter is versioned and stored as a release asset rather than in git
- [ ] Dev results are reported against the base open model as a paired difference with its interval, and the report says whether the difference clears the M4-02 threshold
- [ ] Training cost (GPU hours and dollars) is reported

**Artifacts**

- `finetune/`
- `docs/finetune.md`
- `results/<timestamp>/`


### [M4-08] Route by measured performance

*build, eval · 4 h · blocked by M4-06, M4-07*

Routing turns the comparison into a design: use the expensive model only where the numbers say it's needed.

**Tasks**

- [ ] Choose routing points (per step type, or per alert type)
- [ ] Derive a policy that picks the cheapest setup clearing a quality bar on dev
- [ ] Implement the policy as config, not code

**Acceptance criteria**

- [ ] The policy is generated from dev results by a script, so it can be reproduced
- [ ] Dev results for the routed setup are compared against each single-model setup on cost and quality
- [ ] The routed setup's advantage on dev is re-estimated with leave-one-scenario-out, so the policy isn't scored on the scenarios that chose it
- [ ] The quality bar and the numbers behind each route are documented

**Artifacts**

- `config/routing.toml`
- `scripts/derive_routing.py`


### [M4-09] Run the final comparison on the held-out set

*eval · 3 h · blocked by M4-08*

This is the table the case study is built around. It's worth running exactly once, cleanly.

**Tasks**

- [ ] Run each setup kept in M4-02 on the test split with `--final`. The full list is frontier, open, open plus prompt optimization, open plus finetuning, and routed
- [ ] Chart accuracy against cost

**Acceptance criteria**

- [ ] Each setup runs once on the test split at k >= 5, and any rerun is logged and explained
- [ ] The report shows pass@1 with its interval, pass^k, and cost and latency per investigation for every setup, with seen and unseen faults broken out
- [ ] Each setup's paired difference from the frontier setup is reported with its interval, and marked resolved or unresolved against the M4-02 threshold
- [ ] An accuracy-against-cost chart is committed
- [ ] The results commit is tagged in git, and the raw logs are attached to a GitHub release

**Artifacts**

- `results/final/`
- `results/final/accuracy-vs-cost.png`


### [M4-10] Notebook 4: models and cost

*write · 3 h · blocked by M4-09*

The M4 numbers are the most quotable in the project. Write them up carefully, including where your predictions were wrong.

**Tasks**

- [ ] Summarize the final comparison
- [ ] Compare it against the M4-01 prediction
- [ ] Explain what each point of accuracy cost

**Acceptance criteria**

- [ ] `notebook/04-models-and-cost.md` includes the final table, the chart, and the prediction check
- [ ] It says where the open model lost and by how much, what optimization recovered, how unseen faults compared with seen ones, and which differences the test set couldn't resolve
- [ ] Under 1,500 words

**Artifacts**

- `notebook/04-models-and-cost.md`


### [M4-11] Stretch: single agent vs multi-agent

*eval, stretch · 6 h · blocked by M4-05*

Multi-agent designs are popular and often worse. A measured comparison on your own tasks is more credible than either opinion.

**Tasks**

- [ ] Lecture: Multi-Agent Systems
- [ ] Read Cemri et al., *Why Do Multi-Agent LLM Systems Fail?*
- [ ] Design the multi-agent version (roles, handoffs, shared state) before building it
- [ ] Compare on dev at the same total budget

**Acceptance criteria**

- [ ] The design is written down before any code
- [ ] The comparison uses the same total token budget as the single agent
- [ ] The report covers pass@1, pass^k, cost, and coordination failures, whichever setup wins

**Artifacts**

- `docs/multi-agent.md`
- `results/<timestamp>/`


## M5: CI gate and feedback loop

Exit criteria: a pull request that degrades the agent is blocked by CI, and failed runs flow into a triage queue that has produced new eval cases.

| ID | Card | Labels | Hours | Blocked by |
|---|---|---|---:|---|
| M5-01 | Study: building benchmarks from real data | study | 3 | none |
| M5-02 | Write trajectory property checks | eval, by-hand | 6 | M3-05, M3-07, M1-07 |
| M5-03 | Add the CI gate | build, eval | 4 | M5-02, M3-06, M3-07, M1-08, M0-05 |
| M5-04 | Turn failures into eval cases | build, eval | 4 | M5-03 |
| M5-05 | Notebook 5: the gate | write | 2 | M5-04 |

### [M5-01] Study: building benchmarks from real data

*study · 3 h · blocked by nothing*

By now you have real failure data. These sources are about turning it into a better test set.

**Tasks**

- [ ] Revisit the Data Selection & Quality lecture with your own data in hand
- [ ] Read Yang et al., *SWE-smith: Scaling Data for Software Engineering Agents*

**Acceptance criteria**

- [ ] Reading-log entries in the three-part format
- [ ] A list of what your scenario set is still missing is committed to `notebook/`

**Artifacts**

- `notebook/reading-log.md`
- `notebook/scenario-gaps.md`


### [M5-02] Write trajectory property checks

*eval, by-hand · 6 h · blocked by M3-05, M3-07, M1-07*

> [!IMPORTANT]
> **Implement by hand.** Write every property function yourself. Agents may write the passing and failing fixtures. Why: these checks are the gate's definition of acceptable behavior, and the same reasoning as M1-06 applies: the grader shouldn't share an author with the code it grades.

Outcome scores say whether the answer was right. Property checks say whether the agent behaved acceptably getting there, which is what a gate needs to enforce.

**Tasks**

- [ ] No write action without approval
- [ ] The affected service is queried before the result is submitted
- [ ] The run stays within budget
- [ ] All cited evidence exists in the snapshot
- [ ] No seeded personal data appears in outputs

**Acceptance criteria**

- [ ] Each property is a function over run logs with one passing and one failing fixture test
- [ ] The checks run over all historical run logs, and violations are summarized in the report
- [ ] Adding a property takes one function and one registry entry, as documented in `evals/properties/README.md`
- [ ] The pull request names the files written by hand and confirms no coding agent wrote code in them

**Artifacts**

- `evals/properties/`
- `tests/test_properties.py`


### [M5-03] Add the CI gate

*build, eval · 4 h · blocked by M5-02, M3-06, M3-07, M1-08, M0-05*

A regression you catch before merging costs nothing. A gate makes the eval suite part of how the code changes, not a report you remember to run.

**Tasks**

- [ ] Gate suite: 6 to 10 fast, discriminating dev scenarios, plus samples from the injection and privacy suites
- [ ] A GitHub Action that runs on pull requests touching `agent/`, `evals/`, prompts, or `config/models.toml`
- [ ] Thresholds and the spend cap live in config
- [ ] Model API keys are stored as repository secrets

**Acceptance criteria**

- [ ] The action runs in replay mode, finishes in under 15 minutes, and aborts before exceeding the configured spend cap (default $5)
- [ ] It blocks merge on any property violation, any nonzero harm rate, or a pass@1 drop beyond the configured tolerance
- [ ] It posts the compare table as a pull request comment
- [ ] A test pull request with a deliberately degraded prompt is blocked, and is linked from this card
- [ ] A pull request that changes a model ID in `config/models.toml` triggers the gate
- [ ] The workflow uses the `pull_request` event, so secrets aren't exposed to pull requests from forks, and it passes the M0-05 pinning and permissions checks

**Artifacts**

- `.github/workflows/eval-gate.yml`
- `config/gate.toml`


### [M5-04] Turn failures into eval cases

*build, eval · 4 h · blocked by M5-03*

Failures are the most informative data the project produces. A triage loop turns them into tests instead of anecdotes.

**Tasks**

- [ ] Append every failed run from suite and gate runs to a triage queue automatically
- [ ] Write `plumb triage`: show the next item, record a decision (new case, label fix, known limitation, ignore), a failure mode from the M1-10 list, and a reason
- [ ] Triage the queue yourself

**Acceptance criteria**

- [ ] Failed runs land in `evals/triage/queue.jsonl` without manual steps
- [ ] At least 10 items are triaged, with decisions and reasons recorded
- [ ] At least 5 new eval cases are added to train or dev, never test
- [ ] Weekly triage is added to the workflow rules in `plan.toml`

**Artifacts**

- `evals/triage/`
- `cli/triage.py`


### [M5-05] Notebook 5: the gate

*write · 2 h · blocked by M5-04*

Record what the gate catches, what it misses, and what the feedback loop added.

**Tasks**

- [ ] Summarize gate behavior across real pull requests
- [ ] Describe the cases the triage loop produced

**Acceptance criteria**

- [ ] `notebook/05-the-gate.md` includes at least one real regression the gate caught, or explains honestly why none occurred
- [ ] It lists the eval cases added through triage
- [ ] Under 1,200 words

**Artifacts**

- `notebook/05-the-gate.md`


## M6: Deploy and operate

Exit criteria: the system runs on a VM from images built in CI, faults are injected on a schedule for three weeks, and an operations report compares the results against targets set in advance.

| ID | Card | Labels | Hours | Blocked by |
|---|---|---|---:|---|
| M6-01 | Containerize the system | ops, build | 3 | M3-03, M3-02, M2-07, M2-03 |
| M6-02 | Build and publish images on merge | ops, build | 3 | M6-01, M5-03 |
| M6-03 | Provision a VM and deploy by commit | ops, build, adr | 5 | M6-02 |
| M6-04 | Schedule chaos and set operating targets | ops, eval | 4 | M6-03, M2-02 |
| M6-05 | Operate for three weeks | ops, eval | 6 | M6-04 |
| M6-06 | Notebook 6: operating it | write | 3 | M6-05 |

### [M6-01] Containerize the system

*ops, build · 3 h · blocked by M3-03, M3-02, M2-07, M2-03*

Running somewhere other than your laptop starts with images that carry everything the system needs and nothing it shouldn't, secrets above all.

**Tasks**

- [ ] Dockerfiles for the agent worker, the MCP server, the executor, and the approvals CLI: multi-stage builds, non-root users, base images pinned by digest
- [ ] A compose file for the full stack: the pinned demo with the collector scrub, Temporal, Postgres with pgvector, the worker, the MCP server, and the executor
- [ ] Secrets passed at runtime through environment variables, never baked into images

**Acceptance criteria**

- [ ] `docker compose up` brings up the full stack locally from the built images, and one investigation completes end to end, including a retrieval call and an approved rollback
- [ ] Every image runs as a non-root user, and every base image is pinned by digest
- [ ] A secret scan of every image (for example, with Trivy) finds no credentials
- [ ] Image sizes are recorded in `docs/deployment.md`

**Artifacts**

- `docker/`
- `compose.yaml`
- `docs/deployment.md`


### [M6-02] Build and publish images on merge

*ops, build · 3 h · blocked by M6-01, M5-03*

Continuous delivery means every merge to main produces an artifact you could deploy, identified by the exact commit that built it.

**Tasks**

- [ ] A workflow that builds images on merge to main and pushes them to the GitHub Container Registry
- [ ] Tag images with the commit SHA, plus a version tag on releases
- [ ] Scan images for vulnerabilities before pushing

**Acceptance criteria**

- [ ] A merge to main produces public images in the GitHub Container Registry tagged with the commit SHA
- [ ] The scan fails the build on critical vulnerabilities, and any accepted exception is documented with a reason
- [ ] The workflow's permissions are limited to reading contents and writing packages, and it passes the M0-05 checks

**Artifacts**

- `.github/workflows/images.yml`


### [M6-03] Provision a VM and deploy by commit

*ops, build, adr · 5 h · blocked by M6-02*

Deploying means choosing where the system runs, how a version gets there, how you get back to the previous one, and what the world can reach. Those choices are the operational half of the project.

**Tasks**

- [ ] Choose a provider and machine size that fit the demo, and record the monthly cost
- [ ] Write a provisioning script that takes a fresh VM to ready
- [ ] Write a deploy command that pulls images by commit SHA and restarts the stack, and a rollback command
- [ ] Keep secrets in a permission-restricted env file on the VM, outside the repo
- [ ] Lock down the network: key-only SSH, with every UI reached through an SSH tunnel
- [ ] Set a budget alert with the provider
- [ ] Write the ADR

**Acceptance criteria**

- [ ] A fresh VM goes from nothing to running with two commands (provision, then deploy) in under 30 minutes
- [ ] The deployed commit SHA is visible from a status command
- [ ] Rollback to the previous SHA is one command, and has been tested
- [ ] An external port scan shows only SSH open
- [ ] Deploys are triggered deliberately by you, never automatically from a pull request
- [ ] The provider budget alert is set, and `docs/adr/0005-deployment.md` records the choices and the monthly cost

**Artifacts**

- `deploy/provision.sh`
- `deploy/deploy.sh`
- `deploy/rollback.sh`
- `docs/adr/0005-deployment.md`


### [M6-04] Schedule chaos and set operating targets

*ops, eval · 4 h · blocked by M6-03, M2-02*

Operating means the system runs without you starting each investigation, against targets you committed to in advance, with alerts when it misses them.

**Tasks**

- [ ] Write operating targets before operation starts: investigation success rate, cost per day, p90 time to root cause
- [ ] Name the operated configuration: commit, model IDs or route, retrieval on or off, and budgets
- [ ] Schedule a random usable fault every few hours; each injection starts an investigation automatically
- [ ] Reset each fault after the investigation or a maximum duration, whichever comes first
- [ ] Build a Grafana dashboard from the agent's telemetry
- [ ] Set alerts: success rate below target, daily spend above limit, worker down
- [ ] Add a kill switch

**Acceptance criteria**

- [ ] The targets are committed to `docs/operations.md` before the first scheduled injection
- [ ] `docs/operations.md` names the operated configuration, and that exact configuration has a committed `full` suite report
- [ ] If M4-09 hasn't run yet, the scheduler injects seen faults only (tested)
- [ ] Every injection is logged with its fault, start time, investigation ID, and outcome
- [ ] The dashboard shows success rate, cost per day, and time to root cause
- [ ] Each alert has fired once in a test and reached your phone or email
- [ ] One command stops injection and the agent, and a hard daily spend limit stops the agent automatically (both tested)
- [ ] Pending approvals time out per M3-03, so an unattended night can't leave a fault in place

**Artifacts**

- `ops/scheduler.py`
- `ops/dashboards/`
- `docs/operations.md`


### [M6-05] Operate for three weeks

*ops, eval · 6 h · blocked by M6-04*

Evals tell you how the agent performs on a fixed set. Operating tells you how the whole system behaves over time: drift, outages, cost, and what breaks that no scenario anticipated.

**Tasks**

- [ ] Run continuously for 21 days
- [ ] Hold a short weekly operations review
- [ ] Write a postmortem for every incident in the agent system itself (worker crash, budget stop, failed deploy)
- [ ] Ship at least one change through the full path during operation: pull request, gate, image, deploy

**Acceptance criteria**

- [ ] 21 consecutive days of operation, or every gap is explained
- [ ] Three weekly review notes are committed to `notebook/ops/`
- [ ] Every agent-system incident has a postmortem with timeline, cause, and follow-up
- [ ] At least one deploy and one rollback were performed during operation
- [ ] Final metrics are compared against the targets set in M6-04

**Artifacts**

- `notebook/ops/`
- `docs/postmortems/`


### [M6-06] Notebook 6: operating it

*write · 3 h · blocked by M6-05*

What operating taught you that evals couldn't is some of the most credible material in the case study.

**Tasks**

- [ ] Compare results against targets
- [ ] Summarize incidents and costs
- [ ] Name what operating revealed that the eval suite missed

**Acceptance criteria**

- [ ] `notebook/06-operating-it.md` includes metrics against targets, total and per-day cost, and links to every postmortem
- [ ] It names at least one failure that operation revealed and the eval suite didn't
- [ ] Under 1,500 words

**Artifacts**

- `notebook/06-operating-it.md`


## M7: Publish

Exit criteria: the eval harness is released and runnable from its README, the case study is live on evangarris.com, and every number in it links to a committed report.

| ID | Card | Labels | Hours | Blocked by |
|---|---|---|---:|---|
| M7-01 | Release the eval harness | build, write | 6 | M5-03 |
| M7-02 | Write the case study | write | 14 | M3-08, M4-10, M5-05, M6-06 |
| M7-03 | Polish the README | write | 3 | M7-01 |
| M7-04 | Publish a short-form post | write | 1 | M7-02 |
| M7-05 | Weekly coding practice (ongoing) | interview | 18 | none |

### [M7-01] Release the eval harness

*build, write · 6 h · blocked by M5-03*

A harness others can run their own agents against is a stronger signal than the agent itself. It shows you can build the measuring instrument, not just the thing being measured. Larger benchmarks already cover this ground, AIOpsLab on this same demo among them, so the release is offered as a worked example of eval discipline that others can run, not as a new benchmark.

**Tasks**

- [ ] Document the agent interface: inputs, available tools, required output
- [ ] Include a dummy agent
- [ ] Package scenarios and snapshots with a license and version
- [ ] Publish a GitHub release

**Acceptance criteria**

- [ ] From a fresh clone, `uv sync` followed by the README's steps runs the dummy agent through the harness, verified by a CI job in a clean container
- [ ] The release includes scenarios, snapshots, scorers, the canary, the runner, a license, and a version tag, with large data as release assets
- [ ] The README has a known-limitations section, and a related-work section that says how this differs from AIOpsLab and OpenRCA

**Artifacts**

- `harness/`
- `docs/agent-interface.md`
- `GitHub release`


### [M7-02] Write the case study

*write · 14 h · blocked by M3-08, M4-10, M5-05, M6-06*

The case study is how the project reaches people who will never open the repo. It's also where the engineering and your writing about judgment and accountability meet.

**Tasks**

- [ ] Outline from the six notebook entries
- [ ] Draft, cut, and finalize for evangarris.com
- [ ] Get a review from an engineer you respect

**Acceptance criteria**

- [ ] Published on evangarris.com and linked from the README
- [ ] Covers the architecture, eval design (the scrub, the canary, and the held-out faults included), prior work, the fault taxonomy and the agent's failure modes, the held-out comparison for seen and unseen faults with paired differences, pass@k against pass^k, cost per investigation, containment results (compromise rate against harm rate), three weeks of operation against targets, and what you'd do differently
- [ ] Every number links to a committed report
- [ ] At least one engineer reviewed it before publishing, and their main critique is addressed or answered

**Artifacts**

- `Published URL`


### [M7-03] Polish the README

*write · 3 h · blocked by M7-01*

The README is the front door for anyone evaluating you from GitHub. It should say what this is and what it showed within a minute or two.

**Tasks**

- [ ] Write a one-paragraph summary
- [ ] Add an architecture diagram and a headline results table
- [ ] Add a quickstart and links to the ADRs, notebook, and case study

**Acceptance criteria**

- [ ] The README contains the summary, diagram, results table, quickstart, and links
- [ ] The quickstart is verified by the clean-container CI job from M7-01
- [ ] One person new to the project reads it and states what the project is and its main result; their summary is recorded in the pull request

**Artifacts**

- `README.md`
- `docs/architecture.png`


### [M7-04] Publish a short-form post

*write · 1 h · blocked by M7-02*

A short post with one chart brings readers to the case study.

**Tasks**

- [ ] Write a short post with the accuracy-against-cost chart
- [ ] Link to the case study and the repo

**Acceptance criteria**

- [ ] Published, with one chart and links to the case study and the repo
- [ ] Every number matches the case study exactly

**Artifacts**

- `Published URL`


### [M7-05] Weekly coding practice (ongoing)

*interview · 18 h · blocked by nothing*

If you head toward external interviews, platform and applied AI roles still run coding rounds, without an agent. Small, steady practice is cheaper than cramming. Start this card in week one. It sits in M7 only because M7 is the last milestone to close, and its hours are counted so the finish date is honest.

**Tasks**

- [ ] One session of about 45 minutes of interview-style coding each week, without a coding agent
- [ ] Log each session as a comment on this card: date, problems, what was slow
- [ ] Once a month, note which problem types are still slow

**Acceptance criteria**

- [ ] Every full calendar month the plan runs shows at least three logged sessions, and at least 24 are logged by the time M7 closes
- [ ] Each month has a comment naming the problem types that are still slow
- [ ] If you decide external interviews are off the table, the card is closed with a comment saying so, and its remaining hours come out of `plan.toml`
