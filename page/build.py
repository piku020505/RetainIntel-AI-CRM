"""Build docs/index.html from page/template.html.

Customer scores are the same ones the explorer page uses (docs/explorer.html, produced by
scripts/retention_engine.py on the seeded simulated database). Model metrics are read from
the README results table.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    exp = (ROOT / "docs/explorer.html").read_text()
    start = re.search(r"const D\s*=\s*", exp).end()
    data, _ = json.JSONDecoder().raw_decode(exp[start:])
    models = []
    for line in (ROOT / "README.md").read_text().splitlines():
        m = re.match(r"\|\s*\**([A-Za-z ]+?(?:\(Selected\))?)\**\s*\|\s*\**([\d.]+)%\**\s*\|\s*\**([\d.]+)%\**\s*\|"
                     r"\s*\**([\d.]+)%\**\s*\|\s*\**([\d.]+)%\**\s*\|\s*\**([\d.]+)\**\s*\|", line)
        if m:
            models.append([m.group(1).strip()] + [float(x) for x in m.groups()[1:]])
    data["models"] = models
    html = (ROOT / "page/template.html").read_text().replace("__DATA__", json.dumps(data, separators=(",", ":")))
    (ROOT / "docs/index.html").write_text(html)
    print("wrote docs/index.html", len(html), "models:", [m[0] for m in models])


if __name__ == "__main__":
    main()
