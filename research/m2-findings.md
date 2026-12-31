# M2 · Validação em execução e decisão

**28/12/2026 · Android 1.55.2 (600914) · base Git `a9c90ad`.** O cliente original abriu em Linux por tradução ARM64 no Android Emulator. A instalação limpa e a reabertura com dados preservados chegaram ao aviso de falta de conexão com o servidor antes de um perfil acessível. A M2 recomenda um recorte desktop independente para a M3.

| Pergunta | Resultado e evidência |
| --- | --- |
| A amostra estava íntegra e isolada? | Oito hashes, cinco membros e quatro extrações conferidos. Três APKs instalados sem alteração. AVD sem rota externa. Snapshot pré-instalação restaurado e verificado. [Ambiente](runtime-environment.md) |
| Onde parou? | Unity e IL2CPP em 2/2 aberturas. Um ANR na primeira. Mesmo alerta de conexão nas duas. Inicialização de Addressables indeterminada. [Cronologia](bootstrap-analysis.md) |
| Há um servidor utilizável? | Estruturas e variantes distribuídas. Nenhum dos dez nomes apareceu nas 1.282 linhas dos processos examinadas. Sem confirmação de execução, seleção ou autonomia. [Hipóteses](offline-runtime.md) |
| O que foi possível testar? | Onze cenários no original, um observado, um parcial e nove bloqueados. [Matriz](runtime-test-matrix.md) |
| O que sobreviveu a uma interrupção? | Apenas o modelo próprio foi testado com SIGKILL. Vinte recuperações íntegras e dez repetições sem duplicação. [Persistência](persistence-validation.md) |
| Há execução desktop nativa? | Cliente Android com diálogo em duas resoluções. Teste Tk independente com teclas, cliques e preferências. Sem validação de gamepad físico ou FPS de gameplay. [Desktop](desktop-runtime.md) |
| O que desenvolver a seguir? | Um perfil, uma área, ações e economia auditáveis sem serviços. Comparação das quatro alternativas e condições de revisão na [decisão](architecture-decision.md) |

**Limites.** Um host, uma imagem, duas aberturas da mesma instalação e nenhuma sessão de produção. O alerta evidencia o impedimento desta trajetória. Não identifica o serviço causal, a autoridade de cada operação ou o comportamento de um perfil provisionado. O teste sintético não comprova paridade com o produto. Não foram usados credenciais, alterações de binário ou contornos de validação.

A [reprodução](toolchain.md#m2) distingue o ensaio assistido do roteiro consolidado. Os arquivos de diagnóstico, telas, dados de máquina virtual, logs e artefatos originais permanecem privados.
