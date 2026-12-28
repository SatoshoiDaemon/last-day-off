# Mapa de subsistemas

> Linha de base da M0. Consulte a [atualização da M1](authority-matrix.md) para os resultados posteriores.

Os identificadores T remetem aos [metadados da M0](architecture.md). A segunda coluna registra declarações observadas. A terceira destaca hipóteses ou decisões de projeto que ainda exigem teste. A classificação é funcional e pode atravessar assemblies.

| Área | Evidência confirmada | Hipótese ou questão em aberto |
| --- | --- | --- |
| Inicialização e identidade | `Core.Manager.GameLoader.GameLoadSteps` inclui autenticação (T400), carga de jogador (T428), pagamentos (T434) e espera de sincronização (T449). `Client.Auth.Session.GameSession` é T1764. | Pode haver pré-condições distintas para perfis novos e já existentes. A ordem numérica dos tipos não é ordem de execução. |
| Gameplay e mundo | `BattleController` T13268, `Inventory` T7000, `RecipeDescription` T6000 e `Assets.LocationGenerator.Generator` T36661. `LdoeClient.Models.Battle.BattleModel` T28776 declara eventos de início e desconexão. | Simulação, apresentação e estado sincronizado podem coexistir. O gerador não demonstra que todas as zonas são definidas localmente. |
| Persistência | `Assets.Core.Manager.PlayerLoader` T4454 declara `ReadServerSave`, `ResolveSave` e `SelectNewestSave`. T4473–4475 nomeiam tarefas de save, comandos locais e patch. T4414 e T4465 declaram `ForceSaveAndWaitServerAck`. | Há sinais de conciliação entre cópias. Não se conhece o critério de escolha, o que fica durável sem confirmação ou se os comandos são reaplicáveis. |
| Interface e entrada | `CraftDialog` T17961, `ExperienceController` T15138, `InputRebinder` T488 e `ShortcutsManager` T13624. `Unity.InputSystem`, UI e UIElements aparecem nas referências de Client. | Separar feedback visual da mutação de estado. A barra de experiência não prova onde se concede XP. Ver [desktop](desktop-feasibility.md). |
| Recursos de conteúdo | `Assets.Core.Any.Addressable` inclui `BundleLoader` T18797, `IAddressableLoader` T18798 e `LocationAddressablePreLoader` T18803. Catálogo local e bundles Android no pack. | Pré-carga por local é plausível. Dependências, atualização, configuração e compatibilidade desktop precisam de comprovação separada. |
| Comunicação | T2881 `UnityHttpTransport`, T5156 `BtlConnection`, T28234 `NetworkClientHost`, T28243 `UdpWrapper`, T38250 `TcpSocketPeer` e T38059 `ENet.Native`. Firebase inclui Auth, Messaging, Analytics e Crashlytics. | Existem várias abstrações de transporte. O caminho de cada ação, a frequência das trocas e a necessidade de cada SDK estão indeterminados. |
| Economia | T5855 `ShopModel`, T4488 `TransactionManager`, T8144 `TransactionModel`, T23586 `Models.Model.Transaction` e Unity.Purchasing. T4915 e T4918 referem comandos associados a anúncios. | Há superfícies de monetização. Não se conhece a dependência econômica de cada recompensa. No protótipo, toda concessão terá origem em ações de jogo. |
| Progressão | T5902 `ExperienceLevelDescription` declara quantidade, recompensa e requisito. T6039 e T6046 descrevem missões. T10793 `Reward`, T10897 `ExperienceRewardResult` e T11158 `LevelRequirement` indicam regras e resultados distintos. | O conjunto sugere regras orientadas por dados. Fórmulas, critérios de validação e tabelas completas não foram demonstrados. |

## Três cruzamentos úteis

1. **Fabricação.** A interface T17961, o inventário T7000 e a receita T6000 são pontos de observação distintos. A receita declara `Check`, `Make` e `get_IsRequireServerCheck`. A presença dos três métodos deixa aberta a possibilidade de validação seletiva. Nenhum deles informa quais receitas a exigem.
2. **Salvamento.** T4934 e T4935 agrupam comandos locais, T4474 nomeia um arquivo de comandos e T4610 uma requisição de save por socket. Essa combinação justifica testar durabilidade e duplicação de ações. A sequência real não foi traçada.
3. **Tempo e recompensas.** T12109 expõe atualização visual de energia e temporizador. T428 declara `InitServerTs`. Não se comprovou que esse relógio rege energia ou expiração. O projeto independente precisa especificar o comportamento quando o relógio local retrocede.

Para repetir a inspeção, passe os números sem o prefixo T a [inventory.py](../scripts/inventory.py), por exemplo `python scripts/inventory.py "$out" 4454 4465 6000 5902`. As listas completas permanecem privadas.
