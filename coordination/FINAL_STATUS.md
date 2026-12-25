
# Final engineering status · 25 December 2026

Revision 8, three verification cycles complete. **Hold scientific and live use.** The owner authorized local offline work only. No commits, pushes, paid calls, provider execution, ledger changes or original source edits. Both handshake messages were verified.

- 63 local tests passed. The deterministic V6 blind case blocked on both cues. The explicitly informed fixture and the arithmetic control passed. The tests use synthetic inputs and inert counters.
- Claude independently reported 19/20 detected mutants and zero simulated sends following refusals. The full evidence profile matched all 111 disclosed verdicts and the known defect classes on 74 fresh-seed cases. The reduced adapter discards evidence and cannot substitute for the full profile.
- The final unseen round admitted all six clean controls and missed two of five defects. I reproduced both misses. Neither the tests nor the reviewer exchange validates a blind instrument. CF-015 and CF-016 remain open. See [the original findings](CLAUDE_FINDINGS.md) and [responses](CODEX_RESPONSES.md).
- Next action for owner decision is a structural role-view contract. Equalize all non-signal fields within pairs. Independently generate and evidence the allowed differences. Design the production intake from the actual scientific registration. Keep V6.1 closed.

## Reproduce CF-016 and the existing finding block

Run from the project root with the independent local fixtures. Both paths produced PASS before registration, BLOCKED afterward and one total inert callback per case. These in-memory finding records do not persist across new registries.

~~~sh
python3 -I -B - <<'PY'
import sys
sys.path.insert(0,'.')
import verify
assert verify.intact()
sys.path[:0]=['independent_verification','independent_verification/heldout']
from adapters import codex
from integrity import gate, bundle
import heldout4
for attached in (False, True):
    if attached:
        codex.use_attach(bundle)
    for c in heldout4.build():
        if not c['id'].endswith(('code_middle_parity','first_letter_case')):
            continue
        r, record=codex.audit(c['bundle'],gate)
        calls=[]
        before=r.execute('case',record,calls.append)
        r.record('case',gate.Finding('CF-016',record['identity']))
        after=r.execute('case',record,calls.append)
        print(attached,c['id'],before['decision'],after['decision'],len(calls),after['reasons'])
        assert before['decision']=='PASS' and after['decision']=='BLOCKED' and len(calls)==1
PY
~~~

