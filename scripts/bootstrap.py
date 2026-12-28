"""Verifica registros de inicialização e tipos serializados sem executar o cliente."""
from collections import Counter
import json
from pathlib import Path
import re
import warnings
from zipfile import ZipFile

import UnityPy

ROOT = Path(__file__).resolve().parents[1]
DATA = "assets/bin/Data/"
FOCUS = {"BuildEmbeddedContent", "ExternalOfflineServerStep", "ExternalOfflineServerHost",
         "OfflineServerMode", "LocalCommandController", "GamepadSettings", "PcInputSettings",
         "RecipeDescription", "QuestDescription", "ExperienceLevelDescription"}


def split(base, stem):
    prefix = DATA + stem + ".split"
    parts = [n for n in base.namelist() if n.startswith(prefix)]
    return b"".join(base.read(prefix + str(i)) for i in range(len(parts)))


def scripts(objects):
    return {o.path_id: o.read().m_ClassName for o in objects if o.type.name == "MonoScript"}


def main():
    UnityPy.config.FALLBACK_UNITY_VERSION = "6000.3.29f1"
    warnings.filterwarnings("ignore", message=".*fallback.*")
    with ZipFile(ROOT / "artifacts/zombie.survival.craft.z.apk") as base:
        calls = json.loads(base.read(DATA + "RuntimeInitializeOnLoads.json"))["root"]
        print("Registro", [(x["assemblyName"], x["className"], x["methodName"])
                           for x in calls if x["className"] in FOCUS])
        global_types = scripts(UnityPy.load(split(base, "globalgamemanagers.assets")).objects)
        print("MonoScript base", len(global_types), sorted(FOCUS & set(global_types.values())))
    with ZipFile(ROOT / "artifacts/UnityDataAssetPack.apk") as pack:
        indexes = [json.loads(line) for line in (ROOT / ".local/m1/bundles.jsonl").read_text().splitlines()]
        for row in indexes:
            if "MonoScript" in row["classes"]:
                objects = UnityPy.load(pack.read("assets/aa/Android/" + row["file"])).objects
                found = scripts(objects)
                print("MonoScript AA", len(found), sorted(FOCUS & set(found.values())))
        files = [n for n in pack.namelist() if re.fullmatch(DATA + "[a-f0-9]{32}", n)]
        kinds, linked = Counter(), Counter()
        for name in files:
            for obj in UnityPy.load(pack.read(name)).objects:
                kinds[obj.type.name] += 1
                if obj.type.name == "MonoBehaviour":
                    ref = obj.read(check_read=False).m_Script
                    external = obj.assets_file.externals
                    if (0 < ref.m_FileID <= len(external)
                            and external[ref.m_FileID - 1].path == "globalgamemanagers.assets"):
                        linked[global_types.get(ref.m_PathID, "desconhecido")] += 1
        print("Fora de AA", len(files), kinds.total(), kinds["MonoBehaviour"],
              "resolvidos", linked.total(), "foco", sorted(FOCUS & linked.keys()))
        print("Fontes e localização", linked["TMP_FontAsset"], linked["LanguageSourceAsset"])


if __name__ == "__main__":
    main()
