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

## M1

Execução em 28/12/2026, mesma build 600914. Todos os dados de jogo são locais e correspondem aos dois manifestos de hashes da M0. As ferramentas adicionais foram instaladas em ambiente virtual privado, separado da análise. Nenhum APK ou relatório precisa ser enviado a um serviço.

### Reprodução

Requer REA 7.2.0 e Cpp2IL prévia 21 conforme a M0. A máquina usou uv 0.14.0, CPython 3.13.18, UnityPy 1.25.4 e dnfile 0.18.0. Para preparar as bibliotecas em outra instalação, execute na raiz com as ferramentas disponíveis. Em ambiente isolado é possível usar os mesmos pacotes previamente obtidos.

```bash
set -euo pipefail
umask 077
mkdir -p .local/m1
uv venv --python 3.13 .local/m1/venv
uv pip install --python .local/m1/venv/bin/python UnityPy==1.25.4 dnfile==0.18.0
```

A reprodução a seguir usa apenas arquivos locais. O script de análise imprime um diretório novo e o comando abaixo seleciona o da própria execução. A M1 substitui seus resumos privados na repetição. Preserve uma cópia local se precisar comparar duas execuções.

```bash
set -euo pipefail
umask 077
python scripts/verify.py
bash scripts/analyze.sh > .local/m1/baseline.log 2>&1
out=$(sed -n 's/^Saída privada em //p' .local/m1/baseline.log)
test -d "$out/structural"
bash scripts/m1.sh "$out" > .local/m1/replay.log 2>&1
tail -35 .local/m1/replay.log
```

### Cobertura e limitações

| Ferramenta | Procedimento e resultado nesta máquina | Limite |
| --- | --- | --- |
| REA | Metadados originais para índices e nomes. Depois, `inspect-managed-members` com filtros exatos por tipo nas DLLs, distribuídos em nove recortes de cinco assemblies. 83 tipos, 690 campos e 1.429 métodos, todos com assinaturas decodificadas. | A divisão resolve o tamanho das consultas gerenciadas. O relatório combinado nativo da M0 continua acima do limite. A cobertura completa é relativa à seleção. |
| Cpp2IL | A repetição da M0 gerou 190 DLLs em modo `dll_empty`. | A estrutura reconstruída contém assinaturas e relações. Não sustenta inferência sobre retornos, valores padrão, ordem de chamadas ou código ativo. |
| dnfile | Leitura de TypeDef, Extends e InterfaceImpl sem carregar DLLs. Cruzamento de nomes completos com a seleção REA. | A mesma DLL serve às duas ferramentas. Um pai ou interface genérico não expandido recebe o marcador TypeSpec. |
| UnityPy | Leitura em memória dos 5.080 índices UnityFS sem falha. O leitor usa 6000.3.29f1 como versão alternativa para cabeçalhos que informam 0.0.0, com base no arquivo do player. | Não renderiza os assets, nem comprova compatibilidade de plataforma. Carrega a tabela dos objetos e o contêiner, sem reconstruir toda a lógica serializada. |
| Ghidra | `rea doctor` marcou o provedor como não configurado. `command -v ghidra analyzeHeadless` e a consulta ao gerenciador de pacotes não localizaram a instalação. | Não houve análise pelo Ghidra. Poderia complementar a validação de referências nativas em recortes autorizados. Nenhum resultado de chamada, seleção de variante ou código de produção é atribuído a ele. |

[structure.py](../scripts/structure.py) consulta os grupos offline, comandos, adaptadores, desktop e autoridade. O script verifica os nomes e a cobertura de cada consulta. Para examinar um tipo sem exportar o conjunto completo, por exemplo, use o comando abaixo.

```bash
"${REA:-.local/tools/rea}" inspect-managed-members "$out/structural/Client.dll" \
  --type Assets.Core.Any.BuildExtensions.BuildEmbeddedContent \
  --detail complete --json > .local/m1/embedded.json
```

[catalog.py](../scripts/catalog.py) lê o cabeçalho binário de versão 2, a tabela de pares chave/lista, cadeias de fragmentos e os registros de localização de sete palavras. O layout foi inferido desta amostra e validado por correspondência com o pack. O leitor rejeita formatos, referências de bundle e provedores inesperados. Não é uma implementação universal de Addressables.

[bundles.py](../scripts/bundles.py) lê classes, nomes internos, contêiner e dependências declaradas de cada arquivo em memória. [content.py](../scripts/content.py) verifica cada caminho contra as dependências do catálogo e aplica regras de assunto. O cruzamento é feito com as listas do catálogo. Não reconstrói o grafo completo de referências entre objetos Unity.

[bootstrap.py](../scripts/bootstrap.py) examina os registros de inicialização, o índice MonoScript da base recomposto em memória, o índice de scripts em Addressables e 111 arquivos de dados do pack. A busca dos dez tipos usa nomes simples. A associação a scripts globais usa exclusivamente a referência externa de arquivo e o identificador de objeto, sem considerar a presença de um script prova de execução.

**Repetição.** O processamento inicial por etapas e a execução integrada de [m1.sh](../scripts/m1.sh) coincidiram nas contagens de tabelas, recursos e recortes. Os arquivos derivados, caminhos de assets, nomes de chaves e relatórios brutos ficam em `.local/m1/`. Não há necessidade de executá-los ou versioná-los.

## M2

A M2 reutiliza as referências estruturais de `a9c90ad`. Não é necessário executar de novo a M0 e a M1 para medir o cliente. Ver [ambiente, versões e alternativas](runtime-environment.md) e [marcos da carga](bootstrap-analysis.md).

### Preparação local

Exige Linux x86-64 com KVM acessível, namespaces de usuário e rede, iproute2, util-linux, Bash, GNU coreutils, Python, JDK, REA 7.2.0 e Node 26.13.1. Preparar previamente o SDK com `platform-tools`, `emulator`, `cmdline-tools/latest` e a imagem `system-images;android-36;google_apis;x86_64` rev. 7. Não baixar imagens ou ferramentas pelo laboratório. O roteiro usa `ANDROID_HOME` ou o SDK em `$HOME/Android/Sdk`. Reservar espaço para o disco virtual, snapshot, logs e capturas. Usar somente os APKs locais da linha de base.

```bash
umask 077
mkdir -p .local/m2
python scripts/verify.py
export REA="${REA:-$PWD/.local/tools/rea}"
"$REA" --version
"$REA" doctor > .local/m2/doctor-local.log
sdk=${ANDROID_HOME:-$HOME/Android/Sdk}
"$sdk/emulator/emulator" -version
"$sdk/emulator/emulator" -accel-check
"$sdk/platform-tools/adb" version
unshare -Urn bash -c 'ip link set lo up && ip -br link && ip route && ip -6 route show default'
M2_INTERACTIVE=1 bash scripts/m2_runtime.sh
```

### Roteiro e evidência privada

[m2_runtime.sh](../scripts/m2_runtime.sh) repete a verificação, cria um diretório distinto em `.local/m2/`, separa rede e HOME, cria o AVD, verifica a ABI, salva o snapshot, instala os três APKs e chama [m2_trace.sh](../scripts/m2_trace.sh) duas vezes. Na conclusão normal restaura o snapshot e testa o estado do Android antes de encerrar. Se uma etapa abortar, o encerramento tenta desligar emulador e ADB. Descartar o diretório dessa tentativa após revisar as evidências. Não pressupor restauração em uma execução abortada.

O REA inspeciona dispositivo, pacote, janela e tela. Seu comando de abertura é usado na primeira execução. O retorno de timeout fica registrado para confronto com o PID. A segunda abertura usa a atividade resolvida pelo Android após `stop-adb-app`. Os alvos de captura são retorno do disparo e 15, 45, 90 e 150 s, mais 240 e 360 s na primeira. Cada marca tem o instante real no host. O REA limita a consulta principal a 250 linhas. ADB guarda buffers mais amplos em paralelo. Examine os erros e arquivos efetivamente produzidos antes de interpretar um retorno vazio.

Com `M2_INTERACTIVE=1`, revisar cada captura privada no caminho mostrado. Enter prossegue sem interagir. Somente na mesma geometria e com a opção visível, `immersive` dispensa o tutorial do sistema e `wait` escolhe aguardar no ANR. Depois do redimensionamento, o roteiro oferece separadamente Tab, mouse e toque sobre o botão de fechar do aviso observado. Confirmar apenas se esse mesmo diálogo estiver visível no mesmo ponto. Uma mudança no quadro pode cancelar a tentativa. Não aceitar outros diálogos, iniciar sessão ou alterar validações. Sem a variável, não há essas entradas e avisos do Android podem ocultar o cliente.

**Diferença entre medição e roteiro.** A execução registrada foi assistida, com comandos por etapa dentro do namespace. Na abertura limpa o primeiro coletor interrompeu ao receber o timeout. As capturas e consultas foram retomadas manualmente. Na reabertura houve amostras automáticas até 45 s e complementação manual. O roteiro consolidado inclui tratamento do timeout, mais marcas e controles de entrada. O trecho consolidado até a criação do AVD foi reexecutado com sucesso. O avdmanager avisou que não encontrou devices.xml na imagem, mas gerou o perfil com as dimensões esperadas. A sequência integral não foi repetida de ponta a ponta. Os tempos e a janela dos buffers mudam entre execuções.

Para reproduzir os agregados, definir `lab` com o diretório privado informado pelo roteiro. Na sessão M2 original foi usado o diretório abaixo.

```bash
lab=.local/m2/lab
python scripts/m2_signals.py "$lab/cold/complete.log"
python scripts/m2_signals.py "$lab/restart/complete.log"
```

[m2_signals.py](../scripts/m2_signals.py) requer um início do processo principal por arquivo em formato `threadtime`, com buffers main, system, crash e events. Se houver rotação, conferir também o fluxo contínuo `device.log`. Não somar buffers sobrepostos. No ensaio, as telas decisivas foram `cold/late.png` e `restart/late.png`. As consultas de memória tardias ficaram em `late.mem` nas respectivas pastas. Os nomes das capturas automáticas seguem as marcas de tempo. Manter todo esse material privado.

### Testes independentes

Sem APK ou SDK, usar Python com SQLite e, para a janela, Tk, Xvfb, xauth e xvfb-run. As tabelas e preferências temporárias ficam em diretórios privados descartados pelos testes.

```bash
unshare -Urn python scripts/m2_model.py
unshare -Urn xvfb-run -a -s '-screen 0 1600x1000x24' python -B scripts/m2_desktop.py
```

Conferir as [invariantes de persistência](persistence-validation.md) e as [limitações de entrada](desktop-runtime.md). O modelo encerra apenas seus processos filhos de teste. Falha de qualquer invariante interrompe o ensaio.
