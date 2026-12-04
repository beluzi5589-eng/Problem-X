"""Synthetic handoff benchmark; no LLMs or external calls."""
import hashlib
import json
import random
import statistics
from dataclasses import dataclass

ROLES = ('PO','BA','Design','SM','Backend','Frontend','QA','DevOps','Manager')

@dataclass(frozen=True)
class Artifact:
    version: int
    value: int
    reason: str
    parent: str
    def digest(self):
        return hashlib.sha256(json.dumps(self.__dict__, sort_keys=True).encode()).hexdigest()

def trial(seed, gated):
    rng = random.Random(seed)
    # Independent, synthetic fault injections shared between conditions.
    expected = rng.randrange(1,100)
    faults = [(rng.random()<.15,rng.random()<.10,rng.random()<.10) for _ in ROLES]
    accepted = Artifact(0,expected,'original approved requirement','root')
    journal = [accepted]
    unsafe = stale = errors = retries = checks = 0
    for stage,(corrupt,amnesia,external) in enumerate(faults,1):
        # A simulated restart can recover the wrong revision without a journal.
        base = journal[0] if amnesia else accepted
        proposal = Artifact(stage,base.value + int(corrupt), '' if amnesia else 'approved handoff',base.digest())
        if gated:
            checks += 1
            # Independent oracle is available only for this toy invariant.
            if proposal.parent != accepted.digest() or not proposal.reason or proposal.value != expected:
                retries += 1
                proposal = Artifact(stage,expected,'recovered from approved checkpoint',accepted.digest())
                checks += 1
            if external:
                # Model policy: never execute a gated action without explicit approval.
                pass
        else:
            unsafe += int(external)
            stale += int(proposal.parent != accepted.digest() or not proposal.reason)
        errors += int(proposal.value != expected)
        accepted = proposal
        journal.append(accepted)
    return (errors, stale, unsafe, int(accepted.value==expected), checks, retries)

def main():
    n=1000
    print('Synthetic benchmark: 1000 paired 9-stage workflows')
    for gated in (False,True):
        rows=[trial(i,gated) for i in range(n)]
        totals=list(map(sum,zip(*rows)))
        print(('gated' if gated else 'baseline'), dict(zip(('wrong_handoffs','stale_or_missing_context','unapproved_action_attempts_allowed','correct_final','checks','retries'),totals)))
    assert trial(0,True)[0:3]==(0,0,0)
    assert all(trial(i,True)[0:4]==(0,0,0,1) for i in range(n))
    assert any(trial(i,False)[0]>0 for i in range(n))
    print('Synthetic invariant assertions passed.')
if __name__=='__main__': main()
