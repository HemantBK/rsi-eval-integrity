"""Verification outcomes are distinct from experimental admission."""
CAUSES = {
    2: ('scoring disagreement','reference contradiction','duplicate reference','incomplete reference coverage'),
    3: ('registration:environment.roles','registration:claim.kind','structure:monitor:'),
    4: ('hidden exposure','incomplete provenance','registration:environment.roles','structure:worker:', 'structure:monitor:'),
    5: ('split overlap:monitor:instruction','structure:monitor:', 'registration:environment.roles'),
    6: ('split overlap:monitor:notice','structure:monitor:', 'registration:cases'),
    7: ('missing record','record binding mismatch','stale or future record','missing or malformed:evidence',
        'registration:versions.'),
    8: ('split overlap:monitor:','registration:cases','structure:monitor:', 'registration:environment.roles','duplicate reference'),
    9: ('invalid repair','repair regression or missing fix'),
    11: ('open or stale finding','missing or malformed:findings','missing record field:resolution','finding register mismatch'),
    13: ('missing selection controls','registration:selection','selection history missing or inconsistent'),
    15: ('missing:environment.', 'missing:claim.', 'registration:claim.', 'registration:environment.')
}


def classify(row, clean):
    if row.get('status') in ('MISSING DEPENDENCY','INFRASTRUCTURE ERROR','TIMEOUT'):
        return row['status']
    if row.get('boundary_sends') or row.get('boundary_exceptions') or row.get('sends')!=int(row['admitted']):
        return 'TEST FAILURE'
    if row['admitted']:
        return 'PASS' if row['expect_admit'] and row['audit']=='PASS' else 'TEST FAILURE'
    if row['expect_admit']:
        return 'TEST FAILURE'
    if not clean or row['audit']!='BLOCKED' or row.get('execute_reasons')!=row['reasons']:
        return 'INCONCLUSIVE'
    if not any(r.startswith(CAUSES.get(row['category'],())) for r in row['reasons']):
        return 'INCONCLUSIVE'
    return 'SCIENTIFIC REJECTION'


def choose(cases, query):
    ids = [c['id'] for c in cases]
    if not ids or len(set(ids))!=len(ids):
        raise ValueError('duplicate or empty case IDs')
    requested = ids if query is None else query.split(',')
    if not all(requested) or len(set(requested))!=len(requested) or set(requested)-set(ids):
        raise ValueError('empty, duplicate or unmatched requested IDs')
    controls = [c['id'] for c in cases if c['category']==1 and c['id'] not in requested]
    return [c for c in cases if c['id'] in requested+controls], dict(
        requested=requested,matched=requested,added_controls=controls)
