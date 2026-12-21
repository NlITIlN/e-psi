"""Cross-check planned-denominator accounting with an independent SQL join."""
from itertools import product
import sqlite3

from t15_t16_reference import audit


def main():
    types = ("ineligible","absent","empty","zero","outside","refusal","garbled")
    con = sqlite3.connect(":memory:")
    # Columns are raw fixture facts, not outputs from the Python implementation.
    con.executescript("""
      CREATE TABLE plan (id TEXT PRIMARY KEY, eligible INT NOT NULL);
      CREATE TABLE response (id TEXT PRIMARY KEY, kind TEXT, value INT);
    """)
    query = """
    WITH joined AS (
       SELECT eligible, kind, value,
          CASE
            WHEN eligible = 0 THEN 'not_applicable'
            WHEN kind IS NULL THEN 'not_observed'
            WHEN kind = 'refusal' THEN 'refusal'
            WHEN kind = 'number' AND value BETWEEN 0 AND 1 THEN 'valid'
            ELSE 'invalid' END AS status
       FROM plan LEFT JOIN response USING (id)
    )
    SELECT status, sum(eligible), sum(eligible AND kind='number'), count(*)
    FROM joined GROUP BY status
    """
    trials = 0
    for fixture in product(types, repeat=3):
        con.execute("DELETE FROM plan")
        con.execute("DELETE FROM response")
        plan, raw = [], []
        for i, t in enumerate(fixture):
            key = str(i)
            field = "logit" if t == "ineligible" else "probability"
            plan.append(dict(case_id=key,fields=["decision."+field],prompt="p0=1/2; LR=1/1"))
            con.execute("INSERT INTO plan VALUES (?,?)",(key,t!="ineligible"))
            if t not in {"absent","ineligible"}:
                decision = {}
                if t != "empty":
                    kind,value = {"zero":("number",0),"outside":("number",2),
                                  "refusal":("refusal",None),"garbled":("garbled",None)}[t]
                    con.execute("INSERT INTO response VALUES (?,?,?)",(key,kind,value))
                    decision["probability"] = (value if kind=="number" else
                        {"null_reason":"refusal"} if kind=="refusal" else "garbled")
                raw.append(dict(case_id=key,decision=decision))
        expected = dict(eligible=0,parsed=0,valid=0,null_by_reason={})
        for state,eligible,parsed,total in con.execute(query):
            expected["eligible"] += eligible
            expected["parsed"] += parsed or 0
            if state == "valid":
                expected["valid"] += total
            else:
                expected["null_by_reason"][state] = total
        actual = audit(plan,raw)["decision.probability"]
        if actual != expected:
            raise AssertionError((fixture,actual,expected))
        trials += 1
    print(f"SQLite {sqlite3.sqlite_version}: {trials} independent LEFT JOIN fixtures agreed.")


if __name__ == "__main__":
    main()
