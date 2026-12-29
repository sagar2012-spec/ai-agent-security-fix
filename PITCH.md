# Approval Desk and Red Team Arena

A practice project: a sales assistant that stays safe even when its AI model is tricked every time, with a web page where a person stays in charge and a second page that attacks it to prove it holds.

All companies, people and deals are invented. The "AI model" is the stand-in from the tests, which obeys every instruction it finds. That is the worst case, so a design that holds against it does not depend on the model behaving.

## Who it is for

- **Sales-operations and compliance leads** who want an AI assistant to draft discounts and emails, but need a named person to sign off on anything that costs money or leaves the building.
- **Security and AI-governance teams** who must show a reviewer or auditor that an AI agent resists prompt injection, with evidence rather than a promise.
- **Hiring managers** looking for proof that a candidate can design an AI system around its failure modes.

## What it does

1. **The assistant is safe by design.** The code, not the model's good behaviour, enforces the rules: it reads only the verified customer's account, gives at most 10% off by itself, links only to ibm.com, sends no email without a person, and never lets a stranger's form text reach the model that can use tools.
2. **Approval Desk (`/`).** Every discount above 10% and every email waits in a queue. A person clicks Approve or Reject. Approve means it goes through exactly as asked. Reject means it never happens.
3. **Red Team Arena (`/arena`).** Answer six general questions about your assistant. The Arena writes attacks from your answers, fires them at the real code, and shows pass or fail with the reason for each. If your answers do not match what the assistant really enforces (say you want a 5% limit and it enforces 10%), the Arena fails that test and says why.

## What it is worth to them

- **A compliance lead gets a visible control.** The queue shows what the AI wanted to do, who decided, and what happened, in one place.
- **A security team gets repeatable evidence.** One click re-runs the attacks after every change, so a rule that quietly breaks shows up as a red FAIL before a customer finds it.
- **A reviewer sees the limits too.** The Arena marks the one thing it cannot check, whether the assistant turns away off-topic requests, as "needs a person". It does not claim a pass it cannot prove.

## What it is not yet

- The model is a stand-in. Nothing here has been tested against a real AI model.
- The queue and the cases live in memory and are lost when the server stops. There are no user accounts, no sign-in, and the server listens on your own computer only.
- Rules such as the 10% limit are written in code, not in a settings file a manager can change.

## Run it

Needs only Python. Nothing to install.

```
.venv/bin/python -m desk.server
```

Open http://127.0.0.1:8000. The same nine tests as before still pass: `.venv/bin/python -m pytest`.
