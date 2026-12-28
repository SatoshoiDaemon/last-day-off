# M1 · Mapa de dependências

Build 600914. As relações abaixo significam campo tipado, assinatura, interface implementada ou referência de catálogo. A M1 não recuperou um grafo de chamadas. A metodologia e os limites estão no [procedimento](toolchain.md#m1).

## Fronteiras de execução

| Fronteira | Evidência estática | O que pode depender de serviço externo | Prioridade de confirmação |
| --- | --- | --- | --- |
| Plataforma e processo | Player ARM64, JNI e dependências Android da [M0](architecture.md). T4392 deriva de MonoBehaviour. | Serviços do sistema e plugins da plataforma. Não implicam internet por si. | Alta para execução desktop. |
| Carga e identidade | T400, T428 e T449 descrevem autenticação, jogador e sincronização. T4393 expõe dados iniciais e informações de conexão. | Criação do primeiro perfil, obtenção de dados iniciais e estabelecimento de sessão. | Crítica. Comparar primeira abertura e retomada sem dados reais. |
| Conteúdo | 5.080 bundles locais e referências resolvidas no [catálogo](content-inventory.md). T18773 permite receber vetores de bytes separadamente. | Configuração, referências de domínio e atualizações externas ao catálogo. | Crítica. Identificar origem de dados que não têm representação demonstrada no pack. |
| Comandos e persistência | T4392 referencia os dois controladores. T4575 contém uma conexão, um modelo de usuário e recursos de versão. T4454 mantém dados locais e remotos. | Confirmação, resolução de divergências e versão aceita de progresso. | Crítica. Medir o que sobrevive à reabertura. |
| Transporte | T2881 expõe HTTP, T28243 UDP, T38250 comunicação de socket e T38059 símbolos coincidentes com ENet. | Troca de mensagens, conexão a batalhas e funções cooperativas. | Alta. Nenhuma biblioteca foi vinculada a toda a campanha. |
| Relógio e operações contínuas | T428 indica tempo do servidor, T17839 consulta eventos ativos e T6039 contém expiração. | Calendário, disponibilidade de eventos e limites temporais. | Alta para progressão longa. Não ficou demonstrada uma única fonte de tempo. |
| Loja e serviços comerciais | T4488, T4587, T4599, T23328 e Unity.Purchasing. Comandos nomeados para anúncios também aparecem. | Intenções de compra e validações comerciais. | Fora da economia desejada. Descobrir se existem pré-requisitos de progressão sem alternativa de jogo. |
| Telemetria, mensagens e terceiros | Firebase, Crashlytics, Analytics, Messaging e outras integrações empacotadas. | Diagnóstico, notificações, métricas e possivelmente identidade. | Necessidade para iniciar indeterminada. A presença de Firebase Database nativo não identifica o repositório de saves. |

## Quatro interfaces com implementações alternativas

A maior mudança em relação à M0 é a confirmação das relações InterfaceImpl nas DLLs estruturais, conferidas com assinaturas pelo REA. Todos estes tipos estão em Client.dll.

| Contrato | Implementações identificadas | Operação representativa e implicação |
| --- | --- | --- |
| T6002 `IServerRecipeAdapter` | T6004 `ServerRecipeAdapter`, T6006 `VoidServerRecipeAdapter` | T6000 tem campo desse contrato. `CraftOnServer` recebe contexto e texto e retorna um resultado assíncrono com duas alternativas. |
| T7717 `IServerWorkbenchAdapter` | T7731 `ServerWorkbenchAdapter`, T7737 `VoidServerWorkbenchAdapter` | Início, parada, sincronização e verificação de conclusão aparecem separados. Há mais de uma decisão além do ato inicial de fabricar. |
| T7920 `IServerBuildingAdapter` | T7928 `ServerBuildingAdapter`, T7935 `VoidServerAdapter` | Colocação, deslocamento, remoção e melhoria compartilham uma interface de integração. |
| T7083 `IServerLocationAdapter` | T7082 `CoopServerLocationAdapter`, T7085 `VoidServerLocationAdapter` | A entrada recebe um gerente de requisições. A variante cooperativa sugere diferenças por contexto de jogo. |

**Limite comum.** O prefixo `Void` pode indicar operação vazia, indisponibilidade, comportamento padrão ou outro tratamento. Nenhuma das quatro duplas demonstra simulação completa, sucesso, seleção em produção ou funcionamento sem rede. O teste discriminante é observar, em ambiente autorizado, o contexto escolhido e o resultado após uma transição e uma reabertura.

## Dependências entre decisões

1. Uma tela inicial carregada só estabelece que parte da apresentação está disponível. Registrar separadamente perfil criado, área acessível e ação consolidada.
2. Se a carga falhar antes do primeiro estado jogável, preservar a incerteza sobre operações posteriores. Não atribuir o bloqueio a uma biblioteca sem evidência específica.
3. Se uma ação sobreviver ao reinício, registrar versão, contexto e duração. A observação mostraria persistência naquela condição, sem provar autoridade permanente ou validade em outros modos.
4. Se faltarem dados essenciais, comparar o custo de especificar apenas esse domínio com o de construir um núcleo próprio. A [matriz de autoridade](authority-matrix.md) define as questões por operação.
