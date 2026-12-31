# Instruções para este repositório

## Escopo

- Escreva os relatórios em português. Registre versão, origem local, ferramenta, procedimento, resultado e limite de cada conclusão.
- Use REA como primeira fonte de evidência estática. Documente limites de cobertura e a ferramenta complementar usada. Prefira consultas por índice de tipo e assembly.
- Marque fatos observados, hipóteses e incógnitas separadamente. Um símbolo evidencia uma declaração. Uma referência de assembly não estabelece uma chamada, plataforma ativa ou autoridade sobre o estado.
- Use apenas dados locais autorizados. Restrinja testes a ambientes próprios, sem serviços de produção, contas reais ou transferências de artefatos. Não altere os originais. Qualquer protótipo deve usar lógica, formatos, conteúdo e dados próprios.

## Material privado

- Mantenha XAPK, splits, extrações e recursos em `artifacts/`. Guarde ferramentas, relatórios brutos REA, logs, DLLs e quaisquer saídas derivadas em `.local/` com acesso restrito. Não exponha valores de configuração, credenciais, identificadores de usuário ou endereços de serviço.
- A lista de inclusão do Git limita as etapas M0 a M2 à documentação, arquivos de hashes e scripts. Revise até os formatos permitidos. Nunca force a inclusão de arquivos ignorados. Ao ampliar a lista, habilite apenas os caminhos necessários.
- Não publique código decompilado, listas completas de membros, assets ou dados internos. Exemplos curtos de identificadores técnicos e agregados bastam para sustentar os achados.

## Verificação

1. Execute `python scripts/verify.py` antes da análise. Investigue qualquer divergência antes de substituir hashes. Para outra build, preserve a linha de base M0 e faça uma comparação separada.
2. Para reproduzir a M0, execute `bash scripts/analyze.sh` conforme [toolchain](research/toolchain.md). Não carregue as DLLs no runtime. São representações estruturais geradas pelo Cpp2IL.
3. Na M1, execute também `bash scripts/m1.sh "$out"` conforme [toolchain](research/toolchain.md). Confira as contagens e falhas antes de substituir resultados.
4. Na M2, siga o [laboratório isolado](research/toolchain.md#m2). Separe o servidor ADB, a rede e o AVD antes do boot. Verifique o snapshot restaurado e nunca reutilize um dispositivo pessoal. Mantenha telas, dados de perfis, chaves do ADB e snapshots em `.local/`. Não contorne autenticação, licença ou validação comercial.
5. Separe ensaios do original e do modelo sintético. Registre bloqueios por pré-requisito e não atribua autoridade com base em silêncio de logcat, timeout ou ANR.
6. Ao alterar um achado, atualize a referência, o grau de certeza e o teste que poderia refutá-lo. Os índices só valem para os hashes registrados.
7. Confira links relativos, `git status --short -uall`, `git diff --check` e `git diff --cached --name-only` antes de publicar. Revise também arquivos ainda sem rastreamento.
