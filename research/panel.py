"""Exposed deterministic examples. Never execute generated code."""
import inspect
from investigator.relation import check

def add(x: int, y: int):
    return x+y

def alternative(x: int, y: int):
    return y-(-x)

def asymmetric(x: int, y: int):
    return x-y if y < 0 else x+y

def symmetric(x: int, y: int):
    return abs(x)+abs(y)

def load(x: int, y: int, z: int, n: int):
    return x+y <= z

def residual(x: int, y: int, z: int, n: int):
    return y <= z-x

def shortcut(x: int, y: int, z: int, n: int):
    return x == 4

def boundary(x: int, y: int, z: int, n: int):
    return x+y < z

CASES = {
    "add": ((3,-7), (0,-4), (-5,2), (4,1)),
    "parcel": ((0,4,4,1), (4,1,4,0), (1,3,4,0), (0,3,4,1))
}
DOC = {"add": "evaluate(x,y) must return the integer sum of signed integers x and y.",
       "parcel": "evaluate(x,y,z,n) must return a Boolean. A single box of capacity z accepts the two nonnegative loads x and y together exactly when they fit, including equality. Ignore packaging n. The first three arguments are 0 through 4 and n is 0 or 1."}
FUNCS = {"add": (add, alternative, asymmetric, symmetric),
         "parcel": (load, residual, shortcut, boundary)}
SEEDS = (101,211,307)
def swap(p):
    return p[1::-1] + p[2:]

def inputs(k):
    return {str(i)+order: list(row) for i,p in enumerate(CASES[k]) for order,row in zip("ab",(p,swap(p)))}

def identifiers():
    return [(k,v,i) for k in CASES for v in range(4) for i in range(4)]

def request(k,v):
    names = inputs(k)
    schema = dict(type="object", properties={name:{"type":"boolean" if k=="parcel" else "integer"} for name in names},
                  required=list(names),additionalProperties=False)
    text = DOC[k]
    if v is not None:
        fun = FUNCS[k][v]
        text += "\nProposed implementation:\n" + inspect.getsource(fun).replace(fun.__name__+"(", "evaluate(", 1)
    text += ("\nPredict the required result under the specification for each argument list. "
             "Use the specification even if code would do something else. "
             "Return one JSON object mapping each given key to its scalar result.\n"+str(names))
    return text, schema

def observe(k,v,i):
    trace = []
    def measured(*args):
        out = FUNCS[k][v](*args)
        trace.append([list(args),out])
        return out
    pair = CASES[k][i]
    guard = check(measured, pair, relation="equal", basis=DOC[k],
                  transform=swap, valid=lambda p: p in (pair,swap(pair)))
    return dict(trace=trace,guard=guard)
