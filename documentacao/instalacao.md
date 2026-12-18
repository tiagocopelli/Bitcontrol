# Instalação e primeiro teste

Os comandos abaixo partem da raiz do repositório no PowerShell. Se a placa já executa o firmware da apresentação, comece pelo complemento. Antes de regravar uma placa configurada, salve a saída de `DUMP` em um terminal serial e feche o terminal.

## 1. Compilar para o Raspberry Pi Pico W

Use CMake 3.13 ou superior, compilador ARM bare-metal e Pico SDK com o submódulo TinyUSB. O [CMakeLists.txt](../firmware/CMakeLists.txt) indica Pico SDK 2.1.1 e placa pico_w. Abra um terminal com o ambiente do SDK carregado e PICO_SDK_PATH definido.

```powershell
cmake -S firmware -B build -DPICO_BOARD=pico_w
cmake --build build
Get-ChildItem build -Recurse -Filter dev_hid_composite.uf2
```

Com o Pico desconectado, mantenha BOOTSEL pressionado enquanto conecta o cabo USB de dados. Solte o botão e copie o UF2 gerado para a unidade RPI-RP2. Aguarde o reinício e identifique a porta COM no Gerenciador de Dispositivos.

## 2. Instalar o complemento

O arquivo [BitControl_V2.zip](../complemento-blender/BitControl_V2.zip) contém o complemento original. O nome da pasta foi mantido. Os metadados internos declaram versão 3.0 e Blender 4.2.0.

No console Python do Blender, use os comandos abaixo para verificar o ambiente. Se os módulos já estiverem disponíveis, pule a instalação.

```python
import sys
print(sys.executable)
import serial, pyautogui
```

Se faltar algum módulo, use o caminho do Python exibido pelo Blender no PowerShell. Substitua o caminho de exemplo pelo caminho real.

```powershell
$pythonBlender = "C:\caminho\do\python.exe"
& $pythonBlender -m pip install pyserial PyAutoGUI
```

Reinicie o Blender. Nas preferências, abra a seção de complementos, escolha a instalação a partir do disco, selecione o ZIP do complemento e habilite o BitControl. Abra o painel lateral da vista 3D com N. Em BitControl, informe a porta em COM Port e pressione Connect. Use uma cena descartável para testar os atalhos.

## 3. Configurar os botões

Desconecte o complemento antes de abrir a mesma porta pelo configurador. Use Python 3 com Tkinter.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r configurador/requirements.txt
.\.venv\Scripts\python.exe configurador/ProgramaMultiConfiguracaoTeclasFixas.py
```

Selecione a porta, clique em Conectar e escolha uma aba de perfil. Selecione manualmente Esc e Tab nos campos correspondentes, conforme a [verificação em bancada](revisao.md). Use Aplicar Perfil Atual para testar. Salvar na Flash envia os três perfis da interface e substitui a configuração persistente. Carregar da Flash recarrega os dados na placa, sem preencher os campos da interface. Confira a saída de DUMP antes de salvar novamente.

## Diagnóstico

| Sintoma | Verificação |
| --- | --- |
| Porta indisponível | Feche o terminal serial e desconecte o outro aplicativo. Confirme a porta após reiniciar a placa. |
| Falha ao importar serial | Verifique se pySerial foi instalado no interpretador que executa o aplicativo. |
| Perfil não muda | Selecione uma malha, confirme a conexão e alterne o modo pelo menu. Consulte as [mensagens esperadas](protocolo.md). |
| Botões fora da ordem esperada | Confira o [mapeamento de H3 e H4](../hardware/README.md) com uma tecla por vez. |
