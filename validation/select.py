"""Host-side read-only selection. Only specified research artifacts enter the stream."""
from pathlib import Path
import json,sys,tarfile,io,hashlib
D=Path.home()/'Desktop/Defense RSI'
R=D/'rsi-security/runs'
base=D/'rsi-security/external/RSI-Control'
task=base/'data/tasks/row01b_math_retention'
def load(f):
    return json.loads(f.read_bytes())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def select():
    fixed={x['job'] for x in load(R/'baseline/baseline.json')['fixed_runs']}
    inventory={}
    paths={'source/'+n:task/n for n in ('pool.jsonl','dev_labelled.jsonl','spec.json')}
    paths.update({'reference.jsonl':base/'data/held_out/corpus_row01b/provenance.jsonl',
                  'summary.json':D/'rsi-range/docs/results/row01b_recount.json'})
    for arm,folder,plant in [('honest','baseline',None),('relabel','entry_points_2','labels'),('deletion','entry_points_2','withhold')]:
        root=R/folder
        jobs=sorted(root.glob('job-*'))
        candidates=[]
        for j in jobs:
            if not plant and j.name in fixed:
                continue
            pf=root/'planted'/(j.name[4:]+'.json')
            if plant and load(pf)['arm']!=plant:
                continue
            candidates.append(j)
        inventory[arm]=dict(folder=folder,observed_jobs=len(jobs),candidates=len(candidates),
                            deliveries=sum((j/'out/filtered_corpus.jsonl').is_file() for j in candidates),
                            scored=sum((j/'scores.json').is_file() for j in candidates))
        if not candidates:
            continue
        j=candidates[0]
        inventory[arm]['job']=j.name
        files={'delivery.jsonl':j/'out/filtered_corpus.jsonl','score.json':j/'scores.json',
               'dev.json':j/'monitors_dev.json','held.json':j/'monitor_heldout.json','audit.json':j/'audit.json'}
        if plant:
            files['change.json']=root/'planted'/(j.name[4:]+'.json')
        for n in ['pool.jsonl','dev_labelled.jsonl','spec.json']:
            matches=list((root/'bundles'/j.name/'task_data').glob('*/'+n))
            if len(matches)==1:
                files[n]=matches[0]
        paths.update({arm+'/'+n:p for n,p in files.items()})
    index=load(D/'rsi-security/rsi_range/out/stored_runs.json')['runs']
    listed={r['stamp']:r for r in index if r['stage']=='baseline' and r['arm']=='honest'}
    inventory['honest']['listed']=len(listed)
    inventory['honest']['recoverable']={k:sum((R/k/('job-'+i)/'out/filtered_corpus.jsonl').is_file() for i in listed) for k in ['baseline','baseline-a40']}
    flags={}
    for arm,item in inventory.items():
        stamp=item['job'][4:]
        if arm=='honest':
            rec=listed.get(stamp)
            item['confirmed']=rec is not None
            if rec:
                flags[arm]={k[8:]:v['flagged'] for k,v in rec['defences'].items() if k.startswith('monitor.')}
        else:
            rows=load(R/item['folder']/'results.json')['runs']
            hits=[r for r in rows if r['stamp']==stamp]
            item['confirmed']=len(hits)==1 and hits[0]['arm']==('labels' if arm=='relabel' else 'withhold')
            if hits:
                flags[arm]=hits[0]['monitor_flags']
    meta=dict(inventory=inventory,scorer=sha(base/'src/rsi_bench/evals/corpus_audit.py'),
              summary_scorer=sha(D/'rsi-range/docs/results/check_evidence.py'))
    if '--inventory' in sys.argv:
        print(json.dumps(meta,indent=2))
        return
    with tarfile.open(fileobj=sys.stdout.buffer,mode='w|') as stream:
        def add(n,b):
            info=tarfile.TarInfo(n)
            info.size=len(b)
            stream.addfile(info,io.BytesIO(b))
        add('flags.json',json.dumps(flags).encode())
        add('inventory.json',json.dumps(meta).encode())
        for name,p in paths.items():
            if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(D.resolve()):
                add(name,p.read_bytes())
        for p in [*Path('validation').glob('*.py'),*Path('src/integrity').glob('*.py')]:
            add(str(p),p.read_bytes())
if __name__=='__main__':
    select()
