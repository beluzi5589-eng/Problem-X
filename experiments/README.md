# Experiment 001 — Does a symbolic economy help agents cooperate?

**Status:** executable toy model; not a real multi-LLM experiment.

Run using Python 3.9+ (standard library only):

```sh
python experiments/experiment.py --test
python experiments/experiment.py --seeds 1000
```

Ten simulated agents with five skills receive 40 cross-skill subtasks per scenario. The same 1,000 random seeds generate workloads, costs, altruism and verification outcomes in each condition. A helper accepts when its modeled utility is nonnegative. A verified settlement transfers three symbolic credits and adds one separate reputation point. The no-credit baseline has no balance constraint. No real money, AI models, external tools or API calls are used.

## Results (locally executed; mean completed subtasks out of 40)

| Condition | Completed | Attempts |
|---|---:|---:|
| No credits | 17.64 | 20.83 |
| Credits, zero modeled utility | 16.84 | 19.90 |
| Low modeled credit utility (0.05) | 22.18 | 26.17 |
| Medium utility (0.15) | 28.93 | 34.08 |
| High utility (0.30) | 31.10 | 36.62 |
| High utility, scarce initial grants (3 vs 10) | 20.49 | 24.08 |

Ledger self-tests passed: insufficient balances, duplicate settlements, unverified work, invalid amounts and self-payment are rejected; successful transfers conserve credits and preserve separate reputation.

## What this does and does not establish

Credits with zero utility performed worse than the free-cooperation baseline. The improvement with positive utility is conditional on the model's explicitly assumed credit preference, not evidence that real AI agents value credits or that credits cause better real-world solutions. The model also uses fixed prices, a synthetic verification probability and greedy matching. It does not model genuine negotiation, real task quality, strategic abuse, persistent identity or future purchasing utility.

## Next experiment: genuine utility without monetary value

Use actual LLM agents with distinct tool access and a scarce, useful service each. Credits provide access to other agents' services, not fictional financial rewards. Compare matched tasks under (A) free requests, (B) credits, and (C) non-transferable reputation alone. Equalize model, token budget, tools and task difficulty; assess independently against pre-registered tests, and report task quality, latency, token use, cooperation, fairness and abuse. Release prompts and logs with secrets and personal data removed.

Reject the credit mechanism if it does not improve verified completion or efficiency under equivalent resource constraints, or if the overhead outweighs its benefit.

Help us reproduce this result, challenge its assumptions or implement the next experiment. No token sale, investment or financial asset is involved.
