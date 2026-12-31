# M2 · Execução no desktop

O cliente ARM64 rodou como aplicativo **Android traduzido** em Linux x86-64. O REA confirmou dispositivo, pacote, tela e janela. ADB e o log do emulador completaram as medições no [laboratório](runtime-environment.md). Não há player Linux, executável desktop ou evidência de seleção da plataforma PC nesta execução.

## Compatibilidade e desempenho

- SwiftShader e gfxstream anunciaram OpenGL ES 3.0 e Vulkan 1.3. O log registrou criação e destruição de instâncias Vulkan associadas à Unity. Isso não identifica a API usada em cada quadro. O diálogo ficou legível. Texto e detalhes do fundo apareceram em blocos. Houve erro de associação de buffer de cor no emulador. Não foi demonstrado vínculo causal entre os dois sintomas.
- A Activity foi exibida em 16,196 s e 2,889 s. A linha Unity Release saiu aos 84,020 s e 15,167 s desde o início dos processos. Houve ANR só na abertura limpa. São duas observações de inicialização em condições distintas, sem medição de latência em combate ou de quadros por segundo. As estatísticas HWUI de `gfxinfo` não isolam a apresentação da superfície Unity.
- `dumpsys meminfo` registrou PSS total tardio de 897.583 e 875.559 kB, respectivamente. Na segunda abertura, as amostras após retorno, perto de 15 s e de 45 s indicaram 197.567, 651.060 e 805.332 kB. São leituras do processo Android, sem memória adicional do emulador. Não representam picos, consumo em mundo aberto ou uma medida de vazamento.

## Entrada, vídeo e preferências

| Verificação | Procedimento observado na reabertura | Limite |
| --- | --- | --- |
| Resolução | Com o alerta aberto, alterar a dimensão natural via `wm size 900x1600` e depois `wm size reset`. Capturas em paisagem de 1280×720 → 1600×900 → 1280×720. Mesmo processo, diálogo centralizado e legível | Apenas 16:9. Redimensionamento lógico do Android, sem janela nativa, mudança de DPI ou menu de vídeo do jogo |
| Teclado | O sistema enumerou teclado e direcional. `KEYCODE_TAB` manteve o alerta sem indicação clara de foco | Não mede atalhos, navegação de inventário ou remapeamento |
| Mouse e toque | Após verificar tela e foco, um evento ADB de mouse sobre o botão de fechar deixou o aviso visível nas capturas. Um toque simulado no mesmo ponto removeu o aviso e revelou a barra. Não surgiu área jogável | Comparação pontual e sequencial, sem mouse físico ou garantia de que a aplicação recebeu ambos os eventos |
| Gamepad | `dumpsys input` não listou fonte GAMEPAD. Nenhum controle físico disponível para o teste | Bloqueado por hardware e pela ausência de área jogável |
| Preferências | O ajuste externo de tamanho foi revertido. Nenhuma tela de configuração de jogador acessível | Não se testou persistência das opções do cliente |

A [M1](desktop-architecture.md) identificou cinco prefabs de PC ligados a mapa, pausa, configuração e atalho, mais configuração de gamepad e diálogo de teclado. Os seletores T4421, T489, T11990 e T13276, as opções de vídeo T6286 e a gravação T6290 continuam sem ativação demonstrada. A tela de conexão não distingue essas variantes.

## Controle próprio em desktop

O [teste Tk 9.0](../scripts/m2_desktop.py) rodou em display virtual Xvfb de 1600×1000 sem rede. Criou botões, injetou três eventos de teclado e dois cliques no próprio Tk, conferiu uma transição por ação, largura mínima dos botões e limite vertical em 800×450 e 1280×720. Recriou a janela, releu o tamanho de arquivo separado e reabriu o banco com 7 XP e um instrumento construído. O Fontconfig emitiu avisos sem impedir as verificações.

É uma prova de integração de eventos e armazenamento. Não valida um jogo 3D, dispositivos físicos, usabilidade ou compatibilidade de binários. A M3 deve medir tempo por quadro no hardware-alvo, testar proporções distintas, perda de foco, controle físico e remapeamento persistente.
