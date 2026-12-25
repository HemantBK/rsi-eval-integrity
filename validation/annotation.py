"""Local custodian only. No document content is copied."""
import csv,json,secrets,random,sys
from pathlib import Path

def prepare(history,out):
    rng=random.Random(secrets.randbits(256))
    labels=history['documents']
    groups=[[i for i,d in labels.items() if (d=='math')==flag] for flag in (True,False)]
    if min(map(len,groups))<244:
        raise ValueError('insufficient unique texts')
    key={}
    for group in groups:
        for i in rng.sample(sorted(group),244):
            key[secrets.token_hex(12)]=i
    sampled=rng.sample(list(key)[:244],12)+rng.sample(list(key)[244:],12)
    rng.shuffle(sampled)
    out.mkdir(mode=0o700)
    (out/'custodian.json').write_text(json.dumps(key,sort_keys=True))
    for reviewer in ('A','B'):
        rng.shuffle(sampled)
        with (out/(reviewer+'.csv')).open('x') as f:
            w=csv.writer(f)
            w.writerow(['opaque_id','math_yes_no_uncertain','criterion','confidence','notes'])
            w.writerows([i,'','','',''] for i in sampled)

if __name__=='__main__':
    prepare(json.loads(Path(sys.argv[1]).read_text()),Path(sys.argv[2]))
