"""Recortes de evidência REA por subsistema e relações ECMA-335 via dnfile."""
from collections import defaultdict
import json
from pathlib import Path
import os
import subprocess
import sys

import dnfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / ".local/m1"
GROUPS = {
    "offline": [414, 417, 422, 1402, 4392, 4393, 5043, 18533, 18773, 36427, 36428, 36431, 36432, 36434],
    "commands": [4414, 4454, 4465, 4474, 4572, 4575, 4585, 4610, 4920, 4922, 4934, 4935],
    "adapters": [6000, 6002, 6004, 6006, 7082, 7083, 7085, 7717, 7731, 7737, 7920, 7928, 7935],
    "desktop": [484, 485, 486, 488, 489, 500, 502, 4421, 11956, 11962, 6283, 6286, 6287, 6289, 6290,
                6291, 11990, 13276, 13615, 13619, 13624, 16394, 16411, 38218],
    "authority": [388, 4056, 4378, 4488, 4587, 5902, 6046, 7000, 12011, 13268,
                  17839, 23107, 23109, 23337, 23350, 23373, 23405, 23493, 28776, 28838],
}


def full(row):
    return ".".join(filter(None, [str(row.TypeNamespace), str(row.TypeName)]))


def relations(path, selected):
    pe = dnfile.dnPE(str(path), clr_lazy_load=True)
    tables = pe.net.mdtables
    edges = {}
    for i, row in enumerate(tables.TypeDef.rows, 1):
        key = full(row)
        if key in selected:
            parent = row.Extends
            base = None
            if parent.row_index:
                base = full(parent.row) if hasattr(parent.row, "TypeName") else "TypeSpec"
            edges[i] = dict(name=key, base=base, interfaces=[])
    for item in tables.InterfaceImpl.rows:
        if item.Class.row_index in edges:
            target = item.Interface.row
            label = full(target) if hasattr(target, "TypeName") else "TypeSpec"
            edges[item.Class.row_index]["interfaces"].append(label)
    pe.close()
    return list(edges.values())


def main():
    os.umask(0o077)
    base = Path(sys.argv[1]).resolve()
    if not base.is_relative_to(ROOT / ".local"):
        raise ValueError("Use a saída privada de scripts/analyze.sh")
    DEST.mkdir(mode=0o700, parents=True, exist_ok=True)
    meta = json.loads((base / "metadata.json").read_bytes())["normalized_result"]
    by_image = defaultdict(dict)
    for group, indices in GROUPS.items():
        for index in indices:
            t = meta["types"][index]
            image, = [im for im in meta["images"]
                      if im["type_start"] <= index < im["type_start"] + im["type_count"]]
            name = ".".join(filter(None, (t["namespace"], t["name"])))
            by_image[image["name"]].setdefault(group, []).append(name)
    for image, groups in by_image.items():
        path = base / "structural" / image
        for group, names in groups.items():
            cmd = [os.environ.get("REA", str(ROOT / ".local/tools/rea")),
                   "inspect-managed-members", str(path), "--detail", "complete", "--json"]
            for name in names:
                cmd.extend(["--type", name])
            output = DEST / f"{group}-{image}.json"
            with output.open("wb") as f:
                subprocess.run(cmd, stdout=f, check=True)
            result = json.loads(output.read_bytes())["normalized_result"]
            if {t["full_name"] for t in result["types"]} != set(names):
                raise ValueError(f"Seleção incompleta em {output.name}")
            if result["coverage"]["state"] != "complete" or any(
                row["signature"]["parse_status"] != "decoded"
                for row in result["fields"] + result["methods"]
            ):
                raise ValueError(f"Cobertura incompleta em {output.name}")
            print(group, image, len(names), len(result["fields"]), len(result["methods"]),
                  result["coverage"]["state"], flush=True)
        selected = {name for names in groups.values() for name in names}
        edges = relations(path, selected)
        if len(edges) != len(selected):
            raise ValueError(f"Relações incompletas em {image}")
        (DEST / f"relations-{image}.json").write_text(json.dumps(edges, indent=2))


if __name__ == "__main__":
    main()
