"""Optional synthetic checks with the additional Phase 0 validation stack."""
from fractions import Fraction as F
from itertools import product

import duckdb
from hypothesis import given, settings, strategies as st
from pydantic import BaseModel, ConfigDict, ValidationError
import pytest
import z3

from r13_exact_reference import cp_accepts, fpr_missing_verdict_sensitivity
from t05_rules_reference import inspect_rule
from t15_t16_reference import audit


@settings(max_examples=150, derandomize=True, deadline=None, database=None)
@given(st.lists(st.tuples(st.booleans(),st.booleans()),min_size=1,max_size=100))
def test_genuinely_missing_cannot_create_a_robust_pass(flags):
    k=sum(x for x,hidden in flags if not hidden)
    status=fpr_missing_verdict_sensitivity(len(flags),k,sum(h for _,h in flags),F(1,10))
    full=cp_accepts(len(flags),sum(x for x,_ in flags),F(1,10),bound="upper")
    assert status != "robust_pass" or full
    assert status != "criterion_not_met" or not full


def test_z3_checks_boolean_status_independently():
    names=("a","b")
    vars={key:z3.Bool(key) for key in names}
    literals=("a","!a","b","!b")
    clauses=[(),*((v,) for v in literals),("a","!b"),("!a","b")]
    formulas=[(),*((c,) for c in clauses), (("a",),("!a",))]
    def encode(f):
        return z3.And(*(z3.Or(*(z3.Not(vars[x[1:]]) if x[0]=="!" else vars[x] for x in c)) for c in f))
    for p,q in product(formulas,repeat=2):
        def can(x):
            solver=z3.Solver()
            solver.add(encode(p),x)
            verdict=solver.check()
            assert verdict in (z3.sat,z3.unsat)
            return verdict == z3.sat
        yes,no=can(encode(q)),can(z3.Not(encode(q)))
        want={(True,True):"underdetermined",(True,False):"entailed",
              (False,True):"contradicted",(False,False):"impossible_premises"}[yes,no]
        assert inspect_rule(names,p,q).status == want


class HoldoutCounts(BaseModel):
    # Provisional fixture schema, not a production schema.
    model_config=ConfigDict(strict=True,extra="forbid")
    n:int
    observed_fp:int
    unresolved:int


def test_strict_schema_does_not_coerce_boolean_or_string_counts():
    with pytest.raises(ValidationError):
        HoldoutCounts(n="29",observed_fp=0,unresolved=1)
    with pytest.raises(ValidationError):
        HoldoutCounts(n=29,observed_fp=False,unresolved=1)
    x=HoldoutCounts(n=29,observed_fp=0,unresolved=1)
    assert fpr_missing_verdict_sensitivity(x.n,x.observed_fp,x.unresolved,F(1,10))=="unresolved"


def test_duckdb_left_join_keeps_missing_rows_and_observed_zero():
    with duckdb.connect(":memory:") as db:
        db.execute("CREATE TABLE planned(id VARCHAR UNIQUE); CREATE TABLE observed(id VARCHAR UNIQUE,p INTEGER)")
        db.execute("INSERT INTO planned VALUES ('a'),('b'),('c'); INSERT INTO observed VALUES ('a',0),('b',2)")
        counts=db.execute("""
            SELECT count(*), count(p), count(*) FILTER(WHERE p BETWEEN 0 AND 1),
                   count(*) FILTER(WHERE p IS NULL)
            FROM planned LEFT JOIN observed USING(id)
        """).fetchone()
        assert counts==(3,2,1,1)
    planned=[dict(case_id=x,fields=["decision.probability"],prompt="p0=1/2; LR=1/1") for x in "abc"]
    observed=[dict(case_id=x,decision={"probability":p}) for x,p in [("a",0),("b",2)]]
    value=audit(planned,observed)["decision.probability"]
    assert counts==tuple(value[k] for k in ("eligible","parsed","valid"))+(value["null_by_reason"]["not_observed"],)
