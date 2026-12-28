"""Resume evidências REA locais. Não exporta literais, conteúdo de assets ou corpos."""
import argparse
from collections import Counter
import json
from pathlib import Path
from zipfile import ZipFile

BASE = Path(__file__).resolve().parents[1] / "artifacts/zombie.survival.craft.z.apk"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("indices", type=int, nargs="*", help="índices de tipo no REA")
    args = parser.parse_args()

    def read(name):
        return json.loads((args.directory / (name + ".json")).read_bytes())["normalized_result"]

    data = read("metadata")
    images = data["images"]
    types = data["types"]
    methods = data["methods"]
    print("REA", {key: len(data[key]) for key in
                  ("images", "types", "methods", "fields", "properties", "events", "parameters")})
    with ZipFile(BASE) as base:
        declared = set(json.loads(base.read("assets/bin/Data/ScriptingAssemblies.json"))["names"])
    names = {im["name"] for im in images}
    dlls = {p.stem for p in (args.directory / "structural").glob("*.dll")}
    if {n.removesuffix(".dll") for n in names} != dlls:
        raise ValueError("Divergência entre imagens REA e DLLs estruturais")
    print("DLLs", len(dlls), "Unity", len(declared), "interseção literal", len(declared & names))
    for im in images:
        start = im["type_start"]
        rows = types[start:start + im["type_count"]]
        namespaces = Counter(t["namespace"] for t in rows if t["namespace"])
        if im["name"].startswith(("Client.", "Kefir.", "LocationGenerator", "Unity.Addressables",
                                  "Unity.ResourceManager", "Assembly-CSharp.", "Utils.")):
            print(im["name"], start, len(rows), sum(t["method_count"] for t in rows),
                  namespaces.most_common(3))
    print("Tipos em Dialogs.PcVersion e subnamespaces",
          sum(t["namespace"].startswith("Assets.Core.Game.Dialogs.PcVersion") for t in types))
    print("LoadPcVersionUi", [m["declaring_type"] for m in methods if m["name"] == "LoadPcVersionUi"])
    exports = {e["name"] for e in read("enet")["exports"]}
    native, = [i for i, t in enumerate(types) if (t["namespace"], t["name"]) == ("ENet", "Native")]
    managed = {m["name"] for m in methods if m["declaring_type"] == native}
    print("ENet", len(managed & exports), "nomes coincidentes de", len(managed),
          "entre", len(exports), "exports distintos")
    for stem in ("Client", "Kefir.Ldoe.Common.LdoeClient", "Kefir.ENetCS"):
        meta = read(stem)
        table = meta["metadata"]["table_row_counts"]
        print(stem, table["TypeDef"], table["MethodDef"], "AssemblyRef",
              [r["name"] for r in meta["references"]])
    for idx in args.indices:
        if not 0 <= idx < len(types):
            parser.error(f"Índice fora da amostra {idx}")
        row = types[idx]
        print(idx, row["namespace"], row["name"])
        for collection in ("fields", "methods"):
            print(collection, [m["name"] for m in data[collection] if m["declaring_type"] == idx])


if __name__ == "__main__":
    main()
