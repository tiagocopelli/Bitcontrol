# Comunicação pela porta USB CDC

Cada comando termina com uma quebra de linha (LF). O [complemento](../complemento-blender/BitControl_V2/serial_handler/serial_handler.py) abre a porta a 9600 e o [configurador](../configurador/ProgramaMultiConfiguracaoTeclasFixas.py) a 115200. Os dois acessam a mesma interface em momentos diferentes. A interpretação dos comandos está em [main.c](../firmware/main.c).

| Exemplo enviado | Efeito | Resposta esperada |
| --- | --- | --- |
| `HELLO_BLENDER` | Iniciar a sessão com o Blender | `ACK_HELLO` |
| `PING` | Renovar a indicação de conexão | Sem resposta periódica obrigatória |
| `MODE:EDIT` | Selecionar o perfil de edição e atualizar o visor | `OK MODE:1` |
| `SWITCH:2` | Selecionar manualmente o perfil de escultura | `OK SWITCH 2` |
| `SET:0:6:0:41` | Associar Esc ao botão 7 do perfil Objeto | `OK SET p=0 b=6 m=0 k=41` |
| `DUMP` | Listar as configurações em memória | Listagem seguida de `OK DUMP` |
| `SAVE` | Gravar os perfis em flash | `OK SAVE` |
| `LOAD` | Recarregar os perfis na placa | `OK LOAD` |

Em `SET:perfil:botao:modificador:tecla`, o perfil vai de 0 a 2 e o botão de 0 a 15. A interface exibe os botões de 1 a 16. Os modificadores do configurador são 0 para nenhum, 1 para Ctrl, 2 para Shift, 4 para Alt e 8 para Win. O último campo é o código HID da tecla.

O firmware também envia mensagens de diagnóstico. Ao conferir a gravação, compare os valores listados por DUMP antes e depois de reiniciar a placa. Uma resposta OK isolada não identifica todos os comandos anteriores.
