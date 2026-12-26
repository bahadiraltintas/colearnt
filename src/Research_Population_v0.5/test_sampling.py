"""Unit tests for sampling and assignment using artificial records."""
from collections import Counter, defaultdict
import random
from types import MappingProxyType
import unittest

if __package__:
    from .sampling import plan
else:
    from sampling import plan


def records(n=120):
    return [{'student_id': f'S{i:04}', 'class_id': f'C{i//5:03}',
             'teacher_id': f'T{i//10:03}', 'band': f'A{1+i%5}'} for i in range(n)]


class SamplingTests(unittest.TestCase):
    def test_order_and_immutability(self):
        original = records()
        rows = tuple(map(MappingProxyType, original))
        state = random.getstate()
        left = plan(rows, seed=19, n_units=59, stratify='band')
        right = plan(rows[::-1], seed=19, n_units=59, stratify='band')
        self.assertEqual(left, right)
        self.assertEqual(original, records())
        self.assertEqual(random.getstate(), state)
        ids = [r['student_id'] for r in left]
        self.assertEqual(ids, sorted(set(ids)))
        self.assertEqual(len(ids), 59)
        left[0]['arm'] = 'Changed'
        self.assertEqual(plan(rows, seed=19, n_units=59, stratify='band'), right)

    def test_assignment_stability(self):
        rows = [{'student_id': str(i)} for i in range(10)]
        out = plan(rows, seed=110, n_units=6)
        self.assertEqual([(x['student_id'], x['arm']) for x in out],
                         [('0', 'A'), ('2', 'B'), ('3', 'A'), ('4', 'A'),
                          ('7', 'B'), ('9', 'B')])
        self.assertTrue(all(x['student_id'] == x['unit_id'] for x in out))

    def test_cluster_integrity(self):
        rows = records()
        for unit, size in [('class_id', 5), ('teacher_id', 10)]:
            out = plan(rows, unit=unit, seed=9, n_units=7, arms=['A', 'B', 'C'])
            self.assertEqual(len(out), 7 * size)
            grouped = defaultdict(set)
            for entry in out:
                grouped[entry['unit_id']].add(entry['arm'])
            self.assertEqual(len(grouped), 7)
            self.assertTrue(all(len(v) == 1 for v in grouped.values()))
            counts = Counter(entry['arm'] for entry in out)
            self.assertEqual(sorted(counts.values()), [2*size, 2*size, 3*size])

    def test_exclusion_complete_unit(self):
        for unit, count in [('student_id', 119), ('class_id', 115), ('teacher_id', 110)]:
            rows = records()
            out = plan(rows, seed=2, unit=unit, exclude=['S0000'])
            self.assertEqual(len(out), count)
            self.assertNotIn(rows[0][unit], {x['unit_id'] for x in out})
        first = plan(rows, seed=3, unit='teacher_id', n_units=5)
        second = plan(rows, seed=4, unit='teacher_id', exclude=(x['student_id'] for x in first))
        self.assertTrue({x['unit_id'] for x in first}.isdisjoint(x['unit_id'] for x in second))
        self.assertEqual(len(first)+len(second), len(rows))

    def test_proportional_strata(self):
        rows = records(113)
        for i, x in enumerate(rows):
            x['band'] = 'A1' if i<3 else ('A2' if i<31 else ('A3' if i<73 else 'A4'))
        band = {r['student_id']:r['band'] for r in rows}
        frequency = Counter(band.values())
        for k in (1, 2, 3, 4, 7):
            labels = [str(i) for i in range(k)]
            for n in (k, 19, 44, 88, 113):
                out = plan(rows, arms=labels, n_units=n, stratify='band', seed=13)
                self.assertEqual(len(out), n)
                for group in [None, *frequency]:
                    counts = Counter({arm:0 for arm in labels})
                    counts.update(x['arm'] for x in out if group is None or band[x['student_id']]==group)
                    self.assertLessEqual(max(counts.values()) - min(counts.values()), 1)
                    if group is not None:
                        self.assertLess(abs(sum(counts.values())-n*frequency[group]/len(rows)), 1.)

    def test_subset_and_different_seed(self):
        rows = records()[:29]
        first = plan(rows, seed=8, n_units=17)
        second = plan(rows, seed=8, n_units=17, arms=('X', 'Y', 'Z'))
        third = plan(rows, seed=9, n_units=17)
        ids = lambda x: {r['student_id'] for r in x}
        self.assertEqual(ids(first), ids(second))
        self.assertTrue(ids(first) <= ids(rows))
        self.assertNotEqual(ids(first), ids(third))
        self.assertEqual(len(plan(rows, seed=13, arms=('Observation',))), 29)

    def test_error_checks(self):
        rows = records(10)
        for kw in [dict(unit='school'), dict(arms=()), dict(arms='AB'), dict(arms=['A',None]),
                   dict(arms=('A','A')), dict(arms=['A',' ']), dict(arms=['A','A ']),
                   dict(unit='teacher_id', stratify='band'), dict(stratify='label'),
                   dict(n_units=0), dict(n_units=11), dict(n_units=True), dict(n_units=1),
                   dict(n_units=2.5), dict(n_units=2, unit='teacher_id'),
                   dict(exclude=['S999']), dict(exclude='S001'), dict(exclude=[],
                   unit='teacher_id'), dict(exclude=None), dict(exclude=[None]),
                   dict(exclude=['S0000'], unit='class_id'), dict(seed=-1), dict(seed=True)]:
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                plan(rows, **{'seed': 0, **kw})
        for bad in [[], None, [None], [rows[0], rows[0]], [{'student_id': None}],
                    [{'student_id': ''}], [{}], [dict(rows[0], student_id=' S00')]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                plan(bad, seed=0)
        with self.assertRaises(ValueError):
            plan([dict(rows[0], class_id=None),rows[7]], seed=0, unit='class_id')
        with self.assertRaises(ValueError):
            plan([dict(rows[0], band=''),rows[7]], seed=0, stratify='band')


if __name__ == '__main__':
    unittest.main()
