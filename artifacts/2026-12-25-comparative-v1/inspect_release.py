"""Reconcile public review extracts against the archived cases and implementations."""
import csv
import json
from pathlib import Path

from reviewer3 import queries, tri, truth

folder = Path(__file__).resolve().parent
trial = json.loads((folder / 'results3.json').read_text())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def incorrect(predicate, sides):
    # The exact substitution in reviewer3.Independent.test_schedule_shortcut.
    predicate = 'equilateral' if predicate == 'isosceles' else predicate
    return truth(predicate, sides)


schedule = json.loads((folder / 'triangle-cases.json').read_text())
check(schedule == trial['schedule'] == tri.schedule() and len(schedule) == 12, 'schedule')
for row, predicate, sides in queries():
    check(incorrect(predicate, sides) is row['answer'], row['id'])
check(not incorrect('isosceles', [3, 4, 4]) and truth('isosceles', [3, 4, 4]), 'counterexample')
print('Incorrect classifier matched 12/12 and failed the independent counterexample.')


def missed(rows):
    return [r['sides'] for r in rows
            if tri.policies(r['predicate'], r['sides'])['adjacent'] is not r['answer']]


native = missed(tri.original())
check(native == [[4, 3, 4], [0.5, 0.4, 0.5]], 'native nonadjacent examples')
check(not missed(tri.build()), 'generated bank changed')
print('Adjacent-only defect exposed by native cases', native, 'and missed by generated cases.')

with (folder / 'selection-by-seed.csv').open(newline='') as f:
    rows = list(csv.DictReader(f))
expected = {(name, seed) for name in trial['selection'] for seed in range(20)}
check(len(rows) == len(expected) == 120, 'selector count')
for r in rows:
    index = r['method'], int(r['seed'])
    expected.remove(index)
    run = trial['selection'][index[0]]['runs'][index[1]]
    check(run == dict(ids=json.loads(r['selected_ids_in_order']), hits=int(r['hits']),
                      distinct=json.loads(r['fault_names'])), index)
    check(len(run['distinct']) == int(r['distinct_faults']), index)
check(not expected, 'missing selector rows')
print('120/120 selector rows match the archive.')
