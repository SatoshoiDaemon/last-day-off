"""Verifica a amostra M0 sem instalar APKs nem extrair os seus recursos."""
from hashlib import file_digest
import json
from pathlib import Path
from struct import unpack
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts"
BASE = "zombie.survival.craft.z.apk"
ARM = "config.arm64_v8a.apk"
PACK = "UnityDataAssetPack.apk"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(stream):
    return file_digest(stream, "sha256").hexdigest()


def main():
    expected = {}
    for name in ("checksums", "analysis"):
        for line in (ROOT / "research" / (name + ".sha256")).read_text().splitlines():
            sha, path = line.split(maxsplit=1)
            with (ROOT / path).open("rb") as stream:
                check(digest(stream) == sha, f"SHA-256 divergente em {path}")
            expected[Path(path).name] = sha
    check(len(expected) == 8, "Referências incompletas")
    print("SHA-256 OK", len(expected))
    xapk, = [name for name in expected if name.endswith(".xapk")]
    with ZipFile(ART / xapk) as archive:
        names = archive.namelist()
        check(len(names) == len(set(names)) and set(names) ==
              {BASE, ARM, PACK, "icon.png", "manifest.json"}, "XAPK inesperado")
        for name in names:
            with archive.open(name) as member, (ART / name).open("rb") as local:
                check(digest(member) == digest(local), f"XAPK diverge em {name}")
        print("XAPK ↔ disco OK", len(names))
    extracts = {BASE: ["assets/bin/Data/Managed/Metadata/global-metadata.dat"],
                ARM: ["lib/arm64-v8a/" + lib + ".so"
                      for lib in ("libenet", "libil2cpp", "libunity")], PACK: []}
    for apk, paths in extracts.items():
        with ZipFile(ART / apk) as archive:
            check(archive.testzip() is None, f"CRC inválido em {apk}")
            for path in paths:
                with archive.open(path) as member:
                    check(digest(member) == expected[Path(path).name], path)
            print(apk, len(archive.infolist()), "entradas OK,", len(paths), "extrações OK")
            if apk == BASE:
                with archive.open("assets/bin/Data/globalgamemanagers") as data:
                    version = data.read(80)[48:].split(b"\0")[0]
                check(version == b"6000.3.29f1", "Versão Unity inesperada")
                print("Unity", version.decode())
            if apk == PACK:
                settings = json.loads(archive.read("assets/aa/settings.json"))
                print("Addressables", settings["m_AddressablesVersion"], settings["m_buildTarget"],
                      "bundles", sum(n.startswith("assets/aa/Android/") and n.endswith(".bundle")
                                     for n in archive.namelist()))
                print("Atualização no início desabilitada?", settings["m_DisableCatalogUpdateOnStart"])
                print("Catálogo local", "assets/aa/catalog.bin" in archive.namelist())
    with (ART / "analysis/global-metadata.dat").open("rb") as data:
        check(unpack("<II", data.read(8)) == (0xFAB11BAF, 39), "Cabeçalho inesperado")
    print("IL2CPP 0xFAB11BAF v39 OK")


if __name__ == "__main__":
    main()
