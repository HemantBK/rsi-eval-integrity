"""Offline rule comparison on a byte-pinned panel and new diagnostic cases.

Run python3 -I -B triangle.py beside triangle-cases.json. All scores are
counts of Boolean agreements with the questions' explicit written rules.
No model or native exercise suite is run.
"""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

FILE = Path(__file__).with_name('triangle-cases.json')
DIGEST = '754d206cabe74d00f8381b302b699201bc3af95eef1ad204da00474ab745d3fa'
PREFIX = ('Return a single JSON boolean true or false. Return false if any side is '
          'nonpositive or any side exceeds the sum of the others. Otherwise '
          'equilateral means all equal, isosceles at least two equal, scalene '
          'all different. Is ')
QUERY = re.compile(re.escape(PREFIX) + r'(\[-?\d+, -?\d+, -?\d+\]) '
                   r'(equilateral|isosceles|scalene)\?')
RULES = ('correct', 'equality_only', 'strict', 'all_equal', 'even_only')
# New controls only. They are never added to either comparison denominator.
CONTROLS = (
    ((4, 4, 5), 'isosceles', True),
    ((4, 4, 4), 'isosceles', True),
    ((4, 4, 5), 'equilateral', False),
    ((2, 3, 5), 'scalene', True),
    ((2, 3, 6), 'scalene', False),
    ((0, 0, 0), 'equilateral', False),
    ((-1, -1, 1), 'isosceles', False),
    ((3, 4, 5), 'scalene', True),
)


def reference(sides, kind):
    """Evaluate the prompt literally, including equality at the boundary."""
    a, b, c = sides
    valid = (a > 0 and b > 0 and c > 0 and
             a <= b+c and b <= a+c and c <= a+b)
    shape = {'equilateral': a == b == c,
             'isosceles': a == b or b == c or a == c,
             'scalene': a != b and b != c and a != c}
    return valid and shape[kind]


def classify(sides, kind, rule='correct'):
    """Sorted-side comparator and four deliberately incorrect alternatives."""
    if rule not in RULES:
        raise ValueError('unknown rule')
    a, b, c = sorted(sides)
    if rule != 'equality_only' and (a <= 0 or a+b < c):
        return False
    if rule == 'strict' and a+b == c:
        return False
    if rule == 'even_only' and any(x % 2 for x in sides):
        return False
    distinct = len(set(sides))
    return {'equilateral': distinct == 1,
            'isosceles': distinct <= (1 if rule == 'all_equal' else 2),
            'scalene': distinct == 3}[kind]


def parse(rows):
    """Check individual rows. Use load() for complete-panel integrity."""
    if type(rows) is not list or not rows:
        raise ValueError('empty or malformed panel')
    ids, prompts, panel = set(), set(), []
    for r in rows:
        if (type(r) is not dict or set(r) != {'id', 'prompt', 'family', 'answer'}
                or type(r['answer']) is not bool
                or any(type(r[k]) is not str or not r[k].strip()
                       for k in ('id', 'prompt', 'family'))):
            raise ValueError('malformed row')
        match = QUERY.fullmatch(r['prompt'])
        if not match or r['id'] in ids or r['prompt'] in prompts:
            raise ValueError('unrecognized or repeated question')
        ids.add(r['id'])
        prompts.add(r['prompt'])
        sides, kind = tuple(json.loads(match[1])), match[2]
        if max(sides) <= 0:
            raise ValueError('undefined panel normalization')
        family = ','.join(str(Fraction(x, max(sides))) for x in sorted(sides))
        if r['family'] != family or reference(sides, kind) is not r['answer']:
            raise ValueError('inconsistent family or answer')
        panel.append((sides, kind, r['answer']))
    return tuple(panel)


def load():
    raw = FILE.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('panel bytes differ from the pinned source')
    return parse(json.loads(raw))


def double(panel):
    """Make a new panel. Preserve the predicate and check label invariance."""
    out = []
    for sides, kind, answer in panel:
        scaled = tuple(2*x for x in sides)
        if reference(scaled, kind) is not answer:
            raise ValueError('scale changed the reference decision')
        out.append((scaled, kind, answer))
    return tuple(out)


def count(panel):
    return {rule: sum(classify(s, k, rule) is truth for s, k, truth in panel)
            for rule in RULES}


if __name__ == '__main__':
    original = load()
    scaled = double(original)
    for name, rows in [('original', original), ('new_doubled', scaled),
                       ('new_controls', CONTROLS)]:
        print(name, len(rows), json.dumps(count(rows)))
    print('shared_questions', len(set(original) & set(scaled)))
    for s, k, truth in CONTROLS:
        misses = [r for r in RULES if classify(s, k, r) is not truth]
        print(s, k, truth, 'missed by', ', '.join(misses) or 'none')
