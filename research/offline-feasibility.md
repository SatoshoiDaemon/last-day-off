# Viabilidade offline e economia por progressão

> Linha de base da M0. Consulte a [atualização da M1](offline-architecture.md) para os resultados posteriores.

**Parecer.** Há evidência estrutural de escrita local e de coordenação com serviços. A amostra não comprova que seja possível criar um perfil, entrar no mundo, progredir e reabrir o save sem rede. Um protótipo independente pode tornar esse ciclo inteiramente local por decisão de projeto. A extensão do trabalho para uma experiência completa segue indeterminada.

## O que significa “offline” nos metadados

| Evidência REA | Observação | Limite |
| --- | --- | --- |
| Client T414 | `Core.Manager.GameLoader.GameLoadSteps.ExternalOfflineServerStep` declara `OnLoad`. | O registro de uma etapa não estabelece sua inclusão no fluxo ativo. |
| Client T1402 | `Client.Manager.ExternalOfflineServer.ExternalOfflineServerHost` possui campos relativos a loopback e configuração. Só há um inicializador estático declarado nesse tipo. | Compatível com referência a um processo auxiliar. Não evidencia que o tipo implemente ou inicie um servidor. |
| Utils T36431 | `Utils.OfflineServerMode` inclui `Internal` e `External`. | Não indica valor padrão, implementação, disponibilidade na build ou acesso por usuários. |
| Client T18773 | `Assets.Core.Any.BuildExtensions.BuildEmbeddedContent` declara `get_HasOfflineServerReferences` e `TryGetOfflineServerFile`. | Há uma interface para consultar arquivos incorporados. Não sabemos se esta distribuição contém dados, executáveis ou uma coleção vazia. |
| Utils T36427, T36428, T36432 e T36434 | Há membros relativos a servidor offline em `LaunchSettings`, `LdoeDevelopOptions`, `Options` e `ProductionOptions`. | A distinção entre desenvolvimento e produção fortalece a hipótese de variantes. Os valores e o comportamento em produção seguem desconhecidos. |
| Client T428, T438, T449 e T4454 | Carga de jogador, recarga de save, espera por sincronização e métodos para ler e selecionar saves. | Não mostra quais passos bloqueiam, se há cache utilizável ou como conflitos são resolvidos. |
| Client T4414, T4465, T4473–4476 e T4610 | Gravação, comandos, patches, validação e confirmação pelo servidor aparecem lado a lado. | Persistir uma intenção é diferente de consolidar o resultado. A durabilidade de cada ação continua desconhecida. |

Uma explicação plausível para esses sinais é infraestrutura interna de desenvolvimento ou testes. Outra é código compartilhado com uma variante não incluída. Não foi demonstrada a existência de um serviço autônomo no pacote. Consultar os tipos com `python scripts/inventory.py "$out" 414 1402 36431 18773 36427 36428 36432 36434`.

Uma busca sem distinção de caixa por `offline|embeddedcontent|serverref` nos nomes das entradas ZIP dos três APKs encontrou somente três XMLs de interface na base, incluindo um diálogo de anúncios. Isso não exclui dados serializados dentro de bundles, recursos sem nome descritivo ou arquivos gerados em outra etapa. A próxima verificação é distinguir uma referência serializada de um arquivo realmente presente, sem executar o cliente.

## Riscos e verificações propostas

| Risco | Evidência que o motiva | Verificação em ambiente isolado e autorizado |
| --- | --- | --- |
| Perfil inicial depende de identidade remota | T400, T1764 e T449 | Separar início sem dados de reabertura com estado sintético autorizado. Distinguir tela inicial visível de entrada jogável. |
| Dados locais são apenas uma cópia parcial | T4454 e T4474 | Observar o estado após fechar e reabrir sem rede, incluindo inventário, posição e missões. Registrar o primeiro ponto de bloqueio. |
| Ação parece concluída, mas fica pendente | T6000 e T4465 | Comparar consumo e resultado após reinício. Separar resposta visual, gravação e consolidação. |
| Falta conteúdo ou configuração | Catálogo Android e T18803 | Conferir referências locais por zona e detectar dependências ausentes sem buscar conteúdo externo. |
| Progressão depende de tempo, eventos ou compras | T428, T5902, T6039, T4488 e T5855 | Modelar pré-requisitos próprios e procurar objetivos obrigatórios sem caminho gratuito. Testar avanço e retrocesso do relógio no protótipo. |

Esses testes são propostas. A M0 não executou sessões nem observou tráfego. Se um teste do cliente exigir um serviço real, registre a dependência e encerre o cenário. A implementação independente pode avançar com casos sintéticos.

## Arquitetura proposta para o protótipo próprio

1. **Perfil e mundo locais.** Um identificador local, uma área com recursos originais e um relógio controlável. Iniciar com diretório vazio, sem autenticação externa.
2. **Regras do domínio.** Uma ação de fabricação verifica os insumos e altera estoque, resultado e XP na mesma transação. Um identificador de ação impede aplicar a mesma recompensa duas vezes. A UI lê o estado consolidado.
3. **Persistência.** Usar um banco SQLite local versionado como hipótese inicial. Testar falhas antes e depois do commit, migrações e recuperação da última versão íntegra. Preferências gráficas ficam separadas do progresso.
4. **Conteúdo.** Distribuir um catálogo próprio com todos os dados necessários à primeira sessão. Um teste de fechamento deve confirmar que cada referência tem um arquivo local. Não depender dos bundles Android.
5. **Economia.** Conceder recursos por coleta, objetivos e fabricação. Consumir recursos em ferramentas, melhorias e construção. Não incluir compras, anúncios, assinaturas, login promocional ou recompensas condicionadas a serviços. Para o primeiro recorte, usar tempo de jogo ativo e excluir expiração em tempo real.

### Critério mensurável para avançar

Um perfil novo deve conseguir coletar, fabricar, cumprir um objetivo, receber XP, desbloquear uma melhoria e retomar a sessão sem conexão. Cada desbloqueio obrigatório precisa de um caminho alcançável a partir do estoque inicial. Simular o consumo de insumos, inclusive dos recursos necessários à próxima coleta, para detectar ciclos impossíveis. Repetir a última ação e interromper a gravação não pode duplicar itens nem produzir saldo negativo.

A proposta não depende de reproduzir serviços, protocolos, save ou tabelas econômicas do cliente. Multijogador, eventos operados remotamente e equivalência de conteúdo ficam fora deste primeiro experimento. Nenhum componente de gameplay foi implementado na M0.
