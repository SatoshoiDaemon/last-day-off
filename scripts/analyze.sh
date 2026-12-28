#!/usr/bin/env bash
# Apenas leitura da amostra. A instalação das ferramentas é uma etapa separada.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
rea=${REA:-.local/tools/rea}
cpp=.local/tools/Cpp2IL
data=artifacts/analysis
echo "526998e593c52c029c5a6215c5c6c9f9d963706bfc409fc9ff80a95c4c500349  $cpp" | sha256sum -c -
sha256sum -c research/analysis.sha256
sha256sum -c research/checksums.sha256
out=$(mktemp -d .local/m0.XXXXXXXX)
echo "Saída privada em $out"
"$rea" --version
"$rea" inspect-il2cpp-metadata "$data/global-metadata.dat" --detail complete --json > "$out/metadata.json"
for lib in libenet libil2cpp libunity; do
    "$rea" inspect-elf-notes "$data/$lib.so" --max-file-bytes 200000000 --json > "$out/$lib.notes.json"
    "$rea" inspect-elf-dependencies "$data/$lib.so" --max-file-bytes 200000000 --detail complete --json > "$out/$lib.deps.json"
done
"$rea" inspect-native-exports "$data/libenet.so" --detail complete --json > "$out/enet.json"
"$cpp" --force-binary-path "$data/libil2cpp.so" --force-metadata-path "$data/global-metadata.dat" \
    --force-unity-version 6000.3.29f1 --output-as dll_empty --output-to "$out/structural" > "$out/cpp2il.log" 2>&1
for assembly in Client Kefir.Ldoe.Common.LdoeClient Kefir.ENetCS; do
    "$rea" inspect-managed-artifact "$out/structural/$assembly.dll" --detail complete --json > "$out/$assembly.json"
done
python scripts/inventory.py "$out"
