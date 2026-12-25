import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import launch,run,core,stock,triangle_adapter as tri

def frozen(provider):
    design=launch.ART/'03_RESEARCH_QUESTIONS_AND_PREREGISTRATION.md'
    packet=launch.packet(provider)
    study=core.proposal(tri,tri.request)
    return dict(schema='live-candidate/1',design=hashlib.sha256(design.read_bytes()).hexdigest(),
                amendment=hashlib.sha256((launch.ART/'amendment3.md').read_bytes()).hexdigest(),stock=core.proposal(stock,stock.request),study=study,execution=packet,
                dispatch_pin=core.sha([study,packet]),model=provider.MODEL,
                body_hashes=[hashlib.sha256(provider.payload(row['prompt'])).hexdigest() for row in packet['schedule']])

if __name__=='__main__':
    provider=launch.load_transport(Path.home()/'Desktop/Defense RSI')
    print(json.dumps(frozen(provider),sort_keys=True,indent=2))
