"""Reproducible sampling and arm assignment from a fixed learner population.

This module does not generate learners, measure outcomes or modify inputs. Example:

    first = plan(rows, seed=120, unit='class_id', n_units=12)
    used = [x['student_id'] for x in first]
    second = plan(rows, seed=121, unit='class_id', exclude=used)

The second study excludes previous classrooms. Use teacher_id in both studies to keep all classrooms of each teacher together.
"""
from collections import defaultdict
from collections.abc import Mapping
from hashlib import sha256
import json


def _label(value, field):
    if (not isinstance(value, str) or not value.strip() or value != value.strip()
            or not value.isprintable()):
        raise ValueError(f"{field} must be nonempty text without surrounding whitespace.")
    return value


def _rank(seed, stage, key):
    # Use a fixed JSON representation to separate fields.
    data = json.dumps([seed, stage, key], ensure_ascii=True, separators=(',', ':'))
    return sha256(data.encode('ascii')).digest(), key


def _quotas(groups, count, total, seed):
    """Integer sample sizes by largest remainder."""
    quotas, remainder = {}, {}
    for band, ids in groups.items():
        quotas[band], remainder[band] = divmod(count * len(ids), total)
    order = sorted(groups, key=lambda b: (-remainder[b], _rank(seed, 'quota', b)))
    for band in order[:count - sum(quotas.values())]:
        quotas[band] += 1
    return quotas


def plan(rows, *, seed, unit='student_id', n_units=None, arms=('A', 'B'),
         stratify=None, exclude=()):
    """Return learner-ID-sorted assignment records.

    Supply unique learner records and complete clusters when applicable.
    Exclusion removes the entire sampling unit of each excluded learner.
    n_units counts eligible units; None selects all. Each unit enters one arm.
    Stratification by band uses largest remainder at learner level only.
    Arm counts differ by at most one unit; unequal cluster sizes may differ
    in learner counts. SHA-256 ranking is independent of input order and
    global random state. Preserve the study definition and population version.
    """
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a nonnegative integer.")
    if unit not in ('student_id', 'class_id', 'teacher_id'):
        raise ValueError("Unit must be student_id, class_id or teacher_id.")
    if stratify is not None and (stratify != 'band' or unit != 'student_id'):
        raise ValueError("Stratification by band is supported only at learner level.")
    if not isinstance(arms, (tuple, list)) or not arms:
        raise ValueError("Provide at least one arm in an ordered list or tuple.")
    labels = tuple(_label(a, 'arm') for a in arms)
    if len(set(labels)) != len(labels):
        raise ValueError("Arm names must be unique.")
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("A nonempty learner list or tuple is required.")

    students, members, bands = {}, defaultdict(list), {}
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("Each record must map field names to values.")
        student = _label(row.get('student_id'), 'student_id')
        if student in students:
            raise ValueError(f"Duplicate learner ID: {student}")
        key = _label(row.get(unit), unit)
        students[student] = key
        members[key].append(student)
        bands[key] = _label(row.get('band'), 'band') if stratify else ''

    if isinstance(exclude, (str, bytes, Mapping)) or not hasattr(exclude, '__iter__'):
        raise ValueError("exclude must be a collection of learner IDs.")
    blocked = set()
    for student in exclude:
        student = _label(student, 'exclude')
        if student not in students:
            raise ValueError(f"Excluded learner absent from input: {student}")
        blocked.add(students[student])
    total = len(members) - len(blocked)
    count = total if n_units is None else n_units
    if type(count) is not int or count < len(labels) or count > total:
        raise ValueError("Each arm needs at least one eligible unit; sample cannot exceed population.")

    groups = defaultdict(list)
    for key in members:
        if key not in blocked:
            groups[bands[key]].append(key)
    quotas = _quotas(groups, count, total, seed)
    arm_order = sorted(labels, key=lambda x: _rank(seed, 'arm', x))
    output = []
    cursor = 0
    for band in sorted(groups, key=lambda b: _rank(seed, 'band', b)):
        ranked = sorted(groups[band], key=lambda k: _rank(seed, 'sample', k))
        selected = sorted(ranked[:quotas[band]], key=lambda k: _rank(seed, 'assign', k))
        # Continue the same cycle; imbalance is at most one within each stratum and overall.
        for key in selected:
            label = arm_order[cursor % len(arm_order)]
            cursor += 1
            for student in members[key]:
                output.append({'student_id': student, 'unit_id': key, 'arm': label})
    return sorted(output, key=lambda r: r['student_id'])
