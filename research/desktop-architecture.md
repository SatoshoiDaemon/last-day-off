# M1 · Superfície desktop e alternativas de execução

O resultado mais forte da M1 é a correspondência entre **contratos de PC e recursos físicos** na distribuição Android. A M0 já havia encontrado nomes de telas e menus. Agora há também cinco prefabs específicos de PC em cinco bundles, um recurso de gamepad e um diálogo de teclado. Não foram observadas as condições que selecionam esses elementos.

## Abstrações e dependências verificadas

| Área | Estrutura observada | Limite da evidência |
| --- | --- | --- |
| Seleção de plataforma | T4421 `LdoePlatform` inclui PC, mobile e contextos de suporte e teste. T4392 expõe plataforma como string e um método de definição. T11956 e T11962 especializam classes de compartilhamento e galeria para standalone. | Não se comprovou uma conversão entre a string e a enumeração, nem o seletor utilizado no pacote. |
| Controles | T489 `PcInputSettings` referencia T488 e T486. O segundo possui dispositivo ativo textual, evento de troca e operação de seleção. T500 e T502 indicam UI de configuração. | Não há mapa comprovado de ações acessíveis ou teclas padrão. |
| Teclado e gamepad | T13624 aceita `InputAction` e `Gamepad` ao procurar um controle, com texto por referência. T13615 recebe T13619 e reage à mudança de dispositivo. T13619 deriva de ScriptableObject, declara rótulos e dicas de HUD. | O catálogo contém um recurso do tipo GamepadSettings e um diálogo de teclado. O suporte a controle físico pode ser compartilhado com mobile. |
| Resolução e vídeo | T6286 mantém resolução em Vector2Int e modo em FullScreenMode. Os métodos recebem dois inteiros para resolução e a enumeração Unity para o modo. T16394 expõe escolhas de resolução, qualidade e tela cheia. | Capacidade declarada. Não houve alternância real de janela, validação de DPI ou teste gráfico. |
| Interface | T11990 e T13276 declaram `LoadPcVersionUi` com quatro parâmetros. O primeiro é o contêiner de mapa ou de batalha, seguido de GameManager, Transform e DialogsController. T11751 e T11771 identificam estados de UI PC. | A assinatura sugere integração específica por contexto. Só se confirmou o prefab de mapa entre os dois contextos pela regra nominal. |
| Preferências | T6289 agrupa vídeo, idioma, áudio e atalhos. T6290 tem caminho de arquivo, escritor e lista de T6283 `ISaveableSettings`. T484, T485 e T6287 implementam a interface. T489 devolve uma lista desse contrato. | Compatibilidade de tipos não comprova que os objetos estejam conectados ou que a gravação ocorra. Preferências de UI não são progresso do jogador. |
| Armazenamento de plataforma | T38218 em `Kefir.Unity.TokenStorage.Standalone.dll` implementa `Unity.TokenStorage.Core.IDataStorage`. | Há uma abstração standalone de armazenamento. Seu uso nesta build é desconhecido e não há vínculo demonstrado com o save do mundo. |

## Como os recursos corroboram o código

O cruzamento do [inventário](content-inventory.md) localizou um prefab de mapa, três elementos de pausa e configuração e uma dica de atalho sob o marcador de PC. Os cinco dependem, em conjunto, de 37 bundles distintos. Os dois recursos de entrada adicionais têm 29 bundles na união de suas listas. Há sobreposição possível entre os conjuntos. Os sete caminhos foram localizados fisicamente.

Um cliente com código compartilhado entre variantes e uma build Android que retém recursos não utilizados são explicações compatíveis com os dados. Nem o número de recursos nem sua presença em um catálogo Android confirmam uma versão desktop publicada.

## Alternativas comparadas

| Estratégia | O que aproveita | Condição para avançar | Avaliação M1 |
| --- | --- | --- | --- |
| Executar os binários diretamente em desktop | Artefatos atuais | Player desktop, ABI, plugins e dados compatíveis | Sem suporte na amostra. O player é Android ARM64 e os bundles declaram Android. |
| Android em ambiente desktop isolado | Cliente Android sem alterações | Ambiente de teste autorizado, suporte ARM64 e dados descartáveis | Útil para medir inicialização e retomada. Não comprova portabilidade nem autonomia. |
| Comparar uma eventual build desktop autorizada | Implementação específica de outra plataforma, se disponível | Obter localmente essa build e seus hashes em trilha separada | Melhor evidência para distinguir componentes ativos e vestígios. Nenhuma build assim foi analisada. |
| Protótipo desktop independente e modular | Conhecimento das fronteiras funcionais | Dados e código próprios, uma área e um perfil local | Testa usabilidade e persistência com escopo reduzido. Não resolve a disponibilidade de um modo existente. |
| Implementação integral própria | Controle da simulação e da economia | Evidência de lacunas que inviabilizem os recortes menores e estimativa de conteúdo | Decisão adiada. A M1 não demonstra necessidade nem viabilidade de paridade total. |

**Teste proposto.** Avaliar navegação, mapa, inventário, fabricação, remapeamento e troca de resolução em duas dimensões de janela. Reabrir e verificar preferências separadas do save. Registrar se cada ação é acessível com mouse e teclado e, em teste distinto, com gamepad. Para o cliente estudado, qualquer teste depende de um ambiente próprio autorizado. Para um protótipo, usar apenas conteúdo original.

Os índices, a ferramenta e o procedimento são os mesmos dos [recortes por subsistema](toolchain.md#m1), especialmente o grupo `desktop`.
