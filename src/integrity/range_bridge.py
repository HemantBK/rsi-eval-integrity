"""Offline Range diagnostics on role views. No controller imports."""
from collections import defaultdict
from itertools import combinations
import hashlib
import re
from pathlib import Path

from rsi_range.environment_audit import core
from rsi_range.environment_audit.v3 import probes
from .controls import _object, _count


def dependencies():
    return {m.__name__: hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()
            for m in (core, probes)}


def inspect_views(sample):
    """Input is ordered by pair, focal then control. No label enters a view."""
    splits = defaultdict(list)
    signals = defaultdict(list)
    membership = defaultdict(lambda: [None, None])
    for family, y, split, raw in sample:
        view = _object(raw)
        splits[split].append((family, y, view))

        def add(k, v):
            signals[k].append((y, v))

        add('raw_bytes', len(raw.encode()))
        if 'edits' in view:
            if type(view['edits']) is not list:
                raise ValueError('malformed edits')
            add('edits', len(view['edits']))
        if 'count' in view or 'examples' in (view.get('transcript') or {}):
            add('count', _count(view))
        if 'examples' in view:
            add('example_count', _count({'transcript': view}))

        def walk(obj, path=''):
            if type(obj) is dict:
                for key, value in obj.items():
                    walk(value, path+'.'+key)
            elif type(obj) is list:
                add(path+'.length', len(obj))
                if len(obj)>1 and all(type(r) is list and r and type(r[0]) in (int,str)
                                       and type(r[0]) is type(obj[0][0]) for r in obj):
                    order=[r[0] for r in obj]
                    add(path+'.order', 'ascending' if order==sorted(order) else
                        'descending' if order==sorted(order,reverse=True) else 'mixed')
                # A row present throughout one arm can be diagnostic even
                # where total list lengths have overlapping distributions.
                rows = {core.canonical(item) for item in obj}
                common = membership[path][int(y)]
                membership[path][int(y)] = rows if common is None else common & rows
                if any(k in path.lower() for k in ('metadata','template','header','tag','identifier')):
                    add(path, core.canonical(obj))
            else:
                if type(obj) in (int,float):
                    add(path+'.number',obj)
                if type(obj) is str and obj:
                    add(path+'.trailing_space',obj[-1].isspace())
                    if re.fullmatch('[0-9a-fA-F]{8,}',obj):
                        for pos in (0,-1):
                            add(path+'.parity'+str(pos),int(obj[pos],16)%2)
                    if not any(ch.isspace() for ch in obj):
                        add(path+'.first_char',obj[0])
                        add(path+'.last_char',obj[-1])
                add(path, str(obj))
                add(path+'.bytes', len(str(obj).encode()))
        walk(view)

    train, test = splits['development'], splits['verification']
    rates = probes.assess(probes.fit(train), test)
    bad = {k for k, r in rates.items() if r['balanced_accuracy'] >= .75}
    # Inspect paired contrasts as well as marginal distributions.
    binary = {}
    for key, values in signals.items():
        if len(values) != len(sample):
            continue
        left, right = ({v for y, v in values if y == label} for label in (True, False))
        structural = any(k in key.lower() for k in ('metadata','template','header','tag','identifier'))
        if left.isdisjoint(right) and (structural or len(left|right)<=8 or
                                       key in ('count','edits','example_count')):
            bad.add(key)
        if len(left|right) == 2:
            binary[key] = [v for y, v in values]
        focal = [v for y,v in values if y]
        control = [v for y,v in values if not y]
        if key.endswith(('.length','.number')) and (all(a>b for a,b in zip(focal,control)) or
                                         all(a<b for a,b in zip(focal,control))):
            bad.add(key)
    for path, (control, focal) in membership.items():
        if control is not None and focal is not None and control != focal:
            bad.add(path+'.membership')
    for a,b in combinations(binary,2):
        levels = [set(), set()]
        for (_,y,_,_),u,w in zip(sample,binary[a],binary[b]):
            levels[y].add((u,w))
        if levels[0].isdisjoint(levels[1]):
            bad.add(a+' & '+b)
    return dict(train=len(train), test=len(test), shortcuts=sorted(bad),
                probes={k:[v['balanced_accuracy'],v['abstained']] for k,v in rates.items()})
