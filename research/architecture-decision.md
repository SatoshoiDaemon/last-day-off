# M2 · Decisão arquitetural para a M3

**Decisão provisória.** Implementar um recorte desktop independente e pequeno, com estado e economia próprios (estratégia 3). Manter a estratégia 1 como instrumento de observação. Reavaliar a 2 se surgir um fluxo oficial e testável. Não há base para comprometer o projeto com o custo da 4.

## Critérios e evidência

Os três objetivos são cumulativos. A execução no Linux precisa permitir interação em desktop. Um perfil novo deve chegar a uma área, progredir e reabrir sem rede. Toda entrada de recursos e XP deve ser rastreável a ações de jogo, sem compras. Uma tela inicial visível satisfaz apenas parte do primeiro objetivo.

A [cronologia](bootstrap-analysis.md) mostra que o cliente chega ao mesmo impedimento com e sem ANR. A [investigação dirigida](offline-runtime.md) não demonstrou servidor utilizável ou acesso aos adaptadores. O [modelo independente](persistence-validation.md) conservou recursos em interrupções de processo e a [interface](desktop-runtime.md) acionou esse modelo no Linux. As estimativas abaixo são julgamentos de engenharia para o escopo descrito. Não há benchmark de gameplay nem orçamento para paridade.

| Estratégia | Viabilidade e cobertura atual | Complexidade, manutenção e dependências | Desempenho, risco e trabalho restante |
| --- | --- | --- | --- |
| 1 · Compatibilidade Android | Alta para instalar e mostrar a carga no desktop. Sem progresso acessível offline. Economia sem compras não demonstrada | Média para manter imagem, KVM, tradução, emulador e dados compatíveis. Revalidar cada atualização | Arranque variável e um ANR. Medir GPU e entradas físicas. Dependeria de suporte oficial para criar perfil offline e para uma economia só de gameplay |
| 2 · Aproveitar capacidades offline disponíveis | Indeterminada. Contratos e registro de carga confirmados. Nenhuma operação autônoma comprovada para reaproveitar | Custo de investigação moderado, integração incerta e acoplada à variante distribuída. Exige modo e dados oficialmente disponíveis, além de um caminho desktop | Desempenho desconhecido. Risco de confundir fila local com autoridade. Exigir prova de criação, retomada, construção e progressão completa sem serviços ou pagamentos |
| 3 · Componentes independentes por etapas | Demonstrada para transações, entrada sintética e reabertura em Linux. Sem mundo jogável completo | Moderada no recorte. Domínio, interface, armazenamento, regras e conteúdo próprios. Permite testes e migração independentes do fornecedor | Sem tradução ARM no protótipo. Custo gráfico por medir. Implementar área, perfil, controles, custos, fontes e desbloqueios locais. Risco de expansão não planejada |
| 4 · Implementação integral independente | Possível em princípio como projeto original de maior escopo. Sem estimativa confiável de cobertura total | Muito alta. Exigiria produção e manutenção de todos os sistemas, conteúdo, ferramentas, balanceamento e compatibilidade de saves | Orçamento gráfico e de conteúdo desconhecido. Projetar toda a experiência desktop, simulação offline e economia. Alto risco de esforço sem benefício medido sobre a estratégia 3 |

Não existe interface de integração confirmada entre o protótipo e o cliente. A estratégia 3 produz um executável próprio, sem injetar componentes no aplicativo, substituir serviços comerciais ou depender de assets proprietários. O resultado será uma experiência original de escopo definido. A M2 não estabeleceu uma forma de colocar o cliente original inteiro offline.

## M3 proposta e critérios de saída

1. **Domínio e estado.** Separar comandos, regras e persistência. Um perfil, uma área explorável, coleta finita, uma transformação, uma construção e um desbloqueio. Dados próprios e esquema versionado. Gravar comando e efeitos em uma transação. Reconstruir o mundo em outro processo.
2. **Economia.** Manter um livro de entradas e saídas por ação, conferir saldo inicial mais ganhos menos consumo e rejeitar saldo negativo, repetição de recompensa e progressão sem pré-requisito. Sem moeda paga, relógio remoto, loja ou rede. Demonstrar que todos os desbloqueios do recorte são atingíveis jogando.
3. **Desktop.** Medir carga, memória e tempos de quadro mediano e p95 em duas resoluções e proporções diferentes. Testar mouse, teclado, preferências após reinício e gamepad se disponível. Separar medição física de eventos sintéticos.
4. **Aceitação.** Repetir os onze cenários da [matriz](runtime-test-matrix.md) no recorte, com rede isolada. Comparar estado e histórico após encerramento normal, interrupção antes e depois de confirmar e repetição do comando. Incluir disco sem espaço e recuperação de uma migração. Registrar falhas e bloqueios separadamente.

**Revisão da decisão.** Um ambiente oficial com criação e retomada offline, ações duráveis e progressão integral sem compras reabre a estratégia 2. Se o recorte falhar em manutenção ou desempenho, medir o gargalo antes de ampliar o escopo. Um projeto integral só deve ser considerado após estimar custo por sistema e demonstrar a necessidade funcional de cada ampliação.
