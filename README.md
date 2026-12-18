# BitControl — Controle físico para o Blender

O BitControl permite navegar na cena 3D, manipular objetos e executar atalhos sem trocar manualmente o perfil do controle. Ao selecionar o modo de edição pelo menu do Blender, por exemplo, o complemento detecta a mudança e o RP2040 passa a usar os atalhos daquele modo.

![BitControl visto de cima, com teclado matricial, botões coloridos, display e joystick](imagens/prototipo.png)

**Tiago Lauriano Copelli** apresentou este protótipo na *Embedded Systems Competition* (ESC), durante o SBESC 2025. Esta versão parte do código da demonstração e remove os trechos restantes do controle de voz.

[Galeria da apresentação](imagens/README.md) · [Instalação](documentacao/instalacao.md) · [Placas e pinagem](hardware/README.md) · [Gabinete 3D](mecanica/README.md)

## Como o controle acompanha o Blender

O Raspberry Pi Pico W se apresenta ao computador como teclado USB HID e porta serial USB CDC. O primeiro canal envia atalhos à janela ativa. O segundo transporta os dados do joystick, as mensagens de conexão e os comandos de configuração.

| Ação no Blender | Mensagem USB CDC | Perfil ativo |
| --- | --- | --- |
| Selecionar um objeto em modo Objeto | `MODE:OBJECT` | 0 · Objeto |
| Entrar em modo Edição | `MODE:EDIT` | 1 · Edição |
| Entrar em modo Escultura | `MODE:SCULPT` | 2 · Escultura |

O complemento detecta o modo ativo mesmo quando a mudança vem do menu da interface. O visor ST7920 mostra as funções dos seis botões em destaque. A tecla F8 abre um menu radial contextual. O painel lateral também permite escolher entre controlar a vista e manipular um objeto, além de ajustar sensibilidade e suavização.

## Controles e perfis

A placa tem **12 botões físicos** ligados ao PCF8575. O firmware e o configurador mantêm 16 posições por perfil. Quatro posições não têm botão nesta placa. O teclado matricial 4 × 4 usa outro expansor, o PCF8574, e é lido separadamente.

| Componente | Implementação | Onde encontrar |
| --- | --- | --- |
| Firmware | C, Pico SDK, TinyUSB, leitura de entradas e gravação em flash | [Código do RP2040](firmware/main.c) |
| Complemento | Python, API do Blender, pySerial e PyAutoGUI | [Código](complemento-blender/BitControl_V2/__init__.py) · [ZIP para instalação](complemento-blender/BitControl_V2.zip) |
| Configurador | Python, Tkinter e pySerial | [Aplicativo de perfis](configurador/ProgramaMultiConfiguracaoTeclasFixas.py) |
| Eletrônica | Projetos EasyEDA, esquemas, layouts e tabelas de conexão | [Placas](hardware/README.md) |
| Mecânica | Gabinete do protótipo | [Modelo STL](mecanica/CaseFinal.stl) |

## Primeira utilização

1. Siga o [guia de instalação](documentacao/instalacao.md) para preparar a placa e instalar o complemento.
2. Com o configurador fechado, abra uma cena de teste com um cubo. Na vista 3D, pressione **N**, escolha **BitControl**, selecione a porta do Pico e clique em **Connect**.
3. Alterne entre Objeto, Edição e Escultura pelo menu do Blender. Confira o perfil no visor a cada troca.
4. Para personalizar os atalhos, clique em **Disconnect** antes de abrir o configurador. Confira as seleções de Esc e Tab antes de gravar os perfis.

[Protocolo serial](documentacao/protocolo.md) · [Verificação em bancada e limitações](documentacao/revisao.md)

## Versão apresentada

O reconhecimento de voz foi desativado para a apresentação. Nesta revisão, o firmware deixou de enviar o comando serial de microfone ao pressionar o botão ligado ao GP6 e o complemento não carrega módulos de voz. A interface de áudio ainda aparece nas fotografias da montagem. O código preserva os identificadores e textos de interface originais.

## Autoria e licenças

Projeto de [Tiago Lauriano Copelli](https://github.com/tiagocopelli). O firmware parte do [exemplo HID composto do TinyUSB](firmware/README-TinyUSB.md), cuja [licença MIT](firmware/LICENSE.TXT) acompanha o código. Ainda não foi definida uma licença geral para os demais materiais.
