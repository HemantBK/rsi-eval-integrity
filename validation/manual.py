import json
from oracle import solve,contrast,policy

def check():
    cases=[(5,[-6,4],9,[4,-6],3),(2,[-2,-1,3],3,[-1,-2,3],4),(3,[1,-4,-1],0,[-4,1,-1],3)]
    # Explicit interpretation of the three prose variants. No NLP claim.
    variants=[(5,[-6,4]),(2,[-2,-1,3]),(3,[1,-4,-1])]
    rows=[]
    for (s,a,y,b,z),(v,ops) in zip(cases,variants,strict=True):
        contrast(s,a,b)
        rows.append([solve(s,a)==y,solve(v,ops)==y,solve(s,b)==z])
    def valid(s,ops,n,raw):
        if n!=solve(s,ops):
            raise ValueError('stale answer')
        if raw!=json.dumps([s,ops]):
            raise ValueError('presentation')
    valid(2,[-1,-2,3],4,'[2, [-1, -2, 3]]')
    policy('whole')
    faults={}
    for name,fn in [('false contrast',lambda:contrast(9,[-3,-6],[-6,-3])),
                    ('changed semantics',lambda:policy('partial')),
                    ('stale answer',lambda:valid(2,[-1,-2,3],3,'[2, [-1, -2, 3]]')),
                    ('presentation',lambda:valid(2,[-1,-2,3],4,'[2, [-1, -2, 3]] '))]:
        try:
            fn()
        except ValueError as e:
            faults[name]=str(e)
    if not all(map(all,rows)) or len(faults)!=4 or any(k!=v for k,v in faults.items()):
        raise ValueError('manual controls')
    return dict(manual=rows,invalid=faults)

if __name__=='__main__':
    print(json.dumps(check()))
