# M2 · Inicialização sem rede

**Resultado.** A instalação limpa e a reabertura da build 600914 chegaram a um diálogo do jogo intitulado `CONNECTION LOST`. O texto atribui a interrupção à falta de conexão com o servidor do jogo. Nenhuma tela de criação ou seleção de perfil nem mundo controlável foi observada. Há duas execuções no [mesmo AVD](runtime-environment.md), uma única instalação e nenhum controle online.

## Cronologia observada

| Marco | Instalação limpa | Reabertura com dados preservados |
| --- | --- | --- |
| Disparo | REA `start-adb-app` devolveu `unsupported_target` após status de timeout e espera de 12.223 ms | REA parou o processo anterior. ADB resolveu a atividade principal e `am start -W` retornou OK, espera de 2.890 ms |
| Processo | `Start proc` e PID confirmado | Novo PID e estado Android `COLD`. O processo foi recriado sem limpar o armazenamento |
| IL2CPP, `JNI_OnLoad` | +14,223 s | +2,332 s |
| Activity exibida, duração informada pelo Android | 16,196 s | 2,889 s |
| ANR do pacote | Um registro. O sistema esperou 5 s por um evento de foco e registrou o ANR a +32,784 s | Zero registros na janela analisada |
| Unity, linha de build Release | +84,020 s | +15,167 s |
| Interface | Avisos do Android, espera, barra de carga e diálogo de conexão | Tela preta inicial, marca do estúdio, barra e mesmo diálogo, visível na captura de aproximadamente 95 s do host |
| Estado final | Processo ainda ativo antes da parada controlada | Depois de fechar o aviso por toque, a barra continuou visível até a última captura, cerca de um minuto depois |

Os tempos com sinal de mais usam **Start proc do mesmo logcat** como origem. `Displayed` é a duração própria do ActivityTaskManager. A linha de versão marca a emissão do log, sem medir quando a engine terminou de carregar. Os tempos de captura incluem transporte e inspeção. A diferença entre as duas aberturas pode envolver caches, pressão de E/S, avisos e método de disparo. Não há amostras para isolar essas variáveis.

## Evidências e ressalvas

- **Instrumentação.** O timeout inicial interrompeu a primeira coleta automática. A confirmação independente do processo evitou um segundo disparo. Complementamos REA com buffers ADB e capturas manuais. Dispensamos o tutorial imersivo do Android e escolhemos aguardar nos avisos de ANR após verificar janela e tela. A reapresentação do aviso não foi contada como novo ANR. A segunda coleta foi complementada após a amostra de 45 s. Ver [reprodução](toolchain.md#m2).
- **Engine.** O processo registrou Unity 6000.3.29f1 Release, backend IL2CPP, Android 16 e versão 1.55.2. A interface do jogo renderizou nos dois casos. O carregamento nativo básico superou a diferença de ABI.
- **Addressables.** O pack foi instalado e a [M1](content-inventory.md) encontrou catálogo e bundles locais. Zero linhas do PID contiveram os termos `Addressables` ou `AssetBundle` nas duas janelas. A barra e o diálogo podem vir de outros recursos. A abertura do catálogo, a cena ativa, uma eventual atualização e o conjunto efetivamente lido continuam indeterminados. Seria necessário um marcador de provedor ou diagnóstico autorizado de carregamento.
- **Plataforma.** Nas duas amostras o cliente registrou Google Play services desatualizado, indisponibilidade de Firebase Installations e exceções de comunicação com serviços Android. Foram 24 linhas contendo `DeadObjectException` e cinco contendo `Firebase Installations Service` em cada abertura. São ocorrências textuais, possivelmente repetidas. Não identificam a causa do diálogo. Nenhuma linha do PID continha `FATAL EXCEPTION` ou `Fatal signal`. O buffer de crash consultado via REA na segunda abertura retornou zero bytes.
- **Fronteira.** O primeiro problema de observação foi o timeout. O ANR é uma anomalia de responsividade que não reapareceu na segunda execução. O primeiro impedimento funcional reproduzido foi o aviso de conexão antes de um perfil acessível. O aviso pode também refletir uma verificação local de rede. Não permite atribuir a falha a autenticação, licenciamento, catálogo, Firebase ou um protocolo específico. Nenhuma dessas barreiras foi contornada.

A hipótese de que apenas o ANR impediu a entrada perdeu força. Um perfil criado e retomado por um fluxo oficial offline na mesma build refutaria a generalização do impedimento. Uma comparação em ARM64 isolado ajudaria a quantificar quanto da lentidão pertence ao ambiente.
