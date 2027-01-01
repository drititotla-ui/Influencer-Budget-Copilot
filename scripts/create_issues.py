#!/usr/bin/env python3
"""Idempotent bulk creator for GitHub labels, milestones, and issues via `gh` CLI.

Uses the currently authenticated GitHub CLI session (never stores or hardcodes tokens).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def find_gh_binary() -> str:
    """Locate the `gh` executable, including standard Windows install paths."""
    found = shutil.which("gh")
    if found:
        return found
    candidates = [
        Path(r"C:\Program Files\GitHub CLI\gh.exe"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "GitHub CLI" / "gh.exe",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    raise FileNotFoundError(
        "GitHub CLI (`gh`) not found in PATH or standard install locations. "
        "Install it and run `gh auth login` first."
    )


class GitHubCLIError(RuntimeError):
    """Raised when a `gh` command returns a non-zero exit status."""


class GitHubClient:
    def __init__(self, gh_bin: str, repo: str) -> None:
        self.gh_bin = gh_bin
        self.repo = repo

    def _run(self, args: list[str], stdin_data: str | None = None) -> str:
        cmd = [self.gh_bin, *args]
        proc = subprocess.run(
            cmd,
            input=stdin_data,
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=False,
        )
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout).strip()
            raise GitHubCLIError(f"Command failed ({proc.returncode}): {' '.join(args)}\n{err}")
        return proc.stdout

    def check_auth(self) -> str:
        return self._run(["api", "user", "--jq", ".login"]).strip()

    def get_json(self, endpoint: str, paginate: bool = False) -> Any:
        args = ["api", endpoint]
        if paginate:
            args.extend(["--paginate", "--slurp"])
        raw = self._run(args)
        if not raw.strip():
            return [] if paginate else {}
        data = json.loads(raw)
        if paginate and isinstance(data, list) and data and isinstance(data[0], list):
            merged: list[Any] = []
            for page in data:
                merged.extend(page)
            return merged
        return data

    def request_json(self, method: str, endpoint: str, payload: dict[str, Any]) -> Any:
        raw = self._run(
            ["api", "--method", method, endpoint, "--input", "-"],
            stdin_data=json.dumps(payload),
        )
        return json.loads(raw) if raw.strip() else {}


def normalize_title(title: str) -> str:
    return re.sub(r"\s+", " ", title.strip()).lower()


def validate_backlog(data: dict[str, Any]) -> None:
    issues = data.get("issues", [])
    if not issues:
        raise ValueError("No issues found in JSON file.")

    ids: set[str] = set()
    titles: set[str] = set()
    milestone_titles = {m["title"] for m in data.get("milestones", [])}
    label_names = {l["name"] for l in data.get("labels", [])}

    for item in issues:
        issue_id = item["id"]
        if issue_id in ids:
            raise ValueError(f"Duplicate issue id: {issue_id}")
        ids.add(issue_id)

        norm_title = normalize_title(item["title"])
        if norm_title in titles:
            raise ValueError(f"Duplicate issue title in JSON: {item['title']}")
        titles.add(norm_title)

        if not item.get("assignee"):
            raise ValueError(f"{issue_id} is missing an assignee.")
        if isinstance(item["assignee"], list):
            raise ValueError(f"{issue_id} must have exactly one assignee string.")

        if item["milestone"] not in milestone_titles:
            raise ValueError(f"{issue_id} references unknown milestone: {item['milestone']}")

        unknown_labels = [lb for lb in item.get("labels", []) if lb not in label_names]
        if unknown_labels:
            raise ValueError(f"{issue_id} references unknown labels: {unknown_labels}")

        if not item.get("acceptance_criteria"):
            raise ValueError(f"{issue_id} is missing acceptance criteria.")

    for item in issues:
        for dep in item.get("dependencies", []):
            if dep not in ids:
                raise ValueError(f"{item['id']} references unknown dependency: {dep}")
            if dep == item["id"]:
                raise ValueError(f"{item['id']} cannot depend on itself.")

    # Check for dependency cycles via DFS
    graph = {item["id"]: item.get("dependencies", []) for item in issues}
    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(node: str) -> None:
        if node in visiting:
            raise ValueError(f"Dependency cycle detected involving {node}")
        if node in visited:
            return
        visiting.add(node)
        for dep in graph[node]:
            dfs(dep)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        dfs(node)


def format_issue_body(
    issue: dict[str, Any],
    id_to_number: dict[str, int] | None = None,
    title_by_id: dict[str, str] | None = None,
) -> str:
    lines: list[str] = [
        f"**Backlog ID:** `{issue['id']}`",
        "",
        "### Objective",
        issue["objective"],
        "",
        "### Implementation Requirements",
    ]
    for req in issue.get("requirements", []):
        lines.append(f"- {req}")

    lines.extend(["", "### Deliverables"])
    for d in issue.get("deliverables", []):
        lines.append(f"- {d}")

    lines.extend(["", "### Acceptance Criteria"])
    for ac in issue.get("acceptance_criteria", []):
        lines.append(f"- [ ] {ac}")

    lines.extend(["", "### Dependencies"])
    deps = issue.get("dependencies", [])
    if not deps:
        lines.append("- None")
    else:
        for dep in deps:
            dep_title = (title_by_id or {}).get(dep, "")
            if id_to_number and dep in id_to_number:
                suffix = f" ({dep} — {dep_title})" if dep_title else f" ({dep})"
                lines.append(f"- #{id_to_number[dep]}{suffix}")
            else:
                suffix = f" — {dep_title}" if dep_title else ""
                lines.append(f"- `{dep}`{suffix}")

    lines.extend(
        [
            "",
            "---",
            "*Follow PR governance in `CONTRIBUTING.md`. Link PR with `Closes #<issue-number>`. "
            "Synthetic/simulated data and estimates must remain clearly disclosed.*",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bulk-create Influencer Budget Co-pilot labels, milestones, and issues via gh CLI."
    )
    parser.add_argument(
        "--issues-file",
        default="project-management/issues.json",
        help="Path to issues JSON definition (default: project-management/issues.json)",
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Target GitHub repo owner/name (defaults to `repository` field in JSON).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview everything without creating or updating GitHub objects.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip GitHub read checks during --dry-run (validation + preview only).",
    )
    parser.add_argument(
        "--skip-verify",
        action="store_true",
        help="Skip post-creation verification pass.",
    )
    args = parser.parse_args()

    issues_path = Path(args.issues_file)
    if not issues_path.is_file():
        print(f"ERROR: Issues file not found: {issues_path}", file=sys.stderr)
        return 1

    data = json.loads(issues_path.read_text(encoding="utf-8"))
    try:
        validate_backlog(data)
    except ValueError as exc:
        print(f"VALIDATION ERROR: {exc}", file=sys.stderr)
        return 1

    repo = args.repo or data["repository"]
    milestones = data["milestones"]
    labels = data["labels"]
    issues = data["issues"]
    title_by_id = {item["id"]: item["title"] for item in issues}

    print(f"Repository : {repo}")
    print(f"Backlog    : {len(milestones)} milestones, {len(labels)} labels, {len(issues)} issues")

    assignee_counts: dict[str, int] = {}
    milestone_counts: dict[str, int] = {}
    for item in issues:
        assignee_counts[item["assignee"]] = assignee_counts.get(item["assignee"], 0) + 1
        milestone_counts[item["milestone"]] = milestone_counts.get(item["milestone"], 0) + 1
    print("Assignees  :", ", ".join(f"{u}={c}" for u, c in sorted(assignee_counts.items())))
    print("Milestones :", ", ".join(f"{m}={c}" for m, c in milestone_counts.items()))

    existing_labels: dict[str, dict[str, Any]] = {}
    existing_milestones: dict[str, dict[str, Any]] = {}
    existing_issues: dict[str, dict[str, Any]] = {}
    collaborators: set[str] = set()
    client: GitHubClient | None = None

    if not (args.dry_run and args.offline):
        try:
            gh_bin = find_gh_binary()
            client = GitHubClient(gh_bin, repo)
            auth_user = client.check_auth()
            print(f"Auth user  : {auth_user}")

            collab_list = client.get_json(f"repos/{repo}/collaborators", paginate=True)
            collaborators = {c["login"] for c in collab_list}
            missing_assignees = sorted(set(assignee_counts) - collaborators)
            if missing_assignees:
                print(
                    f"ERROR: Assignees missing repository access: {', '.join(missing_assignees)}",
                    file=sys.stderr,
                )
                return 1

            for lb in client.get_json(f"repos/{repo}/labels", paginate=True):
                existing_labels[lb["name"].lower()] = lb

            for ms in client.get_json(f"repos/{repo}/milestones?state=all", paginate=True):
                existing_milestones[ms["title"]] = ms

            for iss in client.get_json(f"repos/{repo}/issues?state=all", paginate=True):
                if "pull_request" in iss:
                    continue
                existing_issues[normalize_title(iss["title"])] = iss
        except (FileNotFoundError, GitHubCLIError, json.JSONDecodeError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1

    # --- DRY RUN ---
    if args.dry_run:
        print("\n=== DRY RUN PLAN (NO CHANGES MADE) ===")
        print("\n[Labels]")
        for lb in labels:
            status = "REUSE" if lb["name"].lower() in existing_labels else "CREATE"
            print(f"  {status:6} | {lb['name']} (#{lb['color']})")

        print("\n[Milestones]")
        for ms in milestones:
            status = "REUSE" if ms["title"] in existing_milestones else "CREATE"
            print(f"  {status:6} | {ms['title']} (due {ms['due_on'][:10]})")

        print("\n[Issues]")
        for item in issues:
            status = "SKIP" if normalize_title(item["title"]) in existing_issues else "CREATE"
            deps = ", ".join(item["dependencies"]) if item["dependencies"] else "-"
            lbls = ", ".join(item["labels"])
            print(
                f"  {status:6} | {item['id']} | {item['assignee']:<17} | "
                f"{item['milestone']:<22} | {item['title']} | labels=[{lbls}] | deps=[{deps}]"
            )
        print("\nDry-run validation passed. No GitHub objects were modified.")
        return 0

    assert client is not None
    report: dict[str, list[str]] = {
        "labels_created": [],
        "labels_skipped": [],
        "labels_failed": [],
        "milestones_created": [],
        "milestones_skipped": [],
        "milestones_failed": [],
        "issues_created": [],
        "issues_skipped": [],
        "issues_deps_updated": [],
        "issues_failed": [],
        "verify_failed": [],
    }

    # --- LABELS ---
    print("\n=== SYNCING LABELS ===")
    for lb in labels:
        name = lb["name"]
        if name.lower() in existing_labels:
            report["labels_skipped"].append(name)
            print(f"  SKIP   label: {name} (exists)")
            continue
        try:
            created = client.request_json(
                "POST",
                f"repos/{repo}/labels",
                {
                    "name": name,
                    "color": lb["color"],
                    "description": lb.get("description", ""),
                },
            )
            existing_labels[name.lower()] = created
            report["labels_created"].append(name)
            print(f"  CREATE label: {name}")
        except GitHubCLIError as exc:
            report["labels_failed"].append(f"{name}: {exc}")
            print(f"  FAIL   label: {name} -> {exc}", file=sys.stderr)

    # --- MILESTONES ---
    print("\n=== SYNCING MILESTONES ===")
    milestone_numbers: dict[str, int] = {
        title: ms["number"] for title, ms in existing_milestones.items()
    }
    for ms in milestones:
        title = ms["title"]
        if title in milestone_numbers:
            report["milestones_skipped"].append(title)
            print(f"  SKIP   milestone: {title} (#{milestone_numbers[title]})")
            continue
        try:
            created = client.request_json(
                "POST",
                f"repos/{repo}/milestones",
                {
                    "title": title,
                    "description": ms.get("description", ""),
                    "due_on": ms["due_on"],
                    "state": "open",
                },
            )
            milestone_numbers[title] = created["number"]
            report["milestones_created"].append(f"{title} (#{created['number']})")
            print(f"  CREATE milestone: {title} (#{created['number']})")
        except GitHubCLIError as exc:
            report["milestones_failed"].append(f"{title}: {exc}")
            print(f"  FAIL   milestone: {title} -> {exc}", file=sys.stderr)

    # --- ISSUES (Pass 1: create or reuse) ---
    print("\n=== SYNCING ISSUES ===")
    id_to_number: dict[str, int] = {}
    newly_created_ids: set[str] = set()

    for item in issues:
        issue_id = item["id"]
        norm_title = normalize_title(item["title"])
        if norm_title in existing_issues:
            num = existing_issues[norm_title]["number"]
            id_to_number[issue_id] = num
            report["issues_skipped"].append(f"{issue_id} -> #{num} ({item['title']})")
            print(f"  SKIP   {issue_id}: #{num} {item['title']} (exists)")
            continue

        ms_num = milestone_numbers.get(item["milestone"])
        if ms_num is None:
            msg = f"{issue_id}: milestone missing ({item['milestone']})"
            report["issues_failed"].append(msg)
            print(f"  FAIL   {msg}", file=sys.stderr)
            continue

        payload = {
            "title": item["title"],
            "body": format_issue_body(item, id_to_number=id_to_number, title_by_id=title_by_id),
            "assignees": [item["assignee"]],
            "milestone": ms_num,
            "labels": item["labels"],
        }
        try:
            created = client.request_json("POST", f"repos/{repo}/issues", payload)
            num = created["number"]
            id_to_number[issue_id] = num
            existing_issues[norm_title] = created
            newly_created_ids.add(issue_id)
            report["issues_created"].append(f"{issue_id} -> #{num} ({item['title']})")
            print(f"  CREATE {issue_id}: #{num} [{item['assignee']}] {item['title']}")
        except GitHubCLIError as exc:
            report["issues_failed"].append(f"{issue_id}: {exc}")
            print(f"  FAIL   {issue_id} -> {exc}", file=sys.stderr)

    # --- ISSUES (Pass 2: resolve dependency #numbers on newly created or unresolved issues) ---
    print("\n=== LINKING ISSUE DEPENDENCIES ===")
    for item in issues:
        issue_id = item["id"]
        if not item.get("dependencies") or issue_id not in id_to_number:
            continue
        if issue_id not in newly_created_ids:
            # Only patch skipped issues if body still contains unresolved backlog IDs
            current_body = existing_issues[normalize_title(item["title"])].get("body") or ""
            has_unresolved = any(f"`{dep}`" in current_body for dep in item["dependencies"])
            if not has_unresolved:
                continue

        num = id_to_number[issue_id]
        updated_body = format_issue_body(item, id_to_number=id_to_number, title_by_id=title_by_id)
        try:
            client.request_json("PATCH", f"repos/{repo}/issues/{num}", {"body": updated_body})
            report["issues_deps_updated"].append(f"{issue_id} (#{num})")
        except GitHubCLIError as exc:
            report["issues_failed"].append(f"{issue_id} (#{num}) dep-link: {exc}")
            print(f"  FAIL   dep-link {issue_id} (#{num}) -> {exc}", file=sys.stderr)

    # --- VERIFY ---
    if not args.skip_verify:
        print("\n=== VERIFYING ISSUES ===")
        live_issues = client.get_json(f"repos/{repo}/issues?state=all", paginate=True)
        by_num = {i["number"]: i for i in live_issues if "pull_request" not in i}
        for item in issues:
            issue_id = item["id"]
            num = id_to_number.get(issue_id)
            if num is None or num not in by_num:
                report["verify_failed"].append(f"{issue_id}: missing on GitHub")
                continue
            live = by_num[num]
            live_title = live.get("title", "")
            live_body = live.get("body") or ""
            live_assignees = sorted(a["login"] for a in live.get("assignees", []))
            expected_assignees = [item["assignee"]]
            live_ms = (live.get("milestone") or {}).get("title")
            live_labels = sorted(lb["name"] for lb in live.get("labels", []))
            expected_labels = sorted(item["labels"])

            mismatches: list[str] = []
            if live_title != item["title"]:
                mismatches.append(f"title {live_title!r} != {item['title']!r}")
            if live_assignees != expected_assignees:
                mismatches.append(f"assignees {live_assignees} != {expected_assignees}")
            if live_ms != item["milestone"]:
                mismatches.append(f"milestone {live_ms!r} != {item['milestone']!r}")
            if live_labels != expected_labels:
                mismatches.append(f"labels {live_labels} != {expected_labels}")
            if f"**Backlog ID:** `{issue_id}`" not in live_body:
                mismatches.append("missing backlog ID in body")
            for dep in item.get("dependencies", []):
                dep_num = id_to_number.get(dep)
                if dep_num is None or f"- #{dep_num} ({dep}" not in live_body:
                    mismatches.append(f"unresolved dependency {dep} (expected #{dep_num})")
                if f"- `{dep}`" in live_body:
                    mismatches.append(f"raw unresolved dependency token `{dep}` still in body")

            if mismatches:
                msg = f"{issue_id} (#{num}): " + "; ".join(mismatches)
                report["verify_failed"].append(msg)
                print(f"  MISMATCH {msg}", file=sys.stderr)

        print(f"\nVerified {len(issues) - len(report['verify_failed'])}/{len(issues)} issues (title, body, assignee, labels, milestone, dependencies).")
        print("\n=== CREATED/VERIFIED ISSUE URLS ===")
        for item in issues:
            num = id_to_number.get(item["id"])
            if num is not None and num in by_num:
                url = by_num[num]["html_url"]
                print(f"  {item['id']} | #{num:>2} | {item['assignee']:<17} | {item['milestone']:<22} | {url}")

    # --- SUMMARY ---
    print("\n=== SUMMARY ===")
    print(f"Labels     : {len(report['labels_created'])} created, {len(report['labels_skipped'])} skipped, {len(report['labels_failed'])} failed")
    print(f"Milestones : {len(report['milestones_created'])} created, {len(report['milestones_skipped'])} skipped, {len(report['milestones_failed'])} failed")
    print(f"Issues     : {len(report['issues_created'])} created, {len(report['issues_skipped'])} skipped, {len(report['issues_deps_updated'])} dep-links updated, {len(report['issues_failed'])} failed")
    print(f"Verify     : {len(report['verify_failed'])} mismatches")

    has_errors = bool(
        report["labels_failed"]
        or report["milestones_failed"]
        or report["issues_failed"]
        or report["verify_failed"]
    )
    if has_errors:
        print("\nErrors occurred during sync/verification; inspect stderr above.", file=sys.stderr)
        return 1
    print("\nAll labels, milestones, issues, assignments, and dependencies verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
