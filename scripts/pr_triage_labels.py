#!/usr/bin/env python3
"""Reconcile PR triage labels from the maintainer's reviews.

Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0

Fork pull requests get a read-only token on ``pull_request_review`` events, so
the review-driven label changes are made here, on a schedule, with the base
repository's token. This script only reads PR metadata through the GitHub API
and never checks out or runs pull request code.

Rules, for each open PR not opened by a bot or the maintainer, based on the
maintainer's latest APPROVED or CHANGES_REQUESTED review:

* CHANGES_REQUESTED, no author activity since: ``response-requested`` on,
  ``needs-triage`` off.
* CHANGES_REQUESTED, author responded since: ``needs-triage`` on,
  ``response-requested`` and ``closing-soon`` off.
* APPROVED, nothing since: ``needs-triage`` off.

"Responded since" means, after that review: the author pushed, force-pushed,
commented, reviewed or reopened the PR, or anyone removed
``response-requested`` or added ``needs-triage``. The label events cover
comment-driven swaps made by the workflow's issue_comment job, and they keep
manual label edits from being undone.
shortcut: a plain push whose commits carry an old commit date or an email with
no GitHub account is not seen as a response (there is no push-event job, as
pull_request_target is blocked by default); remove response-requested by hand.
* No such review (none, or only COMMENTED ones): ``needs-triage`` on, unless
  the PR is a draft. This also backfills PRs opened before this workflow.

Dry run is the default. Pass ``--apply`` to change labels.
Needs the ``gh`` CLI with ``GH_TOKEN`` (or a logged-in ``gh``).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from typing import Any

MAINTAINER = "kddejong"
BOTS = {"dependabot", "dependabot[bot]", "github-actions", "github-actions[bot]"}
NEEDS_TRIAGE = "needs-triage"
RESPONSE_REQUESTED = "response-requested"
CLOSING_SOON = "closing-soon"

# shortcut: only the last 100 reviews and timeline items per PR are read,
# which covers every open PR today; paginate them if a PR ever exceeds that.
QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(states: OPEN, first: 50, after: $cursor) {
      pageInfo { hasNextPage endCursor }
      nodes {
        number
        isDraft
        author { login __typename }
        labels(first: 50) { nodes { name } }
        reviews(last: 100) {
          nodes { state submittedAt author { login } }
        }
        timelineItems(
          last: 100
          itemTypes: [
            PULL_REQUEST_COMMIT
            HEAD_REF_FORCE_PUSHED_EVENT
            ISSUE_COMMENT
            PULL_REQUEST_REVIEW
            REOPENED_EVENT
            LABELED_EVENT
            UNLABELED_EVENT
          ]
        ) {
          nodes {
            __typename
            ... on PullRequestCommit {
              commit {
                committedDate
                author { user { login } }
                committer { user { login } }
              }
            }
            ... on HeadRefForcePushedEvent { createdAt actor { login } }
            ... on IssueComment { createdAt author { login } }
            ... on PullRequestReview { submittedAt author { login } }
            ... on ReopenedEvent { createdAt actor { login } }
            ... on LabeledEvent { createdAt label { name } }
            ... on UnlabeledEvent { createdAt label { name } }
          }
        }
      }
    }
  }
}
"""


def _gh(args: list[str]) -> str:
    return subprocess.run(
        ["gh", *args], check=True, capture_output=True, text=True
    ).stdout


def _login(node: dict[str, Any] | None) -> str | None:
    return (node or {}).get("login")


def fetch_open_prs(repo: str) -> list[dict[str, Any]]:
    owner, name = repo.split("/", 1)
    prs: list[dict[str, Any]] = []
    cursor: str | None = None
    while True:
        args = ["api", "graphql", "-f", f"query={QUERY}"]
        args += ["-f", f"owner={owner}", "-f", f"name={name}"]
        if cursor:
            args += ["-f", f"cursor={cursor}"]
        page = json.loads(_gh(args))["data"]["repository"]["pullRequests"]
        prs.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            return prs
        cursor = page["pageInfo"]["endCursor"]


def response_times(pr: dict[str, Any], author: str) -> list[str]:
    """Timestamps of events that mean the PR is back with the maintainer."""
    times: list[str] = []
    for item in pr["timelineItems"]["nodes"]:
        kind = item["__typename"]
        if kind == "PullRequestCommit":
            commit = item["commit"]
            users = {
                _login((commit.get("author") or {}).get("user")),
                _login((commit.get("committer") or {}).get("user")),
            }
            if author in users:
                times.append(commit["committedDate"])
        elif kind in ("HeadRefForcePushedEvent", "ReopenedEvent"):
            if _login(item.get("actor")) == author:
                times.append(item["createdAt"])
        elif kind == "IssueComment":
            if _login(item.get("author")) == author:
                times.append(item["createdAt"])
        elif kind == "PullRequestReview":
            if _login(item.get("author")) == author and item.get("submittedAt"):
                times.append(item["submittedAt"])
        elif kind == "LabeledEvent":
            if (item.get("label") or {}).get("name") == NEEDS_TRIAGE:
                times.append(item["createdAt"])
        elif kind == "UnlabeledEvent":
            if (item.get("label") or {}).get("name") == RESPONSE_REQUESTED:
                times.append(item["createdAt"])
    return times


def plan(pr: dict[str, Any]) -> tuple[set[str], set[str], str]:
    """Return (labels to add, labels to remove, reason) for one PR."""
    author = _login(pr.get("author")) or ""
    if (pr.get("author") or {}).get("__typename") == "Bot" or author in BOTS:
        return set(), set(), "skip: bot"
    if not author or author == MAINTAINER:
        return set(), set(), "skip: maintainer or unknown author"

    reviews = [
        r
        for r in pr["reviews"]["nodes"]
        if _login(r.get("author")) == MAINTAINER
        and r["state"] in ("APPROVED", "CHANGES_REQUESTED")
        and r.get("submittedAt")
    ]
    labels = {label["name"] for label in pr["labels"]["nodes"]}
    if not reviews:
        if pr.get("isDraft"):
            return set(), set(), "skip: draft without review"
        return {NEEDS_TRIAGE} - labels, set(), "no maintainer verdict"
    latest = max(reviews, key=lambda r: r["submittedAt"])
    # ISO 8601 UTC timestamps from the API sort correctly as strings.
    since = any(t > latest["submittedAt"] for t in response_times(pr, author))

    if latest["state"] == "CHANGES_REQUESTED":
        if since:
            want_on, want_off = {NEEDS_TRIAGE}, {RESPONSE_REQUESTED, CLOSING_SOON}
            reason = "changes requested, author responded"
        else:
            want_on, want_off = {RESPONSE_REQUESTED}, {NEEDS_TRIAGE}
            reason = "changes requested, waiting on author"
    elif since:
        return set(), set(), "approved, activity since"
    else:
        want_on, want_off = set(), {NEEDS_TRIAGE}
        reason = "approved"
    return want_on - labels, want_off & labels, reason


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", default="aws-cloudformation/cfn-lint")
    parser.add_argument("--apply", action="store_true", help="change labels")
    args = parser.parse_args(argv)

    changed = failed = 0
    prs = fetch_open_prs(args.repo)
    for pr in sorted(prs, key=lambda p: p["number"]):
        add, remove, reason = plan(pr)
        if not add and not remove:
            continue
        changed += 1
        print(f"#{pr['number']}: add={sorted(add)} remove={sorted(remove)} ({reason})")
        if not args.apply:
            continue
        issue = f"repos/{args.repo}/issues/{pr['number']}/labels"
        try:
            for label in sorted(remove):
                _gh(["api", "-X", "DELETE", f"{issue}/{label}", "--silent"])
            for label in sorted(add):
                _gh(["api", "-X", "POST", issue, "-f", f"labels[]={label}", "--silent"])
        except subprocess.CalledProcessError as e:
            # Keep going: one PR (e.g. a label removed meanwhile) must not
            # stop the rest. The run still fails at the end.
            failed += 1
            print(f"#{pr['number']}: failed: {e.stderr.strip()}", file=sys.stderr)
    mode = "applied" if args.apply else "dry run"
    print(f"{mode}: {changed} of {len(prs)} open PRs need label changes")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
