"""Lê somente índices e classes dos bundles. A saída contém nomes privados."""
from collections import Counter
import gc
import json
from pathlib import Path
import warnings
from zipfile import ZipFile

import UnityPy

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "artifacts/UnityDataAssetPack.apk"
CACHE = ROOT / ".local/m1/bundles.jsonl"


def inspect(raw):
    env = UnityPy.load(raw)
    counts = Counter(o.type.name for o in env.objects)
    entries = [o.read() for o in env.objects if o.type.name == "AssetBundle"]
    if len(entries) != 1:
        raise ValueError("Quantidade inesperada de objetos AssetBundle")
    ab = entries[0]
    return dict(classes=counts, paths=[key for key, _ in ab.m_Container], name=ab.m_Name,
                deps=list(ab.m_Dependencies), scene=ab.m_IsStreamedSceneAssetBundle)


def main():
    UnityPy.config.FALLBACK_UNITY_VERSION = "6000.3.29f1"
    warnings.filterwarnings("ignore", message=".*fallback.*")
    CACHE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = CACHE.with_suffix(".tmp")
    with ZipFile(PACK) as apk, tmp.open("w", encoding="utf8") as out:
        tmp.chmod(0o600)
        bundles = [n for n in apk.namelist() if n.startswith("assets/aa/Android/")
                   and n.endswith(".bundle")]
        failures = 0
        for i, path in enumerate(bundles, 1):
            raw = apk.read(path)
            row = dict(file=Path(path).name, size=len(raw), unityfs=raw.startswith(b"UnityFS\0"))
            try:
                row.update(inspect(raw))
            except Exception as exc:
                failures += 1
                row["error"] = type(exc).__name__
            print(json.dumps(row), file=out)
            if i % 100 == 0:
                out.flush()
                gc.collect()
        print(len(bundles), "bundles examinados,", failures, "falhas")
    tmp.replace(CACHE)


if __name__ == "__main__":
    main()
