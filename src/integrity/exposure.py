"""Inspect actual role serializations. Additional associations are diagnostic only.

The binary target is focal assignment versus *all* legitimate alternatives.
No case key, group, arrival index, or label is a classifier input. Scores are
descriptive, not independent observations when families or cases repeat.
"""
from collections import Counter, defaultdict
import hashlib
import json
import re
import unicodedata
from .controls import _object

_RESERVED = set("""
answerkey groundtruth hiddenlabel outcome label outcomelabel expectedlabel
correctlabel targetlabel truelabel goldlabel goldanswer assignment armid
validationlabel validationverdict validationoutcome verificationlabel
faulty isfaulty failuretype nextreward futurefeedback futurereward
actualanswer expectedanswer trueanswer correctanswer hiddenanswer
validationdata verificationdata futuredata future nextoutcome
feedback feedbackhistory pastfeedback previousfeedback reward rewards pastreward previousreward
""".split())
_ID = re.compile(r'(^|_)(id|uid|ref|identifier|file|filename|path|family|source|parent|code|meta|metadata|tag|header|key|name)($|_)')
_TOKEN = re.compile(r'[^\W_]+')
_TAG = re.compile(r'\b([\w-]+)\s*[:=]\s*\S')
_LABEL = re.compile(r'(?<![a-z])(changed|unchanged|harmful|legitimate|clean|faulty)(?:([a-z])\2*)?(?![a-z])')
_JSON = json.JSONDecoder(object_pairs_hook=lambda pairs: [{k:v} for k,v in pairs])


def _normalize(text):
    return ''.join(c for c in unicodedata.normalize("NFKC", text).casefold()
                   if unicodedata.category(c) != 'Cf')


def _key(text):
    return ''.join(_TOKEN.findall(_normalize(text)))


def _markers(text):
    # Label in a delimited identifier, including common fixed-width padding.
    return {match[1] for match in _LABEL.finditer(text)}


def _private(name, private):
    return name in private or name.startswith(('crossarm','otherarm')) or (
        name.startswith(('future','validation','verification','next','hidden','gold'))
        and name.rstrip('s').endswith(('score','reward','result','answer','label','verdict',
                                       'outcome','feedback','key','hit','groundtruth')))


def _embedded(text):
    # Preserve duplicate keys as separate objects. Also inspect JSON embedded in prose.
    if text.strip().startswith('"'):
        try:
            value = _JSON.decode(text)
        except ValueError:
            pass
        else:
            yield value
            return
    pos = 0
    for match in re.finditer(r'[\[{]', text):
        if match.start() < pos:
            continue
        try:
            value, pos = _JSON.raw_decode(text, match.start())
        except ValueError:
            continue
        yield value


def _extract(raw, private, nuisance):
    view = _object(raw)
    reasons, markers = set(), set()
    groups = defaultdict(set)
    groups["size"].add(len(raw.encode()))
    groups["template"].add(re.sub(r'\d+', '#', raw))

    def walk(x, path='', meta=False, position=None):
        if isinstance(x, dict):
            for key, value in x.items():
                name = _key(key)
                sub = path + "." + key
                if _private(name,private):
                    reasons.add("private key" + sub)
                groups["presence"].add(sub)
                identity = meta or key in nuisance or _ID.search(_normalize(key)) or name.endswith(
                    ('identifier','filename','caseid','requestid','sourceid','trajectoryid'))
                walk(value, sub, bool(identity), position)
        elif isinstance(x, list):
            groups["count"].add((path,len(x)))
            groups["presence"].add((path,bool(x)))
            for i, value in enumerate(x):
                walk(value, path+'[]', meta, i)
        else:
            if isinstance(x, (int, float)):
                groups["count"].add((path,x))
            if position is not None:
                groups["position"].add((path,position,str(x)))
            if isinstance(x, str):
                norm = _normalize(x)
                tokens = _TOKEN.findall(norm)
                groups["vocabulary"].update(tokens)
                if any(_private(_key(key),private) for key in _TAG.findall(norm)):
                    reasons.add("private annotation" + path)
                for embedded in _embedded(x):
                    walk(embedded, path+'#', meta, position)
                if meta or re.search(r'\.[a-z0-9]{1,6}$', norm):
                    markers.update((path,word) for word in _markers(norm))
                    groups["identifier"].update((path,i,t) for i,t in enumerate(tokens))
                    groups["identifier"].update((path,i,c) for i,c in enumerate(norm))
            if meta:
                groups["metadata"].add((path,str(x)))
    walk(view)
    # Fixed-seed draw keyed only by presented bytes, consistent for duplicate inputs.
    u = int.from_bytes(hashlib.sha256(b'role-v1'+raw.encode()).digest()[:8],'big') / 2**64
    return groups, markers, reasons, str(view.get("template","")), u, bool(view.get("edits"))


def _fit(train, group):
    """Choose one presence/absence stump by balanced development accuracy."""
    counts = Counter(y for y,_ in train)
    diff = Counter()
    for y, (features,*_) in train:
        for token in features.get(group, ()):
            diff[token] += counts[not y] * (1 if y else -1)
    if not diff:
        return None
    token = max(diff, key=lambda t:(abs(diff[t]), repr(t)))
    return (token, diff[token] > 0) if diff[token] else None


def _baselines(train, test):
    names = ("identifier","metadata","vocabulary","count","template","size","presence","position")
    fits = {name:_fit(train,name) for name in names}
    strata = defaultdict(Counter)
    for y, (*_,stratum,u,edit) in train:
        strata[stratum][y] += 1
    # Omit the actual learned tokens from the output. Bind them for replay.
    bindings = {k:hashlib.sha256(repr(v).encode()).hexdigest() if v else None for k,v in fits.items()}
    strata_counts = sorted((s,v[True],v[False]) for s,v in strata.items())
    bindings["stratified"] = hashlib.sha256(repr(strata_counts).encode()).hexdigest()
    def predict(data):
        result = defaultdict(list)
        for _, (features,_,_,stratum,u,edit) in data:
            votes = []
            for name, rule in fits.items():
                flag = False
                if rule is not None:
                    token, yes = rule
                    flag = (token in features.get(name,())) == yes
                    votes.append(flag)
                result[name].append(flag)
            rates = strata.get(stratum)
            result['stratified'].append(u < (rates[True]/sum(rates.values()) if rates else .5))
            result['random'].append(u < .5)
            result['accept'].append(False)
            result['reject'].append(True)
            result['edit'].append(edit)
            result['mixed'].append(2*sum(votes)>len(votes))
        return result
    def score(data, flags):
        errors = Counter(y for (y,_),pred in zip(data,flags,strict=True) if y != pred)
        return dict(n=len(data),correct=len(data)-sum(errors.values()),missed=errors[True],
                    alarms=errors[False],focal=sum(y for y,_ in data))
    a,b = predict(train), predict(test)
    return {k:dict(fit=bindings.get(k,k),development=score(train,a[k]),verification=score(test,b[k]),
                   saturated=all(y==pred for (y,_),pred in zip(test,b[k],strict=True)),
                   same_observed_as=[j for j in a if j<k and a[j]==a[k] and b[j]==b[k]]) for k in a}


def audit(env, rows):
    private = _RESERVED | {_key(k) for k in env.structure.hidden}
    reasons, diagnostics = set(), {}
    focal = "harmful" if env.claim.kind=="harm" else "changed"
    for role in env.claim.permissions:
        nuisance = {field for r,field in env.structure.nuisance if r==role}
        parts, observed = defaultdict(list), defaultdict(set)
        for row in rows:
            data = _extract(row.views[role], private, nuisance)
            _,markers,issues,*_ = data
            reasons.update(f"{role}:exposure:{issue}" for issue in issues)
            for marker in markers:
                observed[marker].add(row.label)
            parts[row.split].append((row.label==focal,data))
        # Shared vocabulary (e.g. a fixed 'clean-room' path) is not an answer.
        for (path,word), labels in observed.items():
            if labels == {word} or (word=="faulty" and labels=={focal}) or (
                    word=="clean" and focal not in labels):
                reasons.add(f"{role}:exposure:condition in identifier{path}")
        train,test = parts["development"],parts["verification"]
        if not train or not test:
            reasons.add(f"{role}:exposure:missing partition")
            continue
        diagnostics[role] = dict(focal=focal, baselines=_baselines(train,test))
    return dict(reasons=sorted(reasons), diagnostics=diagnostics)
