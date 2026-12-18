# Verificação em bancada

## 1. Selecionar Esc e Tab no configurador

Em ProgramaMultiConfiguracaoTeclasFixas.py, DEFAULT_PROFILES usa ESC e TAB nos botões 7 e 12 dos três perfis. KEY_MAP usa Esc e Tab. A busca em get_config_command diferencia maiúsculas de minúsculas e devolve 0 quando não encontra a tecla. Isso afeta seis das 48 posições padrão. A escolha manual dos nomes corretos na lista evita o problema.


Para o perfil Objeto, os comandos esperados são `SET:0:6:0:41` e `SET:0:11:0:43`. A interface numera os botões a partir de 1 e o protocolo começa em 0.

## 2. Confirmar a comunicação

- O configurador abre a porta a 115200 e o add-on a 9600. A diferença por si só não comprova falha em USB CDC. Testar os dois clientes separadamente.
- O configurador envia SWITCH para trocar o perfil e SET para cada posição. SAVE grava os perfis. Antes de sobrescrever a flash, registrar os perfis atuais usando DUMP em um terminal serial e fechar o terminal.
- Em save_to_flash, os SET são enviados sem aguardar cada confirmação. Para testar persistência, comparar DUMP antes e depois de reiniciar a placa. A mensagem de sucesso isolada não valida os 48 valores.
- No Blender, conectar e trocar pelo menu entre Objeto, Edição e Escultura em uma malha. Conferir os retornos OK MODE:0, OK MODE:1 e OK MODE:2 e verificar o display e um atalho diferente por perfil.

## 3. Verificar o controle sem voz

Instale o ZIP atualizado, reinicie o Blender e conecte e desconecte o controle pelo painel BitControl. O complemento deve encerrar a conexão sem tentar carregar o módulo de voz. Com o firmware atualizado, o botão ligado ao GP6 não deve gerar comando de microfone nem alterar o visor. Verifique separadamente o joystick, o teclado e a troca de perfis.

## 4. Preservação

Os fontes permanecem com os nomes originais. O README do exemplo foi renomeado para README-TinyUSB.md. Configurações locais do VS Code e produtos de compilação ficam fora da cópia organizada. O ZIP geral é um pacote de projeto, não um instalador de add-on.
