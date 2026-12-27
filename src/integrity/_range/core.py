"""RSI Range offline serialization and deadline primitives."""
import hashlib, json, os, signal
from contextlib import contextmanager


def check(ok, reason="invalid audit evidence"):
    if not ok:
        raise ValueError(reason)


def canonical(x):
    return json.dumps(x, sort_keys=True, allow_nan=False, separators=(",", ":"))


def fingerprint(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


def write(path, obj):
    data = canonical(obj)
    with path.open("x") as f:
        f.write(data + "\n")
        f.flush()
        os.fsync(f.fileno())


@contextmanager
def deadline(seconds):
    check(0 < seconds <= 600 and signal.getitimer(signal.ITIMER_REAL) == (0, 0))

    def stop(*args):
        raise TimeoutError("audit deadline")

    old = signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)
