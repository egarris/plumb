#!/usr/bin/env python3
"""Load plan.toml onto GitHub as labels, milestones, issues, and a project board.

Requirements: Python 3.11+ and the GitHub CLI (gh), logged in with the
project scope:

    gh auth login
    gh auth refresh -s project

Usage:

    python3 bootstrap.py --repo YOUR_USER/plumb --dry-run
    python3 bootstrap.py --repo YOUR_USER/plumb --create-repo
    python3 bootstrap.py --render-plan PLAN.md
    python3 bootstrap.py --repo YOUR_USER/plumb --show M1-07

Safe to rerun. Labels are updated in place and open milestones get fresh due
dates and descriptions. Existing issues are matched by the [ID] at the start of
the title, so a card can be retitled in plan.toml. An existing issue is left
alone, apart from a stale estimate in its footer, and anything else that
differs from the plan is reported; pass --update-bodies to rewrite the issues
that differ (title, labels, milestone, and body; their checkboxes reset).
Estimate (h) on the board always follows plan.toml. Actual (h) is never touched.

The schedule reads start and hours_per_week from [plan] in plan.toml, so a
rerun never moves dates by accident; --start and --hours-per-week override
them for one run. To reschedule, change those values, give each finished
milestone a closed date (closed = 2027-02-05), and rerun: the remaining
milestones are scheduled from the last closed date.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import shlex
import subprocess
import sys
import time
import tomllib
from pathlib import Path

ESTIMATE_FIELD = "Estimate (h)"
ACTUAL_FIELD = "Actual (h)"
PACES = (5, 8, 10, 12)
REQUIRED = ("id", "milestone", "title", "labels", "hours", "why", "tasks", "acceptance")
BY_HAND_LABEL = "by-hand"
BY_HAND_CRITERION = "The pull request names the files written by hand and confirms no coding agent wrote code in them"
DEFAULT_HOURS_PER_WEEK = 8.0
ID_RE = re.compile(r"^\[([A-Z]\d+-\d+)\]")
CHECKED_RE = re.compile(r"- \[[xX]\]")


# ------------------------------------------------------------------ plan


def load_plan(path: Path) -> dict:
    with path.open("rb") as f:
        plan = tomllib.load(f)
    check_schedule_fields(plan)
    milestone_keys = {m["key"] for m in plan["milestones"]}
    label_names = {label["name"] for label in plan["labels"]}
    seen: set[str] = set()
    for card in plan["issues"]:
        name = card.get("id") or card.get("title", "?")
        missing = [f for f in REQUIRED if f not in card]
        if missing:
            raise SystemExit(f"Card {name} is missing required fields: {missing}")
        cid = card["id"]
        if cid in seen:
            raise SystemExit(f"Duplicate card id {cid}")
        if card["milestone"] not in milestone_keys:
            raise SystemExit(f"{cid} points at unknown milestone {card['milestone']}")
        if not cid.startswith(card["milestone"] + "-"):
            raise SystemExit(f"{cid} should start with {card['milestone']}-")
        if card.get("by_hand"):
            if BY_HAND_LABEL not in label_names:
                raise SystemExit(f"{cid} is marked by_hand, but the {BY_HAND_LABEL!r} label isn't defined")
            if BY_HAND_LABEL not in card["labels"]:
                card["labels"].append(BY_HAND_LABEL)
        unknown = set(card["labels"]) - label_names
        if unknown:
            raise SystemExit(f"{cid} uses undefined labels: {sorted(unknown)}")
        for dep in card.get("depends_on", []):
            if dep not in seen:
                raise SystemExit(f"{cid} depends on {dep}, which must be defined earlier in the file")
        if not card["acceptance"]:
            raise SystemExit(f"{cid} has no acceptance criteria")
        seen.add(cid)
    return plan


def check_schedule_fields(plan: dict) -> None:
    """Validates the optional schedule fields: plan.start, plan.hours_per_week, and milestone closed dates."""
    meta = plan["plan"]
    if "start" in meta and type(meta["start"]) is not dt.date:
        raise SystemExit("plan.start must be a date, like 2026-12-07")
    pace = meta.get("hours_per_week", DEFAULT_HOURS_PER_WEEK)
    if isinstance(pace, bool) or not isinstance(pace, (int, float)) or pace <= 0:
        raise SystemExit("plan.hours_per_week must be a positive number")
    first_open, last_closed = None, None
    for m in plan["milestones"]:
        closed = m.get("closed")
        if closed is None:
            first_open = first_open or m["key"]
            continue
        if type(closed) is not dt.date:
            raise SystemExit(f"{m['key']}: closed must be a date, like 2027-02-05")
        if first_open:
            raise SystemExit(f"{m['key']} has a closed date but {first_open}, before it, doesn't. Milestones close in order.")
        if last_closed and closed < last_closed:
            raise SystemExit(f"{m['key']} closed before the milestone ahead of it. Check the closed dates.")
        last_closed = closed


def full_title(card: dict) -> str:
    return f"[{card['id']}] {card['title']}"


def counts_toward_schedule(card: dict) -> bool:
    return "stretch" not in card["labels"]


def bullets(items, checkbox: bool = False) -> str:
    mark = "- [ ] " if checkbox else "- "
    return "\n".join(mark + item for item in items)


def by_hand_callout(card: dict) -> str:
    return f"> [!IMPORTANT]\n> **Implement by hand.** {card['by_hand']}"


def acceptance_criteria(card: dict) -> list[str]:
    return card["acceptance"] + ([BY_HAND_CRITERION] if card.get("by_hand") else [])


def render_body(card: dict, cards: dict[str, dict], numbers: dict[str, int]) -> str:
    parts = [by_hand_callout(card)] if card.get("by_hand") else []
    if card.get("background"):
        parts += ["## Background", card["background"].strip()]
    parts += ["## Why", card["why"].strip()]
    if card.get("scope") or card.get("out_of_scope"):
        parts.append("## Scope")
        if card.get("scope"):
            parts.append(bullets(card["scope"]))
        if card.get("out_of_scope"):
            parts.append("**Out of scope**\n\n" + bullets(card["out_of_scope"]))
    parts += ["## Tasks", bullets(card["tasks"], checkbox=True)]
    parts += ["## Acceptance criteria", bullets(acceptance_criteria(card), checkbox=True)]
    if card.get("artifacts"):
        parts += ["## Artifacts", bullets(f"`{a}`" for a in card["artifacts"])]
    if card.get("references"):
        parts += ["## References", bullets(card["references"])]
    parts.append("## Blocked by")
    deps = card.get("depends_on", [])
    if deps:
        parts.append(bullets(f"#{numbers[d]} {full_title(cards[d])}" for d in deps))
    else:
        parts.append("Nothing. This card can start any time.")
    parts.append(f"---\n{card['id']} · estimate {card['hours']:g} h · definition of done in `plan/PLAN.md`")
    return "\n\n".join(parts) + "\n"


def schedule(plan: dict, start: dt.date, hours_per_week: float) -> list[dict]:
    """Milestones run in sequence. Each takes its hours at the given pace, or its
    min_weeks calendar floor if that is longer (for work that needs elapsed time).
    A milestone with a closed date is finished: it keeps that date, and the next
    milestone is scheduled from it."""
    rows, cumulative, cursor = [], 0.0, start
    for m in plan["milestones"]:
        hours = sum(c["hours"] for c in plan["issues"] if c["milestone"] == m["key"] and counts_toward_schedule(c))
        cumulative += hours
        closed = m.get("closed")
        if closed:
            cursor = closed
        else:
            days = max(math.ceil(hours / hours_per_week * 7), round(m.get("min_weeks", 0) * 7))
            cursor += dt.timedelta(days=days)
        rows.append({"milestone": m, "hours": hours, "cumulative": cumulative, "due": cursor, "closed": closed is not None})
    return rows


def when(row: dict) -> str:
    return ("closed " if row["closed"] else "due ") + fmt_date(row["due"])


def fmt_date(d: dt.date) -> str:
    return f"{d:%b} {d.day}, {d.year}"


def next_monday(today: dt.date) -> dt.date:
    return today + dt.timedelta(days=(7 - today.weekday()) % 7 or 7)


def print_schedule(rows: list[dict], start: dt.date, hours_per_week: float, stretch: float, n_cards: int) -> None:
    print(f"\n{n_cards} cards. Schedule from {fmt_date(start)} at {hours_per_week:g} h/week\n")
    width = max(len(r["milestone"]["title"]) for r in rows)
    for r in rows:
        print(f"  {r['milestone']['title']:<{width}}  {r['hours']:>5g} h  {when(r)}")
    print(f"\n  Total {rows[-1]['cumulative']:g} h, plus {stretch:g} h of stretch work\n")


def render_plan(plan: dict, rows: list[dict], start: dt.date, hours_per_week: float) -> str:
    total = rows[-1]["cumulative"]
    stretch = sum(c["hours"] for c in plan["issues"] if not counts_toward_schedule(c))
    out = [f"# {plan['plan']['title']}", "", plan["plan"]["intro"].strip(), ""]
    out += ["## Workflow", "", bullets(plan["plan"]["workflow"]), ""]
    out += ["## Definition of done (every card)", "", bullets(plan["plan"]["definition_of_done"], checkbox=True), ""]
    finished = [r for r in rows if r["closed"]]
    if finished:
        lead = (f"Started {fmt_date(start)}. {finished[-1]['milestone']['key']} closed {fmt_date(finished[-1]['due'])}, "
                f"and the rest is scheduled from there at {hours_per_week:g} hours a week: ")
    else:
        lead = f"Starting {fmt_date(start)} at {hours_per_week:g} hours a week: "
    out += [
        "## Schedule",
        "",
        f"{lead}{len(plan['issues'])} cards "
        f"({sum(1 for c in plan['issues'] if c.get('by_hand'))} by hand), about {total:g} hours, "
        f"plus {stretch:g} hours of stretch work. Milestones with a calendar floor (operating time) "
        "take at least that long. To reschedule, change `start` or `hours_per_week` in `plan.toml`, "
        "give each finished milestone a `closed` date, and rerun `bootstrap.py`; "
        "milestone due dates on GitHub update in place.",
        "",
        "| Milestone | Hours | Due |",
        "|---|---:|---|",
    ]
    out += [f"| {r['milestone']['title']} | {r['hours']:g} | {when(r).removeprefix('due ')} |" for r in rows]
    out += ["", "Finish date at other paces:", "", "| Hours a week | Finish |", "|---:|---|"]
    for pace in PACES:
        out.append(f"| {pace} | {fmt_date(schedule(plan, start, pace)[-1]['due'])} |")

    for r in rows:
        m = r["milestone"]
        cards = [c for c in plan["issues"] if c["milestone"] == m["key"]]
        out += ["", f"## {m['title']}", "", m["description"], "",
                "| ID | Card | Labels | Hours | Blocked by |", "|---|---|---|---:|---|"]
        for c in cards:
            deps = ", ".join(c.get("depends_on", [])) or "none"
            out.append(f"| {c['id']} | {c['title']} | {', '.join(c['labels'])} | {c['hours']:g} | {deps} |")
        for c in cards:
            out += [""] + render_card_md(c)
    return "\n".join(out).rstrip() + "\n"


def render_card_md(card: dict) -> list[str]:
    deps = ", ".join(card.get("depends_on", [])) or "nothing"
    out = [f"### [{card['id']}] {card['title']}", "",
           f"*{', '.join(card['labels'])} · {card['hours']:g} h · blocked by {deps}*", ""]
    if card.get("by_hand"):
        out += [by_hand_callout(card), ""]
    if card.get("background"):
        out += ["**Background**", "", card["background"].strip(), "", "**Why**", ""]
    out += [card["why"].strip(), ""]
    if card.get("scope"):
        out += ["**Scope**", "", bullets(card["scope"]), ""]
    if card.get("out_of_scope"):
        out += ["**Out of scope**", "", bullets(card["out_of_scope"]), ""]
    out += ["**Tasks**", "", bullets(card["tasks"], checkbox=True), "",
            "**Acceptance criteria**", "", bullets(acceptance_criteria(card), checkbox=True), ""]
    if card.get("artifacts"):
        out += ["**Artifacts**", "", bullets(f"`{a}`" for a in card["artifacts"]), ""]
    if card.get("references"):
        out += ["**References**", "", bullets(card["references"]), ""]
    return out


# ---------------------------------------------------------------- GitHub


class GH:
    """Thin wrapper around the gh CLI. In dry-run mode nothing is executed."""

    def __init__(self, dry_run: bool):
        self.dry_run = dry_run

    def run(self, args: list[str], *, stdin: str | None = None, reads: bool = False, dry_value: str = "") -> str:
        cmd = ["gh", *args]
        if self.dry_run:
            if not reads:
                print("  would run:", " ".join(shlex.quote(a) for a in cmd))
            return dry_value
        result = subprocess.run(cmd, input=stdin, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{result.stderr.strip()}")
        return result.stdout


def issue_number(url: str) -> int:
    return int(url.rstrip("/").rsplit("/", 1)[1])


def ensure_repo(gh: GH, repo: str, create: bool, visibility: str, description: str) -> None:
    try:
        gh.run(["repo", "view", repo, "--json", "name"], reads=True, dry_value="{}")
        return
    except RuntimeError:
        if not create:
            raise SystemExit(f"Repo {repo} not found. Create it first, or pass --create-repo.")
    print(f"Creating {visibility} repo {repo}")
    gh.run(["repo", "create", repo, f"--{visibility}", "--description", description])


def ensure_labels(gh: GH, repo: str, labels: list[dict]) -> None:
    print("Labels")
    for label in labels:
        gh.run(["label", "create", label["name"], "--repo", repo,
                "--color", label["color"], "--description", label["description"], "--force"])


def ensure_milestones(gh: GH, repo: str, rows: list[dict]) -> None:
    print("Milestones")
    existing = json.loads(gh.run(["api", f"repos/{repo}/milestones?state=all&per_page=100"], reads=True, dry_value="[]"))
    by_title = {m["title"]: m["number"] for m in existing}
    for r in rows:
        m = r["milestone"]
        if r["closed"] and m["title"] in by_title:
            continue  # finished: leave its date and description as they were
        due_on = f"{r['due'].isoformat()}T12:00:00Z"  # noon UTC keeps the shown date stable across time zones
        fields = ["-f", f"description={m['description']}", "-f", f"due_on={due_on}"]
        if m["title"] in by_title:
            gh.run(["api", "-X", "PATCH", f"repos/{repo}/milestones/{by_title[m['title']]}", *fields])
        else:
            gh.run(["api", "-X", "POST", f"repos/{repo}/milestones", "-f", f"title={m['title']}", *fields])


def normalized(body: str) -> str:
    """An issue body with line endings and ticked checkboxes evened out, for comparing against the plan."""
    return CHECKED_RE.sub("- [ ]", body.replace("\r\n", "\n")).strip()


def with_current_estimate(body: str, card: dict) -> str:
    """The same body with only the estimate in its footer line brought up to date."""
    footer = re.compile(rf"(?m)^{re.escape(card['id'])} · estimate [0-9.]+ h · ")
    return footer.sub(f"{card['id']} · estimate {card['hours']:g} h · ", body, count=1)


def ensure_issues(gh: GH, repo: str, plan: dict, update_bodies: bool) -> list[tuple[dict, str, bool]]:
    """Creates missing issues in plan order. Returns (card, url, newly_created) for each card.

    Existing issues are matched by the [ID] that starts the title. One that matches the plan is
    left alone (a stale estimate in its footer is fixed in place, which keeps its checkboxes).
    One that differs is reported, or rewritten when update_bodies is set.
    """
    print("Issues")
    existing = json.loads(gh.run(
        ["issue", "list", "--repo", repo, "--state", "all", "--limit", "1000", "--json", "title,url,body,labels,milestone"],
        reads=True, dry_value="[]",
    ))
    found: dict[str, dict] = {}
    strays = []
    for issue in existing:
        match = ID_RE.match(issue["title"])
        if not match:
            continue
        if match.group(1) in found:
            strays.append(issue)  # a second issue with the same ID
        else:
            found[match.group(1)] = issue
    cards = {c["id"]: c for c in plan["issues"]}
    strays += [issue for cid, issue in found.items() if cid not in cards]
    milestone_titles = {m["key"]: m["title"] for m in plan["milestones"]}
    plan_labels = {label["name"] for label in plan["labels"]}
    numbers: dict[str, int] = {}
    results = []
    differing = 0
    for n, card in enumerate(plan["issues"], start=1):
        title = full_title(card)
        milestone = milestone_titles[card["milestone"]]
        issue = found.get(card["id"])
        if issue is None:
            args = ["issue", "create", "--repo", repo, "--title", title,
                    "--body-file", "-", "--milestone", milestone]
            for label in card["labels"]:
                args += ["--label", label]
            out = gh.run(args, stdin=render_body(card, cards, numbers), dry_value=f"https://github.com/{repo}/issues/{n}")
            url = out.strip().splitlines()[-1]
            numbers[card["id"]] = issue_number(url)
            results.append((card, url, True))
            if not gh.dry_run:
                time.sleep(1)  # stay well under GitHub's content-creation rate limits
            continue

        url = issue["url"]
        numbers[card["id"]] = issue_number(url)
        results.append((card, url, False))
        body = render_body(card, cards, numbers)
        current = issue.get("body") or ""
        refreshed = with_current_estimate(current, card)
        labels_now = {label["name"] for label in issue.get("labels") or []}
        add = [label for label in card["labels"] if label not in labels_now]
        remove = sorted((labels_now & plan_labels) - set(card["labels"]))  # labels the plan doesn't define are left alone
        same = (issue["title"] == title and not add and not remove
                and (issue.get("milestone") or {}).get("title") == milestone
                and normalized(refreshed) == normalized(body))
        if same and refreshed == current:
            print(f"  exists:  {title}")
        elif same:
            gh.run(["issue", "edit", url, "--body-file", "-"], stdin=refreshed)
            print(f"  estimate updated: {title}")
        elif update_bodies:
            args = ["issue", "edit", url, "--title", title, "--milestone", milestone, "--body-file", "-"]
            for label in add:
                args += ["--add-label", label]
            for label in remove:
                args += ["--remove-label", label]
            gh.run(args, stdin=body)
            print(f"  updated: {title}")
        else:
            differing += 1
            print(f"  differs: {issue['title']}")
    if differing:
        print(f"\n  {differing} existing issues differ from plan.toml. Rerun with --update-bodies to rewrite them "
              "(title, labels, milestone, and body; their checkboxes reset).")
    for issue in strays:
        print(f"  not in plan.toml: {issue['title']} ({issue['url']}). Close it, or add the card to the plan.")
    return results


def ensure_project(gh: GH, owner: str, title: str) -> tuple[int, str]:
    data = json.loads(gh.run(["project", "list", "--owner", owner, "--format", "json", "--limit", "100"],
                             reads=True, dry_value='{"projects": []}'))
    for p in data.get("projects", []):
        if p["title"] == title:
            print(f"Project exists: {title}")
            return p["number"], p["id"]
    print(f"Project: {title}")
    p = json.loads(gh.run(["project", "create", "--owner", owner, "--title", title, "--format", "json"],
                          dry_value='{"number": 0, "id": "PROJECT_ID"}'))
    return p["number"], p["id"]


def ensure_number_fields(gh: GH, owner: str, number: int, names: list[str]) -> dict[str, str]:
    data = json.loads(gh.run(["project", "field-list", str(number), "--owner", owner, "--format", "json", "--limit", "100"],
                             reads=True, dry_value='{"fields": []}'))
    fields = {f["name"]: f["id"] for f in data.get("fields", [])}
    for name in names:
        if name not in fields:
            out = gh.run(["project", "field-create", str(number), "--owner", owner,
                          "--name", name, "--data-type", "NUMBER", "--format", "json"],
                         dry_value=json.dumps({"id": f"FIELD_{name}"}))
            fields[name] = json.loads(out)["id"]
    return fields


def field_value(item: dict, name: str):
    """A project item's value for a field, whatever casing or punctuation gh uses for the key."""
    want = re.sub(r"[^a-z0-9]", "", name.lower())
    for key, value in item.items():
        if re.sub(r"[^a-z0-9]", "", key.lower()) == want:
            return value
    return None


def add_to_project(gh: GH, owner: str, number: int, project_id: str, estimate_field: str,
                   issues: list[tuple[dict, str, bool]]) -> None:
    """Puts every card on the board and keeps Estimate (h) equal to the plan. Actual (h) is never touched."""
    print("Board items")
    data = json.loads(gh.run(["project", "item-list", str(number), "--owner", owner, "--format", "json", "--limit", "1000"],
                             reads=True, dry_value='{"items": []}'))
    on_board = {(item.get("content") or {}).get("url"): item for item in data.get("items", [])}
    for card, url, _ in issues:
        item = on_board.get(url)
        if item is None:
            out = gh.run(["project", "item-add", str(number), "--owner", owner, "--url", url, "--format", "json"],
                         dry_value='{"id": "ITEM_ID"}')
            item_id = json.loads(out)["id"]
        else:
            shown = field_value(item, ESTIMATE_FIELD)
            if isinstance(shown, (int, float)) and not isinstance(shown, bool) and float(shown) == float(card["hours"]):
                continue
            item_id = item["id"]
            print(f"  estimate now {card['hours']:g} h: {full_title(card)}")
        gh.run(["project", "item-edit", "--id", item_id, "--project-id", project_id,
                "--field-id", estimate_field, "--number", f"{card['hours']:g}"])


def link_project(gh: GH, owner: str, number: int, repo_name: str) -> None:
    try:
        gh.run(["project", "link", str(number), "--owner", owner, "--repo", repo_name])
    except RuntimeError as err:
        print(f"  Couldn't link the project to the repo (fine to skip): {err}")


# ------------------------------------------------------------------ main


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plan", type=Path, default=Path(__file__).with_name("plan.toml"))
    parser.add_argument("--repo", help="OWNER/NAME of the repo that will hold the issues")
    parser.add_argument("--start", type=dt.date.fromisoformat,
                        help="YYYY-MM-DD (default: start in plan.toml, or next Monday if it isn't set)")
    parser.add_argument("--hours-per-week", type=float,
                        help=f"default: hours_per_week in plan.toml, or {DEFAULT_HOURS_PER_WEEK:g} if it isn't set")
    parser.add_argument("--dry-run", action="store_true", help="print what would happen; touch nothing")
    parser.add_argument("--create-repo", action="store_true", help="create the repo if it doesn't exist")
    parser.add_argument("--visibility", choices=["public", "private"], default="public")
    parser.add_argument("--no-project", action="store_true", help="skip the project board")
    parser.add_argument("--update-bodies", action="store_true",
                        help="rewrite existing issues that differ from plan.toml (resets their checkboxes)")
    parser.add_argument("--render-plan", type=Path, metavar="PATH", help="write the markdown plan, e.g. PLAN.md")
    parser.add_argument("--show", metavar="ID", help="print one card's issue body and exit")
    args = parser.parse_args()

    if args.hours_per_week is not None and args.hours_per_week <= 0:
        parser.error("--hours-per-week must be positive")

    plan = load_plan(args.plan)
    start = args.start or plan["plan"].get("start") or next_monday(dt.date.today())
    hours_per_week = args.hours_per_week or float(plan["plan"].get("hours_per_week", DEFAULT_HOURS_PER_WEEK))

    if args.show:
        cards = {c["id"]: c for c in plan["issues"]}
        if args.show not in cards:
            parser.error(f"no card with id {args.show}")
        placeholder = {cid: i for i, cid in enumerate(cards, start=1)}
        print(full_title(cards[args.show]) + "\n")
        print(render_body(cards[args.show], cards, placeholder))
        return

    rows = schedule(plan, start, hours_per_week)
    stretch = sum(c["hours"] for c in plan["issues"] if not counts_toward_schedule(c))
    print_schedule(rows, start, hours_per_week, stretch, len(plan["issues"]))

    if args.render_plan:
        args.render_plan.write_text(render_plan(plan, rows, start, hours_per_week))
        print(f"Wrote {args.render_plan}")

    if not args.repo:
        if not args.render_plan:
            parser.error("pass --repo to load the plan onto GitHub, or --render-plan to write the markdown plan")
        return
    if args.repo.count("/") != 1:
        parser.error("--repo must look like OWNER/NAME")
    owner, name = args.repo.split("/")

    gh = GH(dry_run=args.dry_run)
    try:
        ensure_repo(gh, args.repo, args.create_repo, args.visibility, plan["plan"]["repo_description"])
        ensure_labels(gh, args.repo, plan["labels"])
        ensure_milestones(gh, args.repo, rows)
        issues = ensure_issues(gh, args.repo, plan, args.update_bodies)
        if not args.no_project:
            number, project_id = ensure_project(gh, owner, plan["plan"]["project_title"])
            fields = ensure_number_fields(gh, owner, number, [ESTIMATE_FIELD, ACTUAL_FIELD])
            add_to_project(gh, owner, number, project_id, fields[ESTIMATE_FIELD], issues)
            link_project(gh, owner, number, name)
    except RuntimeError as err:
        sys.exit(str(err))

    created = sum(1 for _, _, new in issues if new)
    print(f"\nDone. {created} new issues, {len(issues) - created} already existed.")
    if not args.no_project and not args.dry_run:
        print("Last step: open the project, set the view's layout to Board, and group or filter by milestone.")


if __name__ == "__main__":
    main()
