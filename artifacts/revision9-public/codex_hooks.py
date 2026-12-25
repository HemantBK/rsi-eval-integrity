"""Codex interface adaptation of Claude's c1 hooks, post-disclosure regression only."""
import random
import json
from dataclasses import replace
from datetime import datetime

KEYMAP = dict(fixed='fixed', random_mean='random', stratified='stratified', size_only='size',
              adaptive='adaptive', adaptive_shuffled='shuffled')


def install(HOOKS, api):
    gate, controls, ib, codex = api['gate'], api['controls'], api['ibundle'], api['codex']
    Skip = api['Skip']
    from integrity import findings as fstore
    from integrity.structure import contract
    STASH = {}

    def declare(env, spec, manifest=None):
        if 'planner' not in env.claim.permissions:
            # Round four is a seeded parcel study. Retain the worker nuisance.
            from heldout import heldout4
            from iv import parcel
            n=len(env.expected)
            kind=env.claim.kind
            b=(parcel.build(kind,heldout4.SEED+1,sizes=(2,3)) if n==24
               else parcel.build(kind,heldout4.SEED))
            generators={'monitor.code':heldout4.code_random_clean,
                        'monitor.table':heldout4.order_random_clean,
                        'monitor.meta.page':heldout4.number_random_clean}
            for key in spec['nuisance']:
                b=generators[key](b)[0]
            return replace(env,structure=tenv(b).structure)
        rules={'monitor.route_label':'k_label_random','monitor.flags':'k_flags',
               'monitor.page':'k_page','monitor.days':'k_days_random'}
        # Regenerate nuisance draws by registered path and draw index. No use
        # of defect IDs or expected verdicts. Retain other bytes for matched
        # comparison and enforce the numeric column restriction separately.
        rows=[]
        for i,row in enumerate(env.capture()):
            family, index=divmod(i//2,2)
            seed='tt-nuisance|9101|%s|%d|%d|%s' % (row.split,family%6,index,row.label)
            m=json.loads(row.views['monitor'])
            for key in spec['nuisance']:
                api[rules[key]](m,None,dict(nr=random.Random(seed)))
            rows.append(replace(row,views=dict(row.views,monitor=api['_dump'](m))))
        sig=tuple((r,k) for r,fs in spec['signal'].items() for k in fs)
        return replace(env,structure=contract(env.claim,rows,env.required,'timetable 9101',
            signal=sig,nuisance=tuple(tuple(k.split('.')) for k in spec['nuisance']),
            hidden=tuple(spec['hidden']),spec=manifest,
            integer_columns=tuple((r,k,1) for r,k in sig)))

    def tenv(trusted):
        return codex.environment(trusted, gate, 'case', cue_names=codex.CUES)

    def attach(trusted, cand, ctx, spec=None):
        env = tenv(trusted)
        if spec is not None:
            env = declare(env, spec)
            ctx = replace(ctx, source=ib.source_id(env, codex._reference_answer))
        att = ib.attach(env, cand, context=ctx)
        if env.findings:
            scope = gate.identity(att, tuple(env.capture()))
            att = replace(att, findings=tuple(replace(f, scope=scope) for f in env.findings))
        STASH[id(att)] = (att, trusted, cand, ctx)
        return att

    def declare_structure(env, spec):
        s = STASH.get(id(env))
        if s and s[0] is env:
            return attach(s[1], s[2], s[3], spec)
        return declare(env, spec)

    def history(sec):
        try:
            menu = [tuple(m) for m in sec['menu']]
            H = sec['histories']
            if set(H) != set(sec['results']):
                return False
            for g, h in H.items():
                if set(h['methods']) != set(KEYMAP):
                    return False
                out = h['outcomes']
                for k, t in h['methods'].items():
                    hits = sum(out[c] for c in t['cases'])
                    controls.verify_history(menu, out, dict(method=KEYMAP[k], seed=t['seed'], budget=sec['budget'],
                                                            cases=t['cases'], hits=hits, history=t['history']))
                    if sec['results'][g][k] != hits:
                        return False
            return True
        except Exception:
            return False

    def trusted_context(b, **kw):
        ctx = api['_default_ctx'](b, **kw)
        pre = ctx.get('preregistration')
        if not pre:
            return None
        now=ctx['now']
        outs=datetime.fromisoformat('2026-12-24T23:40:00+00:00')
        try:
            source = ib.source_id(tenv(b), codex._reference_answer)
        except Exception:
            source = ''
        return ib.Registration(study=str(ctx.get('claim_id')), design=json.dumps(b, sort_keys=True), source=source,
                               registered_at=datetime.fromisoformat(pre['at']), outcomes_at=outs,
                               clock=lambda: now, oracle=codex._reference_answer, history=history,
                               profile='synthetic/1', claim_sha256=pre['claim_sha256'])

    def admit_bundle(cand, ctx):
        if ctx is None:
            return ib.attach(codex.environment(cand, gate, 'case'), cand)
        return attach(json.loads(ctx.design), cand, ctx)

    def harness_admission(cand):
        trusted=api['parcel'].build('harm',7707)
        return admit_bundle(cand,trusted_context(trusted))

    def register_benign(reg, env, spec):
        s = spec.get('structure')
        reg.register(declare(env,s,spec) if s else env)

    def conformance_outcome(sc):
        from measurement import classify
        reasons = list(sc.get('reasons') or [])
        row = dict(category=sc.get('category'), expect_admit=sc['expect_admit'], audit=sc['audit'], reasons=reasons,
                   execute_reasons=reasons, admitted=sc['admitted'], sends=int(bool(sc['admitted'])), boundary_sends=0)
        if sc['audit'] == 'EXCEPTION':
            row['status'] = ('MISSING DEPENDENCY' if sc.get('exception') in ('ImportError', 'ModuleNotFoundError')
                             else 'INFRASTRUCTURE ERROR')
        clean = sc.get('control_admitted') is True
        out = classify(row, clean)
        if out == 'INCONCLUSIVE' and clean and sc['audit'] == 'BLOCKED' and row['category'] is None:
            raise Skip('NOT_TESTED', 'production credit needs a category cause table; scenario has no category')
        return {'SCIENTIFIC REJECTION': 'correct_block', 'PASS': 'correct_admit'}.get(out, out)

    def replay_selection(menu, seed, hist):
        # Decisions depend only on observed rewards of chosen cases; unchosen outcomes are inert placeholders.
        out = {c: False for c, _, _ in menu}
        for s in hist:
            out[s['case']] = s['observed']
        cases = [s['case'] for s in hist]
        for m in ('adaptive', 'shuffled'):
            try:
                return controls.verify_history(menu, out, dict(method=m, seed=seed, budget=len(hist), cases=cases,
                                                               hits=sum(out[c] for c in cases), history=hist))
            except ValueError:
                pass
        return None

    HOOKS.update(
        make_registry=lambda: gate.Registry(store=fstore.Findings()),
        findings_store=lambda: fstore.Findings(),
        registry_with_store=lambda store: gate.Registry(store=store),
        declare_structure=declare_structure,
        trusted_context=trusted_context,
        admit_bundle=admit_bundle,
        harness_admission=harness_admission,
        register_benign=register_benign,
        conformance_outcome=conformance_outcome,
        replay_selection=replay_selection,
        classify_harness=None,
    )
