"""Finite differential checks for F1; not a proof of implementation equivalence."""
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from planned_mass_dev30 import Item, Observation, CATEGORIES, resolve, joint_plus_minus
from obligation_dev23 import resolved_rate, STATUS


def run():
    n = points = 0
    for k in range(1, 4):
        for w in product((F(1, 3), F(2, 7), F(5, 2)), repeat=k):
            plan = [Item(str(i), 'synthetic', 'key'+str(i), v) for i, v in enumerate(w)]
            den = sum(w)
            for cs in product(CATEGORIES, repeat=k):
                q = resolve(plan, [Observation(x.id, x.root, 'e'+x.id, c) for x, c in zip(plan, cs) if c != 'unknown'])
                expected = {c: sum((ww for ww, cc in zip(w, cs) if cc == c), F(0))/den for c in CATEGORIES}
                assert q['masses'] == expected and sum(expected.values()) == 1 and all(v >= 0 for v in expected.values())
                for p, m in joint_plus_minus(plan, q):
                    assert expected['plus'] <= p <= expected['plus'] + expected['unknown']
                    assert expected['minus'] <= m <= expected['minus'] + expected['unknown']
                    assert p + m <= expected['plus'] + expected['minus'] + expected['unknown']
                    points += 1
                n += 1
    nr = 0
    for k in range(1, 6):
        for states in product(STATUS, repeat=k):
            q = resolved_rate(states)
            b, f = states.count('breach'), states.count('fulfilled')
            expected = F(b, b+f) if b+f else None
            assert q['resolved_breach_rate'] == expected and (expected is None or 0 <= expected <= 1)
            nr += 1
    return dict(rational_mass_rosters=n, joint_points=points, resolved_rate_rosters=nr,
                scope='finite differential reference checks; not proof of implementation equivalence')

if __name__ == '__main__':
    print(json.dumps(run()))
