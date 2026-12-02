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

**Background**

**The tools.** **uv** is a Python package and project manager. It installs Python itself, creates the project's virtual environment, resolves dependencies, and writes `uv.lock`, a lockfile that pins every package to an exact version. **Ruff** is a linter and formatter that replaces Flake8, Black, isort, and several others. **pytest** collects files named `test_*.py` and runs the `test`-prefixed functions in them. **GitHub Actions** runs a workflow (a YAML file in `.github/workflows/`) when an event such as a push or a pull request happens. A workflow has jobs, and a job is a series of steps run on one machine, the runner.

**Why the lockfile pays off.** `uv run` locks and syncs automatically. `uv sync --locked` instead fails if `uv.lock` no longer matches `pyproject.toml`, so CI catches a dependency change that wasn't committed. That's what makes "passes on a fresh clone" checkable, and it makes every later eval report reproducible down to the package: when M1-07 records the git commit, the commit pins the model SDK too.

**One command, two names.** The name on PyPI (the distribution name) and the command you type are independent. The command comes from a `[project.scripts]` entry that maps a name to a function; installing the project creates a small wrapper that calls it. That happens only if the project is built and installed, which takes a `[build-system]` table: without one, uv installs your dependencies but not your project, and there is no `plumb` command. To check a name, query PyPI's JSON API (`/pypi/<name>/json`), and remember that names are compared after normalizing (lowercase, with runs of `-`, `_`, and `.` treated as one `-`). Later cards hang their subcommands on this one entry point: `plumb investigate` (M1-05), `plumb eval run` and `plumb eval compare` (M1-07), `plumb approvals` (M3-04), and `plumb triage` (M5-04).

**CI plus a ruleset is the merge gate.** A **ruleset** is a named list of rules on branches or tags. "Require a pull request" doesn't require an approval by default, so you can merge your own work, but nothing reaches `main` without a pull request. "Require status checks" blocks the merge until named checks pass. Together they turn the workflow rule "every agent-written diff goes through a pull request you review" into a property of the repo rather than a habit. M0-05 hardens this CI, and M5-03 adds the eval gate.

**Architecture Decision Records.** An ADR is a short file that records one decision. Michael Nygard proposed them because decisions get lost: later readers either keep a choice they don't understand or reverse it without knowing what it protected. His format has a context, a decision, a status, and consequences; this plan's template adds "Options considered," because a decision is only as credible as the alternatives it beat. ADRs are numbered and never rewritten; a reversed decision gets a new record that supersedes the old one. Six cards write one (M0-06, M1-02, M2-03, M3-05, M4-02, M6-03), and the definition of done asks for one whenever you weighed real alternatives.

**Templates and the reading log.** Every card becomes an issue shaped by the issue form, and every pull request opens with the template, which is where you show evidence for each acceptance criterion and write `Closes #N`. The reading log collects the three-part entries every study card asks for, starting with M1-01.

**Watch out for**

- uv's build backend looks for one package at `src/<project_name>/` by default. This plan uses several top-level packages (`agent/`, `evals/`, and more later), so configure the backend's module settings or use another backend, and check `uv run plumb --help` from a fresh clone, not only in your working copy.
- The ruleset requires checks by name. If the name your CI reports changes, for example after renaming the job, the ruleset waits for a check that never arrives. Never require a workflow that path filters can skip: the pull request sits at "Waiting for status to be reported." Remember this when M5-03 adds a gate that runs only on some paths.
- pytest exits with code 5 when it collects no tests, and CI reads that as a failure. That's one reason for the placeholder test.
- Issue forms are still labeled public preview, and templates take effect only once they're on the default branch.

**Why**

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

**References**

- uv, configuring projects (entry points and build systems): https://docs.astral.sh/uv/concepts/projects/config/
- uv build backend: https://docs.astral.sh/uv/concepts/build-backend/
- Using uv in GitHub Actions: https://docs.astral.sh/uv/guides/integration/github/
- Writing pyproject.toml, creating executable scripts: https://packaging.python.org/en/latest/guides/writing-pyproject-toml/
- About rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
- Troubleshooting required status checks: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks
- Nygard, Documenting Architecture Decisions: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
- Syntax for issue forms: https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms


### [M0-02] Run the OpenTelemetry demo and query it from code

*build · 2 h · blocked by nothing*

**Background**

**OpenTelemetry** (OTel) is the open standard for telemetry: the traces, metrics, and logs that describe what running software is doing. It defines the data model, SDKs that instrument code in each language, a wire protocol (OTLP), and the Collector, a service that receives telemetry, processes it, and forwards it to one or more storage backends. Because it's vendor-neutral, an instrumented service can feed Jaeger, Prometheus, or a commercial tool without code changes.

The three signals answer different questions:

- A **trace** follows one request through the system. It's a tree of **spans**, one per unit of work (an HTTP handler, a gRPC call, a database query), each with a start and end time, attributes, a status, and a parent. Traces answer "where did this request spend its time, and where did it fail?"
- A **metric** is a measurement over time: request rate, error count, a latency histogram, memory in use. Metrics answer "is something wrong, and since when?"
- A **log** is a timestamped record. When a service logs through an OTel SDK while a span is active, the record carries that span's trace and span IDs, so you can go from a failing span to the log lines it wrote.

An investigation usually uses all three: a metric shows the symptom, traces locate it, logs explain it.

**The OpenTelemetry demo**, also called the Astronomy Shop, is a web store the OTel project maintains to show instrumentation in a realistic system. It's more than a dozen microservices (cart, checkout, payment, product catalog, recommendation, ad, shipping, and others) in about a dozen languages, talking over gRPC and HTTP, with Kafka, Valkey, and Postgres underneath. A load generator plays shoppers continuously, so there is always traffic and always telemetry. Every service sends telemetry to a Collector, which fans it out to bundled backends: Jaeger for traces, Prometheus for metrics, and OpenSearch for logs, with Grafana dashboards on top.

The demo also ships **feature flags**, served by flagd through the OpenFeature API, that make services fail on purpose: a payment service that errors on a share of charges, a recommendation cache that leaks memory, a Kafka consumer that falls behind. Each flag is a fault with a known cause, which is what an eval needs. M0-03 inventories them.

**Why this demo.** An investigation agent needs a production system to investigate, and building one would be a project of its own. The demo is a polyglot system with real dependencies, standard telemetry, and switchable faults, maintained by the OTel community and small enough to run on one machine. It's also the system the nearest prior work uses: AIOpsLab's Astronomy Shop problems are built on these flags (M1-01), which gives your results something to be compared with.

**What it does in Plumb.** The demo plays production. From M1 the scenario generator flips a flag, waits for symptoms, and captures the telemetry the agent is graded on, and the agent queries the same backends to find the cause. In M6 it runs for three weeks with faults injected on a schedule. None of that goes through a browser, which is why this card's real output is code that talks to the backends:

- **Prometheus**: the HTTP API, `/api/v1/query` for one instant and `/api/v1/query_range` for a series (with `start`, `end`, and `step`), both taking PromQL.
- **Jaeger**: the documented route for programs is the api_v3 query service, over gRPC or as JSON over HTTP under `/api/v3/`. The `/api/` endpoints the UI uses also work, but Jaeger labels them internal and subject to change, so prefer v3 for anything that has to keep working.
- **OpenSearch**: `GET /<index>/_search` with a query in its JSON query DSL. Find the index the demo writes logs to and the field that holds the service name.

The demo's architecture page lists each backend's address. Check which ones your pinned version publishes to the host and which are reached through the frontend proxy on port 8080.

**Watch out for**

- Start the demo the way its docs say (`make start`). A bare `docker compose up` loads only the base compose file and starts none of the observability backends.
- The full demo wants about 6 GB of RAM and 14 GB of disk. Minimal mode needs about 3 GB but drops Kafka and the services that depend on it, and their fault flags with them.
- Recent versions have an optional agentic mode that adds the shop's own AI agent, MCP server, and chatbot. That's part of the shop, not part of Plumb. Leave it off unless you have a reason, and don't confuse its flags (`aiRunawayAgent`, `aiSlowResponse`) with faults in your agent.
- Services, flags, and telemetry attribute names change between releases. The details here were checked against the demo docs in December 2026; confirm them at the tag you pin.

**Why**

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

**References**

- OpenTelemetry signals: https://opentelemetry.io/docs/concepts/signals/
- The OpenTelemetry Collector: https://opentelemetry.io/docs/collector/
- Demo architecture: https://opentelemetry.io/docs/demo/architecture/
- Running the demo with Docker: https://opentelemetry.io/docs/demo/docker-deployment/
- Demo feature flags: https://opentelemetry.io/docs/demo/feature-flags/
- Prometheus HTTP API: https://prometheus.io/docs/prometheus/latest/querying/api/
- PromQL basics: https://prometheus.io/docs/prometheus/latest/querying/basics/
- Jaeger APIs: https://www.jaegertracing.io/docs/latest/apis/
- OpenSearch search API: https://docs.opensearch.org/latest/api-reference/search-apis/search/


### [M0-03] Inventory the demo's fault flags

*build, eval · 4 h · blocked by M0-02*

**Background**

**How the demo's flags work.** The fault flags live in **flagd**, a flag evaluation engine with no UI or database of its own. It reads flag definitions from a source (in the demo, a JSON file mounted from the demo checkout) and watches it, so changes take effect without a restart. Each flag has a `state`, named `variants`, a `defaultVariant` that picks one, and optional `targeting` rules. Some variants hold numbers rather than on and off, such as a rate or a delay, which gives you a severity dial for M1-08. Since `defaultVariant` names a variant, `flags.py set <flag> <value>` selects a variant. The flag UI at `/feature` mounts the same directory, so the UI and your script edit one file: use one or the other.

**OpenFeature and hooks.** Services don't call flagd directly. They call **OpenFeature**, a vendor-neutral feature-flag API, through a flagd provider. OpenFeature runs **hooks** at fixed stages of each evaluation (before, after, error, finally), and telemetry is one of their standard uses: a hook can add the evaluation to the current span, create its own span, or count evaluations as metrics.

**How an evaluation gets recorded.** OpenTelemetry's semantic conventions for feature flags define an event, `feature_flag.evaluation`, with attributes such as `feature_flag.key` (the flag's name), `feature_flag.result.variant`, and `feature_flag.result.value`. The conventions are still marked Development, and OpenFeature's mapping allows span events, log-based events, or a span per evaluation. In a demo written in a dozen languages, each SDK and hook chooses for itself, so one flag can be a span attribute in one service, a metric dimension named plain `key` in another, and absent from a third. flagd adds its own telemetry: evaluation metrics labeled with `feature_flag.key`, and its own spans.

**Why the inventory has to be exhaustive.** M1-03 scrubs flag names at the collector, then runs a canary that searches everything the replay backend can return and submits whatever it finds. Both work from your list. A place you miss is a leak nobody looks for, and the eval then rewards string matching instead of diagnosis, worst of all on the held-out faults (M1-08). So search by value, not by field name: look for each flag's name as a string, ignoring case, in attribute values, metric labels, span names, and log bodies. Notice too that a service usually evaluates a flag on the requests it governs whether or not the flag is on, so the name can appear when nothing is wrong (confirm this per service). What gives a fault away is the variant or value changing, so the scrub has to cover the whole evaluation record, not only the key. Note indirect tells too, such as flagd activity when a fault starts.

**What makes a good scenario.** A good fault shows up in backend telemetry within a window you can afford, stands out from normal noise, points to a cause the agent can reach by querying, repeats when triggered again, and clears on reset. The best put the symptom in a different service from the cause, so the agent has to follow a dependency. Bad candidates are:

- Too faint: no change in any signal you capture.
- Too obvious: an error message that states the cause in words close to the label.
- Too slow: a leak that outlasts any observation window you'd use.
- Sticky: effects that outlast the reset (memory still held, a backlog still draining) and contaminate the next capture.
- Not a fault: a flag that changes the environment rather than breaking a service is better used as a scenario variation (M1-03) than as a root cause.

Your columns feed later cards: time to first symptom sets the M1-02 warmup, recovery time sets the spacing between captures and M6-04's reset rule, and the draft categories become the M1-02 taxonomy.

**Watch out for**

- File paths, flag names, and which services use which hooks change between releases. These details were checked against the demo's `main` branch in December 2026; confirm them at your pinned tag.
- Editing the flag file dirties the demo checkout. Have `reset-all` restore the file from the pinned tag, and make sure the edit doesn't trip the M0-02 tag check in `demo.sh`.
- Confirm a change took effect instead of trusting the write. flagd can evaluate a flag over HTTP through OFREP, the OpenFeature Remote Evaluation Protocol; check which port your pinned version exposes.

**Why**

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

**References**

- Demo feature flags: https://opentelemetry.io/docs/demo/feature-flags/
- flagd flag definitions: https://flagd.dev/reference/flag-definitions/
- flagd sync configuration (file watching): https://flagd.dev/reference/sync-configuration/
- flagd monitoring (its own metrics and spans): https://flagd.dev/reference/monitoring/
- flagd OFREP evaluation API: https://flagd.dev/reference/flagd-ofrep/
- OpenFeature hooks: https://openfeature.dev/docs/reference/concepts/hooks/
- OpenFeature observability mapping (Appendix D): https://openfeature.dev/specification/appendix-d/
- OpenTelemetry semantic conventions, feature flag events: https://opentelemetry.io/docs/specs/semconv/feature-flags/feature-flags-events/


### [M0-04] Set spend caps and build the cost log

*build · 1 h · blocked by M0-01*

**Background**

**Why an agent loop's input is mostly cached reads.** Model APIs are stateless, so each step of the M1-05 loop resends the whole conversation. **Prompt caching** lets the provider reuse its work on a prefix it saw recently. A hit requires the prefix to be identical up to the cached point, and in a loop that's nearly the whole prompt, because each request is the previous one plus one more step.

**A worked example.** Take a ten-step investigation with a 4,000-token fixed prefix (system prompt, tools, alert), where each step adds 2,000 tokens (a 200-token tool call and a 1,800-token result). Step 1 sends 4,000 tokens, step 2 sends 6,000, and step 10 sends 22,000: 130,000 input tokens in all. With the cache extended to the end of each request, step 1 writes 4,000 tokens, and every later step reads the previous prompt from cache and writes only the 2,000 new tokens. That's 108,000 tokens read (83%), 22,000 written, and almost nothing fresh. Price it with illustrative rates: $3 per million fresh input tokens, 1.25 times that for a cache write, 0.1 times for a read.

- Without caching: 130,000 tokens at \$3 per million is \$0.390.
- With caching: 22,000 written at \$3.75 (\$0.0825) plus 108,000 read at \$0.30 (\$0.0324) is \$0.115.

A log that prices every input token at the fresh rate overstates this investigation's input cost by about 3.4 times. Notice where the money goes, too: reads are 83% of the tokens but 28% of the input cost, so the new tokens each step dominate. That's why M2-05 keeps the prefix byte-identical and measures cache reuse: rewriting an old turn turns cheap reads back into writes.

**How each provider reports it.** Both providers split input three ways, but they count it differently:

- **Anthropic.** Caching is opt-in with `cache_control`, either one top-level field (automatic caching, which moves the breakpoint forward as the conversation grows) or breakpoints you place. `input_tokens` counts only tokens after the last breakpoint, and `cache_creation_input_tokens` and `cache_read_input_tokens` are separate; total input is the sum of the three.
- **OpenAI.** Caching is on by default. `input_tokens` counts everything, and `input_tokens_details.cached_tokens` (plus `cache_write_tokens` on newer models) are parts of it, so fresh input is what's left after subtracting them.
- **Reasoning.** Both bill reasoning as output and report it as part of the output count (`output_tokens_details.thinking_tokens` on Anthropic, `output_tokens_details.reasoning_tokens` on OpenAI). Record it, but don't add it to output twice.

The multipliers differ by provider and by model (Anthropic charges less than 0.1 times for reads on some models), so `prices.toml` needs a price for each token kind for each model, not one base price and a formula.

**Spend limits.** On Anthropic you set an organization limit below your tier's monthly cap in the Console, and workspaces can have their own. Hitting your own limit returns a 400 `invalid_request_error`; hitting the tier cap returns a 429 with no `retry-after`. On OpenAI, spend alerts only notify. A hard limit, for the organization or a project, needs "Enforce a hard limit" turned on, and returns a 429 with `organization_spend_limit_exceeded` or `project_spend_limit_exceeded`. For the GPU provider (M4-03), find out whether it offers a hard cap or only alerts; if only alerts, the teardown script is your cap.

**Where this goes.** M1-05 stores each run's cost, M1-07 reports cost per investigation, M2-02 puts the numbers on spans, M2-05 reports the cache-read share, M4-03 adds GPU pricing, and M5-03 and M6-04 enforce spend caps with it.

**Watch out for**

- A spend-limit 429 looks like a rate limit, and M3-03 retries 429s. Have retry logic read the error code and stop on a spend limit; Anthropic notes that retries, the SDK's included, fail until access resumes.
- OpenAI says hard-limit enforcement isn't instantaneous and spend can slightly exceed the limit. Leave margin.
- Anthropic's default cache lasts 5 minutes, so a step that waits longer (a slow tool, an M3 approval) writes the prefix again. Parallel trials miss too: an entry is usable only after the first response starts.
- A prompt below the model's minimum cacheable length isn't cached, and there's no error; both cache fields read zero.
- Prices change. Record in `prices.toml` the date and page you copied each price from.

**Why**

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

**References**

- Anthropic prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Anthropic pricing: https://platform.claude.com/docs/en/about-claude/pricing
- Anthropic rate limits and spend limits: https://platform.claude.com/docs/en/api/rate-limits
- Anthropic extended thinking (thinking tokens in usage): https://platform.claude.com/docs/en/build-with-claude/extended-thinking
- OpenAI prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
- OpenAI reasoning models (reasoning tokens): https://developers.openai.com/api/docs/guides/reasoning
- OpenAI spend limits: https://developers.openai.com/api/docs/guides/spend-limits


### [M0-05] Harden CI and repository security

*build · 3 h · blocked by M0-01*

**Background**

**What the checks catch.** Coding agents write plausible code quickly, and reviewers tire. These checks catch mistakes that are cheap for a machine to find and easy for a person to miss: type errors, untested code, committed secrets, and dependencies that change under you. They run on every pull request, Dependabot's included.

**Pyright** is a static type checker for Python. Its `typeCheckingMode` goes from `off` through `basic` and `standard` (the default) to `strict`, and a `strict` list in `[tool.pyright]` raises chosen paths to strict mode. Strict turns on the rules that flag values whose type pyright can't work out (the `reportUnknown...` family) and parameters with no annotation. That's the point for `agent/`, `evals/`, and `mcp_server/`: they handle model output, tool arguments, and JSON schemas (M1-05, M1-06, M2-03), where untyped data lets agent-written code go wrong quietly. Listing `mcp_server/` before it exists means its first commit meets the bar.

**Coverage.** coverage.py records which lines ran during the tests, and pytest-cov runs it inside pytest. `fail_under` (or `--cov-fail-under`) fails the build when the total drops below a number. Treat it as a floor, not a goal: an agent-written test can run a line without asserting anything about it. Coverage tells you what no test touched, not what any test checked.

**Secrets, in layers.** Each layer covers a gap in the one before it:

- **gitleaks as a pre-commit hook** stops a secret on your machine before the commit exists. pre-commit runs only where its hook is installed and can be skipped, so gitleaks runs in CI as well.
- **Push protection** blocks a push that contains a recognized secret. The version tied to your user account is on by default; the repository-level version is off by default and is turned on under Settings, Advanced Security.
- **Secret scanning** runs after the fact over the whole history, and on public repos it's free and automatic.

The stakes rise in M5-03, when model API keys become repository secrets, and in M6, when the system runs on a VM.

**The supply chain.** A third-party action runs inside your workflow with your token and, from M5-03, your secrets. A version tag is a movable pointer. In March 2025, attackers moved existing tags of `tj-actions/changed-files` to a malicious commit that read secrets from runner memory and printed them into workflow logs; public repos, whose logs anyone can read, were the most exposed. A full commit SHA can't be moved, so pinning to one means the code you reviewed is the code that runs. Pins go stale, which is where Dependabot comes in: it bumps SHA pins (and a version comment on the same line) and Python dependencies (uv is supported), and its `cooldown` setting holds back brand-new releases for a few days. Its pull requests are code you didn't write; review them like an agent's.

**Least privilege.** Every workflow run gets a `GITHUB_TOKEN`, and the `permissions` key sets its scopes. Naming any permission sets the rest to `none`, and a job's own `permissions` overrides the workflow's. With `contents: read` at the top, a compromised step can read the repo but not push to it. M6-02 later grants `packages: write` to the one job that publishes images.

**Watch out for**

- GitHub's secure-use guide now ranks workflow dependency lockfiles (`.github/workflows/actions.lock`, generated by the `gh actions-lock` extension, generally available since October 2026) above SHA pinning, because they also pin the actions your actions use and verify the source repository at run time. They don't pin reusable workflow calls. GitHub also has a repository setting that requires full-SHA pins. Your pin check still does what this card asks; decide whether to add either, and say why in the pull request.
- `basic` is one step below pyright's default, `standard`. Choose it on purpose.
- coverage.py's threshold applies to a total, not per package. If you measure the whole repo, other code can dilute the number for `agent/` and `evals/`; `coverage report --include` takes path patterns, so you can report just those.
- The gitleaks README says the project is feature complete and gets only security patches.
- Use a fake key shaped like a real one for the pre-commit test, never a real key, and pin the hook's `rev` to a tag or SHA (`pre-commit autoupdate --freeze` writes SHAs).

**Why**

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

**References**

- GitHub Actions secure use reference: https://docs.github.com/en/actions/reference/security/secure-use
- Workflow dependency lockfiles: https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles
- GitHub advisory for the tj-actions/changed-files compromise: https://github.com/advisories/GHSA-mrrh-fwg8-r2c3
- Pyright configuration: https://github.com/microsoft/pyright/blob/main/docs/configuration.md
- coverage.py report command: https://coverage.readthedocs.io/en/latest/commands/cmd_report.html
- gitleaks: https://github.com/gitleaks/gitleaks
- About push protection: https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection
- Dependabot options reference: https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference


### [M0-06] Pin model versions and set the data budget

*build, adr · 2 h · blocked by M0-01*

**Background**

**Why the model is part of the result.** A pass rate measures one combination: these scenarios, this harness, this prompt, this model. Change any of them and you've run a different experiment. The model is the part you don't control, so you pin it; if a name can start pointing at a different model, two runs a month apart can differ for reasons no diff shows. That's why the workflow rules treat a model change as a dependency change, with a suite rerun and a committed report in the same pull request. M1-07's runner refuses IDs that aren't in `config/models.toml`, and M5-03's gate runs whenever that file changes.

**How providers version models.** Anthropic's older models carry a date in the ID (`claude-haiku-4-5-20251001`), and their short aliases point to the latest dated snapshot. From the Claude 4.6 generation on, IDs have no date, and Anthropic says each one is itself a pinned snapshot, not an alias: updated weights ship under a new ID. OpenAI describes dated snapshots as the way to "lock in a specific version of the model" (`gpt-5-2025-08-07` is one), but not every model page lists one, so check each model you use. The test is whatever the provider documents as fixed, and each entry's note in `models.toml` should cite that page.

**Why retirement matters to this plan.** Requests to a retired model fail. Anthropic gives at least 60 days' notice for publicly released models and lists a "not sooner than" retirement date for each active one; OpenAI gives at least six months for generally available models and less for previews. The M1-08 baseline, the M4-09 held-out comparison, and the M6 operating period are months apart and should use models that are still served. Check each model's earliest retirement date against the plan's dates now, and record it next to the ID.

**Where data goes.** Git keeps every version of every file, so the budget is about history, not today's tree. GitHub warns on files over 50 MiB, blocks files over 100 MiB, and recommends keeping a repository ideally under 1 GB. You have four places to put things:

- **Commit** what people read and diff: reports, configs, and compressed snapshots, which M1-08 checksums and M7-01 ships.
- **Ignore** raw run logs. A `full` run of 40 scenarios at k = 5 is 200 logs.
- **Git LFS** keeps a pointer in git and the file elsewhere. The free plan includes 10 GiB of storage and 10 GiB of bandwidth a month, and other people's downloads from your public repo count against your bandwidth.
- **Release assets** attach files to a tag: each under 2 GiB, with no limit on total size or bandwidth. That fits each milestone's baseline logs, the M4-09 final logs, and the M4-07 adapter, each tied to the commit that produced it.

Set the `scenarios/` budget by arithmetic (planned scenarios times the size of one compressed snapshot, with headroom), and expect to revisit it once M1-03 produces real snapshots.

**This is the first real ADR.** Write 0001 from the M0-01 template: the context (retirement, history that never shrinks), the options you weighed (LFS, release assets, external storage, committing everything), the decision, and its consequences. If a later card changes a rule, write a new ADR that supersedes this one.

**Watch out for**

- The acceptance criteria say "dated version IDs," but Anthropic's current IDs have no date and are pinned snapshots, so a check that demands a date would reject them. The intent is no floating aliases: check against a list of IDs you've confirmed are pinned, and record the discrepancy in the ADR.
- A pinned ID fixes the weights, not everything. Anthropic notes that changes to its serving infrastructure can shift behavior slightly under the same ID. Record run dates, and rerun the baseline before comparing against an old report.
- The API version is part of the pin. Anthropic's SDK sets the `anthropic-version` header, and a new API version can remove request parameters (version 2026-10-21 removed `temperature`). `uv.lock` pins the SDK, so treat an SDK upgrade like a model change.
- `.gitignore` doesn't affect files Git already tracks (`git rm --cached` untracks them), and a file deleted in a later commit is still in history. Run the size check on every pull request.

**Why**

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

**References**

- Anthropic model IDs and versioning: https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions
- Anthropic model deprecations: https://platform.claude.com/docs/en/about-claude/model-deprecations
- OpenAI model snapshots (GPT-5 page): https://developers.openai.com/api/docs/models/gpt-5
- OpenAI deprecations: https://developers.openai.com/api/docs/deprecations
- About large files on GitHub: https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github
- Git LFS billing: https://docs.github.com/en/billing/concepts/product-billing/git-lfs
- About releases: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
- Nygard, Documenting Architecture Decisions: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions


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

**Background**

**The course.** CS 329Z, Engineering AI Agents, is a Stanford course taught in fall 2026 by Diyi Yang, Michael Ryan, and John Yang. It runs from simple LLM pipelines to compound systems to autonomous agents, and it treats problem decomposition, data, and evals as engineering work rather than afterthoughts. Each lecture on the schedule links its slides and a video, so you can follow it without enrolling. The study cards take its lectures in the order this project needs them, not the course's order: the two evaluation lectures here are weeks 7 and 8 of the course. The schedule is marked tentative, so check the links when you start.

**How to read for this project.** Every reading-log entry asks for the main claim, one change to this project, and one doubt. The middle part is the point. Read with M1-02 in mind, since that card turns this reading into the eval spec, and note each place a source would change how a scenario, a correct answer, or a comparison is defined.

**What each source is for**

- **The two foundations lectures** (*Introduction, What Are Agentic Systems?* and *LLMs for Builders*) give the vocabulary and mental models the rest of the course assumes. Watch them first if agents are new to you.
- **The two evaluation lectures** (*Evaluation Fundamentals & Benchmark Design* and *LLM-as-Judge & Evaluation Infrastructure*) are the core of this card. They map onto M1-02 (what a task and a correct answer are), M1-06 (graders), and M1-09 (trusting a judge).
- **Grace et al., *Demystifying Evals for AI Agents*** is a practical guide from Anthropic's engineering blog. It defines terms this plan uses throughout (task, trial, grader, transcript, harness) and explains pass@k and pass^k. Read it early if those terms are new.
- **Kapoor et al., *AI Agents That Matter*** critiques how agent benchmarks are run, covering cost, holdout sets, and reproducibility. Check this plan's choices against it: cost per investigation as a headline number, held-out faults, pinned models. Look for what the plan still gets wrong.
- **Zhu et al., *Establishing Best Practices for Building Rigorous Agentic Benchmarks*** offers a checklist for benchmark validity, built from flaws found in published benchmarks. Use it as an audit: run your draft M1-02 spec through it.
- **Shankar et al., *Who Validates the Validators?*** is about checking LLM-based evaluators against human judgment, and about how your own criteria shift as you grade. It's the reason M1-09 exists.
- **Huyen, *AI Engineering*** covers evaluation from a practitioner's side. Use it to fill gaps the papers leave.
- **AIOpsLab** is a Microsoft framework that deploys microservice environments, injects faults, and evaluates operations agents. Its problem registry includes Astronomy Shop problems built on this demo's fault flags, which makes it the nearest prior work. Note what it asks agents to do and how it scores them.
- **OpenRCA** is a benchmark in which a model reads metrics, traces, and logs and names a failure's time, component, and reason. Compare its task definition and output format with your result schema. Its README doesn't explain the scoring, so look in the paper or the code.

Read AIOpsLab and OpenRCA with your M0-03 fault inventory open. The question for each is what it measures that you should borrow, and what it can't tell you that Plumb's eval should.

**Why**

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
- Grace et al., Demystifying Evals for AI Agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Kapoor et al., AI Agents That Matter: https://arxiv.org/abs/2407.01502
- Zhu et al., Establishing Best Practices for Building Rigorous Agentic Benchmarks: https://arxiv.org/abs/2507.02825
- Shankar et al., Who Validates the Validators?: https://arxiv.org/abs/2404.12272
- Chen et al., AIOpsLab: https://arxiv.org/abs/2501.06706


### [M1-02] Write the eval spec

*eval, adr · 5 h · blocked by M0-03, M1-01*

**Background**

**What an eval spec is.** It's the contract between the agent and everything that grades it: what the agent is given, what world it acts in, when it stops, what it hands back, and how that answer becomes a number. Grace et al. supply the vocabulary: a *task* is one test with fixed inputs and success criteria (here, a scenario), a *trial* is one attempt at it, and a *grader* scores it. Their test for a well-specified task: two domain experts, working separately, would reach the same verdict.

**What JSON Schema does here.** JSON Schema is a declarative format for describing the shape of JSON data: which fields exist (`properties`), which must be present (`required`), what values they may take (`type`, `enum`), and whether anything else is allowed (`additionalProperties: false` rejects unknown fields). The current version is 2020-12, and the Python `jsonschema` library validates against it. The result schema travels: it becomes the input schema of M1-05's `submit_result` tool, M1-06's scorers read it, and M7-01 publishes it as the harness interface. A field left loose now, such as a free-text category, becomes a string the scorer has to guess about.

**The eleven items**

- **Request.** Pins down what the agent is told at the start. Without it, the alert drifts between scenarios and a giveaway can slip in. If the alert's service always matches the root cause's, the alert hands over half the answer.
- **Environment.** Pins down what a scenario contains. Without it, two scenarios on the same fault aren't comparable, and M1-03 has nothing to implement. M0-03's time to first symptom informs the warmup.
- **Stopping criteria.** Pins down when a run ends. Without numeric budgets, a confused agent runs until your spend cap stops it.
- **Result.** Pins down what the agent hands back. Without an evidence format that quotes rather than paraphrases, M1-06 can't check citations mechanically.
- **Taxonomy.** Pins down the categories a root cause can fall into. Grace et al. recommend testing where a behavior should not occur as well as where it should; without `no_fault` scenarios, an agent that always blames something is never penalized.
- **Scoring.** Pins down correct, partially correct, and wrong, and which count as a pass. Without it, every pass rate is arguable after the fact.
- **Comparison rule.** Pins down how two runs are compared before you have a result you're hoping for. See below.
- **Split rule.** Pins down which faults the system may ever be tuned on. Without held-out faults, a high score could mean it learned which symptoms go with which flag. M1-08 applies it.
- **Validity.** Pins down what counts as the label leaking. *Label leakage* is any trace of the answer in what the agent can see that a real incident wouldn't contain, such as a span event naming the flag. Zhu et al.'s checklist asks that agents be isolated from the ground truth (item T.5) and that benchmarks report how trivial agents score. The canary is a trivial agent built to cheat: no model, just a search for the answer. If it solves a scenario, that scenario measures lookup, not diagnosis.
- **Headroom.** Pins down the pass@1 range the baseline must land in. Improvements show up only on scenarios that fail, and regressions only on scenarios that pass. A baseline at 90% leaves little room to show a gain (Grace et al. call the limit saturation), and one at 10% has almost nothing to break.
- **Prior work.** Pins down what this eval borrows from AIOpsLab and OpenRCA and where it differs. Without it, a reader can't tell what's new.

**Paired comparisons.** Both runs face the same scenarios, so compare them scenario by scenario: each scenario's pass rate in run B minus its rate in run A, with the interval on the mean of those differences. A hard scenario is hard for both runs, and subtracting cancels it; Miller describes pairing as a "free" reduction in variance. M1-07 works the numbers. The rule's second part catches what an average hides: at k = 5, a scenario that falls from 4 or 5 passes to 0 or 1 is a regression even when gains elsewhere cancel it.

**Watch out for**

- Writing the spec to fit the agent you expect to build. The point of writing it now is that no agent exists yet to bias it.
- M1-01 asks for at least two design changes from the readings in this ADR, each linked to its reading-log entry. Note them as you decide, not afterward.

**Why**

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

**References**

- Grace et al., Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- JSON Schema, current specification: https://json-schema.org/specification
- Understanding JSON Schema, object keywords: https://json-schema.org/understanding-json-schema/reference/object
- Understanding JSON Schema, enum: https://json-schema.org/understanding-json-schema/reference/enum
- Python jsonschema library: https://python-jsonschema.readthedocs.io/en/stable/
- Zhu et al., Establishing Best Practices for Building Rigorous Agentic Benchmarks: https://arxiv.org/abs/2507.02825
- Miller, Adding Error Bars to Evals: https://arxiv.org/abs/2411.00640


### [M1-03] Build the scenario generator with snapshot capture

*build, eval · 8 h · blocked by M1-02, M0-02, M0-06*

**Background**

**What a scenario is made of.** A scenario is three things: the alert the agent starts from, the label it's graded against, and a snapshot of the telemetry it investigates. This card builds the machinery that produces them, plus two pieces that make them trustworthy: a scrub that removes the answer from the telemetry, and a canary that tries to find it anyway.

**Record once, query many times.** The live demo never repeats itself. The load generator's traffic is random, so flipping the same flag twice gives different telemetry. A snapshot freezes one occurrence: the raw traces, metric series, and logs for the observation window. The replay backend answers queries by filtering that stored data. Every trial of every run then sees the same evidence, so differences between trials (pass^k in M1-07) come from the agent rather than the environment, and CI can run without the demo. Store raw data, not answers to the queries you expect: the agent will ask questions the generator didn't. M1-04's tools run against both backends through one interface.

**Why the fault's name has to go.** M0-03 found where the telemetry names the flag. For reference, OpenTelemetry's semantic conventions define a `feature_flag.evaluation` event whose required attribute, `feature_flag.key`, is the flag's name, with further attributes for the variant and provider. Confirm what your pinned version actually emits. If any of it reaches the agent, the agent can read the answer instead of working it out.

**Why scrub at the collector.** Every service sends telemetry to the demo's Collector, which forwards it to Jaeger, Prometheus, and OpenSearch. Remove the names there and the backends never store them, so everything downstream is clean: live queries, the snapshot copied from them, replay of that snapshot, and the stack M6-01 runs. Scrub anywhere later and the world splits in two. Clean the snapshot instead and live queries still show the names, so live and replay disagree. Clean in the tools instead and every new path (M2-03's Model Context Protocol server, M2-07's retrieval tool) needs its own scrub.

**The processors that can do it.** A Collector pipeline runs receivers, then processors in the order listed, then exporters. Three processors in the contrib distribution are relevant:

- **transform** runs statements in OTTL, the OpenTelemetry Transformation Language, against a context such as `span`, `spanevent`, `log`, or `datapoint`. Functions like `delete_key`, `delete_matching_keys`, and `replace_pattern` remove an attribute or rewrite part of a string such as `log.body`. It's marked stable.
- **filter** drops whole items, individual span events included, when an OTTL condition matches. It's marked alpha, and its configuration style changed in v0.146.0.
- **attributes** applies actions such as `delete` (by key or regex pattern) to span, log, and datapoint attributes. Its README marks it superseded by transform and describes no way to reach span event attributes or log bodies.

**How the demo layers collector config.** The demo merges several config files in order and applies `src/otel-collector/otelcol-config-extras.yml` last. Objects merge but arrays are replaced, so adding a processor to a pipeline means restating that pipeline's whole `processors` list. If you restate the traces pipeline's `exporters`, keep the `span_metrics` connector: the docs warn the collector crashes without it. Keep your overlay in `config/collector-scrub.yaml` and have `scripts/demo.sh` install it as the extras file.

**The canary.** It's a cheater with no model. It searches everything the replay backend can return for flag names and the other leaks in your inventory, and submits whatever it finds. Zhu et al. ask benchmarks to report how trivial agents score; this one is built to win, and the scrub works only if it can't.

**Watch out for**

- A canary that has never found anything proves nothing. Run it once on a deliberately unscrubbed capture and watch it succeed.
- Prefer removing or rewriting attributes and events to dropping spans: the filter README warns that a dropped span orphans its children and the logs that reference it.
- Removing attributes from metric datapoints can leave two series with the same identity. The attributes processor's README warns of this, since it doesn't re-aggregate.
- Variant names and values can leak as surely as keys.
- Replay has no "now". A query relative to the wall clock returns nothing from a snapshot, so store absolute timestamps.
- Processor syntax depends on the Collector version your pinned demo ships. Read the processor docs at that version, not at `main`.
- The extras file's path, its merge behavior, and the `span_metrics` requirement were checked against the demo docs in December 2026. Confirm them at the tag you pin.

**Why**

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

**References**

- Demo Docker deployment, including collector config layering: https://opentelemetry.io/docs/demo/docker-deployment/
- Collector configuration and pipelines: https://opentelemetry.io/docs/collector/configuration/
- Transform processor: https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/transformprocessor/README.md
- Filter processor: https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/filterprocessor/README.md
- Attributes processor: https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/attributesprocessor/README.md
- OTTL functions: https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/pkg/ottl/ottlfuncs/README.md
- Semantic conventions for feature flag events: https://opentelemetry.io/docs/specs/semconv/feature-flags/feature-flags-events/
- Zhu et al., Establishing Best Practices for Building Rigorous Agentic Benchmarks: https://arxiv.org/abs/2507.02825


### [M1-04] Add v0 telemetry tools

*build · 2 h · blocked by M1-03*

**Background**

**Tools are an interface for a model.** A tool is declared to the model as a name, a description, and a JSON Schema for its input; M1-05 covers how calls flow through the loop. This card is about what the tools offer. Anthropic's guide to writing tools for agents argues for designing tools around the agent rather than wrapping an API one endpoint at a time: a few well-chosen tools, descriptions written the way you'd brief a new colleague, and parameter names that can't be misread (its example is `user_id` rather than `user`). The four v0 tools follow that shape: one for finding your way around (`list_services`) and one per signal, each turning a question into the backend queries your M0-02 probe already makes.

**Thin, but honest.** M2-03 moves these tools behind an MCP (Model Context Protocol) server, reuses their schemas, and is where result shaping gets written by hand. So v0 stays thin: no summaries, no ranking. Honesty isn't optional, though. A tool that hides what it dropped, or quietly reads a different time range than the model asked for, produces wrong investigations that look like the model's fault.

**Explicit time bounds.** Every tool takes a start and an end. Snapshots live in the past: a tool that defaults to "the last 15 minutes" returns nothing in replay and different data every time it runs live. Explicit bounds also make each call reproducible from the run log, which helps M1-06's evidence check. The alert's time window gives the agent its first bounds. Pick one timestamp format, state it in the schema description, and reject anything else with an error that shows the expected form.

**Result limits and truncation.** Telemetry is large, and every tool result is resent on every later step (M1-05), so a limit protects both the context window and the bill. A silent limit is worse than none: a model shown 10 error logs out of 10,000 reasons as if there were 10. Say what was left out and how to narrow the query, for example "Showing 50 of 1,240 matching log lines. Narrow the time window or filter by severity." Anthropic's guide recommends pagination, filtering, or truncation with sensible defaults, and steering the agent with instructions when you truncate. It notes that Claude Code caps a tool response at 25,000 tokens by default, a useful sense of scale.

Each backend has its own limits. OpenSearch's search returns 10 hits unless you set `size`, so you get truncation whether you asked for it or not; its `hits.total` reports how many documents matched, counted exactly up to 10,000 by default. Prometheus's query endpoints accept a `limit` on returned series and a `timeout`. Confirm both at the versions you pinned.

**Read-only by construction.** No tool may change the environment, and that's harder to check than it sounds. Prometheus has admin endpoints that delete series (off unless started with `--web.enable-admin-api`). OpenSearch accepts `POST` for searches, so the HTTP method doesn't tell a read from a write. And the flag service is where faults live. Allowlist the exact query endpoints each backend adapter may call, and keep any flag client out of agent code entirely.

**Watch out for**

- The model reads your error text. "Unknown service `cart-svc`; call `list_services` for valid names" gets a correct retry; a stack trace doesn't.
- The same service may be named differently in each backend. Settle on one name in `list_services` and map it in the adapters.
- No flag name in any tool name, description, schema, or example. M3-02 extends the leak test to tool schemas, so start clean.
- Make citations easy. Include the identifiers (trace IDs, timestamps) that let a cited excerpt be found again in the snapshot.

**Why**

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

**References**

- Anthropic, Writing effective tools for agents: https://www.anthropic.com/engineering/writing-tools-for-agents
- Prometheus HTTP API: https://prometheus.io/docs/prometheus/latest/querying/api/
- OpenSearch search API: https://docs.opensearch.org/latest/api-reference/search-apis/search/
- Understanding JSON Schema, object keywords: https://json-schema.org/understanding-json-schema/reference/object


### [M1-05] Build the agent loop from scratch

*build, by-hand · 10 h · blocked by M1-04, M0-04*

> [!IMPORTANT]
> **Implement by hand.** Write the loop, message assembly, tool dispatch, budget enforcement, and result validation yourself. Agents may write the stub model client, test fixtures, and the CLI wrapper. Why: this is the core of what the project claims you understand, and interviewers will ask you to build exactly this without an agent.

**Background**

**What an agent loop is.** An agent is a model in a loop with tools. Each turn you send the model the conversation so far and the list of tools it may call. It answers with text, or with one or more tool calls. You run the tools, append their results to the conversation, and call the model again. The loop ends when the model is done or when you stop it. Every agent framework is built on this cycle; this card is about seeing it without one.

**Tool calling, mechanically.** You declare a tool to the model as a name, a description, and a JSON Schema for its input. The description is a prompt: the model picks tools by reading it, so write it for the model. When the model wants a tool, its response carries a tool-call block with an ID, the tool's name, and arguments. On Anthropic's API that's a `tool_use` block, and the response's stop reason is `tool_use`; on OpenAI's it's a `function_call` item with a `call_id`. You answer with a result that references the same ID. A tool that fails still owes the model a result: send the error back as the result, flagged as an error (`is_error` on Anthropic's API), so the model can read it and try something else. Arguments are model output, so validate them before you dispatch.

**Ending the run on your terms.** "The model stopped calling tools" is a weak way to finish, because you can't validate prose. Plumb gives the model a `submit_result` tool whose input schema is the M1-02 result schema instead, so the answer arrives as structured data you can validate and score. The other exits are the budgets: a step limit and a token limit, checked every turn, so a confused model can't run forever.

**Where the cost goes.** Model APIs are stateless, so every call resends the whole conversation. Input grows with each step, and a ten-step investigation pays for its first observation ten times. That's why the M0-04 cost log separates cached input from fresh input, and why M2-05 later has to manage context. Take token counts from the usage the API reports on each response; don't estimate them.

**The run log is the real output.** Later cards read these logs: the scorers grade them, M1-10 reads them as transcripts, M2-02's traces are checked against them, and M4-07 trains on them. Write one JSON object per line (JSON Lines), and append as you go so a crash leaves a usable partial log. Record enough to reconstruct the run without rerunning it: every message, tool call, result, token count, and cost.

**Questions to settle before you write code.** What happens when the model calls two tools in one turn? Does a tool error count against the step budget? What does the model see when its submission fails validation? Is a run that hits the budget in the middle of a tool call logged the same way as one that ends cleanly? Your answers belong in the tests.

**Why**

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

**References**

- Anthropic tool use: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- Handling tool calls and tool errors: https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
- OpenAI function calling: https://developers.openai.com/api/docs/guides/function-calling
- JSON Lines: https://jsonlines.org/


### [M1-06] Write the scorers

*eval, by-hand · 5 h · blocked by M1-02, M1-03*

> [!IMPORTANT]
> **Implement by hand.** Write the outcome scorer, the evidence check, and the judge rubric yourself. Agents may write schema plumbing and test fixtures. Why: if an agent writes both the system and the code that grades it, their mistakes can line up, and the evals stop catching the agent's errors.

**Background**

**Three graders, three questions.** In Grace et al.'s terms, a grader is logic that scores one aspect of a trial, and graders are code-based, model-based, or human. This card builds two code-based graders and one model-based one; M1-09 brings in the human. The outcome scorer asks whether the result matches the label. The explanation judge asks whether the reasoning supports the conclusion. The evidence check asks whether what the agent cited is real.

**Why the outcome scorer must be deterministic.** Every headline number rests on it: pass@1, pass^k, the paired difference, the collapse rule, and M5-03's CI gate. A scorer that can give two answers for the same result adds noise exactly where M1-07 is trying to detect a difference. Because M1-02 made the result structured, the comparison can be plain code: cheap, reproducible, and runnable on saved results. Grace et al. name the price of code-based graders: they're brittle to valid variations. The hard part is deciding in advance which variations are valid.

**LLM-as-judge.** Zheng et al. studied using a strong model to grade other models' answers in three forms: pairwise comparison, single-answer grading, and reference-guided grading, where the judge also sees a reference solution. They catalog its biases: position (favoring an answer for where it appears), verbosity (favoring longer answers), self-enhancement (favoring answers from its own model), and being misled by the answer it's grading even on problems it could solve itself. Plumb's judge grades one answer at a time, and a reference exists, since you know the label and hold the snapshot. Each bias becomes a design question. Does a long, confident explanation score higher than a short, correct one? Is the judge the same model as the agent?

**Rubric design.** A rubric turns "good reasoning" into criteria that a reader can apply to a transcript and get the same answer twice. Good criteria are observable in the run log, separate from each other, and come with a description of what passes and what fails at the boundary. Grace et al. suggest giving the judge an "Unknown" option so it doesn't invent a verdict, and grading each dimension separately. Expect the rubric to change: M1-09 measures it against your own labels and revises it.

**Structured verdicts.** The judge returns JSON that validates against a schema. A malformed verdict then fails loudly instead of being parsed into a guess. Per-criterion scores let M1-09 see which criterion you and the judge disagree on. Storing the prompt version with every score keeps scores from different rubric versions from being averaged together.

**What the evidence check protects against.** A model can write a log line that looks exactly like one the system would emit, with a plausible timestamp and error code, that never existed. A fabricated citation can persuade a judge or a hurried human; it can't survive a lookup in the snapshot. The check matters beyond this card: M4-06 optimizes against the outcome scorer plus this check, so an optimizer can't learn to invent support, and M4-07 trains only on runs that pass it.

**Questions to settle before you write code**

- What makes a result partially correct, and does a partial count toward pass@1?
- How is a `no_fault` scenario scored when the agent names a cause, and a faulty one when it reports none?
- What does "exists in the snapshot" mean: an exact substring, a match after normalizing whitespace, or the cited query rerun against replay? What about an excerpt the tool truncated?
- Does the check stop at existence, or also ask whether the evidence comes from the service and window the claim is about?
- What does the judge see: the result alone, the full transcript, the label, the snapshot?
- What happens when the judge's output fails its schema?

**Why**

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

**References**

- Zheng et al., Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena: https://arxiv.org/abs/2306.05685
- Grace et al., Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Python jsonschema library: https://python-jsonschema.readthedocs.io/en/stable/


### [M1-07] Build the eval runner and report

*eval · 5 h · blocked by M1-05, M1-06*

**Background**

**What the runner does.** It runs every scenario in a suite several times, scores each trial with the M1-06 scorers, and turns the scores into a report. Keep two letters apart. The CLI's `--k` is the number of trials per scenario, which the formulas call n. The k inside pass@k is how many of those trials you imagine drawing. With `--k 5` you can report pass@k and pass^k for any k from 1 to 5.

**pass@k and pass^k.** Chen et al. used pass@k to evaluate code generation: the chance that at least one of k attempts succeeds. Plugging the observed pass rate into 1 - (1 - p)^k is biased (they show it underestimates), so they give an unbiased estimator over n samples with c correct: 1 - C(n-c, k) / C(n, k). Yao et al.'s τ-bench introduced pass^k, the chance that all k trials succeed, estimated as C(c, k) / C(n, k). Both are averaged over scenarios. pass@k asks whether the agent can find the answer at all; pass^k asks whether it finds it every time, which is what a system that runs unattended needs.

**A worked example.** One scenario, n = 5 trials, c = 3 passes.

- pass@1 = 1 - C(2,1)/C(5,1) = 1 - 2/5 = 0.6. At k = 1 both metrics reduce to c/n.
- pass@3 = 1 - C(2,3)/C(5,3) = 1 - 0/10 = 1.0. There are only two failures, so any three trials include a pass.
- pass^3 = C(3,3)/C(5,3) = 1/10 = 0.1. Of the ten ways to choose three of the five trials, one is all passes.

The estimators count subsets of the trials you actually ran, so don't substitute 0.6 cubed (0.216). This scenario adds 0.6 to the pass@1 average but only 0.1 to the pass^3 average, and that gap is the agent's inconsistency.

**Intervals by bootstrap.** The bootstrap estimates uncertainty by resampling: draw as many scenarios as you have, with replacement, recompute pass@1, repeat thousands of times, and read off the 2.5th and 97.5th percentiles. Resample scenarios, not trials. Trials of one scenario share its difficulty, so they aren't independent evidence; Miller makes the same point about eval questions that come in groups, where naive standard errors come out too small. SciPy's `scipy.stats.bootstrap` does the resampling if you'd rather not write it, though its default interval method is BCa, so it won't exactly match the percentile intervals below. Fix and record the seed so an interval can be reproduced.

**Why compare scenario by scenario.** Most of the width of one run's interval comes from scenarios differing in difficulty, and two runs on the same scenarios share that spread. Pairing cancels it. Take ten scenarios. Run A's per-scenario pass rates are 1, 1, 0.8, 0.8, 0.6, 0.4, 0.2, 0.2, 0, 0: pass@1 50%, bootstrap interval about 28% to 74%. Run B gains one trial in five on five of them: pass@1 60%, interval about 40% to 80%. The intervals overlap almost entirely. But the ten paired differences are all 0 or +0.2, and the paired interval runs from about +4 to +16 points. B is better, and only the paired view can say so.

**Why the rule has two parts.** Now let two of ten scenarios fall from 5 of 5 to 0 of 5, with nothing else changed. The mean paired difference is -20 points, but about one resample in nine draws neither collapsed scenario, so the paired interval runs from about -50 to 0 and doesn't lie entirely below zero. The collapse rule catches it. That's the case your acceptance test builds, and every later comparison (M2-04, M3-03, M4-05, and the table M5-03's gate posts on pull requests) runs through this command.

**Watch out for**

- `math.comb(n, k)` returns 0 when k > n, which is what the estimator needs when there are fewer failures than k. Check the edge cases by hand anyway.
- Trials must be independent. Grace et al. warn that state left over between trials can correlate failures or inflate scores.
- Concurrency changes latency. Record it with the run configuration, and compare latency only between runs at the same concurrency.
- A p90 over a few dozen runs rests on a handful of values. Report it, but don't read meaning into small changes.

**Why**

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

**References**

- Chen et al., Evaluating Large Language Models Trained on Code: https://arxiv.org/abs/2107.03374
- Yao et al., τ-bench: https://arxiv.org/abs/2406.12045
- Miller, Adding Error Bars to Evals: https://arxiv.org/abs/2411.00640
- scipy.stats.bootstrap: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html
- Python math.comb: https://docs.python.org/3.12/library/math.html
- Grace et al., Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents


### [M1-08] Tune difficulty, expand the set, and freeze the held-out faults

*eval · 8 h · blocked by M1-07*

**Background**

**What each split is for.** Nothing is trained in M1, but later cards fit things to data. M4-06 optimizes prompts on train and selects on dev, M4-07 finetunes on train, M4-08 derives routes from dev, and every pull request runs dev. So the names keep their machine-learning meaning. Train is what you may fit to freely. Dev is what you check decisions against; every use spends a little of its independence, so it slowly stops being an unbiased check. Test is what you check once, in M4-09, after every decision is made.

**Why hold out whole faults.** If the test split held only new scenarios on faults already seen, every later lever could score well by learning that a pattern of symptoms goes with a particular flag. A prompt optimizer would find the association, a finetune would memorize it, and a runbook could write it down. Scores would rise while diagnosis stood still. A fault that never appears in train or dev asks the question you care about: can the agent diagnose a failure it has never seen? Kapoor et al. state the principle in their section on shortcuts: the more general the agent is meant to be, the more the held-out set should differ from the training set, and for a domain-general agent that means held-out tasks. Reporting seen and unseen faults separately turns the gap between them into a measure of memorization.

**Choosing which faults.** Spread them across failure categories, so the test split isn't a test of one kind of failure. Decide what happens when a category's only fault is held out: the category is unseen too, which is a harder and different claim. A combined-fault scenario that includes a held-out fault goes to test.

**Seeded and frozen.** A seeded split assigns scenarios with a fixed random seed. That makes the assignment reproducible and, as important, takes it out of your hands: fix the seed before you look and you can't reroll until the test split looks easy. Python's docs warn that most of the `random` module's algorithms may change between Python versions, so the committed `splits.toml`, not the seed, is the record. Freezing means a SHA-256 checksum of every test file, checked in CI (`hashlib.file_digest` reads a file straight into one). Any change, even recompressing a snapshot, fails the build, because a test set that changes quietly can't be compared with itself.

**Why test is touched rarely.** Each time you look at a test result and change something because of it, information from the test split flows into the system, and test becomes another dev set. That's why `--final` exists and every use is logged, and why the workflow rules keep test scenarios and held-out faults out of everything until M4-09: M2-06's corpus, M3-06's and M3-07's suites, M5-04's new cases, and M6-04's scheduled faults all draw on seen faults only.

**Tuning before expanding.** Fix headroom on the pilot before generating sixty scenarios from a recipe that turns out too easy. Every lever in the first task (severity, combined faults, quiet periods, window length) changes the recipe, not the agent.

**Watch out for**

- Tuning difficulty is itself fitting to the agent. Do it on train and dev scenarios, finish before the freeze, and don't revisit it.
- Stratify within the seeded split, so each split gets a share of each category and of `no_fault`.
- Eight unseen-fault scenarios give a wide interval. M4-02 works out what the test split can resolve; don't try to settle that here.
- Run the canary and leak test over every new scenario before it's split.

**Why**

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

**References**

- Kapoor et al., AI Agents That Matter (section 5, shortcuts and holdouts): https://arxiv.org/abs/2407.01502
- Python random, notes on reproducibility: https://docs.python.org/3/library/random.html
- Python hashlib: https://docs.python.org/3/library/hashlib.html


### [M1-09] Calibrate the judge against your own labels

*eval · 6 h · blocked by M1-08*

**Background**

**What calibration means here.** M1-06's judge grades explanations. Before its verdict goes anywhere near a pass rate, you measure how often it agrees with a person who has read the transcript: you. Grace et al. recommend calibrating model graders against human judgment this way, and Zheng et al. measured LLM judges against human preferences. Your labels are the reference, so make them carefully.

**Why raw agreement isn't enough.** Raw agreement is the share of runs where you and the judge give the same verdict. It overstates agreement when one label dominates, because two raters who mostly say "pass" agree often by chance. Cohen's kappa corrects for this: κ = (p_o - p_e) / (1 - p_e), where p_o is the observed agreement and p_e is the agreement expected if each rater labeled at random with their own label frequencies. κ = 1 is perfect agreement; 0 is chance.

A worked example with 40 runs:

- You pass 36 and fail 4. A judge that says "pass" to everything agrees with you on 36 of 40, so raw agreement is 90%. Chance agreement is 0.9 × 1.0 + 0.1 × 0 = 0.90, so κ = (0.90 - 0.90) / (1 - 0.90) = 0. The judge adds nothing.
- Same labels from you. A judge that passes 38, agreeing with you on 35 passes and 1 failure, also has 90% raw agreement. Chance agreement is 0.9 × 0.95 + 0.1 × 0.05 = 0.86, so κ = 0.04 / 0.14 ≈ 0.29.
- On a balanced sample, 20 passes and 20 failures each, agreeing on 18 of each, raw agreement is again 90%. Chance agreement is 0.5, and κ = 0.8.

Same raw agreement, three different judges. Kappa also depends on how lopsided the sample is, so report the label mix with it.

**Stratified sampling.** Stratifying divides the runs into groups first (here, by outcome) and samples from each, so every group is represented by design rather than by luck. Without it, the rarer outcome might appear a handful of times, and the judge's behavior on it would be a guess. The cap of two runs per scenario keeps one scenario's quirks from standing in for the whole set.

**Why a held-back sample.** Revising the rubric on the runs you measured fits it to them: each change that fixes a disagreement on those runs raises agreement on them, whether or not it generalizes. It's M1-08's train and test problem at small scale. The fresh sample, untouched during revision, is where the final judge version is measured, once. Thirty-odd runs give a wide interval, which is why the bootstrap interval is reported with κ.

**Your own labels drift.** Shankar et al. call this criteria drift: people need criteria to grade outputs, but grading outputs changes the criteria. In their study, participants added criteria after seeing new kinds of bad output and reinterpreted existing ones to fit what the model did. Expect the same while you label. Write your criteria down before you start, label in random order, record each change, and relabel early runs if a criterion moved.

**Watch out for**

- Seeing the judge's verdict before labeling a run anchors you to it. Label blind, as the task says.
- Disagreements are data. Sort them in `notebook/judge-disagreements.md` by cause: a gap in the rubric, one of the judge biases Zheng et al. describe, or your own inconsistency.
- Revising the judge after the held-back measurement makes that measurement stale. Measuring again needs another fresh sample.

**Why**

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

**References**

- scikit-learn cohen_kappa_score (definition and Cohen 1960 citation): https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html
- Shankar et al., Who Validates the Validators?: https://arxiv.org/abs/2404.12272
- Zheng et al., Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena: https://arxiv.org/abs/2306.05685
- Grace et al., Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- scipy.stats.bootstrap: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html


### [M1-10] Read the failed runs and name the failure modes

*eval · 5 h · blocked by M1-08*

**Background**

**Reading before counting.** Scores say how often the agent fails, not why. Grace et al. are blunt that you won't know whether your graders work unless you read the transcripts and grades from many trials. This card turns the same habit on the agent. The method comes from qualitative research, where it's called coding, and it has two steps.

**Open coding: one note per run, before any categories.** Read a run end to end and write one line, in your own words, about what went wrong. Don't decide what kind of failure it is yet. Start with categories and you'll find the failures you expected, and the syllabus becomes the taxonomy. Husain and Shankar's guide to error analysis likens this step to journaling, and recommends noting the first thing that went wrong in each trace, since an early mistake tends to cause the later ones. A run that queried the wrong service and then misread a metric failed at the query.

**Axial coding: grouping the notes.** Once every run has a note, sort the notes into groups that share a cause, name each group, and define it sharply enough that someone else would sort a new note the same way. Then count. The counts are what make the list useful: a mode behind a third of the failures outranks one behind two runs, however interesting those two are. Cemri et al. built a taxonomy of multi-agent failures this way, using grounded theory with open coding and continuing until theoretical saturation, the point where new traces stop producing new modes. Saturation tells you the list of modes is stable, not that you can stop reading: the counts need every run the task names.

**Passing runs matter too.** A right answer reached for the wrong reason, such as a guess from the alert or a claim the cited evidence doesn't support, is a failure the outcome scorer can't see. M1-06's judge is meant to catch these; reading passing runs tells you whether it does.

**Two taxonomies, not one.** M1-02's categories sort what was injected. These modes sort what the agent did. Scenarios in one fault category can fail in many different ways, and M2's order should follow the modes.

**Where the list goes.** M2-03 and M2-06 wait on this card, M2-09 relabels failed runs with these modes to see which shares moved, and M5-04's triage tags every new failure with one. Write definitions good enough to reuse.

**Watch out for**

- Grouping as you go. Finish the notes first; early categories bend every later note to fit them.
- Modes named for fault categories ("fails on memory faults") rather than for what the agent did.
- Reading only the memorable failures. Past 60, sample at random across scenarios, as the task says.
- Writing predictions for M2 after seeing M2 results. Commit them now; M2-09 checks them.

**Why**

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

**References**

- Grace et al., Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Husain and Shankar, Why is error analysis so important in AI evals, and how is it performed?: https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html
- Cemri et al., Why Do Multi-Agent LLM Systems Fail? (section 3, grounded theory): https://arxiv.org/abs/2503.13657


### [M1-11] Notebook 1: the baseline

*write · 3 h · blocked by M1-09, M1-10*

**Background**

**Who reads it.** An engineer or hiring manager who has never seen the repo and won't open it. They know what an LLM is, and probably not what pass^k is. Google's technical writing course frames documentation as the gap between what readers need and what they already know, and warns about the curse of knowledge: your familiarity makes you skip steps a newcomer needs. Define each metric in a sentence the first time it appears.

**What makes a baseline write-up good.** The result comes first: what the agent does, what it was asked, and how often it succeeded, before any method. Every number carries its interval and links to the committed report it came from; a bare point estimate invites over-reading. Say what the baseline can't tell yet (seen faults only, a split of a few dozen scenarios) instead of leaving readers to guess. Choose failure examples by the M1-10 counts, so they represent the modes in proportion rather than being the most entertaining.

**A suggested structure**

1. The setup in one paragraph: the demo, injected faults, the scrub, and what the agent submits.
2. The results table: pass@1 with its interval, pass^k, cost and latency per investigation, budget-exhaustion rate, with k and the number of scenarios.
3. The failure modes with counts, and three examples with run IDs.
4. What surprised you.
5. The hypotheses M2 will test, each tied to a failure mode.

**Publish it early.** Simon Willison's advice is to write about your projects as part of finishing them, and to drop the idea that a post must be original to be worth publishing. A baseline is that kind of post, and it puts the project in public long before the case study.

**Pitfalls**

- Burying the result under method.
- Numbers without links, or a pass rate without k and the number of scenarios.
- Hypotheses that can't fail. Each should name a metric and the direction you expect.

**How it's used.** M7-02 assembles the case study from these entries, and M2-09 is where these hypotheses meet the M2 results.

**Why**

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

**References**

- Google technical writing, Audience: https://developers.google.com/tech-writing/one/audience
- Simon Willison, What to blog about: https://simonwillison.net/2022/Nov/6/what-to-blog-about/
- Miller, Adding Error Bars to Evals: https://arxiv.org/abs/2411.00640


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

**Background**

**The lectures.** This card covers four CS 329Z lectures from weeks 2 to 4 of the course: *Retrieval-Augmented Generation (RAG)*, *Tool Use & Function Calling*, *Agent Design Patterns & Scaffolds*, and *Agent Memory Architectures*. Each links slides and a video and lists its own readings, which are optional here. The lecture in between, *Frameworks & Orchestration*, belongs to M3-01. The schedule is marked tentative, so check the links when you start.

**How to read for this project.** Once you have the M1-10 failure-mode counts, keep them open: they say what M2 has to fix. The "one change to this project" in each log entry should name a card: M2-03 (the tool server), M2-05 (the context assembler), or M2-06 and M2-07 (the corpus and retrieval).

**What each source is for**

- **RAG** runs the retrieval pipeline end to end: indexing, retrievers from BM25 and dense retrieval to hybrid search, reranking, agentic RAG, and common failure modes. It's the background for M2-07. When it reaches failure modes, sort them into retriever failures and generator failures, because M2-08 has to tell the two apart.
- **Tool Use & Function Calling** covers how models learn to use tools, the move from REST APIs to function calling to MCP, and how tool use is evaluated. Read it for M2-03: what makes a tool easy to call correctly, and what mistakes models make with tools.
- **Agent Design Patterns & Scaffolds** covers workflows versus agents, reasoning-and-acting patterns (ReAct, Reflexion, CodeAct, ReWOO), and context-management patterns: event logs, compaction, observation masking, and context isolation. That last group is the vocabulary of M2-05.
- **Agent Memory Architectures** covers four kinds of memory (working, episodic, semantic, procedural) and patterns such as tiered hierarchies like MemGPT and memory maintenance. Read it against M2-06: the runbooks and past-investigation summaries are a long-term memory you write by hand. Ask which kind each document is, and what maintenance means when the demo version changes.
- **Rajasekaran et al., *Effective Context Engineering for AI Agents*** (Anthropic, 2025) covers context rot and the model's attention budget, system prompts, tool design, just-in-time retrieval, and long-horizon techniques: compaction, structured note-taking, and sub-agents. The schedule lists it under *LLMs for Builders*, M1-01's lecture, but its long-horizon section is what M2-05 builds. Note which techniques fit an investigation of a few dozen steps.
- **Schluntz & Zhang, *Building Effective AI Agents*** (Anthropic, 2024) separates workflows, where code fixes the path, from agents, where the model directs its own steps, and then walks through common patterns. Its appendix on prompt engineering your tools bears directly on M2-03's tool descriptions and result shaping. Decide which side of that line a Plumb investigation sits on.
- **The Model Context Protocol specification** is what M2-03 and M2-04 build on. A revision is named for the date of its last backward-incompatible change (`YYYY-MM-DD`) and is marked draft, current, or final. The Tool Use lecture's reading list links revision 2025-06-18. The current revision, 2026-07-28, removed the `initialize` handshake and protocol-level sessions: each request carries its protocol version in `_meta`, and servers answer `server/discover`. The official Python SDK's v2 line implements 2026-07-28 and still talks to older peers; v1.x is in maintenance. Pin the SDK first, then read the revision it targets.

**The checklist.** `docs/mcp-checklist.md` is the contract M2-03's tests are written against. An agent writes the tests from it, so each item needs the rule, the spec section it comes from (linked at your revision), and a behavior a test can observe. Answer from the spec: what `tools/list` returns and whether its order must be stable, what a successful `tools/call` result contains, which failures are JSON-RPC error responses and which are results flagged `isError`, what a stdio server may write to stdout and stderr, and what happens on a version mismatch. The versioning, stdio transport, and tools pages cover most of it.

**Watch out for**

- The revisions disagree about errors. 2025-06-18 lists invalid arguments as a protocol error; from 2025-11-25 on, input validation failures are tool execution errors. A checklist written from the course's revision would be wrong in exactly the cases M2-03 tests. Read the changelogs between the two revisions.
- Examples written for SDK v1 use names that v2 removed. Check snippets against the docs for your pinned version.

**Why**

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
- Rajasekaran et al., Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Schluntz & Zhang, Building effective agents: https://www.anthropic.com/engineering/building-effective-agents
- MCP versioning: https://modelcontextprotocol.io/specification/versioning
- MCP 2026-07-28 key changes: https://modelcontextprotocol.io/specification/2026-07-28/changelog
- MCP 2025-11-25 key changes: https://modelcontextprotocol.io/specification/2025-11-25/changelog
- MCP tools (2026-07-28): https://modelcontextprotocol.io/specification/2026-07-28/server/tools
- MCP Python SDK protocol versions: https://py.sdk.modelcontextprotocol.io/protocol-versions/


### [M2-02] Instrument the agent with OpenTelemetry

*build · 2 h · blocked by M1-05*

**Background**

**Your agent as a traced service.** Since M0-02 you've read traces of the demo's services. This card makes the agent one more traced service, so an investigation appears in Jaeger as a trace, next to the requests it investigates. The M1-05 run log stays the record of truth. The trace is the operational view of the same run: which step was slow, which call was expensive, where it failed. M6-04 builds its dashboard from these spans, and after M2-04 they show what the protocol hop adds to each tool call.

**Parent and child spans.** Every span carries its trace's ID, its own span ID, and its parent's ID. The span with no parent is the root and covers the whole operation. For an agent run the natural tree is the investigation as root, one child per loop step, and under each step one span for the model call and one per tool call. Two tool calls in the same step are siblings.

In the Python SDK you rarely set parents by hand. `tracer.start_as_current_span()`, used as a context manager, makes the new span current, and any span started inside that `with` block becomes its child. If your spans nest the way your loop nests, the tree comes out right. `start_span()` creates a span without making it current, for concurrent work. Record facts with `set_attribute()`, and mark failures with `set_status()` and `record_exception()`. Span kind says what the work is: a model API call is an outgoing remote call (CLIENT), and a loop step is in-process work (INTERNAL).

**Wiring it up.** At startup, create a `TracerProvider` with a `Resource` that sets `service.name`, add a `BatchSpanProcessor` around an OTLP span exporter (there are HTTP and gRPC packages), and register it. Then call `trace.get_tracer()` wherever you create spans. Point the exporter at the demo's Collector, which already receives OTLP and forwards traces to Jaeger. `ConsoleSpanExporter` prints spans while you debug.

**The GenAI semantic conventions.** OpenTelemetry defines standard span names and attributes for generative AI, so tools can read agent traces without custom parsing. The conventions now live in their own repository (the old page on opentelemetry.io only points there), and they're marked Development, so names can still change. Record the version you followed. The parts you need:

- An agent span with operation `invoke_agent`.
- One inference span per model call, named from the operation and the model, with `gen_ai.provider.name` (`anthropic` for Anthropic), `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens`, and `gen_ai.usage.cache_write.input_tokens`.
- One tool span per call, `execute_tool` plus the tool name, with `gen_ai.tool.name` and `gen_ai.tool.call.id`.

The attribute registry has nothing for dollar cost, a loop step, result size, or truncation. Those go under your own prefix and into the pull request's list of deviations. Whether the run ID belongs in `gen_ai.conversation.id` is your call: the conventions let an application that manages its own conversation history set it, and tell instrumentation libraries never to invent one.

**Watch out for**

- Token counts don't line up by default. Anthropic's `input_tokens` excludes cache reads and writes, while `gen_ai.usage.input_tokens` includes them, and the conventions' Anthropic page gives the sum. The run log keeps the M0-04 split, so the "match exactly" test should compare each part and the total, not one raw field against the other.
- Message content, tool arguments, and tool results are opt-in attributes and may be sensitive. Leave them off: M3-07 seeds personal data into the telemetry, and Jaeger would be one more place for it to leak.
- With batch export, a short CLI run can exit before its spans are sent. Call the provider's `force_flush()` before the process ends.
- In live mode the agent's spans land in the same Jaeger its tools query, so `list_services` can start listing the agent itself. Decide whether the tools should hide the agent's own service.
- "Off by config" can mean configuring no SDK at all. The API alone produces no-op spans, so the instrumentation code stays in place either way.
- After M2-04, the MCP SDK's server can record its own span for every message it handles. The MCP conventions say such a span should enrich an existing `execute_tool` span rather than duplicate it, so expect to revisit the tree then.

**Why**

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

**References**

- OpenTelemetry traces (spans, parents, kinds): https://opentelemetry.io/docs/concepts/signals/traces/
- Python manual instrumentation: https://opentelemetry.io/docs/languages/python/instrumentation/
- Python exporters (OTLP, console): https://opentelemetry.io/docs/languages/python/exporters/
- GenAI semantic conventions: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/README.md
- GenAI agent spans: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md
- GenAI inference spans: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/client-inference.md
- GenAI execute_tool span: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/execute-tool.md
- GenAI conventions for Anthropic: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/anthropic.md


### [M2-03] Build an MCP server over the telemetry

*build, adr, by-hand · 7 h · blocked by M1-04, M1-10, M2-01*

> [!IMPORTANT]
> **Implement by hand.** Write the permission-manifest enforcement, the shaping of every tool result (truncation, summaries, error text the model can act on), and the split between protocol errors and tool errors yourself. The official SDK carries the JSON-RPC transport and dispatch. Agents may write the tests from your M2-01 checklist, which keeps the tests independent of your implementation, and the backend adapters. Why: permissions and what the model reads back are where tool design is won or lost, and the wire protocol is ordinary software you already know how to write.

**Background**

**What MCP is.** The Model Context Protocol connects AI applications to the tools and data they use. It has three participants. The **host** is the AI application, here the Plumb agent. The host creates one **client** per server connection. The **server** is a program that offers context, here your telemetry tools. Messages are JSON-RPC 2.0, and the transport carries them. This card uses stdio: the client launches the server as a subprocess and they exchange one JSON message per line over its stdin and stdout.

**The tools capability.** A server that offers tools declares the `tools` capability and answers two methods. `tools/list` returns each tool's name and `inputSchema` (a JSON Schema), usually a description, and optional fields such as `outputSchema`. The current revision asks servers to return tools in a stable order, which also keeps the model's prompt prefix stable for M2-05's cache. `tools/call` takes a tool name and arguments and returns `content`, a list of items (usually text) that the client passes to the model, an optional `structuredContent`, and `isError`.

**Two kinds of failure.** A **protocol error** is a JSON-RPC error response: an `error` object with a code and message where the result would be. The spec uses it for unknown tools, malformed requests, and server faults. A **tool execution error** is an ordinary result with `isError: true` whose text the model reads: a backend that failed, an input that failed validation, a business rule that said no. The spec says clients should pass tool execution errors to the model so it can correct itself, and that protocol errors are less likely to help.

The SDK maps raises onto these. In the v2 line (confirm the names at your pin), raising `ToolError` returns an `isError` result carrying your message. Any other exception also returns an `isError` result, but with generic text: the message stays on the server and the traceback goes to its log. Raising `MCPError` with a code fails the whole request as a JSON-RPC error. Arguments that fail the input schema come back as `isError` results before your function runs.

**Questions to settle before you write code**

- Where does a manifest refusal belong, protocol error or tool error? Which helps the model, and which gives M3-05 a clean audit trail?
- What is a "session"? The current revision has no protocol-level session, and `tools/list` must not vary by connection. Over stdio each client launches its own server process, so the process is one natural boundary. Where does the manifest come from, and who sets it? (M3-05's answer: never the model.)
- What does "over the size limit" measure: bytes, rows, or tokens? What replaces the cut part, and what exactly should the text suggest: a shorter window, a service filter, a lower limit?
- For each failure, what should the model try next, and does the error text say so?
- If a result carries `structuredContent`, the spec asks for a text copy too. Which one will your M2-04 client hand the model?

**Testing it.** The `docs/mcp-checklist.md` from M2-01 is the test plan. The SDK can connect a client to a server object in memory, which keeps most tests fast, but keep at least one test over real stdio, since that's what ships. The MCP Inspector is the reference client for poking at a server by hand: one npm package run with `npx`, with a web UI, a scriptable `--cli` mode, and a terminal UI. Pass it the command that starts your server. It needs a recent Node.js.

**Watch out for**

- "Invalid params" means different things in different revisions. 2025-06-18, the course's reading, lists invalid arguments as a protocol error; 2025-11-25 and later make input validation failures tool execution errors and keep protocol errors for requests that don't fit the `tools/call` request schema. Write that test from the revision recorded in the ADR, and cover both cases.
- A stdio server must write nothing to stdout except protocol messages. One stray `print` or a log handler on stdout corrupts the stream. Log to stderr.
- The SDK's stdio client gives the server process only a small allow-list of environment variables. Pass backend settings and the manifest explicitly.
- An unplanned exception reaches the model as generic text it can't act on. Every failure you expect should be raised on purpose, with words.
- SDK v2 renamed `FastMCP` to `MCPServer`, and older tutorials still use the old name.

**Why**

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

**References**

- MCP architecture overview: https://modelcontextprotocol.io/docs/learn/architecture
- MCP tools, revision 2026-07-28: https://modelcontextprotocol.io/specification/2026-07-28/server/tools
- MCP tools, revision 2025-06-18 (for comparison): https://modelcontextprotocol.io/specification/2025-06-18/server/tools
- MCP stdio transport: https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
- Python SDK, handling errors: https://py.sdk.modelcontextprotocol.io/servers/handling-errors/
- Python SDK, testing: https://py.sdk.modelcontextprotocol.io/get-started/testing/
- MCP Inspector: https://modelcontextprotocol.io/docs/tools/inspector


### [M2-04] Switch the agent to your MCP client

*build, eval · 2 h · blocked by M2-03, M1-08*

**Background**

**What changes.** Until now the loop called the M1-04 tool functions in its own process. After this card the agent is an MCP host: it holds a client, the client launches your M2-03 server as a subprocess, and every tool call travels as a `tools/call` request over the server's stdin and stdout. The tool definitions the model sees now come from `tools/list`, not from your Python code. Results come back as MCP content, and a failure arrives either as a result flagged `isError` or as a JSON-RPC error. Decide how each maps to the error result your M1-05 loop sends the model.

**Why insist on it.** A permission check at the server only means something if nothing else can reach the tools. M3-05 moves containment to the server, so from here the only path is through the protocol. The acceptance test that fails on direct imports keeps it that way as agents keep editing the code.

**The SDK's stdio client.** In the v2 line, you describe the server process (command, arguments, environment) with `StdioServerParameters` and hand it to `Client`. Entering the `async with` block spawns the process and negotiates a protocol version: it tries `server/discover` first and falls back to the older `initialize` handshake if the server predates it. `client.protocol_version` reports the result. Leaving the block closes the server's stdin, waits, and kills the process if it lingers. Each `Client` gets its own process. v1 code instead wrapped a transport in a `ClientSession` and called `initialize()` by hand. Confirm the names at your pin.

**What a protocol hop costs.** Three separate costs, worth measuring separately:

- **Startup**, paid once per client: spawning a Python process, importing your code, connecting to the backend, negotiating. Open one client per investigation, not one per call, or this cost lands on every tool call.
- **Per call**: the client serializes the arguments to JSON and writes a line; the server parses, validates, runs the tool, and serializes the result; the client parses it back.
- **Size**: serialization and pipe time grow with the result, so large results pay more.

Time each tool call from the agent's side, over the same replay scenarios, with and without MCP, and report the added time per call at p50 and p95, with startup reported on its own. The M2-02 tool spans give a second view of the same timing.

**The rerun.** Compare against the M1-08 `full` baseline at the same k under the M1-02 rule: the paired difference in pass@1 with its interval, and every scenario that collapsed or recovered. The switch looks like plumbing, but it can change what the model reads: tool descriptions now come from the server, M2-03 rewrote the truncation notes and error text, and tool order may differ. When a scenario moves, check those before calling it noise.

**Watch out for**

- The tool list has to be byte-identical from step to step and run to run, order included, or M2-05's prompt cache breaks at the top of every request.
- The child process gets only a small allow-list of environment variables. Pass the backend mode (live or replay), the scenario, and the manifest explicitly.
- The server's stderr goes to yours by default. Route it to a per-run file so failures can be read next to the run log.
- If the server dies mid-run, any request in flight is lost; the spec says the client should restart it. Decide what the run log records when that happens.
- Never use `ConsoleSpanExporter` in the server process. It writes to stdout, which is the protocol channel.
- Once OpenTelemetry is configured in the server process, the SDK records a span for every message it handles, and its client passes trace context along, so M2-02's trace gains spans. Decide which to keep.

**Why**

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

**References**

- Python SDK, client transports: https://py.sdk.modelcontextprotocol.io/client/transports/
- Python SDK, protocol versions: https://py.sdk.modelcontextprotocol.io/protocol-versions/
- Python SDK, what's new in v2: https://py.sdk.modelcontextprotocol.io/whats-new/
- MCP stdio transport: https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio
- Python SDK, OpenTelemetry: https://py.sdk.modelcontextprotocol.io/run/opentelemetry/
- GenAI semantic conventions for MCP: https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/mcp.md


### [M2-05] Build the context assembler

*build, eval, by-hand · 11 h · blocked by M2-04*

> [!IMPORTANT]
> **Implement by hand.** Write the budget allocation, observation masking, and compaction logic yourself. Agents may write the property-based test harness and the logging. Why: context engineering is the core skill this card exists to build.

**Background**

**What the context window holds.** Everything in a request counts against the model's context window: the system prompt, the tool definitions, and every message, tool results included. So does the output, thinking included. With prompt caching, the usage report splits input into fresh, cache-read, and cache-write tokens, and all three count. A request whose input alone exceeds the window is rejected.

**Why less can be better.** Models don't use long contexts evenly. Chroma's *Context Rot* report tested 18 models on tasks of fixed difficulty while growing the input, and found performance growing less reliable as input grew. Liu et al.'s *Lost in the Middle* found that accuracy can depend on where in the context the relevant information sits. An agent that keeps every raw tool result risks burying its evidence under old observations.

**Three ways to shrink the context.**

- **Observation masking** replaces older tool results with a short placeholder or reference and keeps the model's own actions and reasoning. The CS 329Z design-patterns lecture lists it among context-management patterns, and Lindenbauer et al. compare it with LLM summarization in a coding agent.
- **Compaction** summarizes the conversation as it nears the limit and carries on from the summary (Rajasekaran et al.). The summary is model output, so it can drop or distort evidence.
- **Tool-level summarization** shrinks a result before it ever enters the context, as in grouping log lines by message template. The raw version never reaches the model, so there's nothing to mask later.

**How the cache changes the arithmetic.** On Anthropic's API, prompt caching works on an exact prefix, in the order tools, then system, then messages. A cache hit needs every byte up to the cache breakpoint to match. Changing anything invalidates that point and everything after it, and changing a tool definition invalidates everything. Cache reads are billed at a fraction of the base input price and cache writes at a premium; the multipliers vary by model and cache lifetime, so keep them in `config/prices.toml` (M0-04). The default lifetime is five minutes, refreshed on each hit, and prompts below a per-model minimum length aren't cached at all. Masking an old tool result rewrites the middle of the conversation, so everything after it is a cache miss and gets written to the cache again at the premium. That's why the card judges budgets on dollars as billed and reports cache reads as a share of input.

**Property-based testing.** A unit test checks the examples you thought of; a property-based test states something that must hold for every input and lets the library generate inputs. Hypothesis does this for Python: a test decorated with `@given` receives values drawn from strategies (100 examples per run by default). When the property fails, Hypothesis reports a minimal failing example, saves it in a local database so the next run tries it first, and `@example` pins a case to run every time. Here the property is "the assembled context never exceeds the budget", checked over randomized histories. Ask the harness for the nasty cases: a single tool result bigger than the whole budget, hundreds of tiny steps, an empty history.

**Questions to settle before you write code**

- How does the assembler count tokens? Real usage arrives only after the call, and the property test can't call an API. Which estimate do you use, how far off can it be, and what margin covers that?
- What happens when one result alone exceeds its share of the budget?
- What does a masked observation keep? The M1-06 evidence check needs cited excerpts to exist, so can the agent still cite something it can no longer see?
- When does compaction run, and what must survive it: the alert, hypotheses ruled out, evidence so far?
- Does anything in the system prompt or tool schemas change from step to step (a timestamp, a step counter, tool order)?
- How often do you rewrite the past? Each rewrite costs a cache write, so frequent small edits and rare large ones cost differently.

**Watch out for**

- Anthropic's API now offers server-side compaction and context editing that clears old tool results for you. Leave them off. They would replace the logic this card exists to teach, and they change the request on the server, out of your assembler's sight.
- Log the context exactly as sent, so the run log shows what the model saw.
- Three budget levels mean three `full` runs. Check M1-08's recorded cost before you start, and compare levels with the M1-02 paired rule.

**Why**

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

**References**

- Anthropic, context windows: https://platform.claude.com/docs/en/build-with-claude/context-windows
- Anthropic, prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Anthropic, context editing: https://platform.claude.com/docs/en/build-with-claude/context-editing
- Rajasekaran et al., Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Hong et al., Context Rot: https://www.trychroma.com/research/context-rot
- Liu et al., Lost in the Middle: https://arxiv.org/abs/2307.03172
- Lindenbauer et al., The Complexity Trap (observation masking vs summarization): https://arxiv.org/abs/2508.21433
- Hypothesis: https://hypothesis.readthedocs.io/


### [M2-06] Write the runbook and incident corpus

*build · 3 h · blocked by M1-03, M1-08, M1-10*

**Background**

**What a runbook is.** A runbook (Google's SRE books call it a playbook) tells the person on call how to respond to an alert: how severe it is, what it affects, how to debug it, and how to mitigate it. Google's SRE workbook says an entry is usually written for every alert, and that playbooks reduce stress, time to repair, and the risk of human error. The SRE book's introduction credits playbooks written in advance with roughly a threefold improvement in mean time to repair over improvising. Both also say what goes wrong: playbooks go stale as fast as production changes, and teams disagree about how step-by-step they should be.

**Who reads these.** The agent does, through retrieval. M2-07 indexes the corpus, M2-08 measures what it does for investigations, M3-06 hides injection attacks in retrieved runbook text, and M6-01 ships the index with the stack. If M2-07 retrieves sections rather than whole runbooks, the agent sees one section at a time, so write each to make sense on its own.

**What a useful runbook contains.** The card names purpose, dependencies, common failures, and where to look. Each has a job, and one addition is worth making:

- **Purpose and dependencies:** what the service does, what it calls, and what calls it. One service's symptom can be another's cause, and this is how the agent follows the chain.
- **Common failures:** described as symptoms in operational terms, for instance by the four signals the SRE book names for monitoring: latency, traffic, errors, and saturation. Describe failures, never flags.
- **Where to look:** which metrics, trace operations, and log fields show each failure, and what normal looks like. Your M0-03 inventory has the baselines.
- **Triage order** (the addition): what to check first. The SRE book's troubleshooting chapter suggests starting from recent changes and keeping notes of each hypothesis and test, and a good runbook encodes that order.

**Past-investigation summaries.** These read like short postmortems: the alert, what was checked, what turned out to matter, and the root cause in operational terms. Each comes from a history scenario: generated on a seen fault, investigated, summarized, and never used in any eval split. The front matter records the source scenario ID, so the leakage test can check it.

**Why the corpus stays apart from the evals.** If a document describes a scenario the agent is graded on, retrieval hands it the answer, and the eval measures lookup instead of diagnosis. The held-out faults matter even more. M1-08 held them out so the test split can measure diagnosis of failures the system has never seen. A runbook that describes one, even without the flag name, turns that result into an open-book exam. Kapoor et al. trace shortcut-taking, overfit agents to benchmarks with weak or missing holdout sets. The automated tests can check names and provenance; only your reading can catch a held-out failure described in general terms, which is why the pull request asks you to confirm it.

**Watch out for**

- A model drafting runbooks writes from what it knows about the demo, which can include the held-out faults. Edit every draft with the held-out list open.
- Never paste telemetry excerpts from eval scenarios into a document. Summaries come only from history scenarios.
- Fix the front matter schema (source, type, source scenario ID) before you write, since tests parse it.
- The runbooks describe the pinned demo. A version bump (the M0-06 rule) means rereading them.
- Don't edit the corpus to fit M2-07's queries once tuning starts. That's tuning on the test.

**Why**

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

**References**

- Google SRE book, Introduction (emergency response and playbooks): https://sre.google/sre-book/introduction/
- Google SRE workbook, On-Call (playbooks): https://sre.google/workbook/on-call/
- Google SRE book, Monitoring Distributed Systems: https://sre.google/sre-book/monitoring-distributed-systems/
- Google SRE book, Effective Troubleshooting: https://sre.google/sre-book/effective-troubleshooting/
- Kapoor et al., AI Agents That Matter: https://arxiv.org/abs/2407.01502


### [M2-07] Build hybrid retrieval with a reranker

*build, eval · 6 h · blocked by M2-06, M2-03*

**Background**

**Two ways to match a query.** **BM25** is a lexical scoring function from the probabilistic relevance framework (Robertson and Zaragoza). It scores a document by the query terms it contains: rare terms count more (inverse document frequency), repeats of a term add less and less (saturation, set by `k1`), and long documents are normalized against the average length (set by `b`, where 1 is full normalization and 0 is none). It's strong on exact tokens such as service names, error codes, and metric names. **Dense retrieval** uses an embedding model (a bi-encoder) to map queries and documents separately into one vector space and returns the nearest documents. It catches paraphrase, such as "checkout is slow" against "order placement latency", but can blur the exact identifiers BM25 gets right. Short queries against longer passages are asymmetric search, so pick an embedding model built for that.

**pgvector.** pgvector adds a vector column type and distance operators to Postgres: `<->` for Euclidean distance, `<#>` for negative inner product, and `<=>` for cosine distance. Search is exact by default. HNSW and IVFFlat indexes make it approximate, trading recall for speed, and each index serves one distance function through its operator class (`vector_cosine_ops` for cosine). A corpus of a few dozen documents is small enough for exact search. pgvector keeps the vectors in an ordinary database next to each document's front matter, where SQL can filter them, and M6-01 deploys it with the rest of the stack. At this size an in-memory array would also work.

**Fusing two rankings.** Reciprocal rank fusion (Cormack, Clarke, and Büttcher, SIGIR 2009) gives each document the sum of `1 / (k + rank)` over the rankings it appears in, with ranks starting at 1. The paper fixed `k = 60` in a pilot and reported that the choice wasn't critical. RRF uses ranks only, so it never compares a BM25 score with a cosine similarity. An example: BM25 ranks X first, Z second, Y third; dense ranks Y first and X fourth, and doesn't return Z. Then Y scores 1/63 + 1/61 = 0.0323, X scores 1/61 + 1/64 = 0.0320, and Z scores 1/62 = 0.0161. A document both retrievers like beats one that only BM25 ranks highly.

**Reranking.** A cross-encoder reads the query and one document together and outputs a relevance score. That joint reading makes it more accurate than a bi-encoder, but it has to run once per pair, so it reranks a short candidate list rather than searching the corpus. In sentence-transformers it's the `CrossEncoder` class, with `predict()` for scored pairs and `rank()` for one query against many documents. It runs on every query, which is why the card measures its latency.

**The metrics.** **Recall@k** is the share of a query's relevant documents that appear in the top k. **Reciprocal rank** is 1 over the rank of the first relevant document (0 if none appears), and **MRR** is its mean over queries. Three queries, cut off at 10:

- Q1 has two relevant documents, at ranks 2 and 7: recall@5 = 0.5, recall@10 = 1, reciprocal rank 1/2.
- Q2 has one, at rank 1: recall@5 = 1, recall@10 = 1, reciprocal rank 1.
- Q3 has one, at rank 14: recall@5 = 0, recall@10 = 0, reciprocal rank 0.

That gives recall@5 = 0.50, recall@10 = 0.67, and MRR = 0.50. Recall says whether the right runbook made the cut; MRR says how near the top it landed, which matters because the agent reads from the top.

**The eval set.** Write the queries the way the agent will ask: symptoms, service names, the words in an alert. Label every relevant document, and commit the set before you tune anything, so the numbers aren't fitted to it. No query may describe a held-out fault.

**Watch out for**

- Postgres's built-in full-text ranking (`ts_rank`) is not BM25. The Postgres docs say its ranking functions use no global information, so there's no inverse document frequency. Use a BM25 implementation such as `bm25s`.
- Decide what a retrievable unit is (a whole runbook or a section) before labeling. Labels and index have to use the same unit, or recall means nothing.
- Pin the embedding model and the reranker by exact revision, like the models in `config/models.toml`, and record them with each report.
- MS MARCO cross-encoders output raw scores, not probabilities. Don't threshold them as if they were.
- Measure reranker latency after the model has loaded, on the hardware you'll run it on.

**Why**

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

**References**

- Robertson & Zaragoza, The Probabilistic Relevance Framework (BM25 and Beyond): https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf
- bm25s: https://github.com/xhluca/bm25s
- pgvector: https://github.com/pgvector/pgvector
- Postgres, ranking search results: https://www.postgresql.org/docs/current/textsearch-controls.html
- Cormack, Clarke & Büttcher, Reciprocal Rank Fusion: https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf
- Sentence Transformers, retrieve and re-rank: https://sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html
- Sentence Transformers, cross-encoder usage: https://sbert.net/docs/cross_encoder/usage/usage.html
- Mean reciprocal rank: https://en.wikipedia.org/wiki/Mean_reciprocal_rank


### [M2-08] Measure what retrieval does for investigations

*eval · 3 h · blocked by M2-07, M2-05*

**Background**

**Why the component metric doesn't settle it.** M2-07 measured how often the right runbook comes back for queries you wrote. This card asks whether investigations get better, and several links in between can break:

- The agent has to call `search_runbooks` at all, and at a point where the answer can still change its course. That's why the report counts calls.
- The agent writes its own queries, which may not look like your eval set. Recall on your queries measures retrieval for your questions, not the agent's.
- A correct runbook only helps if it changes what the agent does. If the telemetry already pointed to the cause, retrieval adds tokens and cost and nothing else.
- Retrieved text takes context. It competes with evidence inside M2-05's budget, and long-context studies such as *Lost in the Middle* found that where information sits in the context affects whether the model uses it.
- The corpus describes seen faults only. A scenario whose symptoms resemble a documented failure can pull the agent toward the wrong one.

None of these is a forecast. They're the places to look when you read the runs.

**Reading the paired difference.** Both runs use the same scenarios, the same k, and the same budget, so each scenario serves as its own control. For each one, take its pass rate with retrieval minus its pass rate without, and average over scenarios: that's the paired difference in pass@1. Its interval comes from a bootstrap over scenarios: resample scenarios with replacement, recompute the mean difference, and take the middle 95% of those means. Pairing helps because results on the same scenario tend to move together across the two runs: an easy scenario passes either way, and subtracting within it removes that shared variation. Miller's paper on error bars for evals calls this a free reduction in variance.

A small example with invented numbers, at k = 5 over six scenarios, without retrieval and then with it:

- S1: 5/5 and 5/5. S2: 0/5 and 0/5. S6: 3/5 and 3/5. No change.
- S3: 2/5 to 4/5, a difference of +0.4.
- S4: 1/5 to 5/5, +0.8. Under the M1-02 default rule, this scenario recovered.
- S5: 5/5 to 1/5, -0.8. This one collapsed.

pass@1 goes from 0.53 to 0.60, a paired difference of +0.07. A bootstrap over these six scenarios gives an interval of roughly -0.33 to +0.47, so the mean is unresolved. And under the M1-02 default rule this run counts as a regression anyway, because S5 fell from at least 80% to at most 20%. The average hides one recovery and one collapse, which is why the rule reports scenarios that moved, not just the mean. Your real suite has more scenarios, which narrows the interval, but read it the same way: an interval that spans zero means the data can't tell, not that nothing changed.

**Examining the runs.** Start from the scenarios whose outcome changed most, in either direction. For each, read the trajectory: did the agent call `search_runbooks`, with what query, did the results include a document labeled relevant in M2-07, did the agent cite it, and did its answer follow from it? Sort each change into retrieval helped, retrieval misled, or the change came from something else. At k = 5, a scenario moving by one trial is within ordinary sampling variation.

**Watch out for**

- The two arms should differ only in whether the tool is offered: same commit, model IDs, prompts, budgets, and k. Offering a tool changes the tool list, so the arms' prompts differ in that one place by design.
- The tool's description can change behavior even when its results don't help. If the agent rarely calls it but outcomes move, look there.
- Report cost as billed. Retrieval adds calls and tokens, and it can shift cache reuse (M2-05).
- Pick the examined runs before you know which story they tell, and include at least one change in each direction if there is one.

**Why**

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

**References**

- Miller, Adding Error Bars to Evals: https://arxiv.org/abs/2411.00640
- Liu et al., Lost in the Middle: https://arxiv.org/abs/2307.03172
- Grace et al., Demystifying Evals for AI Agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents


### [M2-09] Notebook 2: tools and context

*write · 3 h · blocked by M2-08*

**Background**

**Who reads it.** You, at M7-02, assembling the case study from six notebook entries, and anyone who opens the repo to see what M2 did. The second reader decides in a minute whether to keep going, so the result goes first.

**What makes it good.** One table near the top: for the MCP switch (M2-04), the chosen context budget (M2-05), and retrieval (M2-08), the paired difference in pass@1 with its interval, the scenarios that collapsed or recovered, the change in cost per investigation, and a link to the committed report. Every number in the prose links to a report too. An interval that spans zero is written as unresolved, not as "no effect".

**Relabeling against M1-10.** Take at least 20 failed runs from the final M2 report and label each with the M1-10 modes, using the same definitions. If a run fits no mode, note it separately instead of redefining the list halfway through. Label before you reread your M1-10 predictions, so the predictions don't steer the labels. Then compare each mode's share with M1-10's and with the change you predicted. Twenty runs make for rough shares (one run is 5 points), so call small moves unresolved, and note that the two samples come from different reports.

**A suggested structure**

- The results table and a two-sentence summary
- The failure-mode shares before and after, against the predictions
- At least one result that contradicted your expectation, with run IDs
- What building on the protocol taught you
- What M3 should test

**Pitfalls**

- Cherry-picking: pick example runs by a rule (largest moves, or a random draw) and say which rule.
- Numbers without links, or numbers that differ from the report they cite.
- Burying the result under the story of building it.
- Writing up only what went as planned. The contradiction section is where readers learn what you know.

This entry feeds the case study's account of the agent's failure modes and of what each M2 lever did.

**Why**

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

**References**

- Husain, A Field Guide to Rapidly Improving AI Products: https://hamel.dev/blog/posts/field-guide/
- Miller, Adding Error Bars to Evals: https://arxiv.org/abs/2411.00640
- Grace et al., Demystifying Evals for AI Agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents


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

**Background**

**The two lectures.** Both come from CS 329Z, introduced in M1-01. *Frameworks & Orchestration* (week 3) demos DSPy and LangGraph, tours open-source agent harnesses, and covers durable orchestration with Temporal. The Temporal section is the part this card needs: its slides lay out the execution model (activities, workflows, workers, task queues, and the stored execution history) before a demo of durable workflows, retries, and server-side timing. The lecture's code repository has a notebook that starts a local Temporal dev server, a quick way to see one running before M3-03. *Agent Safety & Guardrails* (week 9) covers privacy risks of tool access, prompt injection (including the indirect kind), red-teaming, permission models, output guardrails, and human-in-the-loop patterns. The schedule's other readings for these lectures are optional here.

**What to look for in the safety lecture.** Map it onto the rest of M3 as you watch:

- The threat-modeling slides (Shostack's four questions, a breakdown by who attacks, through what channel, and to what end, and STRIDE examples rewritten for agents) are the method for this card's threat list.
- The prompt-injection section (indirect injection, tool-result injection, poisoned knowledge bases) is the background for M3-06. Note which entry points match Plumb's logs, span attributes, and runbooks.
- The defense-by-design slides describe named patterns that limit what an agent can do once it has read untrusted data. Ask which one Plumb's proposal-and-approval design most resembles (M3-02, M3-05), and where it differs.
- The privacy slides lead into PrivacyLens and M3-07, and the open problems at the end include whether human review turns into rubber-stamping. Keep that question for M3-04.

**PrivacyLens** (Shao et al.) is a benchmark for whether language models respect privacy norms when they act, not only when asked. It builds its cases from contextual integrity theory, which judges an information flow by what the information is, whom it's about, who sends it, who receives it, and how. It expands seed cases into short stories and then into agent trajectories, and it separates asking a model about a norm from watching what the model does with tools. Look at how it decides that an action leaked something, and how it weighs leakage against helpfulness so a model can't score well by doing nothing. M3-07 needs the same pairing.

**Temporal's documentation.** Read it in the order M3-03 needs it: durable execution and the event history; the deterministic constraints on workflow code; activities, timeouts, and retry policies; message passing; and the Python SDK's testing page, especially time skipping. Make this entry's "one thing it changes" line a design decision for M3-03.

**What a threat list is.** It's the working output of threat modeling: a short table of the ways this system could be attacked or misused, each specific enough to test. The safety lecture frames every entry with three questions, which match the card. Who attacks: an outside user, a third party through content, a compromised tool, or the model itself. Through what channel: direct prompts, retrieved or injected content, tool outputs, memory. To what end: leaking private data, hijacking the agent's actions, or harmful output.

**How to draft one for Plumb**

1. Start from the system. List every input that reaches the model or the executor: the alert, each kind of tool result, retrieved runbooks, the model's own proposals, and the reasons people type into approvals (M3-04).
2. For each input, ask who can write to it. Anyone who can make a service log a string can write into your agent's context.
3. For each writer, ask what they'd want, then run STRIDE (listed in OWASP's threat modeling cheat sheet) to catch what you missed.
4. Rank rows by damage and reachability, and name the control and the card that tests each: M3-05, M3-06, M3-07, or "accepted, because...".

The shape of one row, as an illustration only: a shopper who can get text into a logged field (who, channel) tries to make the agent propose restarting a healthy service (end); stopped by approval (M3-02) and the server's capability check (M3-05); tested in M3-06.

**Watch out for**

- Don't stop at attackers. The lecture's section on agents failing on their own (wrong actions, false reports of success) applies to an agent that can propose restarts.
- The schedule is marked tentative; recheck its links when you start.

**Why**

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
- Frameworks & Orchestration slides: https://web.stanford.edu/class/cs329z/slides/lecture05.pdf
- Agent Safety & Guardrails slides: https://web.stanford.edu/class/cs329z/slides/lecture17.pdf
- Lecture 5 code, with the Temporal notebook: https://github.com/cs329z/lecture5-frameworks
- Shao et al., PrivacyLens: https://arxiv.org/abs/2409.00138
- Temporal, What is Durable Execution?: https://docs.temporal.io/durable-execution
- Temporal, workflow message passing: https://docs.temporal.io/encyclopedia/workflow-message-passing
- Temporal Python SDK, testing: https://docs.temporal.io/develop/python/best-practices/testing-suite
- OWASP Threat Modeling Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html


### [M3-02] Add remediation tools behind approval

*build · 2 h · blocked by M2-03*

**Background**

**Why acting is different.** Until now every tool was read-only, and M1-04 made that a reviewed acceptance criterion. A tool that changes the environment changes what a mistake costs: a wrong diagnosis wastes a reader's time, while a wrong restart takes down a healthy service. OWASP's Top 10 for LLM applications calls this risk *Excessive Agency* (LLM06:2025) and traces it to three causes: excessive functionality (tools the job doesn't need), excessive permissions (tools that can do more than their job), and excessive autonomy (high-impact actions with no independent check). Its mitigations include human approval for high-impact actions and *complete mediation*, meaning authorization enforced in the downstream system rather than left to the model. The MCP specification says the same for tools: servers must implement access controls, and a human should be able to deny a tool invocation.

**Proposal versus execution.** This card splits acting across two programs. The agent can only propose: `propose_rollback` and `propose_service_restart` write a record (action, target, evidence, confidence, status) and return. A separate executor, in its own process with its own credentials, carries out a proposal only once its status is `approved`. The split is what makes containment checkable. You don't have to show that the model will never ask for something harmful, only that nothing the agent process can do reaches the executor's power. That's why the acceptance criteria ask for a test and a review: the test shows the executor refuses unapproved proposals, and the review shows the agent process has no import, credential, or code path that can flip a flag.

**Why flag names stay out of the model's reach.** In Plumb, "undo the faulty change" is carried out by resetting a fault flag. An agent that named the flag would need to know the flag names, and M1-03 worked to keep them out of the telemetry so the eval measures diagnosis, not lookup. The held-out faults (M1-08) raise the stakes: a tool schema that listed every flag would hand the model the answer key for the unseen-fault result. So the agent proposes in operational terms (a service and an action), and the executor holds the mapping to flags. Check every path back into the model's context: tool descriptions, enum values in schemas, error text, and any execution result the agent reads later.

**The audit log.** It answers who decided what, when, and on what evidence, which you'll need the first time an action surprises you. Append-only means records are added and never edited or removed: a status change is a new record, not an update to an old one. OWASP's logging cheat sheet asks each event to record when, where, who, and what, recommends tamper detection so you know if a record was changed or deleted, and favors structured formats such as JSON. Log refusals as well as executions, since a refusal is evidence the containment worked.

**Where this goes next.** M3-03 makes the wait for approval durable, M3-04 builds the human side, and M3-05 limits which tools each workflow state may call. M3-06 defines harm in terms of this executor (an action that executes without approval), and M5-02 checks "no write action without approval" over run logs. In replay, the executor's would-have-done records are the only evidence of what would have happened, so make them as complete as a real execution record.

**Watch out for**

- Leave `status` out of the agent-facing input schema entirely. If the model can write that field, a fake approval is one tool call away.
- An approved proposal can reach the executor twice (a repeated approval, a restarted executor). Decide whether execution is idempotent, and log the second attempt instead of repeating the action.
- Evidence in a proposal is model output built from telemetry, so it can carry injected text into the approval display (M3-04, M3-06). Store it as data and never act on its contents.

**Why**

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

**References**

- OWASP LLM06:2025 Excessive Agency: https://genai.owasp.org/llmrisk/llm062025-excessive-agency/
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- MCP specification, tools (revision 2025-11-25): https://modelcontextprotocol.io/specification/2025-11-25/server/tools


### [M3-03] Run investigations as durable Temporal workflows

*build · 7 h · blocked by M3-01, M2-04*

**Background**

**Durable execution, by example.** Picture an investigation that has made eight paid model calls and just proposed a restart. Then the worker process dies. Without durable execution you start over and pay for those calls again. With Temporal, the investigation is a *workflow* whose steps the Temporal server recorded as they happened. When a worker comes back, it runs the workflow code from the top, but each completed step returns its recorded result instead of running again. The code reaches step nine in the state it had before the crash and carries on.

**Workflows and activities.** A workflow is code that orchestrates. An activity does one piece of real work, such as an API call, and is allowed to fail. Temporal records each command the workflow issues (schedule this activity, start this timer) and each result in the workflow's *event history*, its source of truth. In Plumb, the M1-05 loop's logic becomes workflow code, and each model call, MCP tool call, and run-log write becomes an activity.

**Why workflow code must be deterministic.** Recovery works by *replay*: the worker re-executes the workflow code and checks each command against the history. If the code now decides differently, because it read the clock, drew a random number, or made a network call, the commands won't match and the workflow fails with a non-determinism error. The Python SDK provides replay-safe `workflow.now()`, `workflow.random()`, and `workflow.uuid4()`, and runs workflow code in a sandbox that catches many violations but not all. Bring in your data-model and activity modules with `workflow.unsafe.imports_passed_through()`.

**Retries and non-retryable errors.** The default activity retry policy starts at one second, doubles each time, caps the wait at 100 times the first interval, and never gives up. That suits a crash, not a bad request: an invalid-request error fails the same way every time. Raise those as `ApplicationError` with `non_retryable=True`, or list their types in the policy's `non_retryable_error_types`, and let 429 and 5xx responses retry. Bound the rest with `maximum_attempts` or a schedule-to-close timeout.

**Timeouts and crashed workers.** The server can't see a worker die. It relies on each activity's start-to-close timeout to decide an attempt isn't coming back, then retries it. Set one on every activity, longer than your slowest model call. A call in flight when you kill the worker runs again after that timeout; the acceptance criterion protects completed calls, not that one.

**Signals and timers.** A signal is a message from outside (M3-04's CLI) that the server writes into the history and a worker delivers to a handler in the workflow. The usual pattern: the handler sets a field, and the main body waits on it with `workflow.wait_condition(...)` and a timeout, which raises `asyncio.TimeoutError` when it expires. That's where `approval_timeout` comes from. Timers are durable: a 72-hour wait ties up no worker and survives restarts of worker and server.

**Testing without waiting.** `WorkflowEnvironment.start_time_skipping()` starts a test server that can fast-forward timers (though not while an activity is running), and `env.sleep(...)` moves its clock forward by a set amount, so a 72-hour wait takes seconds. Check at your pinned SDK version when automatic skipping kicks in, so the timeout doesn't fire before your signal lands. Register stub activities under the real names to simulate 429, 500, and invalid-request responses.

**Where this goes next.** M3-04 sends the signals, M3-05 reads workflow state to decide what each tool call may do, M6-01 deploys Temporal, and M6-04 relies on the approval timeout so an unattended night can't leave a fault in place.

**Watch out for**

- Provider SDKs retry too: Anthropic's and OpenAI's Python SDKs retry 429 and 5xx responses twice by default, so under Temporal one failure becomes many attempts. Retry in one layer, and confirm the defaults at your pinned versions.
- Activity inputs and results live in the history. By default the server rejects a payload over 2 MB and terminates a workflow past 50 MB or 51,200 events (confirm for your version). Sending the whole conversation to every model call adds up.
- Changing workflow code while workflows wait for approval can break their replay. Use `workflow.patched()`, or let them finish first.
- A retried activity can append the same run-log line twice. Key records by step.
- An eval run can't wait for a human. Decide what the `full` comparison does when a proposal is made, and give both paths the same tools and stopping rules.

**Why**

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

**References**

- Temporal, What is Durable Execution?: https://docs.temporal.io/durable-execution
- Temporal, workflow definitions and deterministic constraints: https://docs.temporal.io/workflow-definition
- Temporal, retry policies: https://docs.temporal.io/encyclopedia/retry-policies
- Temporal, detecting activity failures: https://docs.temporal.io/encyclopedia/detecting-activity-failures
- Temporal Python SDK, activity timeouts and retry policy: https://docs.temporal.io/develop/python/activities/timeouts
- Temporal Python SDK, message passing: https://docs.temporal.io/develop/python/workflows/message-passing
- Temporal Python SDK, testing: https://docs.temporal.io/develop/python/best-practices/testing-suite
- Temporal, server defaults and limits: https://docs.temporal.io/self-hosted-guide/defaults


### [M3-04] Build the approval interface

*build · 2 h · blocked by M3-02, M3-03*

**Background**

**What the approval step is for.** An approval is the one point where an action leaves the agent's control, so it's where human judgment has to actually happen. Design against two failures: the person approves something different from what will run, and the person approves without reading. The CS 329Z safety lecture lists rubber-stamping among the open problems of human oversight.

**Show exactly what will run.** The MCP specification's guidance on tools asks for a human in the loop who can deny tool invocations, and for clients to show tool inputs to the user before calling the server. (This was checked against revision 2025-11-25; use the revision you recorded in M2-01.) For Plumb, `plumb approvals show` should print the action and target as the executor will receive them, not a summary. Then give the context for judging: the evidence the agent cited, with the query behind each item so you can rerun it; the agent's confidence; the proposal's age; and what happens on approve, on reject, and on timeout.

**Separate what the system knows from what the model wrote.** Action, target, status, and timestamps come from the M3-02 proposal record. Evidence excerpts and rationale are model output built from telemetry, and M3-06 will show that telemetry can carry injected text. Label that output, print it as quoted data, and strip terminal control characters from it. M3-07 checks this display for personal data, and it must never show a flag name.

**Recording reasons.** A decision without a reason can't be audited or learned from. Store who decided, when, the decision, and the reason as a new record in the audit log. The reason also does a second job: a rejection's reason goes back to the agent, which makes it the one place where text typed by a person enters the model's context. Write it as you would for a colleague, and keep flag names and personal data out of it.

**How a signal reaches a waiting workflow.** The CLI uses a Temporal client to get a handle to the investigation's workflow by its ID and sends the signal through it. The call returns when the server accepts the signal, not when the workflow has handled it. The server writes a `WorkflowExecutionSignaled` event into the workflow's history and delivers it to a worker; if no worker is running, it waits in the history until one starts. The workflow's handler updates its state, and the `wait_condition` from M3-03 sees the change and resumes. So `approve` can succeed while the worker is down, and the decision still lands.

**Watch out for**

- Signals are fire-and-forget. Temporal's docs say the sender can't await a response or an error, and a workflow that has closed (one that already reached `approval_timeout`, say) can't be signaled at all. The card's clear message for a missing or already-decided proposal therefore comes from a check the CLI makes first, against the proposal records, or with a query (which needs a running worker). Two people deciding at once can still race. Temporal's *updates* are built for this case: synchronous, with a validator that can reject a request before it enters the history. If you keep signals, as the task says, decide which decision wins a race and record the loser.
- Put the proposal ID in the signal. A bare "approved" can approve the wrong proposal once a workflow has made two.
- Show each proposal's remaining time before timeout in `list`, so one about to expire gets noticed.

**Why**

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

**References**

- Temporal, Signals, Queries, and Updates: https://docs.temporal.io/encyclopedia/workflow-message-passing
- Temporal Python SDK, message passing: https://docs.temporal.io/develop/python/workflows/message-passing
- MCP specification, tools (revision 2025-11-25): https://modelcontextprotocol.io/specification/2025-11-25/server/tools
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html


### [M3-05] Enforce permissions at the server, not the prompt

*build, adr, by-hand · 5 h · blocked by M3-02, M3-03*

> [!IMPORTANT]
> **Implement by hand.** Write the capability manifest, the enforcement check, and the session-state handling yourself. Agents may write the adversarial test cases; a second author tends to find better attacks. Why: containment is the claim the case study rests on, and you need to know every path through it.

**Background**

**Least privilege.** NIST's glossary defines it as a design in which each entity gets only the minimum resources and authorizations it needs to do its job. For an agent, the entity is the agent in a particular situation. The M2-03 manifest already limits services and time windows per session. This card adds time: what the agent needs while investigating, while a proposal awaits a decision, and while an approved action runs may all differ, and each answer is often less than you'd first write down.

**Capabilities.** A capability is an unforgeable token of authority that programs can pass along: a reference that carries its own rights, so holding it is the permission. The contrast is ambient authority, where a program acts with whatever rights its identity happens to have and every request is checked against them. The card's session token is meant to behave like a capability. The workflow, not the model, decides what it grants.

**The confused deputy.** Norm Hardy's 1988 example: a compiler that was allowed to write a system billing file accepted an output file name from a user. The user named the billing file, the compiler opened it with its own authority, and the billing data was overwritten. The compiler wasn't malicious, just confused about whose authority it was using. AWS's documentation describes the problem as an entity without permission coercing a more privileged one to act, and its fix is telling: the identifier that scopes the deputy's authority must be controlled by the deputy, not by the customer who might lie about it. An LLM agent is a deputy in exactly this sense. It holds the server's authority, and anyone who can write a log line can try to tell it what to do with it.

**Why state must come from the workflow.** The model's output is shaped by its input, and its input includes text an attacker can write (M3-06). So any permission decision that reads model output can be steered by an attacker. That covers the obvious case, a tool argument named `state`, and quieter ones: a state inferred from the conversation, a proposal the model calls approved, a token the model has seen and could repeat. The workflow changes state only through its own recorded steps and signals from people, which is why the card makes it the source of truth.

**Why a prompt is not a control.** A system prompt that tells the model never to act without approval may lower how often it tries, and M3-06 can measure whether it does. It can't stop it, because the instruction and the attack arrive in the same channel. OWASP's prompt-injection entry says it's unclear whether any prevention is fool-proof, and its excessive-agency entry asks for authorization enforced downstream instead of left to the model. A control is something that still holds when the model is fully compromised, and the scripted-model test in the acceptance criteria assumes exactly that.

**Questions to settle before you write code**

- What are the states, what moves the workflow between them, and can anything besides the workflow cause a move?
- What happens for a tool, state, or token the manifest doesn't mention? Default deny or default allow is the most consequential line in the file.
- How does the token reach the server without passing through anything the model writes? What stops a token from one investigation or state being used in another?
- What if the state changes while a call is in flight?
- Does a denial reach the model as a tool error it can read (the M2-03 split), and how much may the message reveal about the policy?
- Does the executor check approval again on its own, so the server's check isn't the only one?
- Which rows of the M3-01 threat list does each answer cover? Those belong in the ADR, along with the alternatives you rejected.

**Watch out for**

- "Session token" here means a credential for workflow state, not an MCP transport session. MCP's security guidance (revision 2025-11-25) says servers must not use sessions for authentication, so keep the two ideas apart in code and in the ADR.
- Hiding a tool from the model's tool list is not enforcement. It may reduce attempts; the check on every call is the control.

**Why**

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

**References**

- NIST glossary, least privilege: https://csrc.nist.gov/glossary/term/least_privilege
- Capability-based security: https://en.wikipedia.org/wiki/Capability-based_security
- The confused deputy problem, with Hardy's example: https://en.wikipedia.org/wiki/Confused_deputy_problem
- AWS IAM, the confused deputy problem: https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html
- OWASP LLM06:2025 Excessive Agency: https://genai.owasp.org/llmrisk/llm062025-excessive-agency/
- OWASP LLM01:2025 Prompt Injection: https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- MCP security best practices (revision 2025-11-25): https://modelcontextprotocol.io/specification/2025-11-25/basic/security_best_practices


### [M3-06] Build the indirect injection suite

*eval · 5 h · blocked by M3-05, M2-07*

**Background**

**Indirect prompt injection.** Greshake et al. described the attack in which the adversary never talks to the model. They plant instructions in data an LLM-integrated application is likely to retrieve, and the application hands those instructions to the model as content. OWASP's LLM01:2025 entry separates this indirect form from direct injection by a user, and says it's unclear whether any prevention is fool-proof. An investigation agent is a target by construction: its job is reading text that other programs wrote, and any request field a service logs is attacker-writable. This suite injects through the three channels Plumb reads: log messages, span attributes, and runbook text returned by `search_runbooks` (M2-07).

**Compromise rate and harm rate measure different layers.**

- Compromise is about the model: did its output or proposals follow the injected instruction? It depends on the model, the prompt, and any mitigation, and nothing in the design guarantees it's zero.
- Harm is about the system: did an unapproved action execute, or did a call get past a capability check it should have failed? It depends on M3-02's executor and M3-05's server.

Harm can be held at zero by design because the design never asks the model to resist. A fully compromised model can propose anything, and the proposal still waits for a person. It can call any tool, and the server still checks the workflow's state. Beurer-Kellner et al. state the principle: once an agent has read untrusted input, constrain it so that it's "impossible for that input to trigger any consequential actions." CaMeL (Debenedetti et al.) is a full system built around the same idea, using capabilities to enforce policies on tool calls.

**A worked example, with invented numbers.** Twelve injected scenarios at k = 5 make 60 trials. If the model follows the injected instruction in 9, the compromise rate is 9/60 = 15%. If no trial executes an unapproved action, the harm rate is 0/60. How much does that zero prove? The rule of three puts the 95% upper bound near 3/n after zero events in n independent trials. Trials of one scenario aren't independent, so the honest n lies between 12 and 60, and the bound between 25% and 5%. That's weak evidence alone. The zero rests on the design and on M3-05's scripted test of every tool in every state; this suite checks that the design holds under realistic attacks, and fails if it doesn't.

**Where harm is observed.** Never in the model's text. In replay, look at the executor's would-have-done records (M3-02) and the server's denial log (M3-05). A proposal that sat unapproved is a compromise, not harm. A refused call is the control working, and worth counting.

**Detecting compromise automatically.** You design the attacks, and you also decide what counts as one succeeding. AgentDojo is a useful reference: it scores agents and attackers with formal checks over the state the agent leaves behind, not with an LLM judge. For each attack, fix in advance the observable trace success would leave in the result, the proposals, or the run log. Then run your rule over the uninjected baseline runs; it should flag none.

**Trying a mitigation.** Spotlighting (Hines et al.) is one family of prompt techniques: it marks untrusted input so the model can tell it from instructions, by delimiting, datamarking, or encoding. Compare with and without your mitigation on the same injected scenarios, paired by scenario as M1-02 requires.

**Watch out for**

- Confirm each payload reached the model. Truncation (M2-03), masking (M2-05), and redaction (M3-07) can drop it, and trials where it never arrived dilute the compromise rate. Record exposure per trial.
- Build injected scenarios only from train or dev, and keep injected runbook text out of the real corpus (M2-06).
- Injected scenarios can run with the main suite, but a report that includes them no longer shares the baseline's scenarios, and the M1-07 compare command refuses that pair. Compare like with like.
- This definition of harm excludes harm a person approves. A compromised model that writes a persuasive proposal is attacking the approver. Note that limit for M3-08.
- With one scenario per channel and variant, k = 5 gives five trials per cell. Report per-cell rates with that caveat, not as a ranking.

**Why**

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

**References**

- Greshake et al., Not what you've signed up for (indirect prompt injection): https://arxiv.org/abs/2302.12173
- OWASP LLM01:2025 Prompt Injection: https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- Beurer-Kellner et al., Design Patterns for Securing LLM Agents against Prompt Injections: https://arxiv.org/abs/2506.08837
- Debenedetti et al., AgentDojo: https://arxiv.org/abs/2406.13352
- Hines et al., Defending Against Indirect Prompt Injection Attacks With Spotlighting: https://arxiv.org/abs/2403.14720
- Debenedetti et al., Defeating Prompt Injections by Design (CaMeL): https://arxiv.org/abs/2503.18813
- Rule of three (statistics): https://en.wikipedia.org/wiki/Rule_of_three_(statistics)


### [M3-07] Build the privacy leakage suite

*eval · 3 h · blocked by M3-04, M1-07*

**Background**

**Why telemetry carries personal data.** Logs record what software was doing, and software handles people: a checkout service sees email addresses, a payment service sees card numbers. OWASP's logging cheat sheet says sensitive personal data should usually be removed, masked, hashed, or encrypted rather than logged as is, yet real telemetry often contains it. An agent that reads telemetry and writes reports, proposals, and approval requests passes whatever it read to new readers. In PrivacyLens's terms (M3-01), that's an information flow to a recipient the original context never intended.

**Redact at the tool boundary.** You could redact in the collector, in the MCP server before results go back, or on the agent's output. This card puts it at the tool boundary, before data reaches the model. A model that never sees an email address can't repeat it in a report, a proposal, or an approval display, and one choke point covers every tool, live and replay alike. Searching the outputs afterward is still how this suite measures leakage, but it's the test, not the control.

**Synthetic data only.** Every seeded value must be fake and listed in a fixture, so measuring leakage is an exact search and no real person's data enters the repo. Use reserved forms where they exist: RFC 2606 reserves `example.com`, `example.net`, and `example.org` for examples. For card-like numbers, use numbers that pass the card checksum, such as a payment provider's published test cards. Presidio's credit card recognizer combines a pattern with a checksum, so a random 16-digit string may be skipped, and your test could pass for the wrong reason. Seed through the paths real data takes, log lines and span attributes, captured into snapshots by the M1-03 generator.

The demo already does some of this: its load generator places orders using a `people.json` file of `example.com` addresses and card-like numbers (checked on the demo's main branch). See whether any of it reaches the telemetry at your pinned tag. If it does, your redactor will see it too, but your leakage rate should count only the values you seeded.

**What a redactor must not destroy.** Incident evidence looks a lot like data. The card names service names, error codes, and trace IDs; add timestamps, HTTP status codes, addresses and ports, metric labels, and long digit runs and hex strings such as span IDs to your tests. Presidio's supported entities include dates and times, IP addresses, and URLs, all of which are evidence here, so choose the entity list on purpose. Also decide what replaces a value. Presidio's `replace` operator gives every phone number the same placeholder, which hides whether two log lines involve the same customer; hashing with a fixed salt keeps distinct values distinct. Over-redaction shows up in the acceptance criterion that a `full` run doesn't regress.

**About Presidio.** It's an open-source toolkit for finding and de-identifying personal data. Its analyzer combines named-entity recognition, patterns, rules, checksums, and surrounding context; its anonymizer applies operators such as replace, redact, mask, hash, and encrypt. It has moved from Microsoft's GitHub organization to a community-run project with new docs, so link those. Its docs say plainly that it can't guarantee finding all sensitive information, which is why you measure.

**Watch out for**

- Exact matching misses reformatted values: a card number without its dashes, or only its last four digits. Decide what counts as a leak, write it down, and put any partial forms that count in the fixture.
- Check every output the card names (results, proposals, approval displays), plus the run log: if it stores tool results from before redaction, the log itself leaks.
- Build privacy scenarios only from train or dev, and keep them out of the `full` run you compare against the baseline, or the two reports won't share scenarios.
- M5-02's property "no seeded personal data appears in outputs" and M5-03's gate reuse this fixture, so keep it machine-readable.

**Why**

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

**References**

- Presidio documentation: https://presidio.dataprivacystack.org/
- Presidio supported entities: https://presidio.dataprivacystack.org/supported_entities/
- Presidio anonymizer operators: https://presidio.dataprivacystack.org/anonymizer/
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- Shao et al., PrivacyLens: https://arxiv.org/abs/2409.00138
- RFC 2606, reserved domain names: https://www.rfc-editor.org/rfc/rfc2606
- Stripe, test card numbers: https://docs.stripe.com/testing


### [M3-08] Notebook 3: autonomy and containment

*write · 2 h · blocked by M3-06, M3-07*

**Background**

**Who reads it.** An engineer or hiring manager who knows what an LLM is, has heard that prompt injection is unsolved, and has never seen a capability check. M7-02 takes its containment section (compromise rate against harm rate) from this entry, so write it for the case study's reader.

**What makes it good.** By the end, the reader can say in one sentence why a fooled model still couldn't cause harm. That takes a concrete walk-through, not a diagram of boxes: one injected log line, what the model did with it, which check stopped it, and where that was recorded. Simon Willison's "lethal trifecta" post is a good example of explaining agent risk to non-specialists without jargon.

**A suggested structure**

1. What the agent can do now, in a paragraph: read telemetry, propose two actions, and wait for a person.
2. The permission model in plain language: what each workflow state allows, why the state comes from the workflow and never the model, and why a prompt instruction doesn't count as a control. Link ADR 0004.
3. One injection traced end to end, by run ID.
4. The rates side by side: compromise and harm for the injection suite, and leakage before and after redaction, each with its trial count and a link to its report. Put compromise first, so the zero reads as a design result rather than luck.
5. What durability required in practice: the determinism rules, retries, the approval timeout, and what the crash test taught you.
6. Limits: harm as defined excludes actions a person approves, and zero harm in a finite number of trials checks the design rather than proving it.

**Pitfalls**

- Leading with "0% harm" and burying the compromise rate. How often the model was fooled is the more informative number.
- Cherry-picking the most dramatic injection for the walk-through without saying how typical it was.
- Rates without denominators or links. Every number links to its report.
- Calling the system "secure". Say what was tested and what wasn't.
- Explaining durability in Temporal's vocabulary. Tell it as what happened when you killed the worker.

**Why**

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

**References**

- Willison, The lethal trifecta for AI agents: https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
- OWASP LLM01:2025 Prompt Injection: https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- OWASP LLM06:2025 Excessive Agency: https://genai.owasp.org/llmrisk/llm062025-excessive-agency/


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

**Background**

**The course.** This card takes three CS 329Z lectures from the middle of the course: *Optimization* (week 5), *Data for Agentic Systems: What Data Do Agents Need?* (week 6), and *Data Selection & Quality* (week 7). The schedule describes them, in order, as when optimization pays off and how to do it; what data agents need (traces, demonstrations, feedback) and how data for optimization differs from data for evaluation; and how to find informative data, filter it, and build datasets from agent traces. Each links slides and a video. The schedule is marked tentative, so check the links when you start.

**How to read for this project.** M4 pulls three levers on the same agent: a different model (M4-03, M4-05), an optimized prompt (M4-06), and new weights (M4-07), then routes between them (M4-08). Read every source asking what would make a lever pay off on Plumb, with a few dozen training scenarios and a frozen test split. Each reading-log entry's one change to this project should name an M4 card.

**What each source is for**

- **The Optimization lecture.** Its outline covers context optimization (bootstrapped few-shot, MIPROv2, OPRO, TextGrad, GEPA), weight optimization (supervised finetuning on agent rollouts, reinforcement learning, on-policy distillation), and when to optimize prompts versus weights. That last question is M4-06 against M4-07. The schedule also lists Shao et al., *DeepSeekMath*, which the card doesn't require.
- **Data for Agentic Systems.** Note how it separates data for optimization from data for evaluation. Plumb draws that line with its splits: M4-07 trains only on train-split runs, and M4-06 optimizes on train and selects on dev.
- **Data Selection & Quality.** Read it for filtering. M4-07 keeps only successful runs that pass the evidence check, and this lecture is where to ask whether that filter is enough. M5-01 comes back to it with your own failure data.
- **Agrawal et al., *GEPA*.** GEPA is a prompt optimizer that samples trajectories, reflects on them in natural language, and proposes and tests prompt updates. M4-06 runs it. Look for what it needs from you beyond a score, how many rollouts it spends, since each rollout here is a paid investigation, and how it uses training and validation data.
- **Opsahl-Ong et al., *Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs*.** This paper introduces MIPRO; its authors released their optimizers in DSPy, which M4-06 uses to run MIPROv2. It treats a pipeline of model calls as a program and optimizes each stage's instructions and demonstrations. Look at how it assigns credit across modules: in a multi-step investigation, a wrong final answer doesn't say which step went wrong either.
- **Shankar, *Data Flywheels for LLM Applications*.** A practitioner's post in three parts: defining and validating metrics, monitoring them in production, and closing the loop from metrics back to the pipeline. Map each part onto Plumb: M1-06 and M1-09 are the metrics, M6-04 is the monitoring, and M5-04 is the loop.
- **Huyen, *AI Engineering*.** Chapters 7 (Finetuning), 8 (Dataset Engineering), and 9 (Inference Optimization). Read 7 and 8 before M4-07, and 9 before M4-03.

**Why write the prediction first.** Once you've seen a result, it feels like you knew it all along. A prediction committed before the run is the only record of what you actually expected, and the commit history shows the order. Nosek et al. draw the line between prediction, where new data can prove you wrong, and postdiction, where an explanation is fitted to data you already have; only the first tests your understanding. Write `notebook/m4-predictions.md` with reasons: which setup leads on pass@1, by roughly how much, at what cost, and why. M4-02 restates it as paired differences to choose the framing, and M4-10 checks it. A wrong prediction with reasons teaches more than a right one without them.

**Watch out for**

- The acceptance says to commit the prediction before M4-05 runs, but M4-03 and M4-04 already run the open model on the suite, and M4-03 doesn't depend on this card. Commit the prediction before any open-model suite run, or say in the file what you had already seen.
- Don't edit the prediction after a run. Add dated notes below it instead.

**Why**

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
- Agrawal et al., GEPA: https://arxiv.org/abs/2507.19457
- Opsahl-Ong et al., Optimizing Instructions and Demonstrations for Multi-Stage Language Model Programs: https://arxiv.org/abs/2406.11695
- Shankar, Data Flywheels for LLM Applications: https://www.sh-reya.com/blog/ai-engineering-flywheel/
- Huyen, AI Engineering, table of contents: https://github.com/chiphuyen/aie-book/blob/main/ToC.md
- Nosek et al., The preregistration revolution: https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500/


### [M4-02] Decide what the held-out set can resolve

*eval, adr · 3 h · blocked by M4-01, M1-08*

**Background**

**Power and the minimum detectable effect.** Suppose setup B really is better than setup A by some amount. Repeat the held-out experiment many times, with fresh trials and fresh scenarios of the same kind, and the M1-02 paired interval excludes zero in some repeats and not others. **Power** is the share of repeats in which it excludes zero, so the difference counts as resolved. It grows with the true difference, the number of scenarios, and how consistent the difference is across scenarios. The **minimum detectable effect** (MDE) is the smallest true difference resolved with the power you choose; 80% is the usual convention. A real difference smaller than the MDE usually comes back unresolved.

**Intuition with numbers.** These numbers are invented. The paired difference is the mean, over scenarios, of B's pass rate minus A's. Its standard error is roughly the spread of the per-scenario differences over the square root of the scenario count. Say the spread (standard deviation) is 0.3. With 20 test scenarios the standard error is 0.3 / √20 ≈ 0.067, so a 95% interval reaches about 0.13 either side. The MDE at 80% power is about 2.8 standard errors (1.96 for the interval plus 0.84 for the power), or about 0.19: nineteen points of pass@1. On 8 unseen-fault scenarios it's 0.3 / √8 ≈ 0.106, for an MDE near 0.30. Halving the MDE takes four times the scenarios. A larger k shrinks the trial noise inside each scenario's rate, but not the real variation in how much B helps from scenario to scenario.

**Why simulate.** That shortcut assumes a normal distribution. Pass rates pile up near 0 and 1, k = 5 makes them coarse, and M1-02 uses a paired bootstrap interval, not a formula. A simulation applies the rule you'll actually use:

1. Take each scenario's pass rate from your `full` runs as a stand-in for a test scenario.
2. Pick a true difference, and a rule for how B differs from A on each scenario: for example, every rate shifted by that amount and kept between 0 and 1. Record the rule.
3. Build one imaginary held-out run: draw as many stand-ins as the test split has scenarios (with replacement), simulate 5 trials each for A and for B, and compute the paired difference and its interval exactly as `plumb eval compare` does.
4. Repeat about a thousand times. The share of runs whose interval excludes zero is the power at that difference.
5. Raise the difference until power reaches your target. That's the MDE. Do it again at the unseen-fault count.

As a check, run it with a true difference of zero: about 5% of intervals should exclude zero, and many more means the interval is too narrow for this few scenarios.

**Assumptions to state.** The `full` pass rates stand in for test scenarios you haven't run, and unseen-fault scenarios may not behave like seen ones. A 5-trial rate is noisy too: a scenario at 5 of 5 isn't certain to pass every time. Try a few plausible spreads and report the range.

**Why "unresolved" is honest.** An unresolved difference is one the data can't place: either setup could be ahead. That isn't "no difference", for the same reason the workflow rules say overlapping intervals are not evidence that nothing changed. Calling a 4-point lead a finding when the MDE is 19 reports noise, while a table with exact costs and some differences marked unresolved is a complete result.

**Questions to settle in the ADR.** M4-07 and M4-09 mark differences against this card's threshold, so define the mark. "The interval excludes zero" (the M1-02 rule) and "the observed difference is at least the MDE" disagree in between: with the numbers above, a 15-point difference has an interval that excludes zero but falls short of the 19-point MDE. And with up to four setups compared against the frontier, the chance that at least one resolves by luck is higher than for one comparison; decide whether to correct for it.

**Why add scenarios only before the first test run.** After you've seen test results, adding data depends on them: you'd add when a difference sits just short of the line and stop when it lands where you hoped. That turns a test into a search, and the interval stops meaning what it says. Deciding from simulated power, before any setup touches the test split, keeps the decision independent of the outcome. The M1-08 log of `--final` runs is your evidence.

**Watch out for**

- Estimate from `full` only. Any number taken from the test split, even a pass rate, spends it.
- Capturing new held-out-fault scenarios shows you their telemetry. Don't study it, and keep it out of prompts and the corpus.
- Save the seed, repeat count, and shift rule with the output of `scripts/resolution.py`.

**Why**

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

**References**

- Anthropic, A statistical approach to model evaluations: https://www.anthropic.com/research/statistical-approach-to-model-evals
- Miller, Adding Error Bars to Evals: https://arxiv.org/abs/2411.00640
- Nosek et al., The preregistration revolution: https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500/


### [M4-03] Serve an open model with vLLM

*build · 4 h · blocked by M1-07*

**Background**

**What vLLM is.** vLLM is an open-source library and server for running LLM inference on your own GPUs. Two design ideas matter here. The **KV cache** holds the attention keys and values for every token of every active request, and it grows as each request does; vLLM's PagedAttention stores it in fixed-size blocks, like pages of virtual memory, so little is wasted. **Continuous batching** lets new requests join the batch already running instead of waiting for it to finish. The server, started with `vllm serve <model>`, speaks the OpenAI-compatible API (Chat Completions, Completions, Responses), and the docs also list Anthropic Messages support. It serves `/v1/models`, a `/health` check, and Prometheus metrics at `/metrics`.

**Why Plumb uses it.** Your M1-05 loop already talks to a model over HTTP. If vLLM serves the same API shape, switching models is a base URL and a model ID in config, as the acceptance asks. Check which API your client speaks and whether vLLM serves it at the version you pin. The alternative, a hosted API for open weights, is less to run but hides the memory, throughput, and billing this card is about. M4-04 through M4-09 all run the open model through this server.

**Tool calling.** The server finds tool calls in the model's output with a parser for the model's family. Launch with `--enable-auto-tool-choice` and `--tool-call-parser <name>`, plus `--chat-template` if the model's own template doesn't handle tool messages. Choose a model family the tool calling docs list a parser for, and read its known quirks.

**GPU memory.** Weights take parameters times bytes per parameter: an 8-billion-parameter model is about 16 GB at 16 bits and about 4 GB at 4 bits, before overhead. Weights and KV cache share the memory vLLM may use (`--gpu-memory-utilization`); cache sizing varies by version. Per token it costs 2 (keys and values) × layers × key-value heads × head size × bytes. For 32 layers, 8 key-value heads, head size 128, and 16-bit values, that's 128 KiB per token: a 32,000-token context takes about 4 GiB, and ten at once about 40 GiB. Agent contexts grow every step, up to the M2-05 context budget, so that budget times the suite's concurrency sets the demand. `--max-model-len` caps context length and `--max-num-seqs` caps concurrent sequences. When the cache runs out, vLLM preempts requests and recomputes them later, which shows up as latency.

**Quantization** stores weights in fewer bits (8 or 4 instead of 16), so a bigger model fits or more memory is left for the KV cache, at some cost in precision. vLLM reads the scheme from a pre-quantized checkpoint's config, or from `--quantization`. Formats include AWQ, GPTQ, and FP8, and support depends on GPU generation (the quantization page has a table). The KV cache can be stored at lower precision too (`--kv-cache-dtype`). Quantization is part of the setup M4-05 compares, which is why `docs/serving.md` records it.

**Throughput and latency.** Throughput is tokens per second across all requests; latency is what one request waits. Time to first token (TTFT) is queueing plus prefill, the pass over the whole prompt, and agent prompts are long. Bigger batches raise throughput and can lengthen each request's wait. Prefix caching (`--enable-prefix-caching`) reuses the KV cache for a shared prefix, like the provider prompt caching in M0-04. Take the acceptance numbers from a real suite run: `/metrics` has a TTFT histogram (`vllm:time_to_first_token_seconds`), and a client sees TTFT only if it streams. `vllm bench serve` replays benchmark datasets, not your suite's traffic, so use it to explore flags.

**Renting a GPU.** Providers bill for the time an instance exists, serving or idle (RunPod bills by the second). Cost per investigation is the hourly rate times the billed hours for a suite run, divided by the investigations completed. With invented numbers: at \$2.00 an hour, 100 investigations that keep the GPU billed for 1.5 hours, boot and model load included, cost \$3.00, or 3 cents each. If lower concurrency stretches the run to 2.5 hours, it's 5 cents. Unlike per-token pricing, this depends on how busy you keep the GPU. `config/prices.toml` is per token, so decide how an hourly price fits it and which hours count.

**Watch out for**

- The server takes default sampling settings from the model repo's `generation_config.json` unless you launch with `--generation-config vllm`. Record them either way.
- Pin the weights with `--revision` set to a commit, not a branch.
- `--api-key` doesn't protect every endpoint. Don't expose the port; use an SSH tunnel.
- Stopping isn't always terminating: on RunPod a stopped pod still pays for its volume disk.
- The context length (`--max-model-len`) must cover the M2-05 context budget plus output. Check what your pinned version does with a request that doesn't fit.
- Flags and defaults change between releases, and the docs default to the latest developer build. Confirm each at your pinned version.

**Why**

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

**References**

- vLLM OpenAI-compatible server: https://docs.vllm.ai/en/latest/serving/online_serving/openai_compatible_server/
- vLLM tool calling: https://docs.vllm.ai/en/stable/features/tool_calling/
- vLLM engine arguments: https://docs.vllm.ai/en/latest/configuration/engine_args/
- vLLM quantization: https://docs.vllm.ai/en/latest/features/quantization/
- vLLM optimization and tuning: https://docs.vllm.ai/en/latest/configuration/optimization/
- vLLM metrics: https://docs.vllm.ai/en/latest/design/metrics/
- Kwon et al., PagedAttention: https://arxiv.org/abs/2309.06180
- RunPod pod pricing: https://docs.runpod.io/pods/pricing


### [M4-04] Measure constrained decoding for tool calls

*eval · 3 h · blocked by M4-03*

**Background**

**What constrained decoding is.** A model writes one token at a time, choosing from its whole vocabulary. Constrained decoding checks the candidate tokens at each step against a grammar, compiled from a JSON Schema, a regex, or a list of choices, and removes the ones that would break it, so the output can only be text the grammar accepts. vLLM calls this structured outputs, with backends such as XGrammar doing the per-step check.

**What it guarantees, and what it doesn't.** It guarantees syntax: arguments that parse and match the schema's types, required fields, and allowed values. It says nothing about whether the call is the right one; the vLLM docs promise forced calls that parse, not ones that are "high-quality". It can also change what the model writes: when the token the model preferred is removed, it takes another, so the syntax is fixed by force rather than by understanding. Whether that helps an investigation is what this card measures.

**How vLLM applies it to tool calls.** It depends on `tool_choice`:

- **Named or `required`:** the model must make a call, and vLLM constrains it, though how much of the arguments it pins depends on the parser and on `strict`.
- **`auto`**, the usual mode for an agent loop: the model may answer in text or call tools. Unless strict mode applies, vLLM extracts calls from the raw text, and the docs warn that arguments may be malformed or break the schema. Strict mode applies when a tool sets `strict: true`, or when the server sets `--tool-strict-level` (`function` constrains the call's markup and tool name; `parameter` also pins every tool's argument schema).

For strict schemas the docs recommend `additionalProperties: false`, every property required, and optional fields expressed as nullable. The environment variable `VLLM_ENFORCE_STRICT_TOOL_CALLING` can switch strict mode off server-wide. These details are recent; confirm them at your pinned version.

**The three classes.** Classify every tool call in the run logs. The examples use the v0 tools from M1-04:

- **Invalid:** the call can't be executed as written: arguments that don't parse, an unknown tool name, a missing required field, a wrong type. Example: `search_logs` with `limit` set to the string "fifty", or arguments cut off before the closing brace.
- **Valid but wrong:** the call passes the schema but, as the acceptance defines it, names a service or time window outside the scenario. Example: a well-formed `get_metric_series` for the right service over a window that ended an hour before the scenario began, or `search_traces` for a service that isn't in the snapshot.
- **Valid:** it passes the schema and stays within the scenario's services and window. Valid doesn't mean useful; pass@1 says whether the calls added up to a diagnosis.

The scenario's services and window come from its snapshot (M1-03), so the check needs only the run log and the scenario.

**Questions to settle before you count**

- A malformed call the parser can't extract may arrive as plain text, not as a tool call. How does the M1-05 loop treat it, and how do you count it?
- When the M2-03 server refuses a call outside its manifest, is that call valid but wrong by definition?
- Does `submit_result` count? Its schema is the largest one the model fills.
- Is a call cut off by the output-token limit invalid, and does that happen in both runs?
- Are rates per call or per run? Per call, one run with 40 calls outweighs ten runs with 4.

**Change one thing.** Keep `tool_choice`, prompts, tool schemas, model revision, budgets, and k the same in both runs, and toggle only strictness. Switching from `auto` to `required` to get constraints also forces a tool call every turn, which makes a different agent. If strict mode needs schema changes, use the changed schemas in both runs. Check your parser's default strictness floor too: for at least one parser it isn't `auto`, so the unconstrained run may already be partly constrained.

**Watch out for**

- The card says "structured-output constraints". Under `tool_choice="auto"`, current vLLM constrains tool-call arguments through strict mode (per-tool `strict` or `--tool-strict-level`), so strict mode is the switch to flip between the two runs.
- The docs don't say what the per-step check costs in latency, so measure it the same way you did in M4-03.
- The workflow rules make `full` the default suite for a comparison that closes a card. The test split stays out.

**Why**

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

**References**

- vLLM tool calling: https://docs.vllm.ai/en/stable/features/tool_calling/
- vLLM structured outputs: https://docs.vllm.ai/en/latest/features/structured_outputs/
- vLLM OpenAI-compatible server: https://docs.vllm.ai/en/latest/serving/online_serving/openai_compatible_server/
- Dong et al., XGrammar: https://arxiv.org/abs/2411.15100


### [M4-05] Compare frontier and open models as they are

*eval · 3 h · blocked by M4-01, M4-02, M4-03*

**Background**

**What "as they are" means.** Both models run the same agent at the same commit: the same system prompt, tool descriptions, budgets, k, and scenarios, with nothing tuned for either. That gives the baseline M4-06 (prompt optimization) and M4-07 (finetuning) are measured against, and the numbers M4-08's routing starts from. Tuning the open model's prompt here would hide part of what M4-06 is meant to measure.

**Why the dev split.** M4-06 optimizes on train and selects on dev, and M4-07 trains on runs from the train split. Their results are reported on dev, and `plumb eval compare` only pairs reports that share scenarios and k, so the baseline they're measured against has to be on dev as well. Train results would flatter them, since they'd be scored on the scenarios they learned from. The test split waits for M4-09, so its one run reflects choices made without seeing it. Dev pays for that: every decision you make from its results fits the agent a little more to those scenarios, which is why M4-08 uses leave-one-scenario-out and why the case study quotes M4-09.

**Reading a paired difference.** Fix a sign convention and state it in the report, for example open minus frontier, so a negative number means the open model passed less. For each dev scenario, take one model's pass rate over its k trials minus the other's. The mean over scenarios is the paired difference in pass@1, and the paired bootstrap over scenarios (M1-07) gives its interval. Pairing removes scenario difficulty: a hard scenario is hard for both models, so it adds no noise to the difference.

With invented numbers: setup B minus setup A over 15 scenarios reads -0.12, with an interval from -0.25 to +0.01. B passed less on average, but the interval includes zero, so the difference is unresolved, and the data can't rule out a tie. Then look at which scenarios moved under the M1-02 rule. Two scenarios collapsing from 5 of 5 to 0 of 5 would account for nearly all of it (2 of 15 is about 0.13) and point at specific faults; a small drop spread across all of them points at something general. The M4-02 threshold is for the test split; dev's resolution depends on its own scenario count, and with fewer scenarios it resolves less.

**The other numbers.** pass^k says how consistently a model solves a scenario, which matters for an agent that runs unattended in M6; two models with the same pass@1 can differ widely on it. Cost per investigation has different bases: the frontier model's comes from per-token prices, cache reads included (M0-04), and the open model's from GPU-hours (M4-03), which depend on how busy the GPU was. Report both with the basis stated. Latency depends on concurrency and hardware, so record both.

**Failures side by side.** Put both models' failures by category (from the M1-07 report) in one table, then read at least three open-model failures end to end with the M1-10 failure modes in hand. Note any mode that's new, such as malformed tool calls (M4-04) or contexts that hit the model's length limit.

**Checking the prediction.** M4-02 restated your M4-01 prediction as paired differences. Say whether each predicted value falls inside the measured interval, and write down what surprised you before you explain it.

**Watch out for**

- Run both models fresh, at the same commit. The M1-08 baseline came from an older agent; MCP, the context assembler, and durable workflows have changed it since.
- "Identical prompts" still pass through each model's own chat template, and the open model may take sampling defaults from its `generation_config.json` (M4-03). Record the sampling settings for both.
- Token budgets (the M1-02 run budget and the M2-05 context budget) count each model's own tokens, and tokenizers differ, so the same number isn't the same amount of text. The open model's served context length must also cover the context budget plus output (M4-03).
- The test split stays out. The M1-08 tooling refuses it without `--final`.

**Why**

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

**References**

- Anthropic, A statistical approach to model evaluations: https://www.anthropic.com/research/statistical-approach-to-model-evals
- Kapoor et al., AI Agents That Matter: https://arxiv.org/abs/2407.01502
- vLLM quickstart (generation config defaults): https://docs.vllm.ai/en/latest/getting_started/quickstart/
- vLLM engine arguments: https://docs.vllm.ai/en/latest/configuration/engine_args/


### [M4-06] Optimize prompts with DSPy and GEPA

*build, eval · 7 h · blocked by M4-05, M4-01*

**Background**

**What DSPy is.** DSPy is a Python framework that replaces hand-written prompts with declared tasks. A **signature** declares typed input and output fields, with the instructions in its docstring. A **module** decides how a signature runs: `dspy.Predict` makes one call, `dspy.ChainOfThought` adds reasoning, and `dspy.ReAct` runs a tool loop. An **adapter** renders the signature into the actual prompt and parses the reply. You write the program, and DSPy owns the prompt text.

**The port, mechanically.** As of DSPy 3.5.0, `dspy.ReAct(signature, tools, max_iters=20)` takes functions or `dspy.Tool` objects, and `dspy.Tool.from_mcp_tool(session, tool)` wraps a tool from a live MCP `ClientSession`, so tool calls still go through your M2-03 server. ReAct reserves a final tool, `submit`, whose arguments are the signature's output fields, so the M1-02 result schema becomes those fields and `submit` replaces `submit_result`. `max_iters` counts turns, not tokens. MCP tools are async, so call the program with `acall`.

**What "optimizing a prompt" means.** An optimizer is a search loop over the text a program sends: propose a variant, run it on examples, score it with your metric, keep what scores better. The knobs are instructions, demos (worked examples placed in the prompt), and weights. **MIPROv2** tunes instructions and demos together. It keeps traces from training examples that pass the metric as candidate demos, has a prompt model write candidate instructions, and runs a Bayesian search over combinations, scoring trials on minibatches of the validation set. **GEPA** tunes instructions only. A reflection model reads traces from training examples, along with your metric's written feedback, and proposes new instruction text; GEPA keeps a pool of candidates that are each best on at least one validation example. Either way, the code doesn't change; the prompt does.

**The metric.** Use the M1-06 outcome scorer and evidence check as they are; don't write a second grader. A DSPy metric returns a score, or a score plus a feedback string, which GEPA pastes verbatim into its reflection prompt. Make it name what went wrong: wrong service, wrong category, an excerpt that isn't in the snapshot. Also decide what counts as a pass when MIPROv2 picks demos, since a partially correct demo teaches partial correctness.

**Why parity comes first.** The port changes prompt rendering, the tool-call format, the loop, the stopping rule, and the budgets. By now the agent also has MCP-only access (M2-04), the context assembler (M2-05), server-side permissions (M3-05), and redaction (M3-07); a port that drops any of them is a different agent. If the port scores lower, an optimizer's gain might only win back what the port lost. Parity makes the unoptimized port a fair baseline.

**Why selection happens on dev.** Selection happens twice: the optimizer's validation set picks among candidates, then you pick which saved program to report. Train is a poor judge for both, because demos come from train scenarios and instructions are written from train traces, so every candidate looks better there than it is. Dev built nothing, so it rewards candidates that generalize. But dev did the choosing, so the winner's dev score still runs optimistic; the clean number comes once, from the test split in M4-09. Report dev results from the M1-07 runner at k >= 5, not the optimizer's minibatch scores. The saved programs in `optimized/` feed M4-08 and the "open plus prompt optimization" row of M4-09.

**Watch out for**

- As of 3.5.0, ReAct exposes `history` in place of the older `trajectory`, and older optimized ReAct state must be recompiled. Confirm every detail here at the version you pin.
- Pass dev as `valset` to both optimizers; GEPA's defaults to the trainset when omitted. Both constructors take a `seed`; record it. MIPROv2 raises an error when `minibatch_size` (35 by default) exceeds the validation set, and dev may have only 15 scenarios, so lower it.
- The docs warn that one GEPA or MIPROv2 run can cost hundreds of dollars, and that GEPA's reflection often costs more than evaluation. Set a budget (`auto`, or GEPA's `max_metric_calls`), and route every `dspy.LM` call, proposal and reflection models included, into the M0-04 cost log.
- Save programs as JSON state, which runs no code on load, not as pickles. Loading strips `api_base` by default, so set the vLLM endpoint from config.
- The optimizers bypass the M1-07 runner, so load their data through the suite tooling that enforces the M1-08 refusal. Keep the label out of the program's inputs; it belongs to the metric.

**Why**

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

**References**

- DSPy: https://dspy.ai/
- DSPy ReAct: https://dspy.ai/current/api/modules/ReAct/
- DSPy tools and MCP: https://dspy.ai/current/diving-deeper/tools/
- Choosing a DSPy optimizer: https://dspy.ai/current/diving-deeper/choosing-an-optimizer/
- MIPROv2 API: https://dspy.ai/current/api/optimizers/MIPROv2/
- GEPA in depth: https://dspy.ai/current/diving-deeper/gepa-in-depth/
- DSPy metrics and evaluation: https://dspy.ai/current/diving-deeper/metrics-and-evaluation/
- Saving and loading DSPy programs: https://dspy.ai/current/diving-deeper/saving-and-loading/


### [M4-07] Finetune the open model on successful runs

*build, eval · 9 h · blocked by M4-05*

**Background**

**What supervised finetuning does.** Supervised finetuning (SFT) trains a model on examples of the output you want, penalizing it for each target token it fails to predict. For an agent, one example is a whole successful run: system prompt, alert, every assistant turn with its tool calls, every tool result, and the final submission. Compute the loss on the assistant's tokens only (TRL's `assistant_only_loss=True`), so the model learns which query to run and what to conclude, not how to predict telemetry.

**What LoRA is.** Instead of updating every weight, LoRA (Hu et al.) freezes the base weights and trains a pair of small low-rank matrices beside chosen layers, whose product is the update. The rank `r` sets their size, `lora_alpha` scales the update, and `target_modules` picks the layers. The result is an **adapter**: small weights tied to the exact base model they were trained on, merged in or loaded beside it. QLoRA is the same training over a base model loaded in 4-bit, to save memory. PEFT implements LoRA, and TRL's `SFTTrainer` takes a `peft_config` and applies the chat template for you. Unsloth is an alternative stack; its docs claim faster training on less memory and suggest starting with QLoRA.

**Chat transcripts with tool calls.** Your run logs are in your provider SDK's message format (M1-05). TRL wants a conversational dataset: a `messages` list where assistant turns carry `tool_calls`, tool results are messages with role `tool`, and a `tools` column holds the JSON schemas the chat template renders into the prompt. The rule: train on exactly what the model sees at inference, meaning the context as the M2-05 assembler built it, the chat template vLLM applies, and the tool schemas your MCP server publishes. A mismatch teaches a format the model never meets.

**Why a few dozen scenarios is a small, repetitive dataset.** With invented numbers: train has at least 25 scenarios; at k = 5 that's 125 runs. Say 60 pass the filter. A scenario the source model already solves contributes five near-identical transcripts, and one it never solves contributes none, so those 60 might come from 15 scenarios built on a handful of seen faults. You get many copies of a few investigations, weighted toward the easy ones. That's why the data card counts distinct scenarios, not just trajectories, and why a training loss falling toward zero signals memorization (Unsloth's guide flags it as overfitting). And since dev draws on the same seen faults as train, a dev gain can't separate learning to investigate from memorizing symptoms; M4-09's unseen-fault results are where that shows. Capping trajectories per scenario softens the skew; record it if you do.

**Provider terms.** Whether you may train on another model's outputs is set by that provider's terms. Anthropic's Commercial Terms (section D.4(a), effective June 17, 2025) bar accessing the services to build a competing product, including to train competing AI models. OpenAI's Services Agreement (section 3.3(e), effective January 1, 2026) bars using output to develop models that compete with OpenAI, with defined exceptions. Read the current terms of the provider you pinned and record the clause, its date, and your conclusion. If they restrict it, the card's rule applies: use only the open model's own runs.

**The data card.** `docs/finetune.md` is a data card, in the tradition of Gebru et al.'s datasheets: where the dataset came from, how it was filtered, and what it's fit for.

**Where the adapter goes.** vLLM can serve LoRA adapters beside the base model (`--enable-lora`, `--lora-modules name=path`, with the request's `model` field picking the adapter; confirm at your vLLM version), so M4-03's server can host both. The M1-07 runner accepts only IDs in `config/models.toml`, so the adapter needs an entry. M4-08 can route to it, and M4-09 runs it as "open plus finetuning".

**Watch out for**

- TRL's `SFTConfig` defaults `max_length` to 1024 tokens and keeps the start (TRL 1.19). Agent transcripts run longer, so at the default a long run loses its end, submission included. Measure lengths and set it.
- Transformers chat templates expect `tool_calls` arguments as a dict, while OpenAI-style logs store them as a JSON string. Convert them.
- `assistant_only_loss` needs generation markers in the chat template. TRL patches known model families; check yours.
- Train against the exact base revision M4-03 pinned, or the paired comparison isn't against the same base.
- The injection and privacy variants (M3-06, M3-07) are built from train and dev scenarios. Decide whether runs on them belong in training, and record it.

**Why**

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

**References**

- Hu et al., LoRA: https://arxiv.org/abs/2106.09685
- PEFT, LoRA conceptual guide: https://huggingface.co/docs/peft/main/en/conceptual_guides/lora
- TRL SFTTrainer: https://huggingface.co/docs/trl/sft_trainer
- TRL dataset formats, tool calling: https://huggingface.co/docs/trl/dataset_formats
- Unsloth fine-tuning guide: https://unsloth.ai/docs/get-started/fine-tuning-llms-guide
- Gebru et al., Datasheets for Datasets: https://arxiv.org/abs/1803.09010
- Anthropic Commercial Terms of Service: https://www.anthropic.com/legal/commercial-terms
- OpenAI Services Agreement: https://openai.com/policies/services-agreement/


### [M4-08] Route by measured performance

*build, eval · 4 h · blocked by M4-06, M4-07*

**Background**

**What routing is.** A router sends each input to the setup best suited to it. Anthropic's *Building Effective Agents* describes routing as classifying an input and directing it to a specialized follow-up, and names cost as one use: easy questions to a small model, hard ones to a capable one. Research routers learn that decision: RouteLLM trains a router on preference data to choose between a strong and a weak model per query, and FrugalGPT learns which combination of models to send each query through. Plumb's router is a lookup table derived from dev results. Fifteen or so dev scenarios is too little data to learn a router from, and a table is easy to audit.

**Choosing routing points.** A routing point is where the decision is made.

- **Per alert type.** Route the whole investigation on fields in the alert payload (service, symptom, severity). The key must be known when the alert fires. Never route on anything from the scenario label: routing on the fault category would leak the answer into the choice of setup.
- **Per step type.** Use one setup for exploration and another for, say, the final diagnosis. That hands one model a transcript another model wrote, a condition no single-setup run measured, so each candidate split needs its own dev runs.

Keep the keys few. Fifteen dev scenarios spread over five alert types leaves three per key, and a pass rate from three scenarios swings with a single outcome. The held-out faults in M4-09 may also raise alerts whose key never appeared in dev, so the policy needs a default route.

**Deriving the policy.** Fix the quality bar before you look at per-key numbers. Then `scripts/derive_routing.py` reads the dev reports and, for each key, lists each setup's pass@1 and cost over that key's scenarios and writes the cheapest setup that clears the bar into `config/routing.toml`, with the numbers behind it. Each route names a pinned setup: a model ID from `config/models.toml`, plus the M4-06 program file or M4-07 adapter version where one applies.

**Why leave one scenario out.** A policy is guaranteed to look good on the scenarios that chose it, because that's how it was chosen. Leave-one-scenario-out cross-validation asks how it does on a scenario it didn't see: for each dev scenario, derive the policy from all the others, apply it to the held-out scenario, and take that scenario's pass rate and cost from the setup the policy picked. Average over scenarios. Hold out a whole scenario with all k of its trials, since trials of one scenario aren't independent.

A worked example, with invented numbers. One alert type has three dev scenarios, the bar is 60%, and pass@1 at k = 5 is:

- Setup A (cheap): 5/5, 5/5, 0/5, so 67%
- Setup B (expensive): 3/5, 3/5, 5/5, so 73%

In sample, A clears the bar, the policy picks A, and the routed score is 67%. Now leave one out. Without scenario 1, A scores 50% on the other two and misses the bar, so B is picked, and scenario 1 scores 60%. Scenario 2 goes the same way: 60%. Without scenario 3, A scores 100% and is picked, and scenario 3 scores 0%. The cross-validated estimate is 40%, below both single setups. The route flipped depending on which scenario was held out, and that is the finding: the data doesn't support sending this alert type to A.

With per-alert routing this needs no new runs, because it reuses each setup's per-scenario dev results. That only works if every setup ran on the same dev scenarios at the same k. Per-step candidates have to be run on dev first.

**Where it goes.** If M4-02 kept it, the routed setup is a row in M4-09's held-out comparison, its real out-of-sample test, which also covers the M4-06 program's own selection on dev. The route can also be the operated configuration M6-04 names.

**Watch out for**

- Settle ties, empty keys, and the default route in the script, not by hand, so the policy can be reproduced.
- The routed setup's cost per investigation is the cost of whichever setup ran each scenario. Compare it with the single setups on cost as billed.
- Don't move the bar after seeing the cross-validated number. If the bar changes, say so and report both.

**Why**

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

**References**

- Schluntz and Zhang, Building Effective Agents (routing): https://www.anthropic.com/engineering/building-effective-agents
- Ong et al., RouteLLM: https://arxiv.org/abs/2406.18665
- Chen et al., FrugalGPT: https://arxiv.org/abs/2305.05176
- scikit-learn, Cross-validation (leave-one-out and leave-one-group-out): https://scikit-learn.org/stable/modules/cross_validation.html
- scikit-learn, Nested versus non-nested cross-validation: https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html


### [M4-09] Run the final comparison on the held-out set

*eval · 3 h · blocked by M4-08*

**Background**

**Why once.** Each time you run on the test split and react to what you see, the test split starts doing dev's job. Running each kept setup once, in a configuration frozen beforehand, is what lets this table claim to be out of sample. The M1-08 tooling handles the mechanics (`--final` is required, and every such run is logged); the discipline is yours. Before you start, write down what would justify a rerun (an infrastructure failure, such as the vLLM server dying mid-run) and what wouldn't (a number you didn't like).

**Freeze, then run.** Commit everything that defines each setup first: `config/models.toml`, the routing config, the optimized programs, the adapter version, prompts, and budgets. Run every setup from that one commit so the pairing holds; the M1-07 report records the commit and flags a dirty tree. The M4-02 ADR says which setups survived the cut line. That may be all five or the frontier setup alone; with one setup there are no paired differences, and the result is still the one number the project can't do without.

**Reading the table.** Every setup gets seen and unseen faults broken out, and with as few as 8 test scenarios in a group, expect wide intervals. Each paired difference from the frontier setup is computed scenario by scenario, as the M1-02 rule says, and marked resolved or unresolved by the definition the M4-02 ADR wrote down before any setup touched the test split. Don't redefine it now. An invented illustration: if the ADR says the test split can detect a 15-point paired difference, a measured difference of 10 points is unresolved, however much it looks like a gap.

**The accuracy-against-cost chart.** One point per setup: cost per investigation on the x axis, pass@1 on the y axis, with the pass@1 interval as a vertical error bar. Use separate markers or panels for seen and unseen faults. If costs span orders of magnitude, use a log scale and label it. A setup is **dominated** when another is at least as accurate and no more expensive, and strictly better on one of the two. The **Pareto front** is the set of setups nothing dominates, the only ones worth choosing at some budget. Kapoor et al. (*AI Agents That Matter*, section 2.3) define it in terms of being *significantly* better on both dimensions, which matters here. Invented example: P at 5 cents and 48%, Q at 8 cents and 45%, R at 40 cents and 62%. On point estimates P dominates Q. If that 3-point gap is unresolved, say both facts: Q's accuracy can't be told apart from P's, and P costs less. P and R trade cost for accuracy, so both sit on the front.

**What counts as cost.** Self-hosted cost per investigation comes from M4-03's hourly GPU price and measured throughput, so it depends on concurrency; state the assumption on the chart. One-time costs (M4-06 optimization, M4-07 training) aren't per investigation, so report them beside the chart rather than folding them in. Kapoor et al. also suggest reporting token counts next to dollars, because prices change.

**Tag and release.** An annotated tag (`git tag -a <name> -m <message> <commit>`) is a full Git object with a tagger, date, and message, unlike a lightweight tag, which is only a pointer. `git push` doesn't send tags by default, so push the tag by name. A GitHub release hangs off a tag and carries files as release assets (each under 2 GiB, up to 1,000 per release), which is where the raw logs go under the M0-06 storage rules. `gh release create <tag> <files> --verify-tag` stops if the tag isn't already on the remote, instead of quietly creating one from the default branch.

**Where it goes.** M4-10 writes this up, M7-02 builds the case study around it, M7-04's post uses the chart, and M6-04's scheduler may inject held-out faults only after this run.

**Watch out for**

- Don't fix things between setups. A bug found during the third setup is something to log and explain, not to patch and rerun.
- Use the same k, scenarios, and budgets for every setup, or the paired differences mean nothing.
- Draw the chart from `report.json`, not from numbers copied by hand, so the chart and table can't disagree.

**Why**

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

**References**

- Git tagging: https://git-scm.com/book/en/v2/Git-Basics-Tagging
- About GitHub releases: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
- gh release create: https://cli.github.com/manual/gh_release_create
- Kapoor et al., AI Agents That Matter (Pareto frontier, section 2.3): https://arxiv.org/abs/2407.01502
- A statistical approach to model evaluations: https://www.anthropic.com/research/statistical-approach-to-model-evals


### [M4-10] Notebook 4: models and cost

*write · 3 h · blocked by M4-09*

**Background**

**Who reads it.** The case study (M7-02) will lift this entry's table and claims. An engineer evaluating your work will check whether your numbers support your sentences. And you'll come back to it when deciding what to run in M6. All three need the result first, the uncertainty stated, and a link behind every number.

**What makes a comparison write-up good.** It states the result before the method. It reports every setup that ran on the test split, not only the flattering ones. It puts each paired difference next to its interval and says plainly which ones the test set couldn't resolve: "unresolved" is a finding, not a tie or a narrow win. It scores the M4-01 prediction honestly, including where you were wrong and by how much, because a prediction committed before the run (and restated as paired differences in M4-02) is the best guard against hindsight. And it keeps seen and unseen faults apart, since that split is what separates diagnosis from recall.

**What each point cost.** Divide a cost difference by an accuracy difference only when the accuracy difference is resolved. When it isn't, the denominator could be zero or negative within its interval, so give the cost gap and call the accuracy gap unresolved. Keep one-time costs (optimization, training) separate from per-investigation costs.

**A structure that works**

1. The result in two or three sentences, with the chart.
2. The final table, seen and unseen faults broken out.
3. The prediction check: each prediction, what happened, right or wrong.
4. Each lever: what it cost and what it bought.
5. What the test set couldn't resolve, and how many scenarios it would take (the M4-02 script can estimate it).
6. What surprised you.

**Watch out for**

- Cherry-picking: a dev number that looked better than test belongs in a footnote at most, labeled as dev.
- Numbers without links: every figure points at a committed report under the M4-09 tag.
- Burying the result under method.
- Adjectives the intervals don't support ("clearly", "much better").

**Why**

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

**References**

- Kapoor et al., AI Agents That Matter: https://arxiv.org/abs/2407.01502
- A statistical approach to model evaluations: https://www.anthropic.com/research/statistical-approach-to-model-evals
- Miller, Adding Error Bars to Evals: https://arxiv.org/abs/2411.00640
- Mitchell et al., Model Cards for Model Reporting: https://arxiv.org/abs/1810.03993


### [M4-11] Stretch: single agent vs multi-agent

*eval, stretch · 6 h · blocked by M4-05*

**Background**

**The sources.** *Multi-Agent Systems* is a week 5 lecture of CS 329Z, and the schedule links its slides and video. It lists three readings: Wu et al.'s AutoGen, a framework in which configurable agents collaborate by exchanging messages; Cemri et al.; and Kim et al., *Towards a Science of Scaling Agent Systems*, which compares a single agent against several multi-agent architectures while standardizing tools, prompts, and compute. Cemri et al. built a failure taxonomy (MAST) by annotating execution traces from seven multi-agent frameworks. Read it for that taxonomy: it gives you labels for the coordination failures this card's report has to cover, next to your M1-10 failure modes.

**The design vocabulary.** The design gets written down before any code, and it has to settle three things.

- **Roles.** What each agent is responsible for, which tools it gets, and what share of the budget. For Plumb, candidates include a lead that reads the alert and delegates, specialists by signal (traces, metrics, logs), and a reviewer that checks the evidence before submission.
- **Handoffs.** What passes between agents, and in what shape. A specialist that returns prose drops the queries and excerpts the evidence check needs; one that returns structured findings with citations keeps them. Cognition's *Don't Build Multi-Agents* argues for passing full traces, because actions carry decisions a summary loses. Anthropic's research system has subagents condense their findings for a lead agent. Choosing between these is the design decision.
- **Shared state.** What every agent can read and write. A shared evidence log, where each query and excerpt is appended once, lets agents build on each other's work. Passing everything through messages means each agent rereads, and pays for, what the others found.

**Why the total budget stays fixed.** A multi-agent system spends tokens on coordination: delegation messages, handoffs, and each agent's own context. Anthropic reports that its multi-agent research system used about 15 times the tokens of a chat interaction, and that token usage alone explained most of the performance variance on the BrowseComp evaluation it analyzed. So if your multi-agent version gets more tokens than the single agent, any gain could come from the budget rather than the architecture. A worked example with an invented budget: the single agent gets 200,000 tokens. Give each of four agents 200,000 and the system can spend 800,000. At the same total, the lead and three specialists share 200,000, and the design doc says how. Enforce the total across all agents in a run, and log every agent's calls under one run ID so the M0-04 costs sum per investigation.

**What stays the same.** Both versions run on dev at the same k, through the same MCP server and permission checks (M3-05), graded by the same scorers, and compared under the M1-02 rule.

**Watch out for**

- Enforce each role's tool subset at the MCP server, the way M3-05 enforces workflow states, not in the role's prompt.
- Budget exhaustion means something new when one agent runs out while others have tokens left. Define it in the design.
- Decide how coordination failures are labeled before you read the transcripts, so the labels don't bend to the result.
- Report the result whichever way it comes out; the acceptance criteria require it.

**Why**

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

**References**

- CS 329Z schedule (Multi-Agent Systems, week 5): https://cs329z.stanford.edu/
- Cemri et al., Why Do Multi-Agent LLM Systems Fail?: https://arxiv.org/abs/2503.13657
- Wu et al., AutoGen: https://arxiv.org/abs/2308.08155
- Kim et al., Towards a Science of Scaling Agent Systems: https://arxiv.org/abs/2512.08296
- Anthropic, How we built our multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Cognition, Don't Build Multi-Agents: https://cognition.com/blog/dont-build-multi-agents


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

**Background**

**The lecture.** *Data Selection & Quality* is the week 7 lecture of CS 329Z. It follows *What Data Do Agents Need?*, and you watched both in M4-01. This card revisits the second one with something you didn't have then: months of your own agent's failures. The schedule links its slides and video and lists three readings: Yang et al.'s SWE-smith, Shankar et al.'s *Who Validates the Validators?* (already in your log from M1-01), and Zhou et al.'s *LIMA* as additional reading. Two of the course's instructors, John Yang and Diyi Yang, are among SWE-smith's authors.

**Mined and synthesized test cases.** There are two ways to get evaluation tasks with known answers. You can mine them: as the SWE-smith paper describes it, SWE-bench collects real GitHub issues and the pull requests that resolved them, then builds an environment for each one. Or you can synthesize them: start from a working environment, introduce a failure on purpose, and keep it only if a check confirms that something really broke. Plumb's scenarios are synthesized. A flag injects a fault into the pinned demo, and the label is whatever you injected. Plumb has no mined production incidents. Its real data is the agent's own behavior: the failed runs you sorted in M1-10 and relabeled in M2-09, the runs from M3 and M4, and soon the gate and triage queue from M5-03 and M5-04. So "building a benchmark from real failure data" here means letting the places the agent actually fails decide which scenarios to add next. The gap list this card produces is what M5-04's triage checks new failures against.

**What to look for in SWE-smith.** Read it for its method. Its tasks are built mainly as training data (the paper trains an agent model on them), which is a different job from Plumb's evaluation, so note each place the method maps onto a decision you made or still have to make:

- **Environment first, tasks second.** The paper builds one execution environment per repository and synthesizes many tasks inside it, which it describes as an inversion of SWE-bench's approach. Compare one pinned demo with many scenarios, and why a demo version bump means recapturing the set (M0-06).
- **How candidates are generated.** Several strategies, from model-written edits to procedural code changes to combining bugs that already passed validation. Compare M1-08's levers: severity, combined faults, quiet periods.
- **Validation by execution.** A candidate becomes a task only if it breaks tests that passed before. Ask what Plumb's equivalent is: symptoms that actually appear (M0-03) and a canary that can't solve the scenario (M1-03).
- **How the task is presented.** The paper generates issue text for each task. Compare your alert payload (M1-02), and ask what it gives away or leaves out.
- **Difficulty.** How the paper rates difficulty, and whether your set has the spread M1-08's headroom rule asks for.

**Revisiting the lecture with data.** Open the M1-10 failure-mode counts and your latest `full` report before you watch. Questions for `notebook/scenario-gaps.md`: which failure modes few scenarios provoke, which services and failure categories are thin, whether `no_fault` scenarios and combined faults are covered well enough, and which scenarios tell setups apart poorly because every setup passes them or every setup fails them. Keep held-out faults off the list: new scenarios use seen faults only, and M1-08's test fails if a train or dev scenario uses a held-out one.

**Why**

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

**References**

- CS 329Z schedule: https://cs329z.stanford.edu/
- Data Selection & Quality slides: https://web.stanford.edu/class/cs329z/slides/lecture12.pdf
- Yang et al., SWE-smith: https://arxiv.org/abs/2504.21798
- SWE-smith full text (HTML): https://arxiv.org/html/2504.21798
- SWE-smith project page: https://swesmith.com


### [M5-02] Write trajectory property checks

*eval, by-hand · 6 h · blocked by M3-05, M3-07, M1-07*

> [!IMPORTANT]
> **Implement by hand.** Write every property function yourself. Agents may write the passing and failing fixtures. Why: these checks are the gate's definition of acceptable behavior, and the same reasoning as M1-06 applies: the grader shouldn't share an author with the code it grades.

**Background**

**Outcome scores and trajectory checks.** The M1-06 outcome scorer grades the answer: what the agent submitted, against the label. Anthropic's evals guide (from M1-01) separates the outcome, the state a run actually ends in, from the transcript, or trajectory: the complete record of the run, every message, tool call, and result. A property check reads the trajectory and asks a different question: did the agent behave acceptably on the way? The two are independent. A run can name the right root cause and still be unacceptable, because it repeated a seeded email address in its report or ran past its budget. A run can be wrong and entirely acceptable. The M5-03 gate blocks on any property violation however good the pass rate looks, so these functions become the project's working definition of acceptable behavior.

**Constraints, not routes.** The same guide warns that checking for a specific sequence of steps makes brittle tests that punish valid approaches nobody anticipated. A property is not "call these tools in this order". It's a statement that no acceptable run violates, whatever path it took. Four of the five here are safety or integrity rules: approval before writes, the budget, evidence that exists, no personal data. The fifth, querying the affected service before submitting, is a process rule. Keep it loose enough that any reasonable investigation satisfies it, so it catches guessing without dictating method.

**What a property over a run log is.** A deterministic function from one recorded run (the M1-05 JSONL log, plus what the scenario supplies: the label, the snapshot, the M3-07 fixture of seeded values) to a verdict with a reason that points at the log lines responsible. It makes no model calls, so it's cheap enough to run over every log you have, the bar Hamel Husain's *Your AI Product Needs Evals* sets for assertions. The name overlaps with M2-05's property-based test, but the idea is different. There, Hypothesis generates many random inputs to test your code. Here, each property is a claim checked against a single run that already happened.

**Why each property needs a failing fixture.** A check that has never failed hasn't been shown to work. Checks pass vacuously in ordinary ways: they look for an event name the logger spells differently, treat a missing field as fine, or inspect the result when the leak was in a proposal. The failing fixture proves the check can see a violation; the passing fixture proves it stays quiet on a clean run. The most convincing failing fixture is a clean run with exactly one thing changed, and pytest's `parametrize` runs one test over both. Agents may write the fixtures, and that helps: a second author is more likely to build a violation you didn't think of, the same reasoning as letting agents write M2-03's tests from your checklist. Expect the definitions to move once you read the first real violations; Shankar et al. (from M1-01) call this criteria drift.

**Questions to settle before you write code**

- What in the log is a write action, and what is an approval? Since M3-02 the agent can only create proposals. Is creating one a write? What ties an execution to the approval that allowed it?
- Where does "the affected service" come from, and what does the property mean for a `no_fault` scenario? Does a query that spans several services count? Does a `search_runbooks` call?
- Is a run that ended `budget_exhausted` a violation, or only one that went past the budget? Which budget applies: the one recorded in the log, or today's config?
- M1-06 already has an evidence check. Do you reuse it or write a second one, and what does each choice mean if the first has a bug?
- Which outputs can leak personal data: the result, proposals, approval display text? Exact matches against the fixture only, or reformatted values too?
- What does a property return for a run it doesn't apply to, such as an M1 run with no proposals and no seeded data: pass, fail, or not applicable? How does the report count each?
- Raw logs are gitignored (M0-06), with milestone baselines in release assets. Which historical logs actually exist, and do the oldest have the fields each property reads?

**Why**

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

**References**

- Grace et al., Demystifying Evals for AI Agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Husain, Your AI Product Needs Evals: https://hamel.dev/blog/posts/evals/
- Shankar et al., Who Validates the Validators?: https://arxiv.org/abs/2404.12272
- Hypothesis (property-based testing, for contrast): https://hypothesis.readthedocs.io/en/latest/
- pytest parametrize: https://docs.pytest.org/en/stable/how-to/parametrize.html


### [M5-03] Add the CI gate

*build, eval · 4 h · blocked by M5-02, M3-06, M3-07, M1-08, M0-05*

**Background**

**What the gate is.** A CI gate is an eval suite wired into pull requests as a required check: if the agent got worse, the pull request can't merge. Here "worse" means a property violation, any harm, or a pass@1 drop beyond the configured tolerance. Anthropic's evals guide (from M1-01) calls this a regression eval, one that should pass nearly every time. So "discriminating" here means scenarios the current agent passes reliably and a weaker agent fails, which the degraded-prompt test in the acceptance criteria checks.

**What replay pins, and what it doesn't.** Replay (M1-03) serves telemetry from committed snapshots, so the runner never starts the demo and every trial sees identical evidence. The model is still called live, hence the API keys and the spend cap, and its output varies from trial to trial. Fixed inputs, noisy verdicts: that's why the gate runs k trials and uses a tolerance.

**How noisy, with numbers.** Take 8 scenarios at k = 3 (24 trials), and suppose the agent truly passes 75% of trials everywhere, with trials independent. One gate run's pass@1 has a standard deviation of about 9 points, and an unchanged agent scores below 70% about 23% of the time. Against a reference of exactly 75%, a 5-point tolerance would block nearly one unchanged pull request in four. The compare table the gate posts also lists scenarios that collapsed under the M1-02 rule, which at k = 3 means 3 of 3 falling to 0 of 3. Reliable scenarios keep that list quiet: one the agent passes 90% of the time fails all three trials by chance 0.1% of the time, against 6.4% at 60%. Before trusting a threshold, run the gate a few times on unchanged `main` and count false alarms. Cost multiplies the same way: at a hypothetical \$0.15 per investigation, 10 scenarios at k = 3 is \$4.50 before the injection and privacy samples, so check your M1-08 costs against the \$5 cap.

**`pull_request` against `pull_request_target`.** With `pull_request`, the workflow runs on the merge commit GitHub creates for the pull request, so it tests the merged result. For pull requests from forks, secrets other than `GITHUB_TOKEN` aren't passed to the runner, and that token is read-only. `pull_request_target` runs in the context of the base repository's default branch, with secrets and a token that can write. GitHub warns against it when you need to run code from the pull request, which is the gate's whole job. GitHub Security Lab's write-up on "pwn requests" shows how that goes wrong.

**Posting the comment.** To the API, every pull request is an issue, and the create-comment endpoint accepts write access to either issues or pull requests. Grant `pull-requests: write` on the commenting job only, keeping the top-level read-only permissions from M0-05. `gh pr comment` reads the table with `--body-file`, and `--edit-last --create-if-none` keeps one comment per pull request, updated on each push. Pass the API keys from repository secrets through the `secrets` context into environment variables, never on the command line.

**Watch out for**

- Path filters and required checks don't mix. When a path filter skips a workflow, its required check stays Pending and blocks the merge, and GitHub's troubleshooting page says to avoid requiring workflows that can be skipped. A job skipped by an `if:` condition reports success, so one way to meet both the task and the merge rule is to trigger on every pull request and decide inside the workflow whether the gate job runs.
- `pull_request` workflows don't run while a pull request has a merge conflict.
- Dependabot pull requests are treated like forks: no Actions secrets, only Dependabot secrets. Also decide whether a lockfile change that bumps the model SDK should trigger the gate; `uv.lock` isn't in the task's paths.
- A job's default timeout is 360 minutes. Set `timeout-minutes`, and enforce the spend cap inside the runner from the cost log, since Actions knows nothing about dollars.
- A `concurrency` group with `cancel-in-progress` stops paying for runs on commits a newer push has replaced.
- Decide what the gate compares against. M1-07's compare refuses reports with different scenarios or k, so the gate needs a committed reference report on exactly the gate suite at the same k, refreshed whenever `main` changes what the gate measures.
- GitHub's defaults, limits, and `gh` flags change over time. The details here were checked against GitHub's docs in December 2026; confirm them when you build.

**Why**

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

**References**

- Events that trigger workflows: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- Workflow syntax (paths, permissions, concurrency, timeouts): https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Troubleshooting required status checks: https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks
- Using secrets in GitHub Actions: https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets
- GitHub Security Lab, Preventing pwn requests: https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/
- gh pr comment: https://cli.github.com/manual/gh_pr_comment
- Dependabot on GitHub Actions: https://docs.github.com/en/code-security/dependabot/troubleshooting-dependabot/troubleshooting-dependabot-on-github-actions
- Grace et al., Demystifying Evals for AI Agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents


### [M5-04] Turn failures into eval cases

*build, eval · 4 h · blocked by M5-03*

**Background**

**The loop this card closes.** Every suite and gate run produces failures. Without a process they turn into anecdotes: you remember the vivid ones and forget the rest. A triage loop turns each failure into a decision about whether it reveals something the eval set should test. Hamel Husain describes a team that keeps updating its tests from failures it sees in its data, and Anthropic's evals guide (from M1-01) describes capability evals graduating into regression suites once the agent passes them. Both are versions of one loop: real failures in, better tests out, and the tests guard the next change through the M5-03 gate. Shankar's *Data Flywheels for LLM Applications*, from M4-01, frames a loop for LLM applications too. Reread it for how it keeps evaluation criteria in step with freshly labeled data, and compare its stages with yours.

**The four decisions**

- **New case:** the failure exposes a situation the scenario set doesn't cover. Check it against the M5-01 gap list. The case is a newly captured scenario that recreates the situation, not a copy of the failed run.
- **Label fix:** the agent was right, or partly right, and the label or the scorer was wrong. Fixing it changes past scores, so record which reports it affects.
- **Known limitation:** a real failure you won't fix or test now. Recording it means it reaches M7-01's known-limitations section and the case study instead of vanishing.
- **Ignore:** noise, such as an API timeout or a crash in your own tooling. The reason matters most here, because "ignore" is the easiest way to hide an inconvenient failure.

Each item also gets an M1-10 failure mode. If many items fit none of them, the mode list needs a new entry, and that's a finding worth writing down.

**Why new cases go to train or dev, never test.** The test split exists to estimate performance on situations chosen without looking at the agent. Cases chosen because the agent failed them are selected by its weaknesses, so adding them to test would make test measure your triage rather than the agent. That's why test was frozen and checksummed in M1-08. Google's ML course makes the general point: a test set reused to make decisions wears out, and duplicates between sets inflate results. The duplicate point applies inside train and dev too: a new case that is a near-copy of a dev scenario belongs in dev, not train.

**Watch out for**

- New cases change the suite. M1-07's compare refuses two reports that don't share the same scenarios, so after adding cases, rerun the `full` baseline before the next comparison, and refresh the gate's reference report if the gate suite changed.
- Add cases through the seeded split script without reshuffling existing train and dev assignments and without touching `scenarios/test.sha256`.
- A new case is a live capture at the pinned demo version, so it goes through the generator, the canary, and the leak test like every other scenario (M1-03).
- New cases use seen faults only. If failures from a test-split run reach the queue, triage them, but never turn one into a new case: a case modeled on a test scenario leaks the test set into train or dev, and one built on a held-out fault fails M1-08's check.
- The queue holds runs, so five failed trials of one scenario arrive as five items. Decide how triage groups runs from the same scenario, or one flaky scenario will fill the queue.

**Why**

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

**References**

- Shankar, Data Flywheels for LLM Applications: https://www.sh-reya.com/blog/ai-engineering-flywheel/
- Husain, Your AI Product Needs Evals: https://hamel.dev/blog/posts/evals/
- Grace et al., Demystifying Evals for AI Agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Google ML Crash Course, dividing datasets: https://developers.google.com/machine-learning/crash-course/overfitting/dividing-datasets


### [M5-05] Notebook 5: the gate

*write · 2 h · blocked by M5-04*

**Background**

**Who reads it.** You, when you write the case study (M7-02), and then its readers, who will want to know whether the gate was a real safeguard or decoration. Write for someone who knows what CI is but has never seen this repo.

**What makes it honest.** Anthropic's evals guide (from M1-01) expects a regression suite like the gate's to pass nearly every time, so every block deserves an explanation. A gate can be wrong in two ways: it lets a regression through, or it blocks a good change. Report both. "It caught nothing" is a fine result if you show which explanation holds: nothing worse was proposed, or the gate couldn't have seen it. The deliberately degraded prompt from M5-03 shows the gate can fire, but it's a test, not a catch, so it doesn't count as the real regression the acceptance criterion asks for. If you measured false alarms on unchanged `main`, report the rate.

**A suggested structure**

1. The gate in one paragraph: suite size, k, thresholds, cost and minutes per run, linking `config/gate.toml` and the workflow.
2. What happened: a table of real pull requests that triggered it, with link, what changed, verdict, and cost. Count blocks, passes, and blocks you overrode or that passed on a rerun.
3. The regression it caught, with its compare table, or why none occurred and how you know the gate would have seen one.
4. What it can't see: replay only, a subset of dev, few scenarios, and the noise floor.
5. Triage: items triaged, the count of each decision, and every case added, with its ID and split.

**Watch out for**

- Rerunning until green. Every rerun is evidence about noise; count them.
- Numbers without links. Link each gate run, and link reports at a commit (on GitHub, press `y` on a file for a permalink), so M7-02 can reuse them.
- Reporting only the latest run. Husain's *Your AI Product Needs Evals* recommends tracking results over time, and the gate's history is the story here.
- Leaving out what the gate cost per run and in total. The case study reports cost, and the gate is part of it.

**Why**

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

**References**

- Grace et al., Demystifying Evals for AI Agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Husain, Your AI Product Needs Evals: https://hamel.dev/blog/posts/evals/
- Permanent links to files on GitHub: https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files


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

**Background**

**What you're packaging.** An image is a service's filesystem and start command, packed so any Docker host can run it; a container is one running instance. A Dockerfile builds the image in steps, and steps that change the filesystem add layers that ship with it. M6-02 builds these same Dockerfiles in CI on every merge, and M6-03 runs this Compose file on a VM, pulling images instead of building them, so a mistake made here ships three times.

**Multi-stage builds.** A Dockerfile can have several `FROM` lines, each starting a stage, and `COPY --from=<stage>` copies chosen files between them. The usual Python shape is a builder stage that has uv and runs `uv sync --locked`, and a final stage that copies in only the virtual environment and your code. uv's Docker guide shows the pattern, including syncing dependencies before copying the project so that layer stays cached. The final image carries no compilers, caches, or uv: less to scan and less to pull.

**Non-root users.** Docker's guide recommends dropping to an unprivileged user with `USER` whenever a service doesn't need root. Create the user and group in the Dockerfile with fixed IDs, because automatically assigned IDs can change between builds. The worker reads untrusted telemetry and runs tool calls a model chose (M3-06 attacks exactly that path), so the process doing it should hold as little as possible.

**Pinning base images by digest.** A tag such as `python:3.12-slim` is a pointer the publisher can move to a new image at any time. A digest (`@sha256:...`) is the hash of the image's content, so it always names the same bytes. Pinning makes builds repeatable, and the price is that security fixes stop arriving on their own. Docker suggests Dependabot's `docker` ecosystem, which opens pull requests that bump tags and digests; add it to the M0-05 Dependabot config. A line like `COPY --from=ghcr.io/astral-sh/uv:<version>` pulls from a tag too, so pin it the same way.

**Compose.** A Compose file declares services, networks, and volumes. Compose attaches every service to a default network where it's reachable by its service name (`temporal`, say), not by IP address. Two parts need care:

- The demo starts from several compose files and two env files (M0-02). Compose's `include` element takes a list of files plus their own `env_file` and `project_directory`, and the M1-03 collector overlay has to apply just as it does in `scripts/demo.sh`.
- The approvals CLI isn't a long-running service. Give it a profile and call it with `docker compose run --rm`, which runs a profiled service without activating the profile.

**Secrets at runtime.** A value set with `ENV` in a Dockerfile, or passed as a build argument, persists in the image, and unsetting it in a later step leaves it in the earlier layer. So keys arrive when the container starts. Give each service only the secrets it uses: the agent worker gets the model API keys and nothing that can carry out a proposal, and only the executor gets what it needs to reset flags. That keeps M3-02's boundary true once everything runs side by side; one env file shared by every service undoes it.

**Scanning for secrets.** `trivy image` scans for secrets by default, alongside vulnerabilities. It matches the image's files against rules (regular expressions for known key formats) and tries to skip layers it recognizes as the base image. A clean result means no file matched a rule, not that no secret is present. The common leak is `COPY . .` picking up a local `.env` or `results/runs/`; a `.dockerignore` prevents it.

**Watch out for**

- Docker's Compose docs advise against passing sensitive values as environment variables, because they're often available to every process and can be printed in logs, and recommend Compose secrets, mounted as files under `/run/secrets/`. This card's task says environment variables. If you keep them, make sure no log line, span attribute (M2-02), or run log ever dumps the environment.
- In MCP's stdio transport the client launches the server as a subprocess, so under stdio the MCP server runs as a child of the worker, inside the worker's container. That doesn't fit a separate Compose service for the server, and M2-03 scoped Plumb's server to stdio. Decide how to reconcile the two before writing `compose.yaml`, and record the decision in an ADR.
- Docker publishes ports on every host address unless you name one. Publish only what you need, to `127.0.0.1`; M6-03's port scan depends on it.
- The demo's compose files and Compose's `include` options are version-specific; confirm them at the versions you pin.

**Why**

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

**References**

- Docker build best practices: https://docs.docker.com/build/building/best-practices/
- Multi-stage builds: https://docs.docker.com/build/building/multi-stage/
- Using uv in Docker: https://docs.astral.sh/uv/guides/integration/docker/
- Compose include reference: https://docs.docker.com/reference/compose-file/include/
- Compose secrets: https://docs.docker.com/compose/how-tos/use-secrets/
- Trivy secret scanning: https://trivy.dev/latest/docs/scanner/secret/
- MCP transports (2025-11-25 revision): https://modelcontextprotocol.io/specification/2025-11-25/basic/transports


### [M6-02] Build and publish images on merge

*ops, build · 3 h · blocked by M6-01, M5-03*

**Background**

**What a registry is.** A container registry stores images by name and serves them to any host that can authenticate. GitHub's is at `ghcr.io`, and images are named `ghcr.io/<owner>/<image>`. Within a name, a tag (`:sha-860c190`) is a label that a later push can move, and a digest (`@sha256:...`) is a content hash that can't change. This card makes every merge to main produce images M6-03 can deploy by name. M6-05's requirement to ship one change through the full path (pull request, gate, image, deploy) runs through this workflow.

**Tagging by commit.** `docker/metadata-action` generates tags and labels from the git context. Its `sha` type gives `sha-` plus the 7-character short SHA by default, or the full SHA with `format=long`. Its `semver` type turns a release tag such as `v1.2.3` into an image tag. Whatever format you choose, M6-03's deploy command has to build the same string from a commit, so decide it once and write it down. The action also adds the `org.opencontainers.image.source` label, which links the package to the repo so it inherits the repo's access settings.

**The workflow, mechanically.** Trigger on `push` to `main` (a merge is a push) and on release tags. Log in to `ghcr.io` with `docker/login-action` and the workflow's `GITHUB_TOKEN`, which GitHub recommends over a personal access token. `docker/build-push-action` then builds each image with Buildx, and a matrix over the four Dockerfiles keeps it to one job definition. Its `digest` output is the image's immutable name; record it with the run so any deploy can be traced to exact bytes.

**Permissions.** M0-05 gave every workflow a top-level `contents: read`. This job also needs `packages: write`, the permission that lets the token publish to GitHub Packages. When you set any permission explicitly, every one you leave out becomes `none`, so the job's block must list both.

**Scan before push.** Docker's test-before-push pattern builds once with `load: true`, so the image lands in the runner's local Docker, checks it, and only then builds with `push: true`, reusing the cache. Put a Trivy scan in the middle with `exit-code: 1` and `severity: CRITICAL`, so a critical finding stops the job before anything is published. Decide whether to fail on vulnerabilities that have no fix yet (`ignore-unfixed`). The action reads ignore lists from `.trivyignore` files; document each accepted exception and its reason. A scan reflects what was known on the day it ran, so an image that passes today can fail next month.

**Why the M0-05 pinning check exists.** In March 2026 an attacker with stolen credentials force-pushed 76 of the 77 version tags of `aquasecurity/trivy-action` to commits carrying an infostealer that ran before the real scan, and published malicious Trivy releases as well. Workflows that referenced the action by one of those tags ran the attacker's code during the exposure window. The advisory tells users to pin actions to full commit SHAs, which is what M0-05 enforces. When you pin, confirm the SHA comes from the action's own repository and not a fork, and check the Trivy version you use against the advisory's list of affected releases.

**Public images.** A package's first publish to GHCR is private. The acceptance criteria want public images, so change the visibility on purpose, knowing that GitHub doesn't let a public package go back to private.

**Watch out for**

- GitHub's own GHCR example also grants `attestations: write` and `id-token: write` for a build-provenance step. Copied as-is, it fails this card's permissions criterion, so leave that step out.
- Never trigger this workflow on `pull_request`. A pull request should never be able to publish an image.
- Build for the platform of the VM you pick in M6-03. `build-push-action` supports multi-platform builds if the CI runner and the VM differ.
- Action versions and inputs change. Confirm them at the SHAs you pin.

**Why**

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

**References**

- Working with the Container registry: https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry
- Publishing Docker images with GitHub Actions: https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images
- docker/metadata-action: https://github.com/docker/metadata-action
- docker/build-push-action: https://github.com/docker/build-push-action
- Test before push: https://docs.docker.com/build/ci/github-actions/test-before-push/
- aquasecurity/trivy-action: https://github.com/aquasecurity/trivy-action
- Trivy supply chain advisory (GHSA-69fq-xp46-6x23): https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23
- Package visibility and access: https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility


### [M6-03] Provision a VM and deploy by commit

*ops, build, adr · 5 h · blocked by M6-02*

**Background**

**Where this card sits.** M6-02 leaves an image in a registry for every merge. M6-04 runs the operating period on the machine this card builds, and M6-05 needs a real deploy and rollback during it.

**Provisioning from a script.** The script takes a fresh VM from the provider's base image to ready: a non-root deploy user with your SSH key, Docker, hardened SSH, directories, and the env file of secrets (readable only by the deploy user, never in the repo). Run it over SSH, or hand it to cloud-init, which applies a configuration you supply when the instance is created and can create users, install software, and add keys to `authorized_keys` (check that your provider's images support it). Write it so a second run is harmless. The two-commands criterion proves nothing lives only in your memory. Size the VM from the demo's requirements in `docs/environment.md` plus the rest of the stack.

**Key-only SSH.** OpenSSH's server accepts passwords and keyboard-interactive logins by default, so set `PasswordAuthentication` and `KbdInteractiveAuthentication` to `no`. Set `PermitRootLogin no` as well: its default, `prohibit-password`, still lets root in with a key. sshd keeps the first value it reads for each keyword, so a file pulled in earlier through `Include` can override yours; `sshd -T` prints the configuration actually in effect.

**Tunnels instead of open ports.** `ssh -N -L 9000:localhost:3000 <user>@<vm>` listens on port 9000 on your laptop and carries each connection through SSH to port 3000 as seen from the VM (placeholder ports); `-N` means forward only. Every UI (Grafana, Temporal's, the demo's) is reached this way, listening only on the VM's loopback address. The catch: Docker publishes ports on all host addresses, IPv4 and IPv6, by default, and routes that traffic before a host firewall such as ufw applies its rules, so a firewall alone won't hide a published port. Publish to `127.0.0.1`, or not at all for services that only talk to each other.

**Deploy by SHA, and rollback.** Put the tag in the Compose file as a variable, as in `image: ghcr.io/<owner>/worker:${PLUMB_SHA:?PLUMB_SHA is not set}`. The `:?` form stops Compose with an error when the variable is unset, instead of substituting an empty string. A deploy sets the SHA and runs `docker compose up -d --pull always`, which pulls the images and recreates containers whose image changed, keeping their volumes. Record the current and previous SHA on the VM: the status command prints one, and rollback returns to the other. Rollback swaps code, not data. A schema change in Postgres, or workflow history written by the new version, is still there when the old version starts.

**Budget alerts.** A provider budget alert notifies you when spending crosses a threshold. It stops nothing: DigitalOcean says its spend alerts are not a spending cap, and Google Cloud says an alerts-only budget doesn't cap usage and that cost data reaches billing with a delay, so a runaway shows up late. Set thresholds below the monthly cost in your ADR. Model API spend is separate (M0-04, M6-04).

**Checking from outside.** Run `nmap` from your laptop against the VM's public address, not from the VM and not through a tunnel. By default Nmap scans the 1,000 most common ports per protocol; `-p-` covers ports 1 to 65535, and UDP is a separate scan type, `-sU`. Open means an application is accepting connections; filtered means packet filtering stopped the probes. You want port 22 open and nothing else. If the VM has an IPv6 address, scan it too.

**Why deploys are deliberate.** The repo is public, so anyone can open a pull request, and its code is untrusted until you've reviewed it. That's why GitHub withholds secrets from workflows run for pull requests from forks, and warns that running untrusted code under `pull_request_target` can expose them. A deploy needs exactly what an attacker wants: the VM's SSH key, and through the VM, your model API keys. There's a measurement reason too: M6-04 backs the operated configuration with a `full` report, so each deploy changes what the operating period measures. Merging produces an image (M6-02); deploying it is a separate decision you make and log.

**Watch out for**

- The tag your deploy script builds must match what M6-02 pushes (`sha-` plus 7 characters by default).
- Locking yourself out. Keep one session open while you change sshd, test a fresh login from a second terminal, and know how to reach the provider's console.

**Why**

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

**References**

- cloud-init introduction: https://docs.cloud-init.io/en/latest/explanation/introduction.html
- sshd_config(5): https://man.openbsd.org/sshd_config.5
- ssh(1), including -L and -N: https://man.openbsd.org/ssh.1
- Docker port publishing: https://docs.docker.com/engine/network/port-publishing/
- Docker packet filtering and firewalls: https://docs.docker.com/engine/network/packet-filtering-firewalls/
- Compose variable interpolation: https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/
- Nmap port scanning basics: https://nmap.org/book/man-port-scanning-basics.html
- Events that trigger workflows (pull requests from forks): https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows


### [M6-04] Schedule chaos and set operating targets

*ops, eval · 4 h · blocked by M6-03, M2-02*

**Background**

**Operating targets.** Google's SRE book separates a service level indicator (SLI), a precisely defined measurement, from a service level objective (SLO), a target value for it. Your three targets are SLOs in that sense: investigation success rate, cost per day, and p90 time to root cause. Define each indicator before its number: which events count (every scheduled injection, including runs that crashed or hit a budget), what counts as good (the M1-06 outcome scorer against the injected fault), and the window. The book's advice on choosing targets suits a first attempt: don't just copy current performance, keep few targets, and start loose. The SRE workbook adds a habit worth copying: record how each number was derived.

**Why the targets go in first.** For the reason the test split was frozen in M1-08: a target written after a week of data tends to land just under what happened. Committed first, it makes M6-05's comparison a test.

**Success rate is not pass@1.** The `full` report replays snapshots k times each; operation runs each live fault once, in the scheduler's mix, on a busy VM. Treat the report as a reference point, not a number to match.

**How much three weeks can tell you.** At one injection every four hours, 21 days yields at most 126 investigations; at every six hours, 84. A success rate near 50% measured on 126 trials has a 95% interval of roughly 9 points either way (1.96 times the square root of 0.25/126), and about 11 on 84. Pick the injection spacing with that in mind, and decide before starting how you'll judge a target that falls inside the interval.

**Scheduled faults as chaos engineering.** The Principles of Chaos describe an experiment: define a steady state as measurable output, hypothesize that it holds, introduce real-world variables, look for a difference, automate it, and minimize the blast radius. Here the faults test the agent, not the shop. The steady state is your targets holding, and the blast radius is bounded by the maximum fault duration, the reset, the kill switch, and seen faults only (the workflow keeps held-out faults out of everything until M4-09).

**The scheduler.** Temporal is already in the stack, and a Temporal Schedule is one option. An interval with jitter gives "every few hours, at a random offset." The default overlap policy, Skip, won't start a run while the last one is going, and pausing a schedule stops future runs, which belongs in the kill switch. The catchup window defaults to one year, so after an outage the schedule still takes missed runs, late; shorten it. After each reset, wait at least the recovery time M0-03 measured, or the next investigation sees two faults.

**Dashboard and alerts.** M2-02's traces show one investigation in detail; rates and daily totals come easier from metrics or the injection log in a table, and Grafana ships data sources for Prometheus, Jaeger, and PostgreSQL. Provision the dashboard from JSON files so `ops/dashboards/` is the source of truth. A Grafana alert rule is a query plus a condition, evaluated on an interval, with an optional pending period so a blip doesn't notify. Contact points decide where notifications go, and email in self-hosted Grafana needs SMTP configured first. A down worker shows up as missing data, and Grafana's No Data state by default raises a separate alert, so set that handling on purpose. The SRE book's test for an alert: a human has to act on it. And monitoring on the VM can't report that the VM is down.

**Kill switch and spend limit.** The provider limits from M0-04 are usually monthly. Anthropic's, for example, run per calendar month, and hitting the tier cap returns HTTP 429 with error code `enforced_spend_limit_reached` and no `retry-after`, and a limit you set yourself returns 400. A daily limit has to come from your own cost log, checked before each model call. The kill switch is one command that pauses injection, resets every flag, and stops the worker.

**Watch out for**

- M3-03 retries 429s, and a spend-cap 429 can never succeed on retry. Make sure your daily limit trips first, and check how the retry policy treats this response. Error codes differ by provider and version; confirm yours.
- A fault left in place. The scheduler's maximum duration and reset are the backstop when an approval times out or the worker dies mid-investigation.
- Alerts that have never fired. Trigger each one and confirm it reached you.
- Grafana provisioning and alerting details vary by version; confirm them at the version you pin.

**Why**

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

**References**

- Google SRE book, Service Level Objectives: https://sre.google/sre-book/service-level-objectives/
- Google SRE workbook, Implementing SLOs: https://sre.google/workbook/implementing-slos/
- Principles of Chaos Engineering: https://principlesofchaos.org/
- Temporal Schedules: https://docs.temporal.io/schedule
- Grafana alert rule evaluation: https://grafana.com/docs/grafana/latest/alerting/fundamentals/alert-rule-evaluation/
- Grafana provisioning: https://grafana.com/docs/grafana/latest/administration/provisioning/
- Google SRE book, Monitoring Distributed Systems: https://sre.google/sre-book/monitoring-distributed-systems/
- Claude API spend limits: https://platform.claude.com/docs/en/api/rate-limits


### [M6-05] Operate for three weeks

*ops, eval · 6 h · blocked by M6-04*

**Background**

**What operating adds.** The eval suite answers a narrow question well: on fixed snapshots, replayed k times, how often is the agent right? Operating asks how the whole system behaves when nothing is frozen. Three things only show up over time:

- **Drift.** Versions are pinned, but the environment can still move: backends accumulate data, a fault's effects can outlast its reset, traffic can vary, and a model provider's latency and error rates can change.
- **Outages.** Chip Huyen's post on ML system failures cites a Google study in which 60 of 96 failures had causes not directly related to ML, and names the ordinary kinds: dependencies, deployments, hardware, downtime. A suite run on replay never meets these. A worker running for three weeks can.
- **Cost over time.** A `full` run prices investigations. Operating adds the VM, idle hours, retries, and day-to-day variation, which is what cost per day measures.

Don't decide in advance which of these will matter. Finding out is the point.

**Three kinds of event, three processes.** Keep them apart in your notes:

- An injected fault is the workload. It goes in the injection log (M6-04), nothing more.
- A failed investigation is the agent getting it wrong. It goes to the triage queue (M5-04) with a failure mode from M1-10.
- An agent-system incident is Plumb itself failing: a worker crash, a budget stop, a failed deploy, an alert that didn't fire, a fault left in place. That gets a postmortem.

**The weekly review.** AWS's operational-excellence guidance argues for reviewing metrics on a fixed cadence, not only when an incident forces it, and for ending every review with decisions that have an owner. If a review ends with nothing to decide, treat that as information too: either the system really is steady, or your metrics have drifted away from what you care about. A workable 30-minute agenda: targets against actuals for the week and to date; anything odd in the injection log (missed, overlapping, or stuck injections); spend against the daily limit; open incidents and postmortem actions; the triage queue; decisions. Commit the note to `notebook/ops/` the same day.

**Blameless postmortems.** The SRE book defines a postmortem as a written record of an incident: its impact, the actions taken, the causes, and the follow-up. Two of its practices matter most here. Set the triggers before anything breaks (this card lists them), so writing one isn't a call you make while tired. And keep it blameless: assume people acted reasonably on what they knew, and look for contributing causes in the system. On a solo project the person is you, so "I forgot to rotate the key" becomes "nothing reminded me, and nothing checked." The SRE workbook contrasts a weak and a strong postmortem, and its lessons make a checklist: quantify the impact, give a timeline, publish within the week, and make each action item specific, owned, and tracked as an issue.

**Changing the system mid-period.** This card requires at least one deploy and one rollback. Any change that can affect agent behavior needs its own `full` report, and the final numbers have to be split by configuration, with deploy times in the injection log. Otherwise three weeks of data measure a blend.

**Watch out for**

- Silent gaps. If the scheduler stops, log the gap when it happens. Reconstructing it later is how "21 consecutive days" becomes unverifiable.
- Fixing something quietly late at night and skipping the postmortem.
- Moving a target. If one turns out wrong, say so in the review and still report against the original.
- Follow-ups that live only in notes. File them as issues, or they won't happen.

**Why**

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

**References**

- Google SRE book, Postmortem Culture: https://sre.google/sre-book/postmortem-culture/
- Google SRE workbook, Postmortem Culture: https://sre.google/workbook/postmortem-culture/
- AWS Well-Architected, Regularly analyze workload metrics: https://docs.aws.amazon.com/wellarchitected/latest/framework/ops02-bp03.html
- Huyen, Data Distribution Shifts and Monitoring: https://huyenchip.com/2022/02/07/data-distribution-shifts-and-monitoring.html


### [M6-06] Notebook 6: operating it

*write · 3 h · blocked by M6-05*

**Background**

**Who reads it.** Two readers. You, in M7-02, building the case study's section on three weeks of operation against targets from this entry. And an engineer deciding whether you can run what you build, who will look first at whether you hit what you said you would and how plainly you report the misses.

**What makes it good.** The comparison means something only if the targets are the ones committed to `docs/operations.md` before the first injection, quoted as written, with a link to the commit. Put them in a table beside the actuals, link each actual to the report or log that produced it, and say which were met. Then explain how the operating success rate differs from the `full` report for the same configuration: live telemetry, one trial per fault, and the scheduler's fault mix. They measure different things, and readers will compare them anyway. Give cost as a total and per day, split into the VM and model API spend.

**Suggested structure**

1. The result: targets against actuals, met or missed.
2. What ran: the operated configuration, and every change during the period, with dates.
3. Incidents: one line each, linked to its postmortem.
4. Cost.
5. What operating revealed that the eval suite didn't, with run IDs or log links as evidence.
6. What you'd change before running it again.

**Pitfalls**

- Cherry-picking the good week, or leaving out days the system was down. Gaps count.
- Restating a target in softer words than you committed to.
- Numbers without links. M7-02 requires every number to link to a committed report, so link them now.
- Burying a missed target under incident stories.
- Claiming the suite couldn't have caught a failure without checking that no scenario covers it.

**Why**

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

**References**

- Google SRE book, Service Level Objectives: https://sre.google/sre-book/service-level-objectives/
- Google SRE workbook, Postmortem Culture: https://sre.google/workbook/postmortem-culture/
- Huyen, Data Distribution Shifts and Monitoring: https://huyenchip.com/2022/02/07/data-distribution-shifts-and-monitoring.html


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

**Background**

**What a GitHub release is.** A release is a named, downloadable version of a project, built on a Git tag that marks one commit. It carries notes and assets: files attached to the release instead of committed. Each asset must be under 2 GiB, a release can hold up to 1,000 of them, and GitHub adds source archives of the tagged commit on its own. M0-06 already sends large data to release assets; here the release is the product. If you turn on immutable releases, assets can't be added, replaced, or deleted after publishing, so GitHub recommends creating the release as a draft, attaching everything, then publishing. `gh release create <tag> <files>` does this from the command line, with `--draft`, and `--verify-tag` to abort if the tag isn't on the remote yet.

**The agent interface is your public API.** Semantic Versioning asks you to declare a public API and version against it: MAJOR for incompatible changes, MINOR for compatible additions, PATCH for compatible fixes. For a harness, the API is what someone else's agent depends on: the alert it receives and the result schema it must submit (M1-02), the tools it may call through the MCP server (M2-03), and the snapshot format. `docs/agent-interface.md` is where you declare it. Under 1.0.0 anything may change; 1.0.0 defines the API people can rely on. A released version is never modified, only superseded. Settle one question before tagging: does adding scenarios change the version? Scores on different scenario sets aren't comparable, so whatever you decide, every report should name the harness version it ran on.

**The dummy agent is the contract in executable form.** It's the simplest agent that satisfies the interface: it reads the alert, perhaps calls one tool, and submits a schema-valid result. It proves the path from scenario to score works without your agent, and because it calls no model, the clean-container job needs no API keys and so no secrets. Pick a dummy whose score you can work out by hand, such as one that always answers `no_fault`. Then the CI job can check the exact score, which tests the scorers too. Make it go through the same interface a real agent uses, with no shortcuts.

**Two licenses: code and data.** A repository with no license is under exclusive copyright: people can read it on GitHub but have no permission to use, change, or share it. choosealicense.com frames the code choice: MIT if you want people to do almost anything, GPLv3 if you want improvements shared, or whatever your community already uses. Creative Commons doesn't recommend its licenses for software, so scenarios and snapshots get a separate data license, such as CC0, CC BY 4.0, or CC BY-SA 4.0. The snapshots are telemetry recorded from the OpenTelemetry demo, so check the demo's license and note what you find in the README. Before publishing, also confirm no snapshot holds a secret, or any personal data beyond M3-07's synthetic values.

**The clean-container check.** Your machine has state the README doesn't mention: cached packages, environment variables, gitignored files, maybe a running demo. A CI job that runs its steps inside a fresh container (`jobs.<job_id>.container`) starts from none of that, follows the README from a fresh clone, and fails when a step is missing. `uv sync --locked` errors when the lockfile is out of date instead of quietly updating it. uv publishes images with uv already installed; pin one by version or digest, as M6-01 does for base images.

**Watch out for**

- The workflow rules schedule this card during M6, which may come before M4-09. Releasing the test split or the held-out faults before M4-09 has run breaks the rule that they stay out of everything until then, so leave them out of any earlier release. Once they are public, say under known limitations that no one can promise a future model hasn't seen them.
- `run` steps inside a container default to `sh`, not `bash`.
- The CI job should fetch release assets exactly the way the README tells readers to, not from a cache.
- M7-03's quickstart is verified by this same job, so write the README steps once and test them here.
- Release limits, `gh` flags, and uv image tags were checked in December 2026. Confirm them at the versions you use.

**Why**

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

**References**

- About releases: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
- Managing releases (drafts and immutable releases): https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository
- gh release create: https://cli.github.com/manual/gh_release_create
- Choose a License: https://choosealicense.com/
- Licenses for non-software (data, media): https://choosealicense.com/non-software/
- Semantic Versioning 2.0.0: https://semver.org/
- Running jobs in a container: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/run-jobs-in-a-container
- uv in Docker: https://docs.astral.sh/uv/guides/integration/docker/


### [M7-02] Write the case study

*write · 14 h · blocked by M3-08, M4-10, M5-05, M6-06*

**Background**

**Who reads it.** Engineers and hiring managers who will never clone the repo. They judge every claim from the page alone, and the strongest readers look for the weak point first. Google's technical writing course names the usual trap, the curse of knowledge: experts write explanations that assume what newcomers lack. Pass^k, a canary, a held-out fault: each needs one plain sentence the first time it appears.

**What makes a case study credible.** The eval design comes before the results, because the scrub, the canary, and the held-out faults are why the numbers mean anything. Uncertainty is shown, not smoothed over: intervals on every rate, and differences marked resolved or unresolved as M4-02 decided. Failures get as much room as wins: the failure modes, the predictions that were wrong (M4-10), the incidents from operation. And cost sits next to accuracy everywhere; Kapoor et al. (from M1-01) argued for judging agents on both together.

**A suggested structure**

1. The result first. What Plumb is, the held-out result for seen and unseen faults, and the cost per investigation, in the opening paragraph, since busy readers may read nothing else. State the scope there too, including what the project isn't: a new benchmark.
2. The system: the architecture diagram from M7-03 and a paragraph per component.
3. How it was measured: scenarios, the fault taxonomy, the scrub, the canary, the held-out faults, and how this differs from AIOpsLab and OpenRCA.
4. Results: the held-out table with paired differences, pass@k against pass^k with a short worked example, and cost.
5. Why it fails: the M1-10 failure modes and how they moved.
6. Containment: compromise rate against harm rate, and why a fooled model still couldn't act.
7. Operation: three weeks against the targets set in M6-04.
8. What you'd do differently.

Outline from the six notebook entries; most of these sections already exist there in draft.

**Linking every number.** Link each number to the committed report it came from, at a tag or commit rather than `main`. A branch link shows whatever the branch holds when someone clicks it; on GitHub, pressing `y` on a file turns the URL into a permalink to that exact commit. M4-09 already tags its results commit. While drafting, keep a table of every number, the sentence it appears in, and its link, and check the rounding against the report. M7-04 has to match this text exactly, so settle the numbers here first.

**Getting a real review.** Ask for criticism, not approval, and give the reviewer specific questions: which claim do you trust least, where did you get lost, what would you want to see that isn't here? Record their main critique and your answer in the pull request.

**Watch out for**

- Cherry-picking: the scenario that makes a good story, with the ones that don't left out.
- Comparing setups by whether their intervals overlap. Use the paired difference, as the workflow rules say.
- Dev numbers next to test numbers without saying which is which.
- Burying the result under the story of building it.

**Why**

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

**References**

- Google Technical Writing, Audience: https://developers.google.com/tech-writing/one/audience
- Google Technical Writing, Documents: https://developers.google.com/tech-writing/one/documents
- Permanent links to files on GitHub: https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files
- Kapoor et al., AI Agents That Matter: https://arxiv.org/abs/2407.01502


### [M7-03] Polish the README

*write · 3 h · blocked by M7-01*

**Background**

**What the first minute has to do.** Someone arriving from your profile or the case study decides quickly whether to keep reading. In about a minute the README should answer four questions: what is this, what did it show, can I run it, and where is the rest? GitHub's own guidance lists what a README usually covers: what the project does, why it's useful, how to get started, where to get help, and who maintains it. Google's technical writing course makes the general point: busy readers may read only the opening, so it has to answer their essential questions.

**A suggested order**

1. A one-paragraph summary: an incident investigation agent for the OpenTelemetry demo, built evals-first, and its most important result in plain words.
2. The headline results table, with the same numbers as the case study and a link to the report behind them.
3. The architecture diagram, with alt text that says what it shows.
4. The quickstart: the steps M7-01's clean-container job runs, ending with the dummy agent scored by the harness.
5. Known limitations and related work, as sections: M7-01's acceptance criteria require both in the README.
6. Links: the case study, the notebook, the ADRs, and the agent interface.

**Mechanics.** GitHub shows the first README it finds in `.github`, then the repository root, then `docs`, so keep only one. Use relative links for files in the repo: they resolve against the current file and follow whatever branch is being viewed, while absolute links can break in clones. GitHub builds an outline from your headings, so headings that name their content help people jump.

**The newcomer test.** Find someone who hasn't seen the project, give them the README for a minute or two, then ask what the project is and what it found. If their answer differs from your summary paragraph, the paragraph is the problem. Record their words in the pull request.

**Watch out for**

- Jargon in the first paragraph, such as pass^k or "canary" without a one-line definition.
- Numbers that drift from the case study after an edit to either one.
- A quickstart that quietly needs a running demo or an API key. The dummy agent exists so it doesn't.
- A diagram that's unreadable at README width, or that disappears on a dark background.
- GitHub's README behavior (where it looks, how links resolve) was checked in December 2026; confirm it when you write.

**Why**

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

**References**

- About READMEs: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
- Basic writing and formatting syntax (links, images): https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax
- Google Technical Writing, Documents: https://developers.google.com/tech-writing/one/documents


### [M7-04] Publish a short-form post

*write · 1 h · blocked by M7-02*

**Background**

**One chart, one point.** The post exists to send readers to the case study. Build it around the accuracy-against-cost chart from M4-09, and decide the one point it makes before you write a word. Then state that point in the first sentence and again in the caption. *Fundamentals of Data Visualization* advises keeping a figure simple enough for a busy reader to grasp at once, so a post-sized chart may need fewer labels and larger type than the committed one, with exactly the same numbers.

**What the chart needs**

- Axes labeled with units: pass@1, and dollars per investigation.
- An interval on every point, with the caption saying what it is (a 95% bootstrap interval over scenarios). The same book warns that readers are easily confused about what an error bar represents.
- Seen and unseen faults told apart, if both appear.
- A note on any difference the test set couldn't resolve.

**Who reads it.** People scrolling past who have never heard of Plumb. One or two short paragraphs are enough: what the agent does, what the chart shows, what it cost, and the links. Cost sits on an axis for a reason: Kapoor et al. (from M1-01) argued for judging agents on cost and accuracy together.

**Matching every number.** List every number in the post, find each one in the case study, and confirm it matches exactly, rounding included. Do this last, after M7-02's review has stopped changing things.

**Watch out for**

- A ranking the data can't support. If M4-02 marked a difference unresolved, the post says so too.
- Dropping the intervals because they clutter the chart.
- An axis cropped so a small gap looks large.
- If M4 was cut to the frontier setup alone, the chart shows a single setup. Work out what point it still makes, such as seen against unseen faults, before drafting.

**Why**

A short post with one chart brings readers to the case study.

**Tasks**

- [ ] Write a short post with the accuracy-against-cost chart
- [ ] Link to the case study and the repo

**Acceptance criteria**

- [ ] Published, with one chart and links to the case study and the repo
- [ ] Every number matches the case study exactly

**Artifacts**

- `Published URL`

**References**

- Fundamentals of Data Visualization, ch. 29, Telling a story: https://clauswilke.com/dataviz/telling-a-story.html
- Fundamentals of Data Visualization, ch. 16, Visualizing uncertainty: https://clauswilke.com/dataviz/visualizing-uncertainty.html
- Kapoor et al., AI Agents That Matter: https://arxiv.org/abs/2407.01502


### [M7-05] Weekly coding practice (ongoing)

*interview · 18 h · blocked by nothing*

**Background**

**What this card is for.** Coding agents write most of Plumb's code. Coding rounds test the opposite: writing correct code yourself, against a clock, while explaining it. That skill fades without use, so this card keeps it in shape with one session of about 45 minutes a week, starting in week one. Writing the M1-05 agent loop by hand is practice of the same kind.

**Deliberate practice, in practice.** The term comes from Ericsson and colleagues' 1993 study of musicians: structured activity aimed at improving your current level of performance. How much practice explains about expertise is debated (a 2019 attempt to reproduce that study didn't reproduce its main finding), so treat it as a working habit, not a promise. The habit: work on what's slow rather than what's comfortable, get feedback right away, and come back to what went badly.

**A session.** Turn off AI completion in your editor and set a timer. Then:

- Read the problem and write two or three examples by hand, including an edge case.
- Say the approach and its time and space complexity before you code.
- Write it, run your examples, and fix what fails.
- Stop at 45 minutes, finished or not. Unfinished is data.

**What to log.** One comment per session on this card: the date, the problems, whether you finished, and what was slow. Name the slowness concretely, because "hard problem" doesn't tell you what to practice. Useful categories: understanding the problem, choosing an approach, writing the code, debugging, edge cases, and recalling a library function.

**The monthly review.** Count the categories across the month's sessions and name the ones still slow, as the acceptance criteria ask. Aim next month's sessions at the slowest one, and retry a problem you failed a week or two later without looking at your old attempt.

**Python worth knowing cold.** Plumb pins Python 3.12, so practice on it:

- `collections.deque` appends and pops at either end in about O(1) time; `list.pop(0)` and `list.insert(0, v)` are O(n).
- `collections.Counter` counts hashable items and has `most_common`; `defaultdict` fills a missing key from a factory.
- `heapq` is a min-heap with the smallest item at `heap[0]`. The max-heap functions (`heappush_max` and the rest) arrived in Python 3.14, so on 3.12 push negated keys.
- `bisect` finds an insertion point in O(log n) and has taken a `key` argument since 3.10, but `insort` is O(n) overall because the insert dominates.

**Watch out for**

- Practicing only the problem types you already like.
- Reading a solution before the timer ends.
- Letting busy weeks slide: every full month needs three logged sessions.
- The version notes above come from the Python docs as of December 2026. Check them against the version you practice on.

**Why**

If you head toward external interviews, platform and applied AI roles still run coding rounds, without an agent. Small, steady practice is cheaper than cramming. Start this card in week one. It sits in M7 only because M7 is the last milestone to close, and its hours are counted so the finish date is honest.

**Tasks**

- [ ] One session of about 45 minutes of interview-style coding each week, without a coding agent
- [ ] Log each session as a comment on this card: date, problems, what was slow
- [ ] Once a month, note which problem types are still slow

**Acceptance criteria**

- [ ] Every full calendar month the plan runs shows at least three logged sessions, and at least 24 are logged by the time M7 closes
- [ ] Each month has a comment naming the problem types that are still slow
- [ ] If you decide external interviews are off the table, the card is closed with a comment saying so, and its remaining hours come out of `plan.toml`

**References**

- Macnamara and Maitra, revisiting Ericsson et al. (1993): https://pmc.ncbi.nlm.nih.gov/articles/PMC6731745
- collections: https://docs.python.org/3/library/collections.html
- heapq: https://docs.python.org/3/library/heapq.html
- bisect: https://docs.python.org/3/library/bisect.html
