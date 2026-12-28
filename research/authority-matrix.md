# M1 · Matriz de autoridade e persistência

**Classificação estrutural da build 600914.** Local significa que o efeito delimitado só tem suporte local identificado. Remoto exige evidência de que o serviço decide o efeito. Híbrido significa coexistência de estruturas de estado ou cálculo no cliente e de contratos externos para aquela família de ações. Indeterminado indica evidência insuficiente para associar ambos ao mesmo efeito. Mesmo na classe híbrida, a decisão final pode ser desconhecida.

A confiança se refere à arquitetura, não ao comportamento em produção. Os identificadores T são índices do [inventário REA](toolchain.md#m1). As chaves e referências de conteúdo vêm do [inventário físico](content-inventory.md).

| Sistema | Classe e confiança | Evidência local e de integração | Limite de autoridade e teste discriminante |
| --- | --- | --- | --- |
| Inventário | Híbrido · média | T7000 possui células, contagem e notificações. T23373–23378 representam mensagens de movimentação, troca e uso. Há variantes de usuário T23440–23443. | Uma mudança visível pode ser provisória. Verificar se o deslocamento permanece após mudança de área e reinício. |
| Fabricação | Híbrido · alta | T6000 tem verificação com jogador, preço, recompensa e adaptador T6002. Existem duas implementações e mensagens T23350 e T23439. | Não se conhecem as receitas que precisam de confirmação. Comparar persistência simultânea de insumos e produto. |
| Construção | Híbrido · alta | T388 mantém alterações estruturais. T7920 tem dois implementadores e T23493 representa colocação de mobília. | Verificar durabilidade de posição e custo após sair e retornar. Não extrapolar uma operação para todas as bases. |
| Combate | Híbrido · média | T13268 coordena batalha e IA. T23337 descreve entrada e T28776 expõe desconexão e início. | Pode haver modos com regras diferentes. Comparar vida, consumo e recompensa depois da saída, isolando contexto cooperativo. |
| Movimentação | Híbrido · alta | T23107 e T23109 declaram processamento em ticks. T4056 possui modelo de navegação, posição prevista e compensação no namespace Sync. | Predição local não prova decisão final. Separar entrada, posição exibida e posição restaurada. |
| Experiência | Indeterminado · média | T5902 descreve quantidade e requisitos. T10897 representa resultado de XP. T15138 trata atualização da interface. | Ainda não foi identificado quem autoriza ou grava a concessão. Conferir valor antes da ação, após a barra animar e ao reabrir. |
| Progressão | Indeterminado · média | T6039, T6046 e T11158 descrevem etapas, missão e requisito. Mensagens de passe T23503 cobrem uma modalidade específica. | Não generalizar o passe para a árvore inteira. Testar desbloqueio permanente e resgate único separadamente. |
| Estado do mundo | Híbrido · média | T12011 modela locais, T36661 declara geração, T7083 possui variante cooperativa e alternativa. T23405 indica atualização de localização. | Conteúdo local não decide a persistência do mundo. Verificar objetos alterados, regeneração e retorno à área. |
| Eventos | Híbrido · média | T17839 atualiza e serializa calendário. T23410 representa solicitação de recompensa de torneio. T428 contém referência a tempo do servidor. | Autoridade temporal e calendário inicial desconhecidos. Distinguir exibição, participação, expiração e entrega do prêmio. |
| Salvamento | Híbrido · alta | T4454 contém dois dicionários de estado, um local e outro de servidor. T4465 implementa T4414 com operação que aguarda confirmação. T4474 e T4610 indicam arquivo e requisição. | Não há prova da preferência em conflito. Verificar primeiro início, retomada e estado após interrupção em ambiente descartável. |
| Economia | Híbrido · alta para a loja | T5855 e T4488 modelam loja e transações. T4587 produz uma mensagem. T4599 e T23328 representam intenção de compra. | Não se conhece a decisão sobre todos os saldos. Testar apenas fontes de progressão em dados sintéticos, sem compra ou conta real. |

## Leitura da matriz

Há **nove famílias híbridas e duas indeterminadas**. Não há evidência suficiente para atribuir uma família inteira exclusivamente ao cliente ou a um serviço. A inclusão de lógica compartilhada em uma imagem IL2CPP não comprova que todo tick seja processado pelo dispositivo. Do mesmo modo, uma mensagem não prova transmissão obrigatória.

**Salvamento é o ponto de maior impacto.** T4454 declara uma leitura de save do servidor, uma resolução entre dois dicionários e uma seleção de versão com dois dicionários e uma string. A assinatura não especifica a precedência. T4935 mantém comandos serializáveis e T4575 aceita confirmação ou falha. Uma hipótese é que a persistência local preserve intenções sem garantir que o estado consolidado seja aceito.

**Critério de revisão.** Para cada cenário autorizado, registrar estado inicial, modo, efeito antes de fechar, efeito após nova abertura e disponibilidade de rede. Se a criação de perfil bloquear, registrar os demais cenários como não exercitados. Somente uma observação que discrimine as alternativas deve mudar o grau de certeza. Nenhum desses testes dinâmicos ocorreu na M1.
