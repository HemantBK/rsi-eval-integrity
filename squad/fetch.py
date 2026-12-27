"""Opt-in public downloads for the full development set and PR comparisons.

No accounts or access tokens. Hash-check before saving. Never overwrite an
existing file. The quick reproduction needs none of these downloads.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

PINS = json.loads(Path(__file__).with_name("downloads.json").read_bytes())


def obtain(folder, key, download=False):
    pin = PINS[key]
    path = folder / key
    if path.is_file():
        data = path.read_bytes()
    elif download:
        url = pin["url"]
        if (urlsplit(url).scheme != "https" or urlsplit(url).hostname
                not in ("raw.githubusercontent.com", "huggingface.co")):
            raise ValueError("unexpected source")
        with urlopen(url, timeout=60) as response:
            data = response.read(8_000_000)
            if urlsplit(response.url).scheme != "https" or response.read(1):
                raise ValueError("invalid transport or size")
    else:
        raise FileNotFoundError(f"missing pinned input {key}")
    if sha256(data).hexdigest() != pin["sha256"]:
        raise ValueError(f"unexpected bytes for {key}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(data)
    return path


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--only", choices=["pr", "data", "all"], default="all")
    args = p.parse_args()
    for key in PINS:
        group = "pr" if key.startswith("pr926/") else "data"
        if args.only in ("all", group):
            obtain(args.folder, key, download=True)
            print("verified", key, flush=True)
