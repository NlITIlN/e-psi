"""Cross-check the finite Boolean reference against SymPy's SAT solver."""
from itertools import product

import sympy
from sympy import And, Not, Or, symbols
from sympy.logic.inference import satisfiable

from t05_rules_reference import inspect_rule


def main():
    syms = dict(zip(("a","b"),symbols("a b")))
    atoms = ((),("a",),("!a",),("b",),("!b",),("a","!b"),("!a","b"))
    formulas = [(), *((a,) for a in atoms), *product(atoms,repeat=2)]
    def translate(f):
        return And(*(Or(*(Not(syms[x[1:]]) if x.startswith("!") else syms[x]
                         for x in clause)) for clause in f))
    converted = [(f,translate(f)) for f in formulas]
    count = 0
    for p, pe in converted:
        for q, qe in converted:
            yes = satisfiable(And(pe,qe),algorithm="dpll2") is not False
            no = satisfiable(And(pe,Not(qe)),algorithm="dpll2") is not False
            expected = {(True,True):"underdetermined", (True,False):"entailed",
                        (False,True):"contradicted", (False,False):"impossible_premises"}[yes,no]
            actual = inspect_rule(syms,p,q)
            if actual.status != expected:
                raise AssertionError((p,q,actual,expected))
            count += 1
    print(f"SymPy {sympy.__version__}: {count} finite CNF pairs agreed with DPLL2.")


if __name__ == "__main__":
    main()
