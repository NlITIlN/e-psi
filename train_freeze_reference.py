"""Draft offline Train handoff checks. This is not a real dataset freeze."""
from dataclasses import dataclass
import re
import secrets

from pilot_split_contract import FrozenSplit, freeze_split, model_inputs, _digest

_TAG = re.compile(r"[A-Za-z0-9_-]+", re.ASCII)


@dataclass(frozen=True)
class TrainFixtureLock:
    split: FrozenSplit
    provenance_sha256: str
    scope: str = "synthetic_fixture"


def freeze_train_fixture(version, families, cases, keys, provenance):
    """Reject declared shared source cases/templates split across partitions."""
    families = tuple(families)
    fixed = freeze_split(version, families, cases, keys)
    by_family = {f: split for f, _, split in families}
    seen, bound, rows = set(), {}, []
    for family, source_case, generator_template in provenance:
        if (type(family) is not str or family not in by_family or family in seen
                or any(type(t) is not str or not _TAG.fullmatch(t)
                       for t in (source_case, generator_template))):
            raise ValueError("invalid or duplicate provenance row")
        seen.add(family)
        split = by_family[family]
        for kind, token in (("source", source_case), ("template", generator_template)):
            if bound.setdefault((kind, token), split) != split:
                raise ValueError("declared source or template crosses splits")
        rows.append((family, source_case, generator_template))
    if seen != by_family.keys():
        raise ValueError("missing provenance")
    return TrainFixtureLock(fixed, _digest(tuple(sorted(rows))))


def dispatch_train_fixture(lock, families, cases, keys, provenance):
    """Only hand the public payload to the worker. Keep the mapping private."""
    families, cases, keys = map(tuple, (families, cases, keys))
    if (type(lock) is not TrainFixtureLock or
            freeze_train_fixture(lock.split.version, families, cases, keys, provenance) != lock):
        raise ValueError("inputs differ from frozen fixture")
    rows = model_inputs(lock.split, families, cases, keys, split="train")
    public, by_dispatch = [], {}
    for row in rows:
        token = secrets.token_hex(16)
        while token in by_dispatch:
            token = secrets.token_hex(16)
        by_dispatch[token] = row["case_id"]
        public.append({"dispatch_id": token, "prompt": row["prompt"]})
    secrets.SystemRandom().shuffle(public)
    return public, by_dispatch


def reconcile_fixture(by_dispatch, returns):
    """Return joined records and explicit missing IDs. No partial final metrics."""
    joined = {}
    seen = set()
    for dispatch, response in returns:
        if type(dispatch) is not str or dispatch not in by_dispatch or dispatch in seen:
            raise ValueError("unknown or repeated dispatch identity")
        seen.add(dispatch)
        joined[by_dispatch[dispatch]] = response
    missing = tuple(sorted(by_dispatch[d] for d in by_dispatch.keys() - seen))
    return {"status": "incomplete" if missing else "complete",
            "responses": joined, "not_observed": missing}
