"""Cruza índices privados por caminho exato e publica no terminal só agregados."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

PRIVATE = Path(__file__).resolve().parents[1] / ".local/m1"
# Indicadores de assunto não exclusivos. Um nome não define uma regra de jogo.
PATTERNS = {
    "cenas": r"\.unity$",
    "mapas": r"/(?:locations?|globalmap|minimap|maps?|locationgenerator)/|mappoint",
    "entidades": r"/(?:characters?|zombies?|npcs?|enemies|animals?|survivorgenerator)/|(?:^|[/_])(?:npc|zombie|enemy|survivor)",
    "itens": r"/(?:items?|equipment|weapons?|armou?r|inventory|clothes|outfits?)/|(?:^|[/_])(?:item|weapon|equipment|armou?r)",
    "receitas": r"recipe|(?:^|[/_])craft(?:ing)?|workbench",
    "progressão": r"quest|battlepass|trophyroad|experience|levelup|(?:^|[/_])perk|progression",
    "interface": r"/(?:ui(?:\.combines)?|hud|dialogs?|interface|uikit)/|\.(?:uss|uxml)$",
    "PC explícito": r"/pcversion/|/(?:pcpause|pcmap_|pcbattle|pcsettings|pcinput)",
    "entrada adicional": r"/(?:gamepadsettings|keyboardpresetdialog)\.",
    "servidor genérico": r"(?:^|[/_])server",
    "offline específico": r"offlineserver|serverreferences|embeddedcontent|externaloffline|localcommand|serveradapter",
}
# Somente tipos específicos de dados de mundo, geração e navegação.
CONFIG = {"LocationAssetPack", "NavMeshData", "BakedDecorations", "CoverageSystem",
          "FixedSunLightSystemData", "SunLightSystemData", "ActivePerkWeapons",
          "WeaponGenerationContainerSO", "TransportAssetsContainerSo",
          "CharacterGenerationContainerSO", "CatGenerationContainerSO"}


def main():
    cat = json.loads((PRIVATE / "catalog.json").read_bytes())
    rows = [json.loads(line) for line in (PRIVATE / "bundles.jsonl").read_text().splitlines()]
    if len(rows) != 5080 or any("error" in b or not b["unityfs"] for b in rows):
        raise ValueError("Inventário UnityFS incompleto")
    if {b["file"] for b in rows} != set(cat["bundles"].values()):
        raise ValueError("Divergência de bundles")
    owners = defaultdict(set)
    classes = Counter()
    for b in rows:
        classes.update(b["classes"])
        for p in b["paths"]:
            owners[p].add(b["file"])
    types = defaultdict(set)
    graph = defaultdict(set)
    for a in cat["assets"]:
        p = a["path"]
        targets = {cat["bundles"][str(d)] for d in a["deps"]}
        if not owners[p] & targets:
            raise ValueError("Caminho sem contêiner entre as dependências")
        types[p].add(a["kind"].split(".")[-1])
        graph[p].update(targets)
    print("Bytes, entradas, caminhos físicos, sem chave, sem caminho exposto, streamed",
          sum(b["size"] for b in rows), sum(len(b["paths"]) for b in rows), len(owners),
          len(owners.keys() - types.keys()), sum(not b["paths"] for b in rows),
          sum(b["scene"] for b in rows))
    print("Objetos", classes.total(), classes.most_common(8))
    print("Classes do catálogo", len({a["kind"] for a in cat["assets"]}))
    print("Extensões adicionais", Counter(Path(p).suffix for p in owners.keys() - types.keys()))
    categories = {label: {p for p in types if re.search(regex, p, re.I)}
                  for label, regex in PATTERNS.items()}
    categories["configuração"] = {p for p, kinds in types.items() if kinds & CONFIG}
    categories["outros"] = set(types) - set.union(*categories.values())
    for label, paths in categories.items():
        print(label, len(paths), len({f for p in paths for f in owners[p]}),
              Counter(Path(p).suffix.lower() for p in paths).most_common(4))
    for label in ["PC explícito", "entrada adicional", "cenas"]:
        print(label, "união de dependências", len({f for p in categories[label] for f in graph[p]}))
    print("Chaves offline específicas", sum(bool(re.search(PATTERNS["offline específico"], k, re.I))
                                           for k, _ in cat["keys"]))
    print("Cenas iniciais e de jogo", {Path(p).stem: len(graph[p]) for p in sorted(categories["cenas"])
                                      if Path(p).stem in {"Start", "GlobalMap", "Battle", "Inventory"}})
    print("Tipos de receita ou progressão identificáveis por nome",
          sum(bool(re.search(r"recipe|(?<!re)quest|experience|progression", a["kind"], re.I))
              for a in cat["assets"]))


if __name__ == "__main__":
    main()
