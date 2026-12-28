# M0 · Relatório técnico de descoberta

> Linha de base da M0. Consulte a [atualização da M1](m1-findings.md) para os resultados posteriores.

**28 de dezembro de 2026 · Last Day on Earth: Survival 1.55.2 · build 600914**

**Recomendação.** Prosseguir com uma prova de conceito desktop independente, limitada a uma sessão local com progressão persistente. Não planejar o projeto com base na disponibilidade de um servidor offline embarcado, de um player desktop ou de código-fonte recuperado. Nenhum dos três foi demonstrado.

## Evidências confirmadas

| ID | Resultado | Como verificar |
| --- | --- | --- |
| E1 | Oito hashes conferem. Cinco membros do XAPK coincidem com o disco, os CRCs passam e as quatro extrações coincidem com as entradas dos APKs. Os três APKs têm assinaturas válidas com o mesmo certificado. | [Integridade e limites de procedência](toolchain.md) |
| E2 | Unity **6000.3.29f1** confirmada no cabeçalho de dados. Player e bibliotecas examinados são Android ARM64, NDK r27c. A distribuição contém 5.080 bundles Android e catálogo Addressables 3.1.0. | [Distribuição e dependências ELF](architecture.md) |
| E3 | REA 7.2.0 leu v39 com 190 imagens, 38.528 tipos e 256.815 métodos. Cpp2IL prévia 21 processou o ELF e os metadados e emitiu 190 DLLs vazias. | [Comandos e reprodução](toolchain.md) |
| E4 | Client concentra 18.819 tipos. Modelos, transporte, UI, recursos, compras e progressão têm agrupamentos identificáveis. Os 17 nomes distintos de métodos de `ENet.Native` coincidem com exports do ELF. | [Inventário](architecture.md) e [subsistemas](subsystems.md) |
| E5 | Há interface específica de PC em dois controladores de jogo, 25 tipos em namespaces de diálogos PC e opções de tela e entrada. | [Evidência desktop](desktop-feasibility.md), T11990, T13276 e T16394 |
| E6 | Existem classificações de servidor offline, opções por ambiente e uma interface para consultar arquivos incorporados. Também há referências a leitura de save remoto, confirmação pelo servidor e verificação de receitas. | [Evidência offline](offline-feasibility.md), T414, T1402, T18773, T36431, T4454, T4465 e T6000 |

## Hipóteses e incógnitas

| Hipótese | Força e justificativa | O que permitiria decidir |
| --- | --- | --- |
| O código contempla mais de um alvo de apresentação. | Forte para a intenção de projeto, por E5. | Um player desktop autorizado ou observação da seleção de interface em ambiente de teste. Não se determinou se houve lançamento. |
| Parte do estado local é conciliada com uma fonte remota. | Plausível por E6. A seleção de saves e o vocabulário de confirmação sustentam a hipótese. | Comparar início frio, reabertura e durabilidade de ações em teste isolado. Não se conhece a autoridade por operação. |
| Há infraestrutura opcional para servidores de teste. | Plausível pelas opções e referências incorporáveis. | Evidência de conteúdo efetivamente incluído e de execução autorizada. O nome de um modo não confirma sua disponibilidade. |
| O pack basta para uma sessão sem conexão. | Em aberto. E2 confirma volume e alvo, sem demonstrar completude. | Resolver as dependências de uma área e identificar recursos ou configurações ausentes. |
| Uma economia exclusivamente por jogo é sustentável. | Viável como projeto próprio de pequeno escopo. O balanceamento permanece em aberto. | Simular fontes, gastos, limites e pré-requisitos. Medir tempo até o primeiro desbloqueio e detectar bloqueios sem rota gratuita. |

## Obstáculos que afetam a decisão

- **Limites das ferramentas.** O relatório REA conjunto ultrapassou 64 MiB, e o pack excedeu o teto do leitor de assinaturas. A análise separada e a verificação com Cpp2IL e apksigner cobriram estrutura e integridade. Permanecem sem validação os vínculos individuais de métodos nativos.
- **Plataforma.** A ABI, as dependências Android e o alvo dos recursos impedem tratar os arquivos como um build desktop pronto. Metadados e DLLs estruturais não fornecem comportamento executável equivalente.
- **Estado e conteúdo.** Sem executar o jogo, não se mediram dependências obrigatórias de identidade, tempo, sincronização, disponibilidade de recursos ou pagamentos. Não há base para estimar equivalência funcional completa ou prazo de produção.

## Próximas milestones propostas

| Marco | Trabalho | Critério de saída |
| --- | --- | --- |
| M1 · Limites de dependência | Mapear carga, área, inventário, fabricação e save. Separar referências de conteúdo de arquivos presentes. Usar somente amostras locais e, se disponíveis, testes isolados autorizados. | Matriz por operação com evidência, dependências locais, dependências externas observadas ou desconhecidas e primeiro bloqueio. |
| M2 · Sessão desktop própria | Criar área e recursos originais, perfil local, entrada por teclado e mouse, coleta, fabricação, XP e save transacional. | Uma instalação limpa conclui o ciclo sem rede e retoma o mesmo estado. Interrupção e repetição não duplicam itens. |
| M3 · Economia e robustez | Definir custos e recompensas próprios, simular progressão, migração de save e variações de tempo. | Cada objetivo obrigatório tem uma rota jogável sem pagamento, anúncio ou serviço externo. Nenhum cenário de teste produz saldo negativo ou perda silenciosa. |

M1 pode reduzir incertezas do estudo. M2 pode começar com dados sintéticos independentemente da existência de um modo offline no cliente. A M0 termina na análise estática e na definição desses critérios.
