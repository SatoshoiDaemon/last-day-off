# M1 · Arquitetura offline

**Resultado.** O pacote Android 1.55.2 (600914) contém contratos para uso de servidor offline e mecanismos de execução local. A infraestrutura atravessa configuração de build, inicialização e controladores. A hipótese de suporte a diferentes ambientes é mais forte que a de um modo autônomo disponível ao jogador. Não foi demonstrado que a distribuição inicialize um servidor, nem que dispense um.

## Fontes e alcance

Os índices T pertencem ao REA sobre o arquivo original de metadados. A associação a assemblies vem dos intervalos das imagens. O REA leu assinaturas nas DLLs estruturais geradas pelo Cpp2IL e o dnfile leu as relações de herança e implementação. Os dois últimos leitores observam o mesmo produto derivado. Não são duas confirmações independentes dos corpos dos métodos. Ver [procedimento e versões](toolchain.md#m1).

As assinaturas abaixo são resumos de tipos, com nomes de namespace abreviados. A referência por endereço foi mantida como `&`, pois sozinha não distingue a intenção de entrada ou saída. O inventário integral de membros fica privado.

## Cinco componentes prioritários

| Tipo e localização | Base e contratos | Evidência de campos e assinaturas | Interpretação e limite |
| --- | --- | --- | --- |
| T1402 `ExternalOfflineServerHost` · Client.dll · `Client.Manager.ExternalOfflineServer` | Classe estática, base Object, nenhuma interface direta | Porta inteira, host de loopback e configuração em duas strings. Só consta um inicializador estático `.cctor() → void`. | Compatível com parâmetros de uma dependência externa ao processo. O próprio tipo não declara um ciclo de servidor. |
| T414 `ExternalOfflineServerStep` · Client.dll · `Core.Manager.GameLoader.GameLoadSteps` | Deriva de T417 `GameLoadStep`, que implementa T422 `IGameLoadStep` | Sem campos próprios. Construtor com `GameManager` e `GameManagerContext`, dois getters de texto e `OnLoad() → void`. A base contém gerente, contexto e estado de conclusão ou falha. | É uma etapa compatível com o carregador. A lista de etapas efetivamente enfileiradas não foi observada. |
| T36431 `OfflineServerMode` · Utils.dll · `Utils` | Enum com armazenamento Int32, sem interface direta | Alternativas `Internal` e `External`. Sem métodos próprios. T36427 `LaunchSettings` contém um campo desse tipo, além de indicador booleano e ramo de configuração. | Há duas escolhas representadas. O rótulo interno pode designar um ambiente, uma ferramenta ou um serviço no processo. A seleção permanece desconhecida. |
| T18773 `BuildEmbeddedContent` · Client.dll · `Assets.Core.Any.BuildExtensions` | Classe estática, base Object, sem interface direta | Campos para nomes de recursos, dois vetores de bytes e um dicionário de string para vetor de bytes. `SetOfflineServerReferences(byte[]) → void`, `TryGetOfflineServerFile(string, byte[]&) → bool` e consulta booleana de presença. | Há um contrato para fornecer e consultar arquivos. Tipo de arquivo, conteúdo e preenchimento efetivo são incógnitas. |
| T4934 `LocalCommandController` · Client.dll · `Assets.Core.Manager.LocalCommands` | Deriva de T18533 `BaseCoreController`, que implementa `Common.ReactCore.IController` | Possui gerente e modelo T4935. Construtor com gerente. `AddAction(ILocalCommand) → IAwaiter<Unit>`, `Cancel(ILocalCommand) → void` e `Save() → void`. A tentativa genérica recebe comando, função assíncrona e argumento e retorna `IAwaiter<bool>`. | Sustenta coordenação de ações e gravação. Uma ação local pode depender de resposta posterior. |

## Relações verificáveis

- **Carga.** T5043 `GameLoader` mantém uma fila de `IGameLoadStep` e recebe essa interface em `AddLoadStep`. T4393 implementa `IGameManagerContext`. Isso explica a compatibilidade de T414 com a fila, sem demonstrar uma chamada de inclusão.
- **Ambientes.** T36428 `LdoeDevelopOptions` e T36434 `ProductionOptions` derivam de T36432 `Options`. Ambos declaram acessores booleanos para servidor offline. A variante de desenvolvimento também declara um campo de controle específico. Um acessor de produção pode simplesmente devolver uma constante. As DLLs vazias não resolvem essa questão.
- **Inicialização.** O arquivo `RuntimeInitializeOnLoads.json` da base registra `Client / BuildEmbeddedContent.ResetStatics`. Foi a única entrada entre os dez nomes consultados em [bootstrap.py](../scripts/bootstrap.py). É registro de inicialização, sem evidência de execução, preenchimento do dicionário ou seleção do modo.
- **Comandos.** T4392 `GameManager` mantém referências ao controlador local e a `IServerCommandModelController`. T4935 mantém uma lista de T4920 `ILocalCommand`, implementa contratos de modelo e serialização e declara execução no reinício da cena. T4920 também herda um contrato de serialização. T4575 implementa o controlador e o processador de comandos de servidor, contém uma conexão de batalha e declara confirmação e falha. Não se estabeleceu uma passagem automática entre as duas filas, nem que toda operação entre em alguma delas.

## Decisão sobre a natureza da infraestrutura

| Hipótese | Peso atual | O que mudaria a avaliação |
| --- | --- | --- |
| Ferramentas de desenvolvimento e teste compartilham código com o cliente distribuído. | Moderado a forte. Há opções especializadas, uma etapa externa e um registro de inicialização real. | Uma build de teste autorizada que permita comparar a composição das etapas e as fontes de dados. |
| Componentes de produção usam persistência e comandos locais. | Forte para a estrutura compartilhada, indeterminado para execução por operação. | Uma sessão isolada que permita comparar o efeito visível com o estado após reabertura. |
| Existe um servidor completo empacotado e pronto para uso. | Sem confirmação. Não houve correspondência específica no [inventário de conteúdo](content-inventory.md). | Uma implementação identificável com dados presentes e uma execução autorizada que sustente criação e retomada de perfil. |
| O sistema de comandos locais substitui o serviço de jogo. | Fraco. Há modelos paralelos, adaptadores distintos e sinais de conciliação. | Evidência de que ações relevantes chegam a um estado durável sem confirmação externa. |

**Conclusão de escopo.** A combinação de extensões de build e contratos compartilhados merece investigação antes de escolher uma reimplementação integral. A distinção decisiva é entre suporte previsto em código, dados realmente entregues e comportamento efetivo. A M1 confirma o primeiro, verifica parte do segundo e não mediu o terceiro.
