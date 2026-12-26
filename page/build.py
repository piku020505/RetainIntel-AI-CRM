"""Build docs/index.html from page/template.html.

Customer scores are the same ones the explorer page uses (docs/explorer.html, produced by
scripts/retention_engine.py on the seeded simulated database). Model metrics come from
backend/models/model_metrics.json, written by scripts/train_model.py.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    exp = (ROOT / "docs/explorer.html").read_text()
    start = re.search(r"const D\s*=\s*", exp).end()
    data, _ = json.JSONDecoder().raw_decode(exp[start:])
    metrics = json.loads((ROOT / "backend/models/model_metrics.json").read_text())
    models = [[name + (" (Selected)" if name == metrics["selected"] else "")]
              + [round(100 * m[k], 1) for k in ("accuracy", "precision", "recall", "f1_score")] + [m["roc_auc"]]
              for name, m in metrics["without_service_features"].items()]
    data["models"] = models
    html = (ROOT / "page/template.html").read_text().replace("__DATA__", json.dumps(data, separators=(",", ":")))
    (ROOT / "docs/index.html").write_text(html)
    print("wrote docs/index.html", len(html), "models:", [m[0] for m in models])


if __name__ == "__main__":
    main()
