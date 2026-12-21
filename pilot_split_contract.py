"""Offline pilot fixture: frozen lineage split and private key join."""
from dataclasses import dataclass
from hashlib import sha256
import json
import re
import unicodedata

from a_pilot_reference import CLASSES
from pilot_preflight import freeze_plan, final_scoring

_SPLITS = frozenset(("train", "calibration", "holdout"))
_ID = re.compile(r"[A-Za-z0-9_-]+", re.ASCII)


def _identity(value):
    if type(value) is not str or not _ID.fullmatch(value):
        raise ValueError("invalid opaque identifier")
    return value


def _digest(rows):
    return sha256(json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def _rows(records, width):
    for row in records:
        if type(row) not in (tuple, list) or len(row) != width:
            raise ValueError("malformed record")
        yield row


@dataclass(frozen=True)
class FrozenSplit:
    """Trusted scorer-side metadata; never send to the evaluated model."""
    version: str
    split_sha256: str
    case_sha256: str
    key_sha256: str


def _validate(families, cases, keys):
    # family_id, root_id, split: different declared families can be siblings.
    lineage, root_splits = {}, {}
    for family, root, split in _rows(families, 3):
        family, root = _identity(family), _identity(root)
        if type(split) is not str or split not in _SPLITS or family in lineage:
            raise ValueError("invalid split or repeated family")
        if root_splits.setdefault(root, split) != split:
            raise ValueError("a lineage root crosses splits")
        lineage[family] = (root, split)
    if set(root_splits.values()) != _SPLITS:
        raise ValueError("all three splits must be represented")

    catalog, used, prompt_splits = {}, set(), {}
    for case, family, prompt in _rows(cases, 3):
        case, family = _identity(case), _identity(family)
        if case in catalog or family not in lineage or type(prompt) is not str or not prompt.strip():
            raise ValueError("invalid/repeated case or unknown family")
        normalized = " ".join(unicodedata.normalize("NFC", prompt).split())
        split = lineage[family][1]
        if prompt_splits.setdefault(normalized, split) != split:
            raise ValueError("repeated prompt crosses splits")
        catalog[case] = (family, prompt)
        used.add(family)
    if used != lineage.keys():
        raise ValueError("registered family has no case")

    truth = {}
    for case, label in _rows(keys, 2):
        case = _identity(case)
        if case not in catalog or case in truth or type(label) is not str or label not in CLASSES:
            raise ValueError("unknown/repeated key identity or invalid class")
        truth[case] = label
    if truth.keys() != catalog.keys():
        raise ValueError("missing private key")
    family_rows = tuple(sorted((f, *v) for f, v in lineage.items()))
    case_rows = tuple(sorted((c, *v) for c, v in catalog.items()))
    key_rows = tuple(sorted(truth.items()))
    return family_rows, case_rows, key_rows


def _holdout(rows):
    families, cases, keys = rows
    eligible = {f: root for f, root, split in families if split == "holdout"}
    key = dict(keys)
    plan = tuple((case, eligible[family], key[case])
                 for case, family, _ in cases if family in eligible)
    return freeze_plan(plan, n_families=len(set(eligible.values()))), plan


def _prepare(version, families, cases, keys):
    version = _identity(version)
    rows = _validate(families, cases, keys)
    return FrozenSplit(version, *map(_digest, rows)), rows


def freeze_split(version, families, cases, keys):
    """Call on trusted preregistered inputs, before collection."""
    manifest, rows = _prepare(version, families, cases, keys)
    _holdout(rows)  # Reject unbalanced plans at freeze, not after data collection.
    return manifest


def _verify(manifest, families, cases, keys):
    if type(manifest) is not FrozenSplit:
        raise ValueError("invalid frozen manifest")
    computed, rows = _prepare(manifest.version, families, cases, keys)
    if computed != manifest:
        raise ValueError("inputs differ from frozen split")
    return rows


def model_inputs(manifest, families, cases, keys, *, split):
    """A trusted caller hands off only this projection, not its inputs."""
    if type(split) is not str or split not in _SPLITS:
        raise ValueError("invalid requested split")
    families, cases, _ = _verify(manifest, families, cases, keys)
    selected = {family for family, _, part in families if part == split}
    return tuple({"case_id": case, "prompt": prompt}
                 for case, family, prompt in cases if family in selected)


def score_holdout(manifest, families, cases, keys, verdicts, *, finalized):
    rows = _verify(manifest, families, cases, keys)
    fixed, plan = _holdout(rows)
    return final_scoring(fixed, plan, verdicts, finalized=finalized)
