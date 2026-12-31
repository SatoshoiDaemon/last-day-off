# M2 · Ambiente de execução

Em 28/12/2026, a partir de `a9c90ad`, instalamos a distribuição Android 1.55.2 (600914) em um AVD descartável. A instalação preservou assinaturas, dados e bibliotecas dos três APKs locais. Nenhuma conta, serviço de produção, modificação do aplicativo ou transferência de amostras integrou o ensaio.

## Integridade e ferramentas

O [verificador](../scripts/verify.py) confirmou oito SHA-256, os cinco membros do XAPK contra o disco, os CRCs e quatro extrações. Os APKs base, ARM64 e pacote de dados têm respectivamente 2.624, 29 e 5.211 entradas. Foram reconhecidos Unity 6000.3.29f1, IL2CPP v39 e 5.080 bundles Android do Addressables 3.1.0. Usamos a análise estática da M1 sem regenerar DLLs. As versões e os comandos estão na [toolchain](toolchain.md#m2).

| Componente | Evidência local e consequência |
| --- | --- |
| Linux x86-64, kernel 7.2.15-4, 4 CPUs lógicas, cerca de 11 GiB de RAM | KVM disponível, API 12. O namespace de usuário permitiu criar rede isolada sem alterar a rede da sessão principal. |
| Emulator 37.3.10.0, imagem Google APIs x86_64 API 36 rev. 7 | Android 16 expôs x86_64 e arm64-v8a com `libndk_translation.so`. O pacote instalado selecionou ARM64. A carga de IL2CPP confirma que a ponte funcionou ao menos até a inicialização. |
| Pixel 5 virtual, 2 vCPUs, 3.072 MiB, dados de 10 GiB | 720×1280 a 320 dpi, teclado habilitado, SwiftShader, sem janela, áudio ou câmeras. A Unity informou 2.976 MB. |
| REA 7.2.0 com Node 26.13.1 e ADB 1.0.41 (37.0.3-16887417) | Inspeções de dispositivo, pacote, tela e janela, capturas e logcat. ADB complementou o diagnóstico com `dumpsys`, PID, buffers e controle do AVD. O Node 26.12.0 do sistema foi rejeitado pelo REA. |

## Alternativas avaliadas

| Opção | Compatibilidade e custo | Decisão |
| --- | --- | --- |
| Android Emulator x86_64 com tradução ARM64 | KVM acelera o convidado x86. A imagem específica fornece tradução das bibliotecas ARM. Há custo adicional de tradução e renderização por software. | Única rota executada. Traz [snapshots do AVD](https://developer.android.com/studio/run/emulator-snapshots) e permitiu repetir o teste sem tocar no Android de uso pessoal. |
| Waydroid | Ausentes o executável e os dispositivos Binder procurados. A [documentação do projeto](https://docs.waydro.id/usage/install-and-run-android-applications) alerta para aplicativos exclusivamente ARM em x86_64. Seria preciso validar uma ponte compatível, o isolamento e a restauração do contêiner. | Não preparado neste host. Menor sobrecarga gráfica é hipótese, sem medição. |
| Convidado ARM64 integral via QEMU | Sem `qemu-system-aarch64` e sem uma imagem Android ARM64 preparada. A [aceleração de VM](https://developer.android.com/studio/run/emulator-acceleration) depende de arquitetura compatível com o host. Emulação de CPU e integração gráfica exigiriam outra linha de base. | Alternativa de diagnóstico, sem previsão de desempenho. |
| Dispositivo ARM64 dedicado sob ADB | Evitaria tradução de instruções e permitiria comparar o driver gráfico real. Exigiria aparelho descartável, isolamento independente dos rádios e restauração verificável. | Controle futuro para separar efeitos do emulador. Nenhum aparelho pessoal usado. |

## Isolamento e retorno à linha de base

1. Criar diretórios privados com `umask 077` e um namespace de usuário e rede via `unshare -Urn`. Iniciar **dentro dele** servidor ADB, emulador e operações REA. Habilitar apenas loopback. Verificar interfaces e ausência de rotas externas. A barreira de rede antecede o boot, inclusive para serviços do sistema.
2. Após o boot, habilitar modo avião, desligar Wi-Fi e dados, conferir ausência de rede padrão e do pacote. Salvar e listar `system_default` antes de instalar. O boot reportado levou 98,519 s. A gravação do snapshot foi demorada e os relógios do host e do convidado divergiram.
3. Instalar base, configuração ARM64 e pack juntos com `adb install-multiple`. Sucesso em 252,863 s de parede. Executar uma abertura limpa e uma segunda após parada do processo preservando dados. Conferir novamente a rede. Não usar a duração de instalação para estimar a velocidade do jogo.
4. Carregar o snapshot explicitamente. A console retornou OK. O ADB confirmou boot completo, pacote de sistema Android presente, cliente ausente, modo avião ativo e nenhuma rede padrão. Encerrar emulador e servidor ADB. Houve avisos de recursos gráficos na restauração. Os controles validam o estado observável do sistema, sem comparar cada bloco de disco ou garantir restauração gráfica perfeita.

O isolamento cobre conectividade externa do laboratório. Os diretórios privados continuam no host e incluem material sensível. Recriar o AVD se mudar a imagem, o emulador ou a configuração. Nunca publicar snapshots.

## Ghidra

O diagnóstico REA não encontrou Ghidra. A consulta local `pacman -Si ghidra` indicou 12.1.2-2, cerca de 355 MiB para baixar e 742 MiB instalado. Há OpenJDK 27 no host. A [instrução oficial](https://github.com/NationalSecurityAgency/ghidra) indica JDK 25 de 64 bits. Uma instalação futura deve validar o par de versões e manter projetos privados. Adiamos a instalação. Não houve sinal fatal nativo atribuído ao cliente e o alerta visível já responde à questão de entrada. Uma falha nativa reproduzível justificaria correlacionar a pilha local com a biblioteca da mesma build.
