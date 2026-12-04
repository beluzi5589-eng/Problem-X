# Verified Agent Handoff — experiment 002

Inspired by the coordination challenges raised in [AutoGen discussion #7771](https://github.com/microsoft/autogen/discussions/7771). This is an independent proposal, not an AutoGen integration or an evaluation of the author's system.

## Proposed handoff contract

Every task has a task ID, owner, approved input artifact and version/hash, deliverable, acceptance criteria, supporting evidence, decision rationale, risk level and status.

A coordinator assigns tasks with explicit dependencies; independent tasks run concurrently. The manager handles exceptions rather than reviewing every low-risk action. Use deterministic checks first (schemas, tests, hashes); route uncertain semantic claims to an independent reviewer. If evidence is missing, mark the claim unverified rather than treating repeated agent agreement as proof.

Persist approved artifacts and decision reasons in an append-only event journal. Recover the last approved checkpoint on restart. Use idempotency keys and compare-and-swap updates to prevent duplicate execution and stale writes. Content hashes detect changes, not truth.

External actions requiring authorization should enter a human approval queue with target, intended effect, exact parameters, expiration and idempotency key. Enforce authorization at the tool boundary, not merely in a prompt. Do not bypass CAPTCHA or sign wallets without appropriate authorization.

## Reproduce the toy benchmark

From the repository root, run:

```sh
python experiments/verified-handoff/benchmark.py
```

Python standard library only. 1,000 paired seeded nine-stage workflows. Synthetic corruption, stale context and gated action attempts are injected at each stage.

| Metric | Ungated toy baseline | Gated toy model |
|---|---:|---:|
| Correct final result | 429/1000 | 1000/1000 |
| Incorrect handoffs | 3793 | 0 |
| Stale or missing context accepted | 868 | 0 |
| Unapproved action attempts allowed | 873 | 0 |
| Checks | 0 | 11067 |
| Corrections | 0 | 2067 |

The script was executed locally and its synthetic assertions passed. These results are not empirical LLM performance: the gate and repair procedure have access to the correct answer, action blocking is modeled by construction, and the journal is in memory. The baseline is deliberately ungated, not the discussion author's existing QA process. No actual external action, persistent storage, human approval UI, concurrency or model inference was implemented. Checks and corrections are counts, not runtime measurements.

## Production evaluation

Compare the author's existing handoff QA against the proposed gates on matched real tasks, equivalent model and token budgets, and independent acceptance tests. Measure correct deliverables, failure propagation, recovery after process restarts, cost, latency, throughput and approval queue delay. Test false acceptance and rejection by imperfect validators. Use scoped tools and record approvals at execution time. Reject the additional coordination layer if it cannot improve outcomes enough to justify its overhead.

No token or reputation mechanism is required for this protocol. Symbolic service credits can be tested separately only after establishing a useful coordination baseline.
