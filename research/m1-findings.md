# M1 · Arquitetura offline e dependências

**Last Day on Earth: Survival 1.55.2, build 600914 · Android ARM64 · 28/12/2026**

**Decisão.** Manter aberta a possibilidade de suporte offline existente. Antes de dimensionar uma implementação independente, verificar se o cliente consegue obter um estado inicial e retomá-lo sem rede em ambiente autorizado. O catálogo local fecha sobre os bundles examinados. O primeiro risco ainda sem resposta é a origem das referências de domínio e do perfil, seguida pela consolidação do progresso.

## O que mudou desde a M0

| Achado | Confiança e consequência |
| --- | --- |
| [Arquitetura offline](offline-architecture.md) | Confirmados o contrato de etapa, a opção de modo, um repositório de bytes e o registro de reinicialização de estado estático. As opções de produção e desenvolvimento compartilham a superfície offline. A ativação e o fornecimento dos dados permanecem desconhecidos. |
| [Dependências](dependency-map.md) | Quatro contratos têm implementações alternativas para receita, bancada, construção e entrada em local. É plausível que o contexto mude o tratamento da ação. Nenhuma alternativa foi comprovada como implementação offline funcional. |
| [Conteúdo](content-inventory.md) | Os 5.080 bundles foram lidos. Todos os 31.549 registros de recurso encontraram um contêiner entre suas dependências. O inventário contém 18 cenas e 24.312 caminhos distintos no catálogo. Não foi identificada uma tabela completa de regras ou um serviço de jogo utilizável. |
| [Autoridade](authority-matrix.md) | Nove das 11 famílias exibem sinais de arquitetura híbrida. Para experiência e progressão geral, a classificação ficou indeterminada. Não se atribuiu autoridade exclusiva a partir de um modelo, uma classe ou uma mensagem. |
| [Desktop](desktop-architecture.md) | Cinco prefabs específicos de PC, um recurso de gamepad e um diálogo de teclado estão fisicamente presentes. A entrega local continua sendo Android. |
| [Ferramentas](toolchain.md#m1) | Nove relatórios REA por assembly e subsistema cobriram 83 tipos, 690 campos e 1.429 métodos. UnityPy e um leitor do catálogo permitiram verificar presença física sem publicar os assets. |

## Três perguntas que a análise estática não resolve

1. **De onde vêm os dados iniciais?** O registro de limpeza de estado e os métodos que aceitam bytes não informam se há dados de servidor incorporados, arquivos auxiliares de teste ou recursos fornecidos em execução.
2. **Que efeito persiste?** Uma fila local pode guardar apenas uma intenção. O cliente dispõe de estruturas para versões locais e remotas. Faltam evidências sobre seleção de versão, rejeição e reabertura.
3. **Qual é o contexto ativo?** Componentes de PC e adaptadores alternativos podem permanecer disponíveis para outras variantes. Nem seleção em produção nem execução de um servidor foram observadas.

## Estratégia para a próxima milestone

| Observação em teste autorizado | Consequência para a estratégia |
| --- | --- |
| Perfil novo e retomada funcionam sem rede | Documentar o alcance por modo e por operação antes de propor substituições. Avaliar desktop separadamente. |
| Apenas um perfil de teste existente abre | Investigar a dependência de provisionamento e separar conteúdo em cache de progresso durável. Não concluir que existe um modo autônomo. |
| A área abre, mas algumas ações se perdem | Delimitar as operações que exigem confirmação. Priorizar uma prova independente dessas regras, com dados sintéticos. |
| A carga exige um serviço real ou não existe ambiente autorizado | Encerrar o cenário nesse limite. Validar um recorte próprio de perfil, inventário e fabricação em desktop, sem reproduzir serviços ou dados privados. |

**M2 proposta.** Registrar uma matriz de início frio e retomada, disponibilidade da área, fabricação, construção e reabertura após encerramento. Em experimento próprio, comparar estoque, XP e desbloqueios antes e depois de uma interrupção. Para a economia por progressão, a primeira evidência de viabilidade será um objetivo alcançável sem compras, anúncios ou serviços e sem duplicar a recompensa ao reabrir. A M1 não demonstrou a completude ou o equilíbrio da economia existente.

**Escopo realizado.** Análise local e estática. Sem execução do cliente, acesso a serviços de jogo, teste de contas ou alteração dos originais. Somente documentação, hashes e ferramentas próprias entram no Git.
