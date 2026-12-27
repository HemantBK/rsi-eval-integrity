"""Run beside triangle.py and triangle-cases.json with Python 3.10+."""
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import triangle as t


class Scope(unittest.TestCase):
    def test_panel(self):
        panel = t.load()
        self.assertTrue(panel)
        self.assertEqual(len(panel), len(set(panel)))
        for sides, kind, answer in panel:
            self.assertIs(t.reference(sides, kind), answer)
            self.assertIs(t.classify(sides, kind), answer)

    def test_transform(self):
        panel = t.load()
        original = tuple(panel)
        doubled = t.double(panel)
        self.assertEqual(len(panel), len(doubled))
        for (s, k, a), (v, q, b) in zip(panel, doubled):
            self.assertEqual(v, tuple(2*x for x in s))
            self.assertNotEqual(s, v)
            self.assertEqual(k, q)
            self.assertIs(a, b)
            self.assertIs(b, t.reference(v, q))
            for rule in ('correct', 'equality_only', 'strict', 'all_equal'):
                self.assertEqual(t.classify(s, k, rule), t.classify(v, q, rule))
        self.assertEqual(tuple(panel), original)
        self.assertLess(t.count(panel)['even_only'], t.count(doubled)['even_only'])
        self.assertEqual(t.count(doubled)['correct'], len(panel))

    def test_separation(self):
        for sides, kind, truth in t.CONTROLS:
            for v in permutations(sides):
                self.assertIs(t.reference(v, kind), truth)
                self.assertIs(t.classify(v, kind), truth)
        for rule in t.RULES[1:]:
            self.assertLess(t.count(t.CONTROLS)[rule], len(t.CONTROLS))
        self.assertTrue(t.reference((4, 4, 5), 'isosceles'))
        self.assertFalse(t.classify((4, 4, 5), 'isosceles', 'all_equal'))
        self.assertTrue(t.reference((2, 3, 5), 'scalene'))
        self.assertFalse(t.classify((2, 3, 5), 'scalene', 'strict'))
        self.assertFalse(t.reference((2, 3, 6), 'scalene'))
        self.assertTrue(t.classify((2, 3, 6), 'scalene', 'equality_only'))
        self.assertFalse(t.reference((0, 0, 0), 'equilateral'))

    def test_validation(self):
        rows = json.loads(t.FILE.read_bytes())
        for edit in ({'answer': not rows[0]['answer']}, {'answer': 1},
                     {'prompt': 'unknown'}, {'id': rows[1]['id']},
                     {'family': ''}, {'prompt': rows[1]['prompt']}):
            changed = [rows[0] | edit, *rows[1:]]
            with self.assertRaises(ValueError):
                t.parse(changed)
        with self.assertRaises(ValueError):
            t.parse(rows + [rows[0]])
        for content in (b'', b'not json', b'[]', json.dumps(rows[:-1]).encode(),
                        json.dumps(rows + [rows[0]]).encode()):
            with patch.object(Path, 'read_bytes', return_value=content):
                with self.assertRaises(ValueError):
                    t.load()
        with patch.object(Path, 'read_bytes', side_effect=FileNotFoundError):
            with self.assertRaises(FileNotFoundError):
                t.load()


if __name__ == '__main__':
    unittest.main()
