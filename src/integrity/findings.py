"""Single-custodian offline findings. Persistent stores must be explicitly provisioned."""
from dataclasses import asdict
import json
from pathlib import Path


class Findings:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else None
        self.memory = {}
        if self.path is not None:
            self.read()

    @classmethod
    def create(cls, path):
        with Path(path).open('x') as stream:
            stream.write('{}')
        return cls(path)

    def read(self):
        if self.path is None:
            return self.memory
        from .controls import _object
        return _object(self.path.read_text())

    def record(self, scope, finding):
        data = self.read()
        data.setdefault(scope, []).append(asdict(finding))
        if self.path is not None:
            self.path.write_text(json.dumps(data,sort_keys=True))

    def current(self, scope):
        return {r['key']:r for r in self.read().get(scope, [])}


DEFAULT = Findings()
