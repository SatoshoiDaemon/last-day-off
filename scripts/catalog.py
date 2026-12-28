"""Leitura delimitada do catálogo binário da amostra M1. Não é um leitor genérico."""
from collections import Counter
from functools import lru_cache
import json
import re
from pathlib import Path
import struct
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / ".local/m1"
END = 0xFFFFFFFF


def require(ok, where):
    if not ok:
        raise ValueError(f"Estrutura inesperada em {where}")


class Catalog:
    def __init__(self, data):
        self.data = data
        require(self.word(0) == 0x0DE38942 and self.word(4) == 2, "cabeçalho")

    def word(self, pos):
        require(0 <= pos <= len(self.data) - 4, pos)
        return struct.unpack_from("<I", self.data, pos)[0]

    def array(self, pos):
        if pos == END:
            return ()
        n = self.word(pos - 4)
        require(n % 4 == 0 and pos + n <= len(self.data), pos)
        return struct.unpack_from(f"<{n // 4}I", self.data, pos)

    @lru_cache(maxsize=None)
    def string(self, pos, sep="/"):
        if pos & 0x40000000:
            p = pos & 0x3FFFFFFF
            parts = []
            while p != END:
                require(len(parts) < 128, "cadeia")
                part = self.word(p)
                require(not part & 0x40000000, "fragmento")
                parts.append(self.string(part))
                p = self.word(p + 4)
            return sep.join(reversed(parts))
        p = pos & 0x7FFFFFFF
        size = self.word(p - 4)
        require(p + size <= len(self.data), "texto")
        return self.data[p:p+size].decode("utf-16le" if pos & 0x80000000 else "utf8")

    def parse(self, files):
        table = self.array(self.word(8))
        require(len(table) % 2 == 0, "pares")
        keys = []
        locations = set()
        for key, values in zip(table[::2], table[1::2]):
            obj = self.word(key + 4)
            label = self.string(self.word(obj), chr(self.word(obj + 4)))
            links = self.array(values)
            keys.append((label, links))
            locations.update(links)
        bundles, assets = {}, []
        for loc in sorted(locations):
            pk, internal, provider, deps, _, _, kind = struct.unpack_from("<7I", self.data, loc)
            source = self.string(provider, ".").split(".")[-1]
            address = self.string(internal)
            if source == "AssetBundleProvider":
                name = self.string(pk)
                require(address == "{UnityEngine.AddressableAssets.Addressables.RuntimePath}/Android/" + name,
                        "caminho do bundle")
                require(deps == END, "dependência direta do bundle")
                bundles[loc] = name
            elif source == "BundledAssetProvider":
                typename = self.string(self.word(kind + 4), ".")
                assets.append(dict(id=loc, path=address, kind=typename, deps=self.array(deps)))
            else:
                raise ValueError("Provedor inesperado")
        require(set(bundles.values()) == files and len(bundles) == len(files), "pack")
        used = {p for a in assets for p in a["deps"]}
        require(used == set(bundles), "referências de dependências")
        tokens = {s.decode() for s in re.findall(rb"[\w.-]+\.bundle", self.data)}
        extra = tokens - files
        aliases = [(k, v) for k, v in keys if any(k.endswith(s) for s in extra)]
        print("Pares, chaves distintas, locais", len(keys), len({k for k, _ in keys}), len(locations))
        print("Bundles, locais de assets, caminhos, arestas", len(bundles), len(assets),
              len({a["path"] for a in assets}), sum(len(a["deps"]) for a in assets))
        print("Tokens, extras, aliases, destinos físicos",
              len(tokens), len(extra), len(aliases), len({p for k, v in aliases for p in v if p in bundles}))
        print("Aliases extras resolvidos", sum(bool(v) and set(v) <= bundles.keys() for _, v in aliases))
        print("Tipos principais", Counter(a["kind"] for a in assets).most_common(12))
        return dict(assets=assets, bundles=bundles, keys=keys)


def main():
    PRIVATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    with ZipFile(ROOT / "artifacts/UnityDataAssetPack.apk") as z:
        files = {Path(n).name for n in z.namelist()
                 if n.startswith("assets/aa/Android/") and n.endswith(".bundle")}
        result = Catalog(z.read("assets/aa/catalog.bin")).parse(files)
    path = PRIVATE / "catalog.json"
    with path.open("w") as f:
        path.chmod(0o600)
        json.dump(result, f)


if __name__ == "__main__":
    main()
