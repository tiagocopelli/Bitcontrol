# BitControl • Hardware da apresentação

A placa de botões e o shield de display têm projetos independentes. Os mapas abaixo usam os registros de conexão dos layouts EasyEDA e o código da apresentação no SBESC 2025. As quatro figuras vêm do apêndice do relatório do Digital Twin do braço robótico. Aquele projeto reutiliza as placas. As conexões externas do robô não fazem parte desta descrição.

## Placa de botões

[Esquemático](figuras/botoes-esquema.png) · [Layout](figuras/botoes-layout.png) · [Conexões por terminal](botoes-conexoes.csv)

![Layout da placa de botões](figuras/botoes-layout.png)

O autor confirmou 12 botões físicos para 16 posições programáveis por perfil. Quatro posições não têm botão nesta PCB. Cada uma liga uma rede ao GND quando pressionada. GP nesta placa identifica uma rede do expansor, não o GPIO do Pico. O teclado matricial 4 × 4 é lido separadamente pelo PCF8574.

| Chave | Rede | Conector e pino | Botão no configurador |
|---|---|---|---|
| SW1 | GP07 | H4-10 | 1 |
| SW5 | GP04 | H4-7 | 2 |
| SW2 | GP05 | H4-8 | 3 |
| SW6 | GP06 | H4-9 | 4 |
| SW4 | GP02 | H4-5 | 5 |
| SW7 | GP01 | H4-4 | 6 |
| SW3 | GP03 | H4-6 | 7 |
| SW8 | GP00 | H4-3 | 8 |
| SW10 | GP10 | H3-1 | a confirmar |
| SW9 | GP11 | H3-2 | a confirmar |
| SW12 | GP12 | H3-3 | a confirmar |
| SW11 | GP13 | H3-4 | a confirmar |

Os oito primeiros números seguem os nomes de rede e o remapeamento de [pcf8575.c](../firmware/pcf8575.c), supondo H4 ligado em ordem a P00–P07. H3 também expõe GP14–GP17 sem chaves correspondentes no layout.

### Por que conferir H3

O firmware combina dois bytes e usa índices de bit de 0 a 15. Se GP10–GP17 seguirem P10–P17 do expansor em ordem, os bits serão 8–15. Nesse caso, SW10, SW9, SW12 e SW11 acionariam respectivamente os botões 13, 14, 10 e 12. Os comentários em main.c sugerem outra ordem. A numeração das redes sozinha não comprova a orientação do módulo.

Para verificar sem gravar na flash, desconecte o add-on e o configurador, abra a porta serial e pressione uma chave por vez. Em uma linha PCF8575 com MASK diferente de zero, identifique o único bit ativo. O botão exibido é o índice desse bit mais um. Por exemplo, MASK=0x0100 indica o botão 9. Registre a ordem das quatro chaves antes de alterar rótulos ou código.

## Shield do display ST7920

[Esquemático](figuras/shield-esquema.png) · [Layout](figuras/shield-layout.png) · [Conexões por terminal](shield-conexoes.csv)

![Layout do shield](figuras/shield-layout.png)

| Função | GPIO do RP2040 | Conector U1 | Display H1 |
|---|---|---|---|
| Seleção RS/CS | GP17 | 6 | 4 |
| Relógio E/SCK | GP18 | 1 | 6 |
| Dados R/W e MOSI | GP19 | 3 | 5 |
| Reset | GP20 | 5 | 17 |

As quatro redes correspondem às definições de [st7920_spi.c](../firmware/st7920_spi.c). H1-15 está em GND. H2 e H3 compartilham GP04, GP08, GP09, 5V e GND nessa ordem. [encoder.c](../firmware/encoder.c) usa GP04 para CLK e GP08 para DT. O uso de GP09 não foi confirmado.

## Barramento de expansão

O código configura I²C0 em GP0 (SDA) e GP1 (SCL) a 400 kHz. Os endereços no firmware são 0x27 para o PCF8575 e 0x22 para o PCF8574. Os layouts não demonstram a seleção de endereço nos módulos externos. A revisão é documental e não inclui teste de continuidade, validação elétrica ou ensaio do protótipo.

## Arquivos editáveis

Abra no EasyEDA o [projeto da placa de botões](easyeda/BitControl.eprj) ou o [projeto do shield](easyeda/Shield-Display.eprj). Cada arquivo reúne uma folha de esquemático e um layout de PCB. Os CSV listam as redes por terminal e usam ponto e vírgula como separador. Uma célula vazia indica um terminal sem rede nomeada no layout.
