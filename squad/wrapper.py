"""Optional full Hugging Face Evaluate check on local, pinned metric packages."""
import argparse
import importlib
import inspect
import json
import os
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

# The scripts must already be present. No Hub module or network fallback.
for key in ("HF_HUB_OFFLINE", "HF_DATASETS_OFFLINE", "HF_EVALUATE_OFFLINE",
            "HF_HUB_DISABLE_TELEMETRY"):
    os.environ[key] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import HERE, METRICS, check_vendor, close, digest, require
from controls import CASES, panel
from fetch import obtain
from oracle import boundaries


def run(folder):
    with TemporaryDirectory() as tmp:
        os.environ["HF_HOME"] = tmp
        import datasets
        import evaluate
        versions = {"evaluate": evaluate.__version__, "datasets": datasets.__version__}
        results = {}
        check_vendor()
        for name, file in (
            ("main", HERE / "vendor/hf/squad_v2.py"),
            ("pr926", obtain(folder, "pr926/metrics/squad_v2/squad_v2.py")),
        ):
            if name == "pr926":
                obtain(folder, "pr926/metrics/squad_v2/compute_score.py")
            metric = evaluate.load(str(file), cache_dir=tmp, keep_in_memory=True)
            loaded = Path(inspect.getfile(type(metric)))
            dependency = importlib.import_module(type(metric).__module__.rsplit(".", 1)[0] + ".compute_score")
            require(digest(loaded) == digest(file) and
                    digest(Path(inspect.getfile(dependency))) == digest(file.with_name("compute_score.py")),
                    "unexpected metric implementation")
            cases = {}
            for case, probs in CASES.items():
                data, pred, grades = panel("hf", probs)
                refs = [{"id": q["id"], "answers": q["answers"]}
                        for q in data["data"][0]["paragraphs"][0]["qas"]]
                inputs = [{"prediction_text": pred[q], "id": q, "no_answer_probability": p}
                          for q, p in probs.items()]
                # The metric schema stores probabilities at float32 precision.
                effective = {q: struct.unpack("f", struct.pack("f", p))[0] for q, p in probs.items()}
                grid = boundaries(grades, effective, "real")

                def compute(t):
                    result = metric.compute(predictions=inputs, references=refs, no_answer_threshold=t)
                    require(result["total"] == len(probs), "population changed in Evaluate")
                    return result

                runs = {t: compute(t) for t in grid}
                for t, output in runs.items():
                    for m in METRICS:
                        require(close(output[m], grid[t][m] * 100), "float32 replay mismatch")
                claimed = runs[1]
                row = {"effective_p": effective}
                for m in METRICS:
                    t = claimed[f"best_{m}_thresh"]
                    actual = compute(t)[m]
                    expected = float(100 * max(x[m] for x in grid.values()))
                    row[m] = dict(reported=claimed["best_" + m], threshold=t, replay=actual, optimum=expected)
                    if name == "pr926":
                        require(close(actual, expected) and close(claimed["best_" + m], actual),
                                "previous patch failed")
                cases[case] = row
            results[name] = {"wrapper": digest(loaded), "cases": cases}
        return {"versions": versions, "results": results}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    print(json.dumps(run(p.parse_args().folder), indent=2, allow_nan=False))
