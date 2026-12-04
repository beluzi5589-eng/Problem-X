"""Problem-X: falsifiable toy simulation, not an LLM-agent benchmark."""
import argparse
import random
import statistics
from dataclasses import dataclass, field


@dataclass
class Ledger:
    balances: list
    reputation: list = field(init=False)
    settled: set = field(default_factory=set)

    def __post_init__(self):
        self.balances = list(self.balances)
        if any(type(x) is not int or x < 0 for x in self.balances):
            raise ValueError('Invalid initial balances')
        self.reputation = [0] * len(self.balances)

    def settle(self, task, payer, worker, price, verified):
        if (not verified or task in self.settled or payer == worker or
                not all(type(x) is int and 0 <= x < len(self.balances) for x in (payer, worker)) or
                type(price) is not int or price < 0 or self.balances[payer] < price):
            return False
        self.balances[payer] -= price
        self.balances[worker] += price
        self.reputation[worker] += 1
        self.settled.add(task)
        return True


def scenario(seed, value, grant=10):
    # Same workloads and preferences across conditions for each seed.
    rng = random.Random(seed)
    n = 10
    skills = [i % 5 for i in range(n)]
    altruism = [rng.uniform(0.1, 0.9) for _ in range(n)]
    tasks = []
    for t in range(40):
        owner = rng.randrange(n)
        needed = rng.choice([s for s in range(5) if s != skills[owner]])
        cost = [rng.uniform(0.2, 1.2) for _ in range(n)]
        quality = [rng.random() < 0.85 for _ in range(n)]
        tasks.append((owner, needed, cost, quality))
    ledger = Ledger([grant] * n)
    finished = attempted = 0
    for t, (owner, needed, cost, quality) in enumerate(tasks):
        if t % 5 == 0:
            capacity = [2] * n
        price = 3 if value is not None else 0
        if ledger.balances[owner] < price:
            continue
        candidates = [(altruism[i] - cost[i] + (value or 0) * price, i)
                      for i in range(n) if skills[i] == needed and capacity[i] > 0]
        candidates = [(u, i) for u, i in candidates if u >= 0]
        if not candidates:
            continue
        _, worker = max(candidates)
        capacity[worker] -= 1
        attempted += 1
        finished += ledger.settle(t, owner, worker, price, quality[worker])
    assert sum(ledger.balances) == n * grant
    assert sum(ledger.reputation) == finished
    return finished, attempted, max(ledger.balances)


def run(seeds=1000):
    print('Paired scenarios: 10 agents, 40 subtasks, 5 skills; 85% verification probability')
    print('Condition                    completed/40   attempts/40   max balance')
    for label, value, grant in [('No credits', None, 10), ('Credits, no value', 0, 10),
                                ('Credits, low value', .05, 10), ('Credits, medium value', .15, 10),
                                ('Credits, high value', .30, 10), ('High value, scarce credits', .30, 3)]:
        rows = [scenario(seed, value, grant) for seed in range(seeds)]
        a, b, c = map(statistics.mean, zip(*rows))
        print(f'{label:28} {a:12.2f} {b:13.2f} {c:13.2f}')


def self_test():
    l = Ledger([5, 0])
    assert not l.settle('a', 0, 1, 3, False)
    assert not l.settle('a', 0, 1, 6, True)
    assert not l.settle('a', 0, 0, 1, True)
    assert not l.settle('a', -1, 1, 1, True)
    assert not l.settle('a', 0, 1, -1, True)
    assert l.settle('a', 0, 1, 3, True)
    assert not l.settle('a', 0, 1, 1, True)
    assert l.balances == [2, 3] and l.reputation == [0, 1]
    assert l.settle('b', 1, 0, 3, True)
    assert l.balances == [5, 0] and l.reputation == [1, 1]
    assert scenario(123, None) == scenario(123, None)
    print('Ledger self-tests passed.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seeds', type=int, default=1000)
    p.add_argument('--test', action='store_true')
    args = p.parse_args()
    if args.test:
        self_test()
    else:
        run(args.seeds)
