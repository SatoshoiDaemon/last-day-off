# Procedimento reproduzível da M0

Execução de 28/12/2026 em Linux x86-64. Todos os caminhos partem da raiz do repositório. O único download de análise foi o executável da ferramenta Cpp2IL. Não se obtiveram amostras externas nem se executou o cliente. Os comandos de instalação abaixo podem ser separados da análise para trabalhar sem rede.

## 1. Ferramentas

| Ferramenta | Versão observada e uso |
| --- | --- |
| REA | `rea-agents` 7.2.0 via MCP e CLI, Node 26.13.1. `doctor` retornou `healthy` e `environment_healthy` verdadeiros. |
| Cpp2IL | `2022.1.0-pre-release.21+58fc404ac503f4e512055cafc48c03088fc6e224`, Linux x64, plugin embutido, formato `dll_empty`. |
| Android SDK Build Tools | 36.0.0, `aapt2` 2.20-13193326 e `apksigner` 0.9, OpenJDK 27. |
| Utilitários | Python 3.15.3 com biblioteca padrão, GNU coreutils 9.12, Git 2.56.0, GitHub CLI 2.105.0. |

O REA já atendia pelo MCP. O comando não estava no PATH do shell. Nesta máquina, `.local/tools/rea` aponta para a instalação do cache npm. Em caso de limpeza do cache, reinstale a versão fixada ou informe o caminho do CLI em `REA`. A [prévia 21 do Cpp2IL](https://github.com/SamboyCoding/Cpp2IL/releases/tag/2022.1.0-pre-release.21) declara suporte à v39 em LibCpp2IL. O binário publicado funcionou sem instalar o SDK .NET.

Em uma instalação nova, com acesso aos distribuidores das ferramentas, use os comandos abaixo. Não é necessário repetir o download no ambiente preparado.

```bash
set -e
umask 077
mkdir -p .local/tools
npm install --prefix .local/rea --no-audit --no-fund rea-agents@7.2.0
export REA="$PWD/.local/rea/node_modules/.bin/rea"
"$REA" --version
"$REA" doctor
gh release download 2022.1.0-pre-release.21 -R SamboyCoding/Cpp2IL \
  -p Cpp2IL-2022.1.0-pre-release.21-Linux -O .local/tools/Cpp2IL
echo '526998e593c52c029c5a6215c5c6c9f9d963706bfc409fc9ff80a95c4c500349  .local/tools/Cpp2IL' | sha256sum -c -
chmod 700 .local/tools/Cpp2IL
.local/tools/Cpp2IL --list-output-formats
```

## 2. Integridade e identidade

O [manifesto original de hashes](checksums.sha256) cobre o XAPK e três APKs. O [manifesto das extrações](analysis.sha256) foi criado nesta etapa e conferido contra os membros internos dos APKs. Os arquivos de entrada devem conservar os nomes dos manifestos, com `icon.png` e `manifest.json` também em `artifacts/`.

```bash
python scripts/verify.py
bt="${ANDROID_HOME:-$HOME/Android/Sdk}/build-tools/36.0.0"
"$bt/aapt2" dump badging artifacts/zombie.survival.craft.z.apk | head -4
for apk in artifacts/*.apk; do
  "$bt/apksigner" verify --verbose --print-certs "$apk" || exit 1
done
```

[verify.py](../scripts/verify.py) exige os oito SHA-256, lê os cinco membros do XAPK até o fim, compara os respectivos hashes com o disco, testa CRC dos três ZIPs e confirma as quatro extrações. A leitura em fluxo evita gravar cópias de assets. Resultado desta amostra, sem divergências.

| APK | Entradas testadas | Extrações verificadas | Esquemas marcados válidos pelo apksigner |
| --- | ---: | --- | --- |
| Base | 2.624 | Metadados em `assets/bin/Data/Managed/Metadata/` | v3 |
| ARM64 | 29 | `libunity.so`, `libil2cpp.so`, `libenet.so` em `lib/arm64-v8a/` | v3 |
| UnityDataAssetPack | 5.211 | Nenhuma extração de referência | v1, v2 e v3 |

Os três retornaram código 0, um signatário e o mesmo SHA-256 de certificado, `0809610b34e143abc785d5f9fbebc4a41d45e3fece9b23c64d14a98018c3c09e`. Sem uma impressão digital oficial independente, a identidade editorial fica em aberto. Os hashes atestam consistência com a amostra local.

O REA `inspect_apk_signature` identificou declarações v2 e v3 na base e no split ARM64. Essa operação não valida assinaturas. O teto de 536.870.912 bytes excluiu o pack de 1.062.616.215 bytes. Por isso foi aplicado o verificador Android a todos. Declaração presente e esquema efetivamente verificado são medidas diferentes.

## 3. Análise estática

```bash
bash scripts/analyze.sh
# Use o caminho privado impresso na execução, por exemplo em uma variável.
out=$(ls -dt .local/m0.*/ | head -1)
python scripts/inventory.py "$out" 414 1402 36431 4454 6000 16394
```

[analyze.sh](../scripts/analyze.sh) confere os hashes, cria uma saída privada por execução e chama o REA para metadados, notas ELF, dependências, exports de ENet e estrutura gerenciada de três DLLs. [inventory.py](../scripts/inventory.py) cruza as imagens, os tipos e as declarações com o inventário da Unity. Os números passados como argumentos são índices de tipo de base zero, válidos apenas nesta versão. Não compartilhe o JSON bruto, que inclui literais.

Equivalentes centrais da execução, com um diretório de saída novo e o CLI local.

```bash
umask 077
out=$(mktemp -d .local/manual.XXXXXXXX)
data=artifacts/analysis
"${REA:-.local/tools/rea}" inspect-il2cpp-metadata "$data/global-metadata.dat" \
  --detail complete --json > "$out/metadata.json"
.local/tools/Cpp2IL --force-binary-path "$data/libil2cpp.so" \
  --force-metadata-path "$data/global-metadata.dat" --force-unity-version 6000.3.29f1 \
  --output-as dll_empty --output-to "$out/structural"
```

**Limite do REA.** Pelo MCP, `inspect_il2cpp_metadata` com `binary_path` esgotou a estimativa inicial de 1 GiB do índice de ponteiros. Com `max_native_index_bytes=4294967296`, o relatório conjunto excedeu o máximo de 67.108.864 bytes mesmo em modo resumo. A consulta só dos metadados funcionou integralmente. Nenhum vínculo individual de endereço foi validado por esse relatório.

**Contraprova estrutural.** O Cpp2IL reconheceu v39 e ELF, localizou os registros de código e metadados, processou 256.815 definições de método e emitiu 190 DLLs em duas execuções bem-sucedidas. O conjunto de nomes coincidiu com o REA ao remover a extensão `.dll`, inclusive para `__Generated`. Comparar tabelas e nomes é mais útil do que comparar hashes de DLLs regeneradas. Não houve recuperação de IL original, inspeção dinâmica ou validação de execução de métodos.
