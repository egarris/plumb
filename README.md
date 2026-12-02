# Plumb

[![CI](https://github.com/egarris/plumb/actions/workflows/ci.yml/badge.svg)](https://github.com/egarris/plumb/actions/workflows/ci.yml)

Plumb is an AI agent that investigates incidents in the [OpenTelemetry demo](https://github.com/open-telemetry/opentelemetry-demo). Given an alert, it queries the demo's traces, metrics, and logs, then reports the root cause: which service failed, what kind of failure it was, and the evidence for it. It's built evals-first. Every test scenario starts from a fault injected on purpose, so every answer can be scored against a known cause.

> [!NOTE]
> **Status: setting up (M0).** There's no agent yet. Progress is tracked in the [milestones](https://github.com/egarris/plumb/milestones), and the full plan is in [`plan/PLAN.md`](plan/PLAN.md).

## The idea

An investigation agent is only as credible as the evidence that it works. Plumb's evaluation is designed to make that evidence hard to fool:

- **Known answers.** The demo ships with feature flags that inject faults. Turning one on gives the scenario a ground-truth root cause.
- **No lookups.** The fault's name is scrubbed from the telemetry before the agent sees it. A canary script with no model, which only searches for leaked names, has to miss every injected fault.
- **Unseen faults.** Whole faults are held out of development and run only once, in the final comparison of model setups. Results for seen and unseen faults are reported separately.
- **Repeatable runs.** Scenarios are captured as snapshots and replayed, so the agent sees identical evidence on every trial, including in CI.
- **Fair comparisons.** Two versions of the agent are compared on the same scenarios, by the paired difference with its confidence interval and the list of scenarios that moved.
- **Counted costs.** Every investigation records its tokens and dollars, with cached input priced separately.

After the evaluation work, Plumb runs on a VM for three weeks against faults injected on a schedule, and the results are published.

```mermaid
flowchart LR
    flag["Fault flag"] --> demo["OpenTelemetry demo"]
    demo -->|"traces, metrics, logs<br/>(fault name scrubbed)"| snap[("Snapshot")]
    snap -->|"alert + replayed telemetry"| agent["Plumb agent"]
    agent -->|"root cause + evidence"| scorer{"Scorer"}
    flag -.->|"known answer"| scorer
```

## Roadmap

| Milestone | What it delivers |
|---|---|
| M0: Setup | The demo pinned and scriptable, its fault flags inventoried, and a repo with CI, pinned models, and a cost log |
| M1: Eval harness and baseline agent | At least 60 scrubbed scenarios, a frozen test split, and a baseline scored with intervals, pass^k, and cost per investigation |
| M2: Tools, context, and retrieval | The agent working through its own MCP server, a fixed context budget, and retrieval measured on its own |
| M3: Autonomy and containment | Investigations as durable workflows, write actions gated on approval, and suites for prompt injection and privacy |
| M4: Models, optimization, and cost | One held-out comparison of model setups, for seen and unseen faults |
| M5: CI gate and feedback loop | CI that blocks a pull request that makes the agent worse, and failed runs that become new eval cases |
| M6: Deploy and operate | Three weeks of scheduled faults on a VM, measured against targets set in advance |
| M7: Publish | The eval harness released, and a case study on [evangarris.com](https://evangarris.com) |

## Getting started

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.12 if you don't have it.

```bash
git clone https://github.com/egarris/plumb.git
cd plumb
uv sync --locked
uv run plumb --help
```

Run the same checks CI does:

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Instructions for running the OpenTelemetry demo arrive with M0-02.

The package is published as `plumb-agent`, because `plumb` was already taken on PyPI. The command is still `plumb`.

## Repository layout

| Path | Holds |
|---|---|
| `agent/` | The investigation agent |
| `evals/` | The eval harness, scorers, and suites |
| `cli/` | The `plumb` command and its subcommands |
| `scenarios/` | Captured fault scenarios |
| `corpus/` | Runbooks and past incidents for retrieval |
| `config/` | Pinned versions, prices, and environment settings |
| `scripts/` | Operational and one-off scripts |
| `results/` | Committed eval reports (raw run logs stay out of git) |
| `tests/` | Unit tests |
| `docs/adr/` | Architecture decision records |
| `notebook/` | The reading log and working notes |
| `plan/` | The plan: `plan.toml` is the source, `PLAN.md` is rendered from it, and `bootstrap.py` loads it onto GitHub |

## How it's built

- **Planned as cards.** Each of the 61 cards in [`plan/plan.toml`](plan/plan.toml) has a reason, tasks, and testable acceptance criteria, and becomes a GitHub issue.
- **Merged through pull requests.** Each pull request closes one card and shows evidence for every criterion. CI must pass before anything merges to `main`.
- **Written mostly by coding agents.** Every agent-written diff is reviewed line by line. Six cards are written by hand: the agent loop, the scorers, the MCP server, the context assembler, permission enforcement, and the trajectory checks.
- **Evals before features.** Nothing that can change the agent's behavior merges without an eval run and a committed report.
- **Decisions on record.** Any choice between real alternatives gets an [ADR](docs/adr/0000-template.md), and readings go in the [reading log](notebook/reading-log.md).

## Related work and credits

- [AIOpsLab](https://github.com/microsoft/AIOpsLab) uses this same demo and its fault flags, and benchmarks incident diagnosis at scale.
- [OpenRCA](https://github.com/microsoft/OpenRCA) benchmarks whether language models can locate the root cause of software failures.
- Plumb doesn't aim to be a new benchmark. It's a worked example of careful evaluation on a small system.
- The course backbone is Stanford's [CS 329Z, Engineering AI Agents](https://cs329z.stanford.edu/), and the reference text is Chip Huyen's *AI Engineering*.

## License

[MIT](LICENSE)
