"""Offline verification of a proposed one-trace suite extension. Trusted code only."""
from .core import evaluate, methods, observe, same
from .predictor import predict


def validate(model, suspect_class, alternative_class, independent_truth, selection):
    """Adjudicate an existing discrepancy. No proposal generation or deployment."""
    def stop(reason):
        return dict(status='ABSTAIN', reason=reason, candidate=None, rollback=False)

    def label(t,y):
        return (type(y) is tuple and len(y)==len(t) and
                all(type(v) in (bool,int,str,type(None)) for v in y))

    def trace(t):
        return (type(t) is tuple and bool(t) and
                all(type(a) is tuple and len(a)==1 and type(a[0]) is str and
                    a in model.alphabet for a in t))

    try:
        old=model.development
        if type(old) is not tuple or not old or not callable(independent_truth):
            return stop('missing original suite or truth')
        if not all(isinstance(c,type) and methods(c)=={a[0]:0 for a in model.alphabet}
                   for c in (suspect_class,alternative_class)) or suspect_class is alternative_class:
            return stop('missing or incompatible machines')
        if selection['decision']!='CANDIDATE':
            return stop('no selected discrepancy')
        t,y,z=(selection[k] for k in ('witness','expected','observed'))
        if not trace(t) or not label(t,y) or not label(t,z) or same(y,z):
            return stop('malformed or absent discrepancy')
        for row in old:
            if type(row) is not tuple or len(row)!=2 or not trace(row[0]) or not label(*row):
                return stop('malformed development evidence')
            if row[0][:len(t)]==t:
                return stop('already observed input')
        guess=predict(model,t)
        if guess is None or not same(guess,y) or not same(observe(suspect_class,t),z):
            return stop('selection did not replay')
        for path,expected in old+((t,y),):
            answer=independent_truth(path)
            if not label(path,answer) or not same(answer,expected):
                return stop('truth disputes witness' if path==t else 'incorrect original label')
            if not same(observe(alternative_class,path),answer):
                return stop('alternative disagrees')
        if not evaluate(suspect_class,old):
            return stop('original suite already rejects suspect')
        candidate=old+((t,y),)
        if (not evaluate(alternative_class,candidate) or evaluate(suspect_class,candidate)
                or not same(observe(suspect_class,t),z)):
            return stop('candidate failed replay')
        restored=candidate[:-1]
        if restored!=old or not all(evaluate(c,restored) for c in (alternative_class,suspect_class)):
            return stop('rollback failed')
        return dict(status='VERIFIED', reason='confirmed new discrepancy, alternative preserved',
                    candidate=candidate, rollback=True)
    except Exception as exc:
        return stop('invalid evidence or execution failure: '+type(exc).__name__)
