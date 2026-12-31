# M2 · Validação de persistência

## Cliente 1.55.2

O segundo processo recebeu a mesma instalação e os mesmos dados no AVD, após a parada pelo REA. A tela de conexão reapareceu. Sem perfil observável, não há estado de jogador para comparar. O [snapshot anterior à instalação](runtime-environment.md) controla o laboratório. Seu retorno não valida salvamento, restauração de perfil ou reparo de transações do jogo.

## Experimento independente

O [modelo de estação de campo](../scripts/m2_model.py) usa Python 3.15.3 e SQLite 3.55.0 sob `unshare -Urn`. Cada ensaio cria um banco temporário privado com uma linha de estado e um histórico de comandos com identificador único. Não há acesso ao cliente, rede, compras, recompensas externas, formatos ou tabelas do jogo. A posição descreve três pontos de um percurso sintético. O indicador de coleta evita repetir a fonte.

| Transição própria | Resultado verificado |
| --- | --- |
| Criar estado e tentar tecer sem insumos | Tudo zerado. Ação inválida rejeitada, sem alterar o estado |
| Mover ao ponto 1 e colher | Fonte marcada, três fibras |
| Tecer e mover ao ponto 2 | Três fibras consumidas, um carretel e 2 XP |
| Instalar pluviômetro | Carretel consumido, um equipamento e 7 XP acumulados |

Cada comando abre uma transação imediata com sincronização completa. Estado e histórico são gravados juntos. Uma nova entrega do mesmo identificador e ação retorna sem novo efeito. O teste fecha a conexão principal e inicia um processo filho para montar o equipamento, em dois momentos distintos. A saída por SIGKILL é verificada pelo processo pai.

| Verificação ao reabrir | Esperado | Resultado |
| --- | --- | --- |
| Interrupção após gravar e antes do commit | Quatro comandos, carretel presente, nenhum equipamento, 2 XP | 10/10 |
| Interrupção depois do commit | Cinco comandos, nenhum carretel, um equipamento, 7 XP | 10/10 |
| `PRAGMA integrity_check` nas duas recuperações | Banco íntegro | 20/20 |
| Repetição da montagem já confirmada | Cinco comandos, sem crédito ou construção em duplicidade | 10/10 |

**Limites.** São dez repetições determinísticas em bancos distintos, vinte interrupções de processo e nenhuma queda de energia simulada. O primeiro ponto também verifica a retomada de um estado salvo antes da montagem. O ensaio não cobre migrações, múltiplos escritores, falha física, restauração de backup ou balanceamento de longo prazo. A [interface sintética](desktop-runtime.md) reabre o banco após fechamento normal. A M3 deve testar também gravação recusada, migração interrompida e reabertura por uma nova instância completa da aplicação.
