# M1 · Inventário de conteúdo distribuído

**Cobertura.** A M1 leu o catálogo binário Addressables 3.1.0 e os índices dos **5.080 de 5.080 bundles** em `UnityDataAssetPack.apk` da build 600914. Todos têm assinatura de formato UnityFS e um objeto AssetBundle legível. Nenhum falhou. O agregado de 1.019.591.891 bytes corresponde aos membros ZIP dos bundles, sem medir o consumo de memória em jogo.

## Do catálogo ao arquivo

| Unidade medida | Total | Significado |
| --- | ---: | --- |
| Chaves únicas | 53.980 | Uma chave pode apontar a vários registros. |
| Registros de localização distintos | 36.629 | 5.080 de AssetBundleProvider e 31.549 de BundledAssetProvider. |
| Caminhos internos distintos do catálogo | 24.312 | O mesmo caminho pode fornecer mais de um tipo ou subobjeto. Foram observados 65 tipos de recurso. |
| Referências de dependência | 1.495.269 | Soma dos comprimentos das listas de dependência dos 31.549 registros de recursos, com repetições entre registros. |
| Entradas físicas de contêiner | 24.314 | Os 24.312 caminhos mais dois arquivos de inclusão de shader, com extensões `.hlsl` e `.cginc`. |
| Objetos nas tabelas de serialização | 2.006.637 | Inclui componentes, transformações e representações internas. Não corresponde a itens ou personagens únicos. |

**Validação cruzada.** A tabela de provedores aponta para o caminho Android de runtime. O conjunto de nomes dos 5.080 registros confere exatamente com o pack. Para cada um dos 31.549 registros de recurso, o caminho foi encontrado no índice físico de um bundle de sua lista de dependências. A união dessas listas cobre os 5.080 bundles. Dois bundles têm índice de caminhos vazio e ainda figuram como dependências. A pesquisa por texto bruto detectou 5.089 nomes de bundle. Os nove excedentes fazem parte de chaves que resolvem para nove destinos existentes. Não se constatou falta de nove arquivos.

## Inventário por função

A unidade é o **caminho distinto**. A coluna de bundles conta proprietários físicos desses caminhos, excluindo dependências indiretas. Uma mesma entrada pode contribuir para mais de uma linha. Nomes de arquivos são pistas de assunto. Somente os tipos explícitos ou o formato fornecem evidência estrutural adicional. As expressões exatas e o conjunto de tipos estão em [content.py](../scripts/content.py).

| Categoria | Caminhos | Bundles | Evidência e limite |
| --- | ---: | ---: | --- |
| Cenas | 18 | 15 | Caminhos `.unity` com tipo SceneInstance. Os 15 bundles também têm a marca de cena em streaming. Inclui inicialização, mapa, combate, inventário e telas sincronizadas. |
| Mapas e locais | 2.480 | 646 | Marcadores de local, minimapa e mapa global. Inclui 1.414 prefabs. O total não conta áreas jogáveis. |
| Entidades e NPCs | 3.875 | 334 | Personagens, inimigos, animais e partes de modelos. Inclui 1.469 FBX. Não determina comportamento ou população. |
| Itens e equipamentos | 1.426 | 388 | Marcadores de arma, item, equipamento e inventário. Inclui 664 prefabs. Não determina o catálogo econômico. |
| Fabricação e bancadas | 452 | 118 | Inclui 176 PNG, 131 prefabs e 77 materiais. Não foram identificadas 452 receitas executáveis. |
| Dados de configuração e mundo | 102 | 45 | Seleção por 11 nomes de tipos, incluindo pacotes de localização, navegação, iluminação, decoração e geradores. Não mede tabelas de balanceamento. |
| Progressão | 245 | 182 | Missões, vantagens, experiência e passes. Inclui 131 prefabs. Não comprova regras de concessão. |
| Interface | 1.940 | 1.259 | UI, HUD, diálogos e estilos. O critério por caminho é conservador. |
| PC explícito | 5 | 5 | Cinco prefabs com identificação de PC. Ver [desktop](desktop-architecture.md). |
| Entrada adicional | 2 | 2 | Um recurso de gamepad e um diálogo de teclado, potencialmente multiplataforma. |
| Menções genéricas a servidor | 6 | 3 | Seleção de servidor, animações e elementos visuais de cenário. Não identificam um serviço executável. |
| Marcadores específicos de servidor offline | 0 | 0 | Nenhum dos termos pesquisados nos caminhos ou nas 53.980 chaves. A ausência é limitada a esse vocabulário. |
| Sem classificação pelas regras acima | 14.707 | 2.813 | Inclui 4.086 FBX e 3.076 prefabs. Mantidos no denominador para indicar a cobertura real. |

As regras atribuem ao menos uma categoria a 9.605 caminhos. Entre os tipos do catálogo, há 12.307 registros GameObject, 6.350 Mesh e 3.445 Texture2D. A distribuição privilegia representação visual. A busca nos nomes dos tipos por receitas, missões, experiência e progressão não encontrou uma tabela inequivocamente identificada. Dados podem estar agregados ou referenciados por nomes genéricos.

## Dependências e limites de conteúdo

- A união das listas das 18 cenas contém 293 bundles. As listas de Start, GlobalMap, Battle e Inventory têm respectivamente 66, 92, 120 e 66 entradas. São dependências declaradas. Não se mediu a ordem nem o volume efetivamente carregado.
- Fora de Addressables, o pack contém 111 arquivos de dados Unity com nomes hexadecimais. A leitura das tabelas encontrou 2.389 objetos, entre eles 702 MonoBehaviour. Foram associados 698 à tabela de scripts globais pelo índice externo. Nenhum desses 698 correspondeu aos dez nomes de interesse de [bootstrap.py](../scripts/bootstrap.py). Quatro ficaram sem associação por esse método.
- O índice global da base contém 21.875 registros MonoScript. O bundle que contém MonoScript reúne 3.181. No segundo, apenas `GamepadSettings` correspondeu à seleção de dez nomes. Um registro MonoScript identifica um tipo, sem estabelecer uma instância inicializada.
- Os marcadores de servidor offline pesquisados incluem `OfflineServer`, `ServerReferences`, `EmbeddedContent`, `ExternalOffline`, `LocalCommand` e `ServerAdapter`. A busca não abrange valores opacos, dados produzidos na execução ou serviços externos.

**Conclusão.** O catálogo examinado tem correspondência física completa para as listas de dependência analisadas. Ainda não se demonstrou que todo o domínio de jogo necessário a uma sessão venha desse catálogo. Uma única referência necessária obtida fora dele já limitaria a conclusão sobre autonomia.

Reprodução e limitações do leitor específico da amostra estão em [toolchain](toolchain.md#m1). Nenhum asset foi publicado.
