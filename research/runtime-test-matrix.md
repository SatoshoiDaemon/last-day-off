# M2 · Matriz comportamental

Amostra Android 1.55.2 (600914), duas aberturas, sem rede externa. **Observado** registra o estado visto. **Bloqueado** significa que faltou um pré-requisito para testar o efeito. **Parcial** indica que somente parte do critério foi mensurável. O experimento independente tem objetivos mais estreitos e não altera o resultado da coluna Android.

| Cenário e critério | Cliente original | Controle independente |
| --- | --- | --- |
| Inicialização limpa offline · identificar a tela alcançada | Observado. Unity, carga e alerta de conexão | Inicialização de banco vazio sem rede |
| Criação de perfil · estado inicial acessível | Bloqueado pelo aviso antes de uma opção de criação | Estado zerado criado em 10 bancos |
| Retomada de perfil · recuperar estado anterior | Bloqueado. Não havia perfil autorizado pronto nem criação disponível | Reabertura do registro local com posição e recursos |
| Entrada em área · mundo jogável | Bloqueado sem perfil | Apenas três posições discretas. Mundo jogável não testado |
| Movimentação · deslocamento controlável | Bloqueado sem área | Dois deslocamentos, inclusive por eventos Tk |
| Coleta · mudança no inventário | Bloqueado sem área e fonte acessível | Três fibras e marca de coleta |
| Fabricação · consumo e produção | Bloqueado sem insumos e interface | Rejeição sem insumos e transformação de três fibras em um carretel |
| Construção · mudança persistente | Bloqueado sem área editável | Pluviômetro gravado e relido |
| Experiência · progressão observável | Bloqueado sem ação de jogo | 0 → 2 → 7 XP, sem crédito repetido |
| Reinicialização · durabilidade | Parcial. Novo processo e mesmo alerta. Durabilidade do perfil bloqueada | Banco e preferências reabertos após fechar |
| Encerramento abrupto · consistência | Bloqueado sem progresso verificável. O ANR não encerrou o processo | Vinte SIGKILL, vinte recuperações íntegras |

**Balanço do cliente.** Um cenário observado, um parcial e nove bloqueados. A segunda abertura preservou dados e não equivale a um novo ensaio de instalação. Não foi comprovada falha de gameplay em nenhum dos nove. Para repetir, ver [procedimento](toolchain.md#m2), [cronologia](bootstrap-analysis.md), [estado sintético](persistence-validation.md) e [entrada](desktop-runtime.md). Para mudar o status de retomada seria preciso um fluxo oficial disponível sem rede ou um perfil de teste próprio já autorizado para esse ambiente. Não usar contas reais.
