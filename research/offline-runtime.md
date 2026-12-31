# M2 · O que a execução revela sobre o modo offline

**Fato observado.** A build 600914 contém estruturas de configuração, uma etapa de carga, modelos e variantes de adaptadores identificados por REA na [M1](offline-architecture.md) e no [mapa de dependências](dependency-map.md). As duas aberturas sem rede pararam antes de expor um perfil. A amostra demonstra mais estrutura que um conjunto exclusivo de interfaces. A execução de um servidor local funcional continua sem confirmação.

## Teste dirigido

Reutilizamos os índices vinculados aos hashes da M0. O [agregador](../scripts/m2_signals.py) lê o logcat local, identifica o processo principal pelo evento de início e conta linhas desse PID com cada nome, sem diferenciar maiúsculas. Houve **zero menções aos dez nomes** em 639 linhas na primeira abertura e 643 na segunda. A primeira janela termina cerca de 347 s depois de iniciar o processo e a segunda cerca de 139 s depois. A segunda termina antes dos testes de entrada. Os marcadores positivos de JNI e Unity nas duas janelas confirmam a cobertura de parte da carga. Logs de produção podem omitir chamadas, nomes e processos auxiliares. Ausência de texto não é ausência de execução.

## Responsabilidades e condições ainda necessárias

| Declaração e relação observada na M1 | Interpretação permitida após a M2 | Evidência discriminante em ambiente autorizado |
| --- | --- | --- |
| T1402 `ExternalOfflineServerHost`, Client, contém parâmetros estáticos de destino local | Compatível com processo auxiliar. Nenhum ciclo de serviço demonstrado | Diagnóstico explícito de inicialização e disponibilidade de uma instância fornecida oficialmente |
| T414 `ExternalOfflineServerStep`, Client, deriva de uma etapa aceita pela fila T5043 | Há uma etapa elegível. A barra de progresso não a identifica | Sequência observável de início, fim ou erro dessa etapa |
| T36431 `OfflineServerMode`, Utils, representa alternativas interna e externa | Uma escolha de ambiente está prevista. Nenhum valor ativo foi observado | Indicação oficial do modo efetivo e da operação atendida |
| T36427 `LaunchSettings`, Utils, agrupa modo, indicador e ramo. Há opções de desenvolvimento e produção | Os contratos são compartilhados. O comportamento do acessor de produção é desconhecido | Documentação da variante ou diagnóstico que identifique as opções efetivamente selecionadas |
| T18773 `BuildEmbeddedContent`, Client, registro de inicialização e consulta de bytes por nome | Registro de reset confirmado. Conteúdo útil, presença de arquivos e uso permanecem abertos | Inventário autorizado da build e leitura bem-sucedida atribuída ao provedor |
| T4934 `LocalCommandController`, Client, ações, cancelamento e gravação com T4935 serializável | Pode manter trabalho pendente ou estado transitório ao lado do controlador de servidor | Ação concluída e retomada após fechar e reabrir sem rede, com distinção entre fila e estado confirmado |
| T6002 `IServerRecipeAdapter` recebe contexto de fabricação | Sem seleção observável da variante concreta | Consumo e produção conservados após reabrir |
| T7717 `IServerWorkbenchAdapter` separa início, parada, sincronização e conclusão | Autonomia temporizada em aberto | Conclusão única após interromper e retomar uma produção |
| T7920 `IServerBuildingAdapter` abrange colocação, remoção, deslocamento e melhorias | Não houve acesso à área para observar decisões | Material debitado e objeto restaurado na posição correta |
| T7083 `IServerLocationAdapter` apresenta variante cooperativa e recebe contexto de requisições | Não se pode extrapolar cooperação para todas as áreas | Entrada e reentrada em área individual por fluxo oficialmente disponível |

**Hipóteses revisadas.** O compartilhamento de infraestrutura entre ferramentas de desenvolvimento e distribuição segue plausível. A ideia de um modo autônomo imediatamente utilizável em instalação limpa perdeu força. Para as quatro interfaces há classes estruturais específicas e variantes `Void`. A M2 não observou a escolha, o corpo executado nem o efeito durável de qualquer delas. Uma variante vazia pode apenas dispensar uma operação.

**Incógnitas.** Não há condição documentada na amostra para selecionar um caminho offline de produção. Persistem em aberto a existência de dados de servidor utilizáveis, o efeito de um perfil de teste previamente provisionado e a autoridade por operação. A [matriz da M1](authority-matrix.md) continua como classificação estrutural. O novo dado é a fronteira de entrada, sem promoção dos onze subsistemas a remotos. Os [testes sintéticos](persistence-validation.md) avaliam apenas uma solução independente.
