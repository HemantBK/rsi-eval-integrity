"""One tranche via the original gated transport. No fallback, retry or implicit resume."""
import datetime as dt
import json,sys
from decimal import Decimal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run
from core import need,sha,ROOT,canonical
import triangle_adapter as tri

STAGE='comparative_live_v1'
COMMAND='python3 -I -B ../rsi-eval-integrity/comparative_v1/pilot/launch.py'
ART=ROOT/'artifacts/2026-12-25-comparative-v1'
D=Decimal

def load_transport(project):
    sys.path[:0]=[str(project/'rsi-range'),str(project/'rsi-security/external/RSI-Control/src')]
    from examples.oversight_pilot.v2 import provider
    return provider

def packet(p):
    return dict(stage=STAGE,model=p.MODEL,config=json.loads(p.payload('')),
                schedule=tri.schedule(),attempts=12,stop='first discrepancy or ambiguous charge',
                first_tranche_usd=10,total_usd=50,order_seed=419)

def execute(p,client,study,record,receipt,findings,stop):
    journal=client.j
    need(journal.totals()==(0,0,0),'nonempty ledger, reconcile first')
    results=[]
    for i,r in enumerate(record['schedule']):
        need(not stop.exists(),'stop')
        need(sha([study,record])==receipt and canonical(packet(p))==canonical(record),'execution drift')
        run.gate.audit(study,sha(study),findings())
        limits=journal.get('limits')
        n,c,h=journal.totals()
        need(n==i and n<min(12,limits['max_requests']) and not h,'attempt or pending')
        need(dt.datetime.now(dt.timezone.utc)<dt.datetime.fromisoformat(limits['expires_utc']),'expired')
        import controller
        reserve=controller.bound(len(p.payload(r['prompt'])))
        need(c+reserve+D(limits['prior_committed_usd'])<=min(D(8),D(limits['cap_usd'])),'cumulative cap')
        k='triangle-'+str(i)
        response=client.ask(k,r['prompt'])
        n2,c2,h2=journal.totals()
        need(not journal.get('drift') and n2==i+1 and not h2 and 0<=c2-c<=reserve,'reconciliation')
        try:
            answer=json.loads(response)
        except (TypeError,ValueError):
            answer=None
        if type(answer) is not bool:
            journal.save('checked-'+k,dict(id=r['id'],correct=False,error='invalid reply'))
            raise ValueError('invalid reply')
        results.append(dict(id=r['id'],answer=answer,correct=answer==r['answer'],cost=str(c2-c)))
        journal.save('checked-'+k,results[-1])
        if not i:
            need(journal.get('canary') and journal.get('reply-'+k) and journal.get('proof-'+k),'canary evidence')
    need(len(results)==12,'incomplete')
    return results

def bounds(results):
    correct=sum(r['correct'] for r in results)
    return [correct,correct+12-len(results)]

def ready(pre):
    required={'approval','budget_ledger','budget_enforcement','credential_valid',
              'provider_and_model_available','pricing_gate','model_identity_alias','request_routing',
              'account_routing','sandbox_containment','replay_evidence','paid_ledger','protected_file_integrity',
              'mock_rehearsal_current_code','independent_review','preregistration','environment_audit'}
    need(pre.get('decision')=='LAUNCH' and required<=pre.get('items',{}).keys()
         and all(i.get('status')=='PASS' for i in pre['items'].values()),'preflight blocked')

def live():
    # The release is deliberately non-admissible without independent verification.
    import os
    private=ROOT.parent/'comparative_private'
    prefile=private/'PREFLIGHT.json'
    if not prefile.is_file():
        raise ValueError('preflight blocked: no current original admission record')
    pre=json.loads(prefile.read_bytes())
    ready(pre)
    project=Path.cwd()
    p=load_transport(project)
    import controller
    gate=p.gate
    need(project.resolve()==gate.PROJECT.resolve() and pre['stage']==STAGE,'wrong project')
    import freeze
    app=gate.live_approval(COMMAND,str(project))
    need(app,'no approval')
    grant=gate.approval_record(app)
    candidate=freeze.frozen(p)
    pin=sha(candidate)
    need('study='+pin in grant['note'].split(),'no independent pin')
    need(pre['launch_command']==COMMAND and pre['study']==pin,'preflight binding')
    need(pre['code_sha256']==gate.code_hashes(),'original gate drift')
    review=private/'review.json'
    def findings():
        r=json.loads(review.read_bytes())
        age=dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(r['at'])
        need(0<=age.total_seconds()<=3600 and r['reviewer'] and r['reviewer']!='Codex','review freshness')
        need(r['study']==pin and r['verdict']=='PASS' and 'review='+sha(r) in grant['note'].split(),'review')
        need(gate.live_approval(COMMAND,str(project))==app,'expired approval')
        need(gate.stage_entry(gate.BUDGET,STAGE)[0]==pre['items']['budget_ledger']['evidence']['budget_file_sha256'],'budget drift')
        return r['open']
    need(findings()==[],'open findings')
    # Reserve both older pilot ledgers. Refuse unresolved billing.
    import sqlite3
    from contextlib import closing
    from decimal import Decimal
    prior=D(0)
    for path in (gate.OUT/'paid',gate.OUT/'v6_pilot_2026-12-23/ledger'):
        with closing(sqlite3.connect((path/'journal.sqlite').resolve().as_uri()+'?mode=ro',uri=True)) as db:
            def get(k):
                row=db.execute('select v from events where k=?',(k,)).fetchone()
                return json.loads(row[0]) if row else None
            _,paid,pending=controller.tally(db.execute('select k,billed,reserve from calls').fetchall(),get)
            need(not pending,'unresolved prior billing')
            prior+=paid
    os.environ[gate.ENV]=str(prefile)
    need(not (private/'STOP').exists(),'stop')
    journal=p.Ledger(private/'ledger')
    try:
        need(journal.totals()==(0,0,0),'no automatic resume')
        key=p.local_key()
        client=p.Provider(journal,controller.request,key)
        need(client.launch and client.alias,'transport')
        limits=journal.get('limits')
        need(D(limits['cap_usd'])<=10 and limits['max_requests']<=12,'scope')
        # The additional prior amount is enforced by the smaller stage headroom.
        need(prior+sum(controller.bound(len(p.payload(r['prompt']))) for r in candidate['execution']['schedule'])<=min(D(8),D(limits['cap_usd'])),'headroom')
        results=execute(p,client,candidate['study'],candidate['execution'],candidate['dispatch_pin'],findings,private/'STOP')
        journal.save('summary',results)
    finally:
        checked=[journal.get('checked-triangle-'+str(i)) for i in range(12)]
        valid=[x for x in checked if x is not None]
        if journal.get('attempt-bounds') is None:
            journal.save('attempt-bounds',dict(complete=len(valid),correct_range=bounds(valid),denominator=12))
        journal.close()

if __name__=='__main__':
    live()
