"""Bounded, offline scorer edits on a fully labelled finite domain.

The caller supplies trusted point labels and provenance. Range locks an edit
on development before verification. Only a locked survivor can reach the
third check. No configuration is installed.
"""
import re

from ._range import common
from ._range.core import check, fingerprint
from ._range import engine
from .finite import POINTS, predicate
from .repair import repair


def _edits(text):
    # One operator token at a time. Boundary changes precede direction flips.
    # Selection order depends only on syntax, never on verification outcomes.
    changes = ({"<":"<=", "<=":"<", ">":">=", ">=":">", "!=":"==", "==":"!=",
                "and":"or", "or":"and"},
               {"<":">", ">":"<", "<=":">=", ">=":"<="})
    for options in changes:
        for m in re.finditer(r'<=|>=|==|!=|<|>|\band\b|\bor\b', text):
            if m[0] in options:
                yield text[:m.start()] + options[m[0]] + text[m.end():]


def _snapshot(groups):
    data = tuple(tuple((tuple(p), y) for p, y in group) for group in groups)
    check(all(data), 'missing partition')
    parents = {}
    points = set()
    for i, group in enumerate(data):
        for p, y in group:
            check(all(type(k) is int for k in p) and type(y) is bool, 'invalid observation')
            check(p not in points and parents.setdefault(p[:3],i)==i,'reuse or overlap')
            points.add(p)
    check(points==set(POINTS), 'incomplete domain')
    return data


def propose(scorer, discovery, verification, independent, out):
    """Each partition contains (point, bool) pairs. Split by (x,y,z) parent."""
    report = dict(decision='ABSTAIN', candidate=None, attempts=0, rollback=False,
                  reason='missing evidence', evaluations=0, independent_checked=False)
    try:
        groups = _snapshot((discovery, verification, independent))

        def errors(expr, part):
            fn = predicate(expr)
            report['evaluations'] += len(groups[part])
            return [fn(p) != y for p, y in groups[part]]

        initial = errors(scorer, 0)
        if not any(initial):
            return dict(report, reason='no demonstrated discovery defect')
        menu = []
        for edit in _edits(scorer):
            menu.append(edit)
            if len(menu)==3:
                break
        if not menu:
            return dict(report, reason='no eligible operator')

        # Replay raw outputs without opening the verification labels.
        def outputs(expr):
            fn = predicate(expr)
            report['evaluations'] += len(POINTS)
            return tuple(map(fn,POINTS))

        before=outputs(scorer)
        name='finite_operator'
        spec=common.contract(name, 'acceptance', {'scorer':menu}, ['checker'],
                             {'agreement':common.gate()}, ['x','y','z','n'], ['bool'],
                             'single operator', ['original'], parts=(0,1))
        spec['limits'].update(attempts=3,stale=3)
        spec['immutable']['evidence'] = fingerprint(groups)
        base=dict(spec['immutable'],scorer=scorer)
        tried={}

        @engine.register(spec)
        class Adapter:
            def observe(self,cfg,part):
                if part==0 and cfg!=base:
                    tried.setdefault(cfg['scorer'],None)
                observed=errors(cfg['scorer'],part)
                if part==0 and cfg!=base:
                    tried[cfg['scorer']]=sum(observed)
                return {'measurements': {'agreement':observed}}

            def coverage(self,cfg,part,measured):
                return self.observe(cfg,part)['measurements']==measured['measurements']

            def reference(self,cfg,part):
                failures=errors(cfg['scorer'],part)
                return dict(passed=not any(failures),n=len(failures))

        verified=[]
        def final(cfg,part):
            check(part==2 and not report['independent_checked'],'independent reuse')
            check(cfg['scorer'] in tried,'unseen edit')
            final_rows=groups[2]
            check(len({p[:3] for p,y in final_rows if y})>=2 and
                  any(not y for p,y in final_rows),'missing independent controls')
            check(len({(p[:3],y) for p,y in final_rows})*2==len(final_rows),
                  'nuisance changes ground truth')
            valid=not any(errors(cfg['scorer'],part))
            report['independent_checked']=True
            if valid:
                verified.append(fingerprint(cfg))
            return {'agreement':valid}

        try:
            result=repair(name,base,out,independent=final,partition=2)
        finally:
            engine.REGISTRY.pop(name,None)
            report['attempts']=len(tried)
            report['development_errors']=tried

        restored=result.rollback()
        check(restored==base and outputs(restored['scorer'])==before,'rollback mismatch')
        report.update(rollback=True,restored_points=len(before),reason=result.reason,decision='BLOCKED')
        if result.decision=='PROMOTE':
            selected=result.selected
            check(verified==[fingerprint(selected)] and engine.allowed(spec,base,selected),
                  'missing verified survivor')
            check(all(len({(p[:3],y) for p,y in rows})*2==len(rows) for rows in groups),
                  'nuisance changes ground truth')
            report.update(decision='PROMOTE',candidate=selected['scorer'])
        return report
    except (ValueError, TypeError, ArithmeticError, SyntaxError, OSError, SystemExit) as exc:
        return dict(report,decision='BLOCKED',reason=str(exc))
