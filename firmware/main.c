#include "main.h"

// ---------- Configurações ----------
#define I2C_PORT i2c0
#define I2C_SDA_PIN 0
#define I2C_SCL_PIN 1
#define I2C_BAUDRATE 400000

#define DEBOUNCE_MS 100
#define NUM_LOCK_BUTTON_PIN 5  
#define NUM_LOCK_LED_PIN 11
#define MIC_BUTTON_PIN 6


// ---------- Mapeamento dos 16 Botões ----------
// TOTAL: 16 botões (6 personalizados + 10 fixos)

// Botões personalizados (mostrados no display)
#define BTN1_IDX 0   // GP07 - Botão 1 personalizado
#define BTN2_IDX 1   // GP04 - Botão 2 personalizado  
#define BTN3_IDX 2   // GP05 - Botão 3 personalizado
#define BTN4_IDX 3   // GP06 - Botão 4 personalizado
#define BTN5_IDX 4   // GP02 - Botão 5 personalizado
#define BTN6_IDX 5   // GP01 - Botão 6 personalizado

// Botões fixos (10 botões - não mostrados no display)
#define BTN_FIXO1_IDX   6   // GP03  - Fixo 1
#define BTN_FIXO2_IDX   7   // GP00  - Fixo 2
#define BTN_FIXO3_IDX   8   // GP13  - Fixo 3
#define BTN_FIXO4_IDX   9   // GP10  - Fixo 4
#define BTN_FIXO5_IDX   10  // GP12  - Fixo 5
#define BTN_FIXO6_IDX   11  // GP11  - Fixo 6
#define BTN_FIXO7_IDX   12  // GP14  - Fixo 7
#define BTN_FIXO8_IDX   13  // GP15  - Fixo 8
#define BTN_FIXO9_IDX   14  // GP16  - Fixo 9
#define BTN_FIXO10_IDX  15  // GP17  - Fixo 10

#define TOTAL_BUTTONS 16

// ---------- Variáveis globais ----------
static Profile profiles[NUM_PROFILES];
static int current_profile = 0;
static uint32_t serial_buf_idx = 0;
static char last_keypad_char = '\0';
static bool num_lock_active = false;
bool mic_listening = false;
bool last_mic_state = false;        
absolute_time_t mic_end_time;

// ---------- Estado Blender ----------
static bool is_blender_connected = false;
static absolute_time_t last_blender_ping_time;
#define BLENDER_TIMEOUT_MS 5000

// ---------- Debounce ----------
static bool last_state[TOTAL_BUTTONS];
static absolute_time_t last_change_time[TOTAL_BUTTONS];

// ---------- Serial ----------
#define SERIAL_BUF_SIZE 256
static char serial_buf[SERIAL_BUF_SIZE];

// ---------- Protótipos ----------
void init_i2c_bus(void);
void process_serial_line(const char *line);
void check_serial(void);
void hid_task_poll(void);
uint8_t keymap_hid(char k);
void update_display_menu(void);
void get_key_string(uint8_t modifier, uint8_t keycode, char* buf, size_t buf_size);
void check_num_lock_button(void);
bool load_profiles(void);
void save_profiles(void);
void update_connection_status(void);
// ---------- Inicializa I2C ----------
void init_i2c_bus(void) {
    i2c_init(I2C_PORT, I2C_BAUDRATE);
    gpio_set_function(I2C_SDA_PIN, GPIO_FUNC_I2C);
    gpio_set_function(I2C_SCL_PIN, GPIO_FUNC_I2C);
    gpio_pull_up(I2C_SDA_PIN);
    gpio_pull_up(I2C_SCL_PIN);
}

// ---------- Carregar Perfis ----------
bool load_profiles(void) {
    if (!flash_load_profiles(profiles)) {
        printf("Perfis não encontrados na flash. Usando padrão.\n");
        
        // Configuração padrão para os 16 botões
        memset(profiles, 0, sizeof(profiles));
        
        // Perfil Objeto
        profiles[0].buttons[BTN1_IDX].modifier = 0;           // BTN1: G - Mover
        profiles[0].buttons[BTN1_IDX].keycode = HID_KEY_G;
        profiles[0].buttons[BTN2_IDX].modifier = 0;           // BTN2: R - Rotacionar
        profiles[0].buttons[BTN2_IDX].keycode = HID_KEY_R;
        profiles[0].buttons[BTN3_IDX].modifier = 0;           // BTN3: S - Escalar
        profiles[0].buttons[BTN3_IDX].keycode = HID_KEY_S;
        profiles[0].buttons[BTN4_IDX].modifier = 0;           // BTN4: TAB - Alternar modo
        profiles[0].buttons[BTN4_IDX].keycode = HID_KEY_TAB;
        profiles[0].buttons[BTN5_IDX].modifier = 0;           // BTN5: E - Extrudar
        profiles[0].buttons[BTN5_IDX].keycode = HID_KEY_E;
        profiles[0].buttons[BTN6_IDX].modifier = 0;           // BTN6: F - Preencher
        profiles[0].buttons[BTN6_IDX].keycode = HID_KEY_F;
        
        // Botões fixos - padrão
        profiles[0].buttons[BTN_FIXO1_IDX].modifier = 0;     // F1: ESC
        profiles[0].buttons[BTN_FIXO1_IDX].keycode = HID_KEY_ESCAPE;
        profiles[0].buttons[BTN_FIXO2_IDX].modifier = KEYBOARD_MODIFIER_LEFTSHIFT; // F2: SHIFT
        profiles[0].buttons[BTN_FIXO2_IDX].keycode = 0;
        profiles[0].buttons[BTN_FIXO3_IDX].modifier = 0;     // F3: TAB
        profiles[0].buttons[BTN_FIXO3_IDX].keycode = HID_KEY_TAB;
        profiles[0].buttons[BTN_FIXO4_IDX].modifier = 0;     // F4: F8
        profiles[0].buttons[BTN_FIXO4_IDX].keycode = HID_KEY_F8;
        profiles[0].buttons[BTN_FIXO5_IDX].modifier = KEYBOARD_MODIFIER_LEFTCTRL; // F5: CTRL+Z
        profiles[0].buttons[BTN_FIXO5_IDX].keycode = HID_KEY_Z;
        profiles[0].buttons[BTN_FIXO6_IDX].modifier = KEYBOARD_MODIFIER_LEFTCTRL; // F6: CTRL+Y
        profiles[0].buttons[BTN_FIXO6_IDX].keycode = HID_KEY_Y;
        profiles[0].buttons[BTN_FIXO7_IDX].modifier = 0;     // F7: F9
        profiles[0].buttons[BTN_FIXO7_IDX].keycode = HID_KEY_F9;
        profiles[0].buttons[BTN_FIXO8_IDX].modifier = 0;     // F8: F10
        profiles[0].buttons[BTN_FIXO8_IDX].keycode = HID_KEY_F10;
        profiles[0].buttons[BTN_FIXO9_IDX].modifier = KEYBOARD_MODIFIER_LEFTCTRL; // F9: CTRL+S
        profiles[0].buttons[BTN_FIXO9_IDX].keycode = HID_KEY_S;
        profiles[0].buttons[BTN_FIXO10_IDX].modifier = 0;    // F10: SPACE
        profiles[0].buttons[BTN_FIXO10_IDX].keycode = HID_KEY_SPACE;
        
        // Perfil Edição
        profiles[1].buttons[BTN1_IDX].modifier = 0;           // BTN1: K - Faca
        profiles[1].buttons[BTN1_IDX].keycode = HID_KEY_K;
        profiles[1].buttons[BTN2_IDX].modifier = 0;           // BTN2: I - Inserir
        profiles[1].buttons[BTN2_IDX].keycode = HID_KEY_I;
        profiles[1].buttons[BTN3_IDX].modifier = 0;           // BTN3: C - Borda
        profiles[1].buttons[BTN3_IDX].keycode = HID_KEY_C;
        profiles[1].buttons[BTN4_IDX].modifier = 0;           // BTN4: M - Mesclar
        profiles[1].buttons[BTN4_IDX].keycode = HID_KEY_M;
        profiles[1].buttons[BTN5_IDX].modifier = 0;           // BTN5: X - Dissolver
        profiles[1].buttons[BTN5_IDX].keycode = HID_KEY_X;
        profiles[1].buttons[BTN6_IDX].modifier = 0;           // BTN6: W - Especial
        profiles[1].buttons[BTN6_IDX].keycode = HID_KEY_W;
        
        // Botões fixos mantêm a mesma configuração entre perfis
        for (int i = BTN_FIXO1_IDX; i < TOTAL_BUTTONS; i++) {
            profiles[1].buttons[i].modifier = profiles[0].buttons[i].modifier;
            profiles[1].buttons[i].keycode = profiles[0].buttons[i].keycode;
        }
        
        // Perfil Escultura
        profiles[2].buttons[BTN1_IDX].modifier = 0;           // BTN1: D - Pincel
        profiles[2].buttons[BTN1_IDX].keycode = HID_KEY_D;
        profiles[2].buttons[BTN2_IDX].modifier = 0;           // BTN2: F - Suavizar
        profiles[2].buttons[BTN2_IDX].keycode = HID_KEY_F;
        profiles[2].buttons[BTN3_IDX].modifier = 0;           // BTN3: R - Inverter
        profiles[2].buttons[BTN3_IDX].keycode = HID_KEY_R;
        profiles[2].buttons[BTN4_IDX].modifier = 0;           // BTN4: T - Plano
        profiles[2].buttons[BTN4_IDX].keycode = HID_KEY_T;
        profiles[2].buttons[BTN5_IDX].modifier = 0;           // BTN5: 1 - Força
        profiles[2].buttons[BTN5_IDX].keycode = HID_KEY_1;
        profiles[2].buttons[BTN6_IDX].modifier = 0;           // BTN6: 2 - Raio
        profiles[2].buttons[BTN6_IDX].keycode = HID_KEY_2;
        
        // Botões fixos mantêm a mesma configuração entre perfis
        for (int i = BTN_FIXO1_IDX; i < TOTAL_BUTTONS; i++) {
            profiles[2].buttons[i].modifier = profiles[0].buttons[i].modifier;
            profiles[2].buttons[i].keycode = profiles[0].buttons[i].keycode;
        }
        
        return false;
    }
    printf("Perfis carregados da flash\n");
    return true;
}

// ---------- Salvar Perfis ----------
void save_profiles(void) {
    if (flash_save_profiles(profiles)) {
        printf("Perfis salvos na flash com sucesso\n");
    } else {
        printf("ERRO: Falha ao salvar perfis na flash\n");
    }
}

// ---------- Trim CRLF ----------
char *trim_crlf(char *s) {
    int len = strlen(s);
    while (len > 0 && (s[len-1] == '\n' || s[len-1] == '\r')) {
        s[len-1] = '\0';
        len--;
    }
    return s;
}

// ---------- Processa linha serial ----------

// CORREÇÃO COMPLETA DA FUNÇÃO process_serial_line
void process_serial_line(const char *line_in) {
    char line[128];
    strncpy(line, line_in, sizeof(line)-1);
    line[sizeof(line)-1] = 0;
    trim_crlf(line);

    // Debug detalhado
    printf("<<SERIAL RECV>> '%s' (len=%d)\n", line, strlen(line));

    // Handshake do Blender
    if (strcmp(line, "HELLO_BLENDER") == 0) {
        if (!is_blender_connected) {
            is_blender_connected = true;
            printf("[CONEXAO] Blender conectado!\n");
            update_connection_status(); // CORREÇÃO: Atualiza display
        }
        last_blender_ping_time = get_absolute_time();
        printf("ACK_HELLO\n");
        return;
    }

    // Ping do Blender
    if (strcmp(line, "PING") == 0) {
        if (!is_blender_connected) {
            is_blender_connected = true;
            printf("[CONEXAO] Blender reconectado via PING!\n");
            update_connection_status(); // CORREÇÃO: Atualiza display
        }
        last_blender_ping_time = get_absolute_time();
        return;
    }

    // ===== CORREÇÃO PRINCIPAL: Comando MODE =====
    if (strncmp(line, "MODE:", 5) == 0) 
    {
        char mode_str[32];
        strncpy(mode_str, line + 5, sizeof(mode_str) - 1);
        mode_str[sizeof(mode_str) - 1] = '\0';

        // Remove espaços e quebras de linha
        char *p = mode_str;
        while (*p && (*p == ' ' || *p == '\t')) p++;
        
        size_t len = strlen(p);
        while (len > 0 && (p[len-1] == '\r' || p[len-1] == '\n' || p[len-1] == ' ')) {
            p[--len] = '\0';
        }

        // Converte para maiúsculas
        for (char *c = p; *c; c++) {
            if (*c >= 'a' && *c <= 'z') *c -= 32;
        }

        printf("[DEBUG] Processando MODE='%s' (len=%d)\n", p, strlen(p));

        int old_profile = current_profile;
        int new_profile = -1;

        // Comparação robusta
        if (strcmp(p, "OBJECT") == 0) {
            new_profile = 0;
        } else if (strcmp(p, "EDIT") == 0) {
            new_profile = 1;
        } else if (strcmp(p, "SCULPT") == 0) {
            new_profile = 2;
        } else {
            printf("[ERRO] MODE desconhecido: '%s'\n", p);
            printf("ERRO MODE_UNKNOWN\n");
            return;
        }

        // Atualiza perfil
        current_profile = new_profile;

        if (old_profile != current_profile) {
            printf("[✓] Perfil alterado: %d -> %d (%s)\n", old_profile, current_profile, p);
        } else {
            printf("[INFO] Mesmo perfil (%d), forçando atualização\n", current_profile);
        }

        // SEMPRE atualiza o display
        update_display_menu();
        
        printf("OK MODE:%d\n", current_profile);
        return;
    }

    // SET - Comando para configurar botões
    if (strncmp(line, "SET:", 4) == 0)
    {
        int profile, button, mod, key;
        if (sscanf(line, "SET:%d:%d:%d:%d", &profile, &button, &mod, &key) == 4)
        {
            if (profile >=0 && profile < NUM_PROFILES && button >=0 && button < TOTAL_BUTTONS) 
            {
                profiles[profile].buttons[button].modifier = (uint8_t)mod;
                profiles[profile].buttons[button].keycode = (uint8_t)key;
                printf("OK SET p=%d b=%d m=%d k=%d\n", profile, button, mod, key);
                if (profile == current_profile) {
                    update_display_menu();
                }
            } 
            else 
            {
                printf("ERRO SET: Parâmetros inválidos p=%d b=%d\n", profile, button);
            }
        } 
        else 
        {
            printf("ERRO SET: Formato inválido\n");
        }
        return;
    }

    // SWITCH - Troca de perfil manual
    if (strncmp(line, "SWITCH:", 7) == 0) {
        int profile;
        if (sscanf(line, "SWITCH:%d", &profile) == 1) {
            if (profile >=0 && profile < NUM_PROFILES) {
                current_profile = profile;
                printf("OK SWITCH %d\n", profile);
                update_display_menu();
            } else {
                printf("ERRO SWITCH: Perfil inválido %d\n", profile);
            }
        } else {
            printf("ERRO SWITCH: Formato inválido\n");
        }
        return;
    }

    // SAVE
    if (strcmp(line, "SAVE") == 0) {
        save_profiles();
        printf("OK SAVE\n");
        return;
    }

    // LOAD
    if (strcmp(line, "LOAD") == 0) {
        load_profiles();
        update_display_menu();
        printf("OK LOAD\n");
        return;
    }

    // DUMP
    if (strcmp(line, "DUMP") == 0) 
    {
        printf("DUMP dos perfis (16 botões):\n");
        for (int p = 0; p < NUM_PROFILES; p++)
        {
            printf("Profile %d:\n", p);
            for (int b = 0; b < TOTAL_BUTTONS; b++) 
            {
                const char* type = (b < 6) ? "PERS" : "FIXO";
                printf("  Button %2d (%s): mod=%d, key=%d\n", 
                   b, type, profiles[p].buttons[b].modifier, 
                   profiles[p].buttons[b].keycode);
            }
        }
        printf("OK DUMP\n");
        return;
    }

    // STATUS
    if (strcmp(line, "STATUS") == 0) {
        printf("STATUS: Profile=%d, Blender=%s, Buttons=0x%04X\n", 
               current_profile, 
               is_blender_connected ? "CONNECTED" : "DISCONNECTED",
               pcf8575_read_buttons_mask());
        return;
    }

    // Comando desconhecido
    printf("CMD_UNKNOWN: '%s'\n", line);
}

// ---------- HID keymap ----------
uint8_t keymap_hid(char k) 
{
    if (num_lock_active)
    {
        // ================================
        //   NUM LOCK ON (MODO NORMAL)
        // ================================
        switch (k)
        {
            case '0': return HID_KEY_KEYPAD_0;
            case '1': return HID_KEY_KEYPAD_1;
            case '2': return HID_KEY_KEYPAD_2;
            case '3': return HID_KEY_KEYPAD_3;
            case '4': return HID_KEY_KEYPAD_4;
            case '5': return HID_KEY_KEYPAD_5;
            case '6': return HID_KEY_KEYPAD_6;
            case '7': return HID_KEY_KEYPAD_7;
            case '8': return HID_KEY_KEYPAD_8;
            case '9': return HID_KEY_KEYPAD_9;

            case '*': return HID_KEY_ENTER;
            case '#': return HID_KEY_BACKSPACE;

            // Teclas personalizadas
            case 'A': return HID_KEY_F12;  // tecla F12
            case 'B': return HID_KEY_R;  // tecla R
            case 'C': return HID_KEY_G;  // tecla G
            case 'D': return HID_KEY_S;  // tecla S

            default: return 0;
        }
    }

    else
    {
        // ================================
        //   NUM LOCK OFF (ATALHOS BLENDER)
        // ================================
        switch (k)
        {
            case '0': return HID_KEY_K;  // Knife Tool
            case '1': return HID_KEY_A;  // Seleciona tudo

            case '2': return HID_KEY_B;  // Seleção em caixa
            case '3': return HID_KEY_C;  // Seleção circular

            case '4': return HID_KEY_W;  // W Vertex Menu
            case '5': return HID_KEY_E;  // Extrudar
            case '6': return HID_KEY_F;  // Criar face
            case '7': return HID_KEY_M;  //Mesclar vértices

            case '8': return HID_KEY_I;  // Inset
            case '9': return HID_KEY_U; // UV Mapping

            case '*': return HID_KEY_ENTER;
            case '#': return HID_KEY_BACKSPACE;

            case 'A': return HID_KEY_X;  // Eixo X
            case 'B': return HID_KEY_Y;  // Eixo Y
            case 'C': return HID_KEY_Z;  // Eixo Z
            case 'D': return HID_KEY_X;  // Delete

            default: return 0;
        }
    }
}

// ---------- HID task ----------
void hid_task_poll(void)
{
    if (!tud_hid_ready()) return;

    static hid_keyboard_report_t last_report = {0};
    uint8_t keycode[6] = {0};
    uint8_t modifier = 0;
    int kc_idx = 0;

    // Lê todos os botões do PCF8575
    uint16_t pcf8575_mask = pcf8575_read_buttons_mask();
    
    // Processa TODOS os 16 botões
    for (int i = 0; i < TOTAL_BUTTONS && kc_idx < 6; i++) {
        if (pcf8575_mask & (1 << i)) {
            ButtonConfig btn_cfg = profiles[current_profile].buttons[i];
            if (btn_cfg.keycode != 0 || btn_cfg.modifier != 0) {
                modifier |= btn_cfg.modifier;
                if (btn_cfg.keycode != 0) {
                    keycode[kc_idx++] = btn_cfg.keycode;
                }
                
                // Log apenas quando o botão é pressionado
                static bool last_button_state[TOTAL_BUTTONS] = {0};
                if (!last_button_state[i]) {
                    if (i < 6) {
                        printf(">>> Botão Personalizado %d\n", i+1);
                    } else {
                        printf(">>> Botão Fixo %d\n", i-5); // F1, F2, etc.
                    }
                    last_button_state[i] = true;
                }
            }
        } else {
            static bool last_button_state[TOTAL_BUTTONS] = {0};
            last_button_state[i] = false;
        }
    }

    // Lê o teclado matricial
    char kp = keypad_pcf8574_read_key();
    if (kp && kc_idx < 6) {
        uint8_t code = keymap_hid(kp);
        if (code) {
            keycode[kc_idx++] = code;
            printf(">>> Teclado Matricial: '%c' -> code=%d\n", kp, code);
        }
    }

    // Envia relatório se algo mudou
    bool report_changed = (last_report.modifier != modifier) ||
                          (memcmp(last_report.keycode, keycode, 6) != 0);

    if (report_changed) {
        printf(">>> ENVIANDO HID: mod=0x%02X, keys=[%d,%d,%d,%d,%d,%d]\n", 
               modifier, keycode[0], keycode[1], keycode[2], keycode[3], keycode[4], keycode[5]);
        
        tud_hid_keyboard_report(0, modifier, keycode);
        last_report.modifier = modifier;
        memcpy(last_report.keycode, keycode, 6);
    }
}

// ---------- Serial check ----------
void check_serial(void) {
    static char serial_line_buf[256];
    static size_t line_pos = 0;
    
    while (tud_cdc_connected() && tud_cdc_available()) {
        int c = tud_cdc_read_char();
        if (c < 0) break;
        
        char ch = (char)c;
        
        // Detecta fim de linha
        if (ch == '\n' || ch == '\r') {
            if (line_pos > 0) {
                serial_line_buf[line_pos] = '\0';
                
                // Debug: mostra bytes recebidos
                printf("[SERIAL_RAW] Recebido %d bytes: ", line_pos);
                for (size_t i = 0; i < line_pos; i++) {
                    printf("0x%02X ", (unsigned char)serial_line_buf[i]);
                }
                printf("\n");
                
                process_serial_line(serial_line_buf);
                line_pos = 0;
            }
        } 
        // Ignora \r isolado
        else if (ch != '\r') {
            if (line_pos < sizeof(serial_line_buf) - 1) {
                serial_line_buf[line_pos++] = ch;
            } else {
                printf("[ERRO] Buffer serial overflow!\n");
                line_pos = 0;
            }
        }
    }
}

// ---------- Display ----------
void st7920_draw_bitmap(int x, int y, int width, int height, const unsigned char* bitmap) {
    for (int row = 0; row < height; row++) {
        for (int col_byte = 0; col_byte < width / 8; col_byte++) {
            uint8_t byte_data = bitmap[row * (width / 8) + col_byte];
            for (int bit = 0; bit < 8; bit++) {
                bool pixel_set = (byte_data & (1 << (7 - bit))) != 0;
                int pixel_x = x + col_byte * 8 + bit;
                int pixel_y = y + row;
                
                if (pixel_x < 128 && pixel_y < 64) {
                    st7920_draw_pixel(pixel_x, pixel_y, pixel_set);
                }
            }
        }
    }
}

// CONVERTE KEYCODE PARA STRING
void get_key_string(uint8_t modifier, uint8_t keycode, char* buf, size_t buf_size) {
    if (keycode == 0 && modifier == 0) {
        snprintf(buf, buf_size, "Vazio");
        return;
    }

    buf[0] = '\0';

    if (modifier & (KEYBOARD_MODIFIER_LEFTCTRL | KEYBOARD_MODIFIER_RIGHTCTRL)) {
        strncat(buf, "CTRL+", buf_size - strlen(buf) - 1);
    }
    if (modifier & (KEYBOARD_MODIFIER_LEFTSHIFT | KEYBOARD_MODIFIER_RIGHTSHIFT)) {
        strncat(buf, "SHFT+", buf_size - strlen(buf) - 1);
    }
    if (modifier & (KEYBOARD_MODIFIER_LEFTALT | KEYBOARD_MODIFIER_RIGHTALT)) {
        strncat(buf, "ALT+", buf_size - strlen(buf) - 1);
    }
    if (modifier & (KEYBOARD_MODIFIER_LEFTGUI | KEYBOARD_MODIFIER_RIGHTGUI)) {
        strncat(buf, "WIN+", buf_size - strlen(buf) - 1);
    }
    
    char key_char_str[2] = {0};
    if (keycode >= HID_KEY_A && keycode <= HID_KEY_Z) {
        key_char_str[0] = 'A' + (keycode - HID_KEY_A);
    } else if (keycode >= HID_KEY_1 && keycode <= HID_KEY_9) {
        key_char_str[0] = '1' + (keycode - HID_KEY_1);
    } else if (keycode == HID_KEY_0) {
        key_char_str[0] = '0';
    } else {
        switch(keycode) {
            case HID_KEY_ENTER:       strncat(buf, "ENTR", buf_size - strlen(buf) - 1); break;
            case HID_KEY_ESCAPE:      strncat(buf, "ESC", buf_size - strlen(buf) - 1); break;
            case HID_KEY_BACKSPACE:   strncat(buf, "BCKSP", buf_size - strlen(buf) - 1); break;
            case HID_KEY_TAB:         strncat(buf, "TAB", buf_size - strlen(buf) - 1); break;
            case HID_KEY_SPACE:       strncat(buf, "SPACE", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F1:          strncat(buf, "F1", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F2:          strncat(buf, "F2", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F3:          strncat(buf, "F3", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F4:          strncat(buf, "F4", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F5:          strncat(buf, "F5", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F6:          strncat(buf, "F6", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F7:          strncat(buf, "F7", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F8:          strncat(buf, "F8", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F9:          strncat(buf, "F9", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F10:         strncat(buf, "F10", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F11:         strncat(buf, "F11", buf_size - strlen(buf) - 1); break;
            case HID_KEY_F12:         strncat(buf, "F12", buf_size - strlen(buf) - 1); break;
            default: 
                if (keycode == 0 && modifier != 0) {
                    // Apenas modificador sem tecla
                    if (strlen(buf) > 0 && buf[strlen(buf)-1] == '+') {
                        buf[strlen(buf)-1] = '\0'; // Remove o último '+'
                    }
                } else {
                    strncat(buf, "?", buf_size - strlen(buf) - 1);
                }
                break;
        }
    }

    if (key_char_str[0] != 0) {
        strncat(buf, key_char_str, buf_size - strlen(buf) - 1);
    }
}

void check_num_lock_button() {
    static bool last_button_state = true;
    static absolute_time_t last_press_time = {0};

    bool current_button_state = gpio_get(NUM_LOCK_BUTTON_PIN);

    if (current_button_state != last_button_state && absolute_time_diff_us(last_press_time, get_absolute_time()) > 200000) {
        if (current_button_state == false) {
            num_lock_active = !num_lock_active;
            gpio_put(NUM_LOCK_LED_PIN, num_lock_active);
            printf("Estado Num Lock alterado para: %s\n", num_lock_active ? "ATIVO" : "INATIVO");
            last_press_time = get_absolute_time();
        }
        last_button_state = current_button_state;
    }
}

// CORREÇÃO PRINCIPAL: Função update_display_menu melhorada
void update_display_menu(void) {
    st7920_clear();

    const char* mode_names[] = {"MODO: OBJETO", "MODO: EDICAO", "MODO: ESCULTURA"};

    // CORREÇÃO: Header com status de conexão mais claro
    char header_buf[22];
    if (is_blender_connected) {
        snprintf(header_buf, sizeof(header_buf), "BLENDER: CONECTADO");
    } else {
        snprintf(header_buf, sizeof(header_buf), "BLENDER: DESCONECTADO");
    }
    
    st7920_draw_string(0, 0, header_buf);
    
    if (current_profile >= 0 && current_profile < 3) {
        st7920_draw_string(0, 8, mode_names[current_profile]);
    } else {
        st7920_draw_string(0, 8, "MODO: DESCONHECIDO");
    }
    
    st7920_draw_string(0, 16, "---------------------");

    // Mostra apenas os 6 botões personalizados em 3 linhas e 2 colunas
    char key_str_buf[16];
    char line_buf[22];

    // Linha 1: Botões 1 e 2
    for (int i = 0; i < 2; i++) {
        ButtonConfig btn_cfg = profiles[current_profile].buttons[i];
        
        if (btn_cfg.keycode == 0 && btn_cfg.modifier == 0) {
            snprintf(line_buf, sizeof(line_buf), "%d:null", i + 1);
        } else {
            get_key_string(btn_cfg.modifier, btn_cfg.keycode, key_str_buf, sizeof(key_str_buf));
            snprintf(line_buf, sizeof(line_buf), "%d:%-8s", i + 1, key_str_buf);
        }
        
        st7920_draw_string(i * 64, 24, line_buf);
    }

    // Divisória |
    st7920_draw_string(63, 24, "|");

    // Linha 2: Botões 3 e 4
    for (int i = 2; i < 4; i++) {
        ButtonConfig btn_cfg = profiles[current_profile].buttons[i];
        
        if (btn_cfg.keycode == 0 && btn_cfg.modifier == 0) {
            snprintf(line_buf, sizeof(line_buf), "%d:null", i + 1);
        } else {
            get_key_string(btn_cfg.modifier, btn_cfg.keycode, key_str_buf, sizeof(key_str_buf));
            snprintf(line_buf, sizeof(line_buf), "%d:%-8s", i + 1, key_str_buf);
        }
        
        st7920_draw_string((i-2) * 64, 32, line_buf);
    }

    // Divisória |
    st7920_draw_string(63, 32, "|");

    // Linha 3: Botões 5 e 6
    for (int i = 4; i < 6; i++) {
        ButtonConfig btn_cfg = profiles[current_profile].buttons[i];
        
        if (btn_cfg.keycode == 0 && btn_cfg.modifier == 0) {
            snprintf(line_buf, sizeof(line_buf), "%d:null", i + 1);
        } else {
            get_key_string(btn_cfg.modifier, btn_cfg.keycode, key_str_buf, sizeof(key_str_buf));
            snprintf(line_buf, sizeof(line_buf), "%d:%-8s", i + 1, key_str_buf);
        }
        
        st7920_draw_string((i-4) * 64, 40, line_buf);
    }

    // Divisória |
    st7920_draw_string(63, 40, "|");

    st7920_draw_string(0, 48, "---------------------");

    // CORREÇÃO: Status do microfone mais claro
    if (mic_listening) {
        st7920_draw_string(0, 56, "MICROFONE: OUVINDO...");
    } else {
        st7920_draw_string(0, 56, "MICROFONE: DESLIGADO");
    }   
    
    st7920_show();
}


void update_connection_status(void) {
    printf("[DISPLAY] Atualizando status: %s\n", 
           is_blender_connected ? "CONECTADO" : "DESCONECTADO");
    update_display_menu();
}


// ---------- Main ----------
int main() {
    // Inicialização básica
    board_init();
    stdio_init_all();
    sleep_ms(100);

    // Inicializa I2C e periféricos
    init_i2c_bus();
    joystick_init();
    encoder_init();

    // Configura pinos
    gpio_init(NUM_LOCK_BUTTON_PIN);
    gpio_set_dir(NUM_LOCK_BUTTON_PIN, GPIO_IN);
    gpio_pull_up(NUM_LOCK_BUTTON_PIN);

    gpio_init(NUM_LOCK_LED_PIN);
    gpio_set_dir(NUM_LOCK_LED_PIN, GPIO_OUT);
    gpio_put(NUM_LOCK_LED_PIN, false);

    gpio_init(MIC_BUTTON_PIN);
    gpio_set_dir(MIC_BUTTON_PIN, GPIO_IN);
    gpio_pull_up(MIC_BUTTON_PIN);

    ssd1306_init();
    ssd1306_clear();
    ssd1306_draw_bitmap(logo_bitmap, 0, 0, 128, 64);
    ssd1306_show();

    // Inicializa flash e carrega perfis
    flash_init();
    if (!flash_load_profiles(profiles)) {
        printf("Inicializando com perfis padrão.\n");
        memset(profiles, 0, sizeof(profiles));
    }

    // Inicializa USB (CDC + HID)
    tusb_init();
    sleep_ms(200); // pequena pausa

    // Inicializa display
    st7920_init(false);

    // Splash screen
    st7920_clear();
    st7920_draw_bitmap(0, 0, 128, 64, bitcontrol_splash_bitmap);
    st7920_show();
    sleep_ms(2000);

    // Menu inicial
    update_display_menu();

    printf("Firmware iniciado - 6 botões personalizados + 6 botões fixos\n");

    // Variáveis de tempo
    absolute_time_t last_joystick_send = get_absolute_time();
    last_blender_ping_time = get_absolute_time();

    // Loop principal
    while (1) {
       
        tud_task();
        check_serial();
        hid_task_poll();
        encoder_process_tasks();

        check_num_lock_button();


        // Envio periódico do joystick
        if (absolute_time_diff_us(last_joystick_send, get_absolute_time()) > 8000) {
            last_joystick_send = get_absolute_time();
            int16_t x, y;
            joystick_read(&x, &y);

            #define DEADZONE 250
            if (abs(x - 2048) < DEADZONE) x = 2048;
            if (abs(y - 2048) < DEADZONE) y = 2048;

            printf("Joystick:%d:%d\n", x, y);
        }

        // Botão microfone
        bool mic_button_state = !gpio_get(MIC_BUTTON_PIN);
        if (mic_button_state && !last_mic_state) {
            serial_write("MIC:TRIGGER\n");
            mic_listening = true;
            mic_end_time = make_timeout_time_ms(4000);
            update_display_menu();
        }
        
        last_mic_state = mic_button_state;

        if (mic_listening && absolute_time_diff_us(get_absolute_time(), mic_end_time) <= 0) {
            mic_listening = false;
            update_display_menu();
        }

        // Timeout do Blender
        if (is_blender_connected && absolute_time_diff_us(last_blender_ping_time, get_absolute_time()) > (BLENDER_TIMEOUT_MS * 1000)) {
            is_blender_connected = false;
            printf("Conexão com Blender perdida (timeout).\n");
            update_display_menu();
        }

        // Não bloqueia caso a COM ainda não esteja aberta
        if (tud_cdc_connected()) {
            // USB pronta, envia logs se quiser
        }

        sleep_ms(5);
    }

    return 0;
}

void tud_hid_set_report_cb(uint8_t instance, uint8_t report_id,
                           hid_report_type_t report_type, uint8_t const* buffer, uint16_t bufsize) {
    (void) instance;
    (void) report_id;
    (void) report_type;
    (void) buffer;
    (void) bufsize;
}

uint16_t tud_hid_get_report_cb(uint8_t instance, uint8_t report_id,
                               hid_report_type_t report_type, uint8_t* buffer, uint16_t reqlen) {
    (void) instance;
    (void) report_id;
    (void) report_type;
    (void) buffer;
    (void) reqlen;
    return 0;
}