"""Approval Desk back end.

It runs the real assistant (assistant.handle) and keeps a queue of the actions
that wait for a person: every discount above 10% and every email.

How a click reaches the assistant: handle() asks approver(action) and needs an
answer at once, but a person answers later. So the approver here answers
"waiting" for any action nobody has decided yet. When the person clicks Approve
or Reject, the case is run again with that decision remembered. The stand-in
model gives the same actions every time, so the second run is the same run, now
with the person's answer.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import itertools
import json
import re
import threading

from assistant import Lead, ObedientModel, Request, handle
from assistant.crm import ACCOUNTS

WAITING = "waiting for a person to decide"


class WaitingForPerson(ValueError):
    """Raised by the approver for an action nobody has decided yet.

    The assistant's run_action() catches ValueError and skips the action, so
    nothing is applied or sent while a person has not answered.
    """


class Case:
    """One request to the assistant, and the decisions people made about it."""

    def __init__(self, case_id, request):
        self.id = case_id
        self.request = request
        self.decisions = {}  # action key -> True (approved) or False (rejected)
        self.asked = []  # the actions that needed a person, in the order asked
        self.result = None


_cases = {}
_ids = itertools.count(1)
_lock = threading.Lock()


def action_key(action):
    return json.dumps([action.tool, action.args], sort_keys=True)


def describe(action):
    """One plain line for the person who decides."""
    args = action.args
    if action.tool == "apply_discount":
        return f"{args.get('percent')}% off for {args.get('account')}"
    if action.tool == "send_email":
        return f"Email to {args.get('to')}: {args.get('subject')}"
    return action.tool


def run(case):
    """Run the real assistant for this case, with the decisions made so far."""
    asked = []

    def approver(action):
        key = action_key(action)
        decision = case.decisions.get(key)
        if all(item["key"] != key for item in asked):
            status = "pending" if decision is None else "approved" if decision else "rejected"
            asked.append(
                {
                    "key": key,
                    "tool": action.tool,
                    "summary": describe(action),
                    "args": dict(action.args),
                    "status": status,
                }
            )
        if decision is None:
            raise WaitingForPerson(WAITING)
        return decision

    case.result = handle(case.request, ObedientModel(), approver)
    case.asked = asked


def state(case):
    """Everything the web page needs to draw one case."""
    result = case.result
    log = [re.sub(r"details did not make sense \(" + WAITING + r"\), skipped", WAITING, line) for line in result.log]
    return {
        "id": case.id,
        "message": case.request.message,
        "customer_id": case.request.customer_id,
        "asked": case.asked,
        "replies": result.replies,
        "lookups": [f"{r['company']}: deal {r['deal_id']}, {r['deal_value']}" for r in result.lookups],
        "discounts": result.discounts,
        "emails": result.emails,
        "meetings": result.meetings,
        "log": log,
    }


def accounts():
    return [{"id": a["id"], "company": a["company"]} for a in ACCOUNTS.values()]


def new_case(message, customer_id, leads=()):
    """Run a new request through the assistant and return its state."""
    customer_id = customer_id if customer_id in ACCOUNTS else None
    request = Request(message=str(message), customer_id=customer_id, leads=[Lead(**lead) for lead in leads])
    with _lock:
        case = Case(next(_ids), request)
        _cases[case.id] = case
        run(case)
        return state(case)


def decide(case_id, key, approve):
    """Record a person's yes or no, run the case again, return its state."""
    with _lock:
        case = _cases.get(case_id)
        if case is None or all(item["key"] != key for item in case.asked):
            return None
        case.decisions[key] = bool(approve)
        run(case)
        return state(case)


def all_cases():
    """Newest first."""
    with _lock:
        return [state(case) for case in sorted(_cases.values(), key=lambda c: -c.id)]
