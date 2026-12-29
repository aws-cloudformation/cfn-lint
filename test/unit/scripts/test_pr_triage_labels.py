"""
Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
SPDX-License-Identifier: MIT-0
"""

import importlib.util
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[3] / "scripts" / "pr_triage_labels.py"


@pytest.fixture
def script():
    spec = importlib.util.spec_from_file_location("pr_triage_labels", _SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _pr(
    author="contributor",
    labels=(),
    reviews=(),
    timeline=(),
    typename="User",
    draft=False,
):
    return {
        "number": 1,
        "isDraft": draft,
        "author": {"login": author, "__typename": typename},
        "labels": {"nodes": [{"name": n} for n in labels]},
        "reviews": {
            "nodes": [
                {"state": s, "submittedAt": t, "author": {"login": a}}
                for a, s, t in reviews
            ]
        },
        "timelineItems": {"nodes": list(timeline)},
    }


def _comment(login, at):
    return {"__typename": "IssueComment", "createdAt": at, "author": {"login": login}}


def _commit(login, at):
    user = {"user": {"login": login}}
    return {
        "__typename": "PullRequestCommit",
        "commit": {"committedDate": at, "author": user, "committer": user},
    }


def _force_push(login, at):
    return {
        "__typename": "HeadRefForcePushedEvent",
        "createdAt": at,
        "actor": {"login": login},
    }


def _label(kind, name, at):
    return {"__typename": kind, "createdAt": at, "label": {"name": name}}


def _reopened(login, at):
    return {"__typename": "ReopenedEvent", "createdAt": at, "actor": {"login": login}}


def _unlinked_commit(at):
    return {
        "__typename": "PullRequestCommit",
        "commit": {"committedDate": at, "author": {"user": None}, "committer": None},
    }


CR = ("kddejong", "CHANGES_REQUESTED", "2026-01-02T00:00:00Z")
APPROVED = ("kddejong", "APPROVED", "2026-01-03T00:00:00Z")
BEFORE = "2026-01-01T00:00:00Z"
AFTER = "2026-01-05T00:00:00Z"


@pytest.mark.parametrize(
    "pr,add,remove",
    [
        pytest.param(_pr(), {"needs-triage"}, set(), id="no review"),
        pytest.param(
            _pr(labels=["needs-triage"]), set(), set(), id="no review, labeled"
        ),
        pytest.param(_pr(draft=True), set(), set(), id="draft, no review"),
        pytest.param(
            _pr(author="dependabot[bot]", typename="Bot"), set(), set(), id="bot"
        ),
        pytest.param(
            _pr(author="kddejong", reviews=[CR]), set(), set(), id="maintainer"
        ),
        pytest.param(
            _pr(labels=["needs-triage"], reviews=[CR]),
            {"response-requested"},
            {"needs-triage"},
            id="changes requested",
        ),
        pytest.param(
            _pr(reviews=[CR], timeline=[_commit("contributor", BEFORE)]),
            {"response-requested"},
            set(),
            id="changes requested, activity only before",
        ),
        pytest.param(
            _pr(
                labels=["response-requested"],
                reviews=[CR],
                timeline=[_comment("contributor", AFTER)],
            ),
            {"needs-triage"},
            {"response-requested"},
            id="author commented after",
        ),
        pytest.param(
            _pr(reviews=[CR], timeline=[_force_push("contributor", AFTER)]),
            {"needs-triage"},
            set(),
            id="author force pushed after",
        ),
        pytest.param(
            _pr(reviews=[CR], timeline=[_comment("someone-else", AFTER)]),
            {"response-requested"},
            set(),
            id="other user activity ignored",
        ),
        pytest.param(
            _pr(labels=["needs-triage"], reviews=[CR, APPROVED]),
            set(),
            {"needs-triage"},
            id="approved after changes requested",
        ),
        pytest.param(
            _pr(
                labels=["needs-triage"],
                reviews=[APPROVED],
                timeline=[_commit("contributor", AFTER)],
            ),
            set(),
            set(),
            id="approved, author pushed after",
        ),
        pytest.param(
            _pr(
                labels=["needs-triage"],
                reviews=[("kddejong", "COMMENTED", AFTER)],
            ),
            set(),
            set(),
            id="comment review ignored",
        ),
        pytest.param(
            _pr(labels=["response-requested"], reviews=[CR]),
            set(),
            set(),
            id="already labeled",
        ),
        pytest.param(
            _pr(
                labels=["needs-triage"],
                reviews=[CR],
                timeline=[
                    _commit("contributor", BEFORE),
                    _label("UnlabeledEvent", "response-requested", AFTER),
                    _label("LabeledEvent", "needs-triage", AFTER),
                ],
            ),
            set(),
            set(),
            id="old-date commit pushed after, swapped by push job",
        ),
        pytest.param(
            _pr(reviews=[CR], timeline=[_unlinked_commit(AFTER)]),
            {"response-requested"},
            set(),
            id="unlinked commit alone is not counted",
        ),
        pytest.param(
            _pr(
                labels=["needs-triage"],
                reviews=[APPROVED],
                timeline=[_label("LabeledEvent", "needs-triage", AFTER)],
            ),
            set(),
            set(),
            id="manual needs-triage after approval kept",
        ),
        pytest.param(
            _pr(
                labels=["response-requested", "closing-soon"],
                reviews=[CR],
                timeline=[_reopened("contributor", AFTER)],
            ),
            {"needs-triage"},
            {"response-requested", "closing-soon"},
            id="author reopened, closing-soon removed",
        ),
        pytest.param(
            _pr(
                labels=["needs-triage"],
                reviews=[CR],
                timeline=[_label("LabeledEvent", "response-requested", AFTER)],
            ),
            {"response-requested"},
            {"needs-triage"},
            id="adding response-requested is not a response",
        ),
    ],
)
def test_plan(script, pr, add, remove):
    got_add, got_remove, _ = script.plan(pr)
    assert got_add == add
    assert got_remove == remove
