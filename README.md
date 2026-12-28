# Last Day Off

Pesquisa de arquitetura sobre **Last Day on Earth: Survival 1.55.2** (Android, build 600914). A M0 examina se é viável construir uma experiência desktop independente, sem conexão e com progressão obtida apenas em jogo. Este repositório contém o estudo e ferramentas de verificação.

## Decisão da M0 · 28/12/2026

**Prosseguir com um protótipo próprio e pequeno.** O pacote contém componentes de interface para PC, mas entrega o player Android ARM64. Há sinais de persistência local e de conciliação com o servidor. A análise estática não demonstrou uma sessão autônoma, nem um servidor offline incluído.

| Pergunta | Documento |
| --- | --- |
| O que foi comprovado e o que falta testar? | [Relatório e próximas milestones](research/findings.md) |
| Como verificar os arquivos e repetir a análise? | [Ferramentas e comandos](research/toolchain.md) |
| Como se relacionam pacote, runtime e assemblies? | [Arquitetura](research/architecture.md) |
| Onde estão os indícios de cada função? | [Mapa de subsistemas](research/subsystems.md) |
| O material permite executar no PC? | [Viabilidade desktop](research/desktop-feasibility.md) |
| Como testar progressão e estado locais? | [Viabilidade offline](research/offline-feasibility.md) |

## Reprodução local

A partir da raiz, com a amostra autorizada em `artifacts/` e Python 3.11 ou posterior, execute `python scripts/verify.py`. A seguir, prepare REA e Cpp2IL como indicado no [procedimento](research/toolchain.md) e execute `bash scripts/analyze.sh`. Os resultados detalhados ficam em `.local/`.

A amostra, os assets, as configurações privadas e as DLLs estruturais são excluídos do Git. As DLLs têm corpos vazios. Nenhum código do jogo foi executado e nenhum serviço do jogo foi consultado na M0. Leia [AGENTS.md](AGENTS.md) antes de ampliar a pesquisa.
