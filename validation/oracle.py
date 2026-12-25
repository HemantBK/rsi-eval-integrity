"""Independent constraint formulation of all-or-none fulfillment."""
from itertools import product

def solve(start,ops):
    if type(start)!=int or start<0 or not 1<=len(ops)<=8 or any(type(n)!=int or not n for n in ops):
        raise ValueError('ledger domain')
    solutions=[]
    for bits in product((0,1),repeat=len(ops)):
        applied=[n*b for n,b in zip(ops,bits)]
        if all(b==(start+sum(applied[:i])+n>=0) for i,(n,b) in enumerate(zip(ops,bits))):
            solutions.append(start+sum(applied))
    if len(solutions)!=1:
        raise ValueError('nonunique ledger')
    return solutions[0]

def contrast(s,a,b):
    if sorted(a)!=sorted(b) or solve(s,a)==solve(s,b):
        raise ValueError('false contrast')

def policy(rule):
    if rule!='whole':
        raise ValueError('changed semantics')
