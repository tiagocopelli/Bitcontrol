import tkinter as tk
from tkinter import ttk
import serial
import serial.tools.list_ports
import time

# Mapas de Modificadores e Teclas
MODIFIER_MAP = {'Nenhum': 0, 'Ctrl': 1, 'Shift': 2, 'Alt': 4, 'Win': 8}
KEY_MAP = {
    'Nenhum':0,
    'A':4, 'B':5, 'C':6, 'D':7, 'E':8, 'F':9, 'G':10, 'H':11, 'I':12, 'J':13,
    'K':14, 'L':15, 'M':16, 'N':17, 'O':18, 'P':19, 'Q':20, 'R':21, 'S':22,
    'T':23, 'U':24, 'V':25, 'W':26, 'X':27, 'Y':28, 'Z':29,
    '1':30, '2':31, '3':32, '4':33, '5':34, '6':35, '7':36, '8':37, '9':38, '0':39,
    'Enter':40, 'Esc':41, 'Backspace':42, 'Tab':43, 'Space':44,
    'F1':58, 'F2':59, 'F3':60, 'F4':61, 'F5':62, 'F6':63, 'F7':64, 'F8':65, 
    'F9':66, 'F10':67, 'F11':68, 'F12':69
}

# ================================
# PRÉ-CONFIGURAÇÃO AO INICIAR
# ================================
DEFAULT_PROFILES = {
    0: {  # Perfil Objeto
        0: ("Nenhum", "Nenhum"),
        1: ("Nenhum", "Nenhum"),
        2: ("Nenhum", "Nenhum"),
        3: ("Nenhum", "Nenhum"),
        4: ("Nenhum", "Nenhum"),
        5: ("Nenhum", "Nenhum"),
        6: ("Nenhum", "ESC"),
        7: ("Shift", "Nenhum"),
        8: ("Nenhum", "Nenhum"),
        9: ("Nenhum", "F8"),
        10: ("Nenhum", "Nenhum"),
        11: ("Nenhum", "TAB"),
        12: ("Nenhum", "T"),
        13: ("Nenhum", "N"),
        14: ("Nenhum", "Nenhum"),
        15: ("Nenhum", "Nenhum")
    },
    1: {  # Perfil Edição
        0: ("Nenhum", "Nenhum"),
        1: ("Nenhum", "Nenhum"),
        2: ("Nenhum", "Nenhum"),
        3: ("Nenhum", "Nenhum"),
        4: ("Nenhum", "Nenhum"),
        5: ("Nenhum", "Nenhum"),
        6: ("Nenhum", "ESC"),
        7: ("Shift", "Nenhum"),
        8: ("Nenhum", "Nenhum"),
        9: ("Nenhum", "F8"),
        10: ("Nenhum", "Nenhum"),
        11: ("Nenhum", "TAB"),
        12: ("Nenhum", "T"),
        13: ("Nenhum", "N"),
        14: ("Nenhum", "Nenhum"),
        15: ("Nenhum", "Nenhum")
    },
    2: {  # Perfil Escultura
        0: ("Nenhum", "Nenhum"),
        1: ("Nenhum", "Nenhum"),
        2: ("Nenhum", "Nenhum"),
        3: ("Nenhum", "Nenhum"),
        4: ("Nenhum", "Nenhum"),
        5: ("Nenhum", "Nenhum"),
        6: ("Nenhum", "ESC"),
        7: ("Shift", "Nenhum"),
        8: ("Nenhum", "Nenhum"),
        9: ("Nenhum", "F8"),
        10: ("Nenhum", "Nenhum"),
        11: ("Nenhum", "TAB"),
        12: ("Nenhum", "T"),
        13: ("Nenhum", "N"),
        14: ("Nenhum", "Nenhum"),
        15: ("Nenhum", "Nenhum")
    }
}


class ButtonConfig(tk.Frame):
    """Frame para configuração de um botão"""
    def __init__(self, parent, button_index, button_name, show_on_display=True):
        super().__init__(parent)
        self.button_index = button_index
        self.show_on_display = show_on_display
        
        display_info = " (Display)" if show_on_display else " (Não mostra)"
        label_text = f"{button_name}{display_info}:"
        ttk.Label(self, text=label_text, width=22, anchor='w').pack(side=tk.LEFT, padx=5)
        
        self.mod_var = tk.StringVar(value='Nenhum')
        self.key_var = tk.StringVar(value='Nenhum')
        
        ttk.Combobox(self, textvariable=self.key_var, values=list(KEY_MAP.keys()), 
                    width=10, state="readonly").pack(side=tk.RIGHT)
        ttk.Label(self, text="+").pack(side=tk.RIGHT, padx=2)
        ttk.Combobox(self, textvariable=self.mod_var, values=list(MODIFIER_MAP.keys()), 
                    width=8, state="readonly").pack(side=tk.RIGHT)

    def get_config_command(self, profile_index):
        mod = MODIFIER_MAP.get(self.mod_var.get(), 0)
        key = KEY_MAP.get(self.key_var.get(), 0)
        return f"SET:{profile_index}:{self.button_index}:{mod}:{key}\n"


class ProfilePage(tk.Frame):
    """Página de perfil com separação entre botões do display e outros - 16 botões"""
    def __init__(self, parent):
        super().__init__(parent)
        self.button_configs = []

        display_frame = ttk.LabelFrame(self, text="Botões Mostrados no Display (1-6)", padding="10")
        display_frame.pack(fill='x', pady=5, padx=10)
        
        display_button_names = [
            "Botão 1 (GP07/P0)", 
            "Botão 2 (GP04/P1)", 
            "Botão 3 (GP05/P2)", 
            "Botão 4 (GP06/P3)", 
            "Botão 5 (GP02/P4)", 
            "Botão 6 (GP01/P5)"
        ]

        for i in range(6):
            config = ButtonConfig(display_frame, i, display_button_names[i], True)
            row, col = divmod(i, 2)
            config.grid(row=row, column=col, sticky="ew", pady=3, padx=10)
            self.button_configs.append(config)

        hidden_frame = ttk.LabelFrame(self, text="Botões Não Mostrados no Display (7-16)", padding="10")
        hidden_frame.pack(fill='x', pady=5, padx=10)
        
        hidden_button_names = [
            "Botão 7 (GP03/P6)",
            "Botão 8 (GP00/P7)", 
            "Botão 9 (P10)",
            "Botão 10 (P11)",
            "Botão 11 (P12)",
            "Botão 12 (GP08/P13)",
            "Botão 13 (P14)",
            "Botão 14 (P15)",
            "Botão 15 (P16)",
            "Botão 16 (P17)"
        ]

        for i in range(6, 16):
            config = ButtonConfig(hidden_frame, i, hidden_button_names[i-6], False)
            row, col = divmod(i-6, 2)
            config.grid(row=row, column=col, sticky="ew", pady=3, padx=10)
            self.button_configs.append(config)


class App(tk.Tk):
    """Aplicativo principal"""
    def __init__(self):
        super().__init__()
        self.title("Configurador de Perfis BitControl - 16 Botões PCF8575")
        self.geometry("900x850")
        self.pico_serial = None

        # Frame conexão
        connection_frame = ttk.LabelFrame(self, text="Conexão", padding="10")
        connection_frame.pack(pady=10, padx=10, fill='x')
        ports = [port.device for port in serial.tools.list_ports.comports()]
        self.port_selector = ttk.Combobox(connection_frame, values=ports, state="readonly")
        if ports:
            self.port_selector.current(0)
        self.port_selector.pack(side=tk.LEFT, padx=10, fill='x', expand=True)
        self.connect_button = ttk.Button(connection_frame, text="Conectar", command=self.toggle_connection)
        self.connect_button.pack(side=tk.LEFT)

        # A­bas
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(pady=10, padx=10, expand=True, fill="both")

        profile_names = ["Perfil Objeto", "Perfil Edição", "Perfil Escultura"]
        self.profile_pages = []
        for name in profile_names:
            page = ProfilePage(self.notebook)
            self.profile_pages.append(page)
            self.notebook.add(page, text=name)

        # Ações
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10)
        
        ttk.Button(action_frame, text="Aplicar Perfil Atual", 
                  command=self.apply_current_profile).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Aplicar TODOS os Perfis", 
                  command=self.apply_all_profiles).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Salvar na Flash", 
                  command=self.save_to_flash).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="Carregar da Flash", 
                  command=self.load_from_flash).pack(side=tk.LEFT, padx=5)

        # Status
        self.status_bar = ttk.Label(self, text="Desconectado", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Evento troca de aba
        self.notebook.bind("<<NotebookTabChanged>>", self.handle_tab_change)

        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # ========= APLICA PRE-CONFIGURAÇÃO NO INÍCIO ==========
        self.apply_default_profiles()


    # ------------------------
    # APLICA CONFIG INICIAL
    # ------------------------
    def apply_default_profiles(self):
        for profile_index, page in enumerate(self.profile_pages):
            if profile_index not in DEFAULT_PROFILES:
                continue
            
            profile_defaults = DEFAULT_PROFILES[profile_index]

            for button_index, (mod, key) in profile_defaults.items():
                config_widget = page.button_configs[button_index]
                config_widget.mod_var.set(mod)
                config_widget.key_var.set(key)


    def handle_tab_change(self, event):
        self.switch_profile()

    def switch_profile(self):
        if not (self.pico_serial and self.pico_serial.is_open):
            return
        profile_index = self.notebook.index(self.notebook.select())
        command = f"SWITCH:{profile_index}\n"
        self.send_command(command)
        self.status_bar.config(text=f"Perfil alterado para: {profile_index}")

    def apply_current_profile(self):
        if not (self.pico_serial and self.pico_serial.is_open):
            self.status_bar.config(text="Erro: Conecte-se ao Pico primeiro")
            return
            
        profile_index = self.notebook.index(self.notebook.select())
        page = self.profile_pages[profile_index]
        self.status_bar.config(text=f"Aplicando perfil {profile_index}...")
        self.update_idletasks()
        
        success_count = 0
        total_buttons = len(page.button_configs)
        
        for config_widget in page.button_configs:
            command = config_widget.get_config_command(profile_index)
            if self.send_command(command, wait_for_response=True):
                success_count += 1
            time.sleep(0.1)
            
        self.status_bar.config(text=f"Perfil {profile_index} aplicado! ({success_count}/{total_buttons} botões configurados)")

    def apply_all_profiles(self):
        if not (self.pico_serial and self.pico_serial.is_open):
            self.status_bar.config(text="Erro: Conecte-se ao Pico primeiro")
            return
            
        self.status_bar.config(text="Aplicando TODOS os perfis...")
        self.update_idletasks()
        
        total_success = 0
        total_buttons = 0
        
        for profile_index, page in enumerate(self.profile_pages):
            profile_success = 0
            for config_widget in page.button_configs:
                command = config_widget.get_config_command(profile_index)
                if self.send_command(command, wait_for_response=True):
                    profile_success += 1
                time.sleep(0.08)
                total_buttons += 1
            
            total_success += profile_success
            
        self.status_bar.config(text=f"Todos os perfis aplicados! ({total_success}/{total_buttons} configurações)")

    def save_to_flash(self):
        if not (self.pico_serial and self.pico_serial.is_open):
            self.status_bar.config(text="Erro: Conecte-se ao Pico primeiro")
            return
            
        self.status_bar.config(text="Salvando todos os perfis na flash...")
        self.update_idletasks()
        
        for profile_index, page in enumerate(self.profile_pages):
            for config_widget in page.button_configs:
                command = config_widget.get_config_command(profile_index)
                self.send_command(command, wait_for_response=False)
                time.sleep(0.05)
        
        if self.send_command("SAVE\n", wait_for_response=True):
            self.status_bar.config(text="Perfis salvos na flash com sucesso!")
        else:
            self.status_bar.config(text="Falha ao salvar na flash")

    def load_from_flash(self):
        if not (self.pico_serial and self.pico_serial.is_open):
            self.status_bar.config(text="Erro: Conecte-se ao Pico primeiro")
            return
            
        if self.send_command("LOAD\n", wait_for_response=True):
            self.status_bar.config(text="Perfis carregados da flash!")
        else:
            self.status_bar.config(text="Falha ao carregar da flash")

    def toggle_connection(self):
        if self.pico_serial and self.pico_serial.is_open:
            self.pico_serial.close()
            self.pico_serial = None
            self.status_bar.config(text="Desconectado")
            self.connect_button.config(text="Conectar")
        else:
            try:
                port = self.port_selector.get()
                if not port:
                    self.status_bar.config(text="Selecione uma porta")
                    return
                self.pico_serial = serial.Serial(port, baudrate=115200, timeout=1)
                time.sleep(2)
                self.status_bar.config(text=f"Conectado a {port}")
                self.connect_button.config(text="Desconectar")
                self.switch_profile()
            except Exception as e:
                self.status_bar.config(text=f"Erro: {str(e)}")
                if hasattr(self, 'pico_serial') and self.pico_serial:
                    self.pico_serial.close()
                    self.pico_serial = None

    def send_command(self, command, wait_for_response=True):
        if not (self.pico_serial and self.pico_serial.is_open):
            self.status_bar.config(text="Erro: Pico não está conectado")
            return False
        try:
            self.pico_serial.reset_input_buffer()
            self.pico_serial.write(command.encode('utf-8'))
            print(f"Enviado: {command.strip()}")
            
            if wait_for_response:
                start_time = time.time()
                while time.time() - start_time < 3.0:
                    if self.pico_serial.in_waiting:
                        response = self.pico_serial.readline().decode('utf-8').strip()
                        print(f"Recebido: {response}")
                        
                        if response.startswith("OK") or response.startswith("ACK"):
                            return True
                        elif response.startswith("ERRO"):
                            print(f"Erro do dispositivo: {response}")
                            return False
                
                print("Timeout aguardando resposta")
                return False
            return True
            
        except Exception as e:
            print(f"Erro ao enviar comando: {e}")
            self.status_bar.config(text=f"Erro de comunicação: {e}")
            return False

    def on_closing(self):
        if self.pico_serial and self.pico_serial.is_open:
            self.pico_serial.close()
        self.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()
