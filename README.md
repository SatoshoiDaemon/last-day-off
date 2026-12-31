# Last Day Off

Pesquisa de arquitetura sobre **Last Day on Earth: Survival 1.55.2** (Android, build 600914). O estudo avalia uma experiência desktop totalmente offline e com progressão obtida apenas em jogo. Este repositório contém o estudo e ferramentas de verificação.

## M2 · Validação em execução

**[Relatório da M2](research/m2-findings.md)** · [Decisão para a M3](research/architecture-decision.md) · [Reprodução](research/toolchain.md#m2)

A build original iniciou no Android Emulator em Linux x86-64. A instalação limpa e a reabertura sem rede mostraram o mesmo aviso de conexão antes do perfil. A M3 proposta é um recorte desktop independente, com dados próprios e economia exclusivamente de gameplay. O protótipo sintético passou por vinte interrupções de processo.

- [Ambiente isolado](research/runtime-environment.md) e [cronologia da carga](research/bootstrap-analysis.md)
- [Componentes offline](research/offline-runtime.md) e [matriz dos onze cenários](research/runtime-test-matrix.md)
- [Persistência](research/persistence-validation.md) e [controles e vídeo](research/desktop-runtime.md)

## M1 · Arquitetura offline e dependências

**[Ler o relatório da M1](research/m1-findings.md)** · 28/12/2026

O cliente distribui interfaces de servidor offline, alternativas por operação e recursos específicos de PC. Todos os 5.080 bundles do catálogo foram encontrados e lidos. Na M1, a próxima decisão dependia de observar a criação e a retomada de perfil sem rede. A necessidade de reimplementação integral continua em aberto.

| Pesquisa | Evidência principal |
| --- | --- |
| [Arquitetura offline](research/offline-architecture.md) | Cinco componentes, interfaces, campos e assinaturas |
| [Dependências](research/dependency-map.md) | Serviços e quatro contratos com variantes |
| [Inventário](research/content-inventory.md) | Catálogo, cenas, categorias e cobertura física |
| [Autoridade](research/authority-matrix.md) | Onze sistemas e seus limites de persistência |
| [Desktop](research/desktop-architecture.md) | PC, controles, configurações e alternativas |

## M0 · Linha de base histórica

| Pergunta | Documento |
| --- | --- |
| O que foi comprovado e o que falta testar? | [Relatório e próximas milestones](research/findings.md) |
| Como verificar os arquivos e repetir a análise? | [Ferramentas e comandos](research/toolchain.md) |
| Como se relacionam pacote, runtime e assemblies? | [Arquitetura](research/architecture.md) |
| Onde estão os indícios de cada função? | [Mapa de subsistemas](research/subsystems.md) |
| O material permite executar no PC? | [Viabilidade desktop](research/desktop-feasibility.md) |
| Como testar progressão e estado locais? | [Viabilidade offline](research/offline-feasibility.md) |

## Reprodução local

A partir da raiz, com a amostra autorizada em `artifacts/` e Python 3.11 ou posterior, execute `python scripts/verify.py`. A seguir, prepare REA e Cpp2IL como indicado no [procedimento](research/toolchain.md) e execute `bash scripts/analyze.sh`. Para a M1, prepare o ambiente de inspeção e execute `bash scripts/m1.sh "$out"` com a saída da M0, conforme [procedimento da M1](research/toolchain.md#m1). Os resultados detalhados ficam em `.local/`.

A amostra, os assets, as configurações privadas e as DLLs estruturais são excluídos do Git. As DLLs têm corpos vazios. M0 e M1 foram estáticas. A M2 executou o cliente em um laboratório separado sem conectividade externa. Leia [AGENTS.md](AGENTS.md) antes de ampliar a pesquisa.
