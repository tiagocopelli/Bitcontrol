# Verificação em bancada

## 1. Selecionar Esc e Tab no configurador

Em ProgramaMultiConfiguracaoTeclasFixas.py, DEFAULT_PROFILES usa ESC e TAB nos botões 7 e 12 dos três perfis. KEY_MAP usa Esc e Tab. A busca em get_config_command diferencia maiúsculas de minúsculas e devolve 0 quando não encontra a tecla. Isso afeta seis das 48 posições padrão. A escolha manual dos nomes corretos na lista evita o problema.


Para o perfil Objeto, os comandos esperados são `SET:0:6:0:41` e `SET:0:11:0:43`. A interface numera os botões a partir de 1 e o protocolo começa em 0.

## 2. Confirmar a comunicação

- O configurador abre a porta a 115200 e o add-on a 9600. A diferença por si só não comprova falha em USB CDC. Testar os dois clientes separadamente.
- O configurador envia SWITCH para trocar o perfil e SET para cada posição. SAVE grava os perfis. Antes de sobrescrever a flash, registrar os perfis atuais usando DUMP em um terminal serial e fechar o terminal.
- Em save_to_flash, os SET são enviados sem aguardar cada confirmação. Para testar persistência, comparar DUMP antes e depois de reiniciar a placa. A mensagem de sucesso isolada não valida os 48 valores.
- No Blender, conectar e trocar pelo menu entre Objeto, Edição e Escultura em uma malha. Conferir os retornos OK MODE:0, OK MODE:1 e OK MODE:2 e verificar o display e um atalho diferente por perfil.

## 3. Conferir o escopo do add-on

Em operators/op_connect.py, a desconexão tenta importar voice.voice_handler dentro de um bloco que ignora exceções. O módulo foi retirado desta versão. Essa referência não impede por si só a desconexão. O autor confirmou que desativou a voz para evitar encerramentos intermitentes do Blender durante a apresentação.

## 4. Preservação

Os fontes permanecem com os nomes originais. O README do exemplo foi renomeado para README-TinyUSB.md. Configurações locais do VS Code e produtos de compilação ficam fora da cópia organizada. O ZIP geral é um pacote de projeto, não um instalador de add-on.
