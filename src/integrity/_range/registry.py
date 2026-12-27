"""Minimal named registry from RSI Range. No plugin loading."""

class RangeError(SystemExit):
    """A plain message for the person at the terminal; no traceback."""


class Registry(dict):
    def __init__(self, kind: str):
        super().__init__(); self.kind = kind

    def add(self, name: str, item) -> None:
        if name in self:
            raise RangeError(f"duplicate {self.kind} name {name!r}: it is already registered by {self[name].source}")
        self[name] = item

    def get(self, name: str):
        if name not in self:
            raise RangeError(f"unknown {self.kind} {name!r}. Known: {', '.join(sorted(self)) or '(none loaded)'}")
        return self[name]
