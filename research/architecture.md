# Arquitetura observada na build 600914

> Linha de base da M0. Consulte a [atualização da M1](content-inventory.md) para os resultados posteriores.

A unidade de análise é o conjunto Android local. As referências T seguidas de um número identificam a posição do tipo em `normalized_result.types` do REA. O [procedimento](toolchain.md) permite consultá-las. Nomes de imagens IL2CPP identificam agrupamentos de tipos, independentemente da existência de DLLs físicas no pacote.

## Distribuição e runtime confirmados

| Camada | Evidência | Interpretação permitida |
| --- | --- | --- |
| XAPK | O manifesto externo e o `aapt2` da base concordam em `zombie.survival.craft.z`, 1.55.2, 600914. A base declara minSdk 29 e targetSdk 36. | Identifica o cliente Android estudado. |
| APK base | `assets/bin/Data/globalgamemanagers` contém `6000.3.29f1` a partir do byte 48. Há `ScriptingAssemblies.json` e metadados IL2CPP. | A versão da Unity foi lida diretamente antes de ser fornecida ao Cpp2IL. |
| Split ARM64 | 27 bibliotecas `.so` sob `lib/arm64-v8a/`, incluindo o player, IL2CPP, ENet e componentes Firebase. | A distribuição contém código nativo específico da plataforma. |
| Pack | `assets/aa/settings.json` indica Addressables 3.1.0, alvo Android e catálogo no caminho de runtime. Há `catalog.bin`, `catalog.hash` e 5.080 arquivos `.bundle` em `assets/aa/Android/`. | Há distribuição local substancial. A cobertura de dependências e a disponibilidade de todo o conteúdo permanecem desconhecidas. |

A opção `m_DisableCatalogUpdateOnStart` é falsa. Isso permite considerar atualizações na investigação, sem estabelecer uma requisição obrigatória. A M0 não resolveu as chaves do catálogo nem carregou bundles.

## Binários nativos

O REA identificou ELF64 little-endian, tipo compartilhado, máquina 183 (AArch64) e NDK r27c, build 12479018, nos três arquivos. As notas Android registram o nível da biblioteca. O requisito do aplicativo vem do manifesto.

| Biblioteca | Bytes | API na nota | Imports dinâmicos | Dependências diretas DT_NEEDED |
| --- | ---: | ---: | ---: | --- |
| `libunity.so` | 25.106.672 | 25 | 417 | libmain, libandroid, liblog, libz, libEGL, libmediandk, libm, libdl, libc |
| `libil2cpp.so` | 179.565.504 | 25 | 283 | liblog, libm, libdl, libc |
| `libenet.so` | 45.528 | 21 | 33 | libc, libm, libdl |

O REA informou cobertura completa das tabelas de dependências examinadas. O sufixo `.so` foi omitido na última coluna. A ausência de ENet em DT_NEEDED de IL2CPP não exclui resolução dinâmica. T38059, `ENet.Native`, tem 17 nomes distintos de métodos que correspondem aos exports de ENet, entre 80 nomes exportados. Essa correspondência sustenta a hipótese de integração e não identifica os fluxos que a utilizam.

## Inventário de metadados

`global-metadata.dat` tem 29.781.724 bytes, magic `0xFAB11BAF`, versão 39 e 31 seções. O REA contou **190 imagens, 38.528 tipos, 256.815 métodos**, 156.621 campos, 51.579 propriedades, 3.572 eventos e 240.726 parâmetros. Os totais incluem SDKs, tipos aninhados e tipos gerados. Uma definição de método pode não ter corpo próprio.

| Imagem | Primeiro T | Tipos | Métodos | Namespace ou domínio observado |
| --- | ---: | ---: | ---: | --- |
| Client.dll | 0 | 18.819 | 126.467 | `Assets.Core.Models`, `Assets.Core.Game`, `Assets.Core.Sync`, `Client.Auth` |
| Kefir.Ldoe.Common.Models.dll | 23080 | 1.817 | 8.112 | `Models.Message`, `Models.Entities`, `Models.Rewards` |
| Kefir.Ldoe.Common.LdoeClient.dll | 28049 | 1.083 | 8.248 | `LdoeClient.Network`, `LdoeClient.Models.Battle` |
| Unity.InputSystem.dll | 25927 | 666 | 5.906 | `UnityEngine.InputSystem` |
| Unity.ResourceManager.dll | 33402 | 147 | 980 | `UnityEngine.ResourceManagement` |
| Unity.Addressables.dll | 34607 | 100 | 646 | `UnityEngine.AddressableAssets` |
| LocationGenerator.dll | 36646 | 20 | 110 | `Assets.LocationGenerator`, `LocationGenerator.Jobs` |
| Assembly-CSharp.dll | 36666 | 43 | 208 | Componentes diversos, incluindo `Assets.Core.Game` |
| Kefir.ENetCS.dll | 38035 | 29 | 82 | `ENet`, `ENetCS.NativeStructs` |
| Kefir.Ldoe.TcpClient.dll | 38246 | 5 | 41 | `TcpSocketClient` |
| Kefir.Ldoe.Common.AuthContract.dll | 38410 | 6 | 14 | `AuthContract` |

**Prioridade de leitura.** `Client.dll` concentra quase metade dos tipos e métodos. Investigar somente `Assembly-CSharp.dll` deixaria de fora os principais agrupamentos de domínio. No primeiro, três namespaces de `Assets.Core.Models.DomainSpecificLanguage` se destacam por contagem exata de namespace, sem subnamespaces. São `LocationActions` (358), `Reward` (316) e `Requirement` (280).

**Escopos distintos.** A lista `ScriptingAssemblies.json` tem 269 nomes distintos. A interseção literal com as 190 imagens é 176. Há 93 exclusivos da lista e 14 exclusivos das imagens, incluindo bibliotecas de sistema e `__Generated`. Não há evidência suficiente para atribuir cada diferença a stripping, configuração ou outra etapa do build.

## Relações estruturais

Nas DLLs vazias do Cpp2IL, o REA confirmou as contagens TypeDef e MethodDef de Client, LdoeClient e ENetCS. As tabelas AssemblyRef reconstruídas mostram estas relações selecionadas.

- **Client** tem 72 referências, entre elas Models, LdoeClient, LocationGenerator, InputSystem, Addressables, ResourceManager, Purchasing, Firebase.Analytics, Firebase.Messaging e AndroidJNIModule.
- **LdoeClient** tem nove, incluindo Models, Legacy.Udp, Legacy.Ecs e Legacy.Resource.
- **ENetCS** tem duas, System e mscorlib. O vínculo nominal com o ELF foi conferido separadamente.

Esse recorte sugere coordenação de UI, modelos e serviços no cliente. Não estabelece a direção de chamadas em execução, a existência de um backend embarcado ou o uso de Firebase como armazenamento de progresso. As DLLs PE/CLI AnyCPU foram geradas durante a análise e não caracterizam a plataforma de origem.
