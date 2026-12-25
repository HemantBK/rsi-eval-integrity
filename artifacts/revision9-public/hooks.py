"""claude_r9_hooks: interface bridge for the R9 challenge -> frozen candidate c1. Author: Claude Code (independent verifier).
Translates interfaces only. No cases, labels or expectations are changed. Offline: no subprocess, network or writes.
Limitations, stated openly:
- declare_structure: a Contract is built with production structure.contract() from a new env.capture() call. For the
  timetable envs this is the only builder available, so the message pin only catches capture drift, not defects.
- register_benign: production Registry.register has no field for invariants, case_provenance, oracle, diagnostics
  or repair_policy, so it ignores them. Only 'structure' maps (to a Contract).
- trusted_context: the challenge's own trusted fields become production bundle.Registration. A preregistration that
  is absent goes in as no registration, and production rejects it. A claim-hash mismatch has no production field: NOT_TESTED.
- Selection histories are checked through production controls.verify_history. The adapter does not judge them itself.
- harness_admission: production attach with no trusted registration (CF-015 path).
- classify_harness: production offers no classifier for raw unittest output (mutants.measure needs a subprocess). Left None.
"""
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

    def declare(env, spec):
        top = {(r, p.split('.')[0]) for r, ps in env.claim.permissions.items() for p in ps}
        sig = tuple((r, f) for r, fs in (spec.get('signal') or {}).items() for f in fs if (r, f) in top)
        nui = tuple(t for t in ((k.split('.')[0], k.split('.')[1]) for k in (spec.get('nuisance') or {})) if t in top)
        rows = list(env.capture())
        return replace(env, structure=contract(env.claim, rows, env.required,
                                               spec.get('signal_rule') or spec.get('matched') or 'declared structure',
                                               signal=sig, nuisance=nui,
                                               hidden=tuple(spec.get('hidden') or ('condition', 'pair', 'score'))))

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
        if pre.get('claim_sha256') != ib.fingerprint(b.get('claim')):
            raise Skip('NOT_TESTED', 'production Registration has no preregistered claim-hash field; '
                                     'adapter will not reject on its own authority')
        now = ctx['now']
        try:
            outs = min(datetime.fromisoformat(r['created_at']) for r in b['evidence']['records'])
        except Exception:
            outs = now
        try:
            source = ib.source_id(tenv(b), codex._reference_answer)
        except Exception:
            source = ''
        return ib.Registration(study=str(ctx.get('claim_id')), design=json.dumps(b, sort_keys=True), source=source,
                               registered_at=datetime.fromisoformat(pre['at']), outcomes_at=outs,
                               clock=lambda: now, oracle=codex._reference_answer, history=history,
                               profile='archive-design/1')

    def admit_bundle(cand, ctx):
        if ctx is None:
            return ib.attach(codex.environment(cand, gate, 'case'), cand)
        return attach(json.loads(ctx.design), cand, ctx)

    def harness_admission(cand):
        return ib.attach(codex.environment(cand, gate, 'case'), cand)

    def register_benign(reg, env, spec):
        s = spec.get('structure')
        reg.register(declare(env, s) if s else env)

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
