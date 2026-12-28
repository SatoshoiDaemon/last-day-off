# Viabilidade desktop

> Linha de base da M0. Consulte a [atualização da M1](desktop-architecture.md) para os resultados posteriores.

**Conclusão preliminar.** O material indica trabalho específico de interface para PC. Não foi identificado um player desktop utilizável nesta distribuição. Para validar a experiência, a opção recomendada é um executável próprio, com conteúdo de teste original.

## Evidências por força explicativa

| Observação confirmada | Alcance |
| --- | --- |
| T4421 `Assets.Core.Manager.LdoePlatform` contém os nomes `Mobile`, `Pc`, `Support` e `UITest`. | O domínio distingue PC. O valor selecionado não foi observado. |
| O método `LoadPcVersionUi` aparece em `GlobalMapUiController` T11990 e `BattleUiController` T13276. T11751 e T11771 nomeiam adaptações de canvas e grupos de estado. | Evidência específica de UI em dois contextos do jogo. Nenhuma chamada foi observada. |
| Há 25 tipos com namespace `Assets.Core.Game.Dialogs.PcVersion` ou descendente. T16394 declara controles de resolução, tela cheia e qualidade. T16411 declara configurações de controles. | Mais informativo do que a simples presença de módulos genéricos da Unity. Não identifica telas realmente acessíveis. |
| T488–489, T502 e T13624 incluem remapeamento, seleção de dispositivo, teclado e gamepad. T6290 declara salvar e carregar preferências de PC. | Sugere suporte planejado ou compartilhado para múltiplas entradas. Não mede jogabilidade ou cobertura das ações. |
| T38218 em `Kefir.Unity.TokenStorage.Standalone.dll` declara armazenamento em arquivo. O pack inclui entradas com nomes relativos a PC e configuração desktop. | Indícios acessórios. SDKs e empacotamento compartilhado também podem explicá-los. Não se registraram valores de configuração. |

**Como conferir.** Consulte `python scripts/inventory.py "$out" 4421 489 11990 13276 16394 16411 6290 38218` conforme o [procedimento](toolchain.md). Para conferir os limites de distribuição sem listar conteúdo privado, execute na raiz o inventário abaixo.

```bash
python - <<'PY'
from pathlib import Path
from zipfile import ZipFile
for path in sorted(Path("artifacts").glob("*.apk")):
    with ZipFile(path) as apk:
        names = apk.namelist()
        abis = {n.split("/")[1] for n in names if n.startswith("lib/") and n.endswith(".so")}
        desktop = sum(n.lower().endswith((".exe", ".dll", ".dylib", ".app", ".x86_64")) for n in names)
        hints = sum("/pcversion/" in n.lower() or "desktop" in n.lower() for n in names)
        print(path.name, sorted(abis), desktop, hints)
PY
```

A busca por essas extensões nas entradas diretas retornou zero nos três APKs. Ela não examina o interior de bundles nem detecta todo formato executável. O indício mais forte é positivo, pois o player depende de bibliotecas Android, a ABI fornecida é ARM64 e o catálogo declara Android. Uma CPU desktop ARM64 por si só não fornece o ambiente Android exigido.

## Decisão por alternativa

| Caminho | Parecer | O que falta |
| --- | --- | --- |
| Rodar os arquivos fornecidos diretamente em Windows, Linux ou macOS | Não sustentado pela amostra | Player, plugins e recursos compatíveis com o sistema escolhido. As DLLs vazias não suprem esses requisitos. |
| Usar Android em um computador de teste | Pode servir à observação autorizada | Compatibilidade ARM64, dependências e comportamento sem rede continuam sem teste. Isso preserva o ambiente Android. |
| Criar uma aplicação desktop independente | Viável como experimento delimitado | Provar controle, legibilidade, salvamento e disponibilidade de conteúdo próprio. Esforço de uma experiência completa ainda desconhecido. |

**Hipótese principal.** A equipe pode compartilhar código entre alvos ou manter uma variante interna de testes. Não há base para concluir lançamento público, suporte a uma loja específica ou existência de uma build desktop completa. Um pacote desktop obtido legitimamente e examinado em separado seria evidência mais forte.

**Teste de aceitação proposto.** Em uma plataforma desktop escolhida para o protótipo, iniciar sem rede e sem arquivos Android, mover o personagem, usar inventário e fabricar com teclado e mouse. Alternar entre janela e tela cheia, testar duas resoluções e verificar que atalhos e preferências sobrevivem à reinicialização. Registrar ações inacessíveis, controles sobrepostos e falhas de foco.
