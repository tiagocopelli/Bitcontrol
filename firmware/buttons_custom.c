#include "main.h"
#include "pcf8575.h"

// Mapeamento de botões personalizados no PCF8575 (ativo baixo)
typedef struct {
    uint8_t pin;         // Bit no PCF8575 (0–15)
    uint8_t modifier;    // Modificador HID (Ctrl, Shift, etc.)
    uint8_t keycode;     // Código HID
} CustomButton;

// Lista de 12 botões personalizados
static const CustomButton buttons_custom[] = {
    { 7,  0,               HID_KEY_A },                // GP07 → tecla A (exemplo)
    { 4,  0,               HID_KEY_B },                // GP04 → tecla B
    { 5,  0,               HID_KEY_C },                // GP05 → tecla C
    { 6,  0,               HID_KEY_D },                // GP06 → tecla D
    { 2,  0,               HID_KEY_E },                // GP02 → tecla E
    { 1,  0,               HID_KEY_F },                // GP01 → tecla F

    { 3,  0,               HID_KEY_ESCAPE },           // GP03 → ESC
    { 0,  KEYBOARD_MODIFIER_LEFTSHIFT, HID_KEY_NONE }, // GP00 → SHIFT
    { 13, 0,               HID_KEY_TAB },              // GP13 → TAB
    { 12, 0,               HID_KEY_ENTER },            // GP12 → ENTER
    { 10, KEYBOARD_MODIFIER_LEFTCTRL,  HID_KEY_Z },    // GP10 → CTRL+Z
    { 11, KEYBOARD_MODIFIER_LEFTCTRL,  HID_KEY_Y },    // GP11 → CTRL+Y
};

#define NUM_CUSTOM_BUTTONS (sizeof(buttons_custom)/sizeof(buttons_custom[0]))

// Função para ler os botões e enviar HID
void custom_buttons_hid_task(void) {
    if (!tud_hid_ready()) return;

    static hid_keyboard_report_t last_report = {0};
    hid_keyboard_report_t report = {0};

    uint16_t mask = pcf8575_read_buttons_mask();

    int kc_idx = 0;
    for (int i = 0; i < NUM_CUSTOM_BUTTONS && kc_idx < 6; i++) {
        if (mask & (1 << buttons_custom[i].pin)) {
            // Botão pressionado (ativo baixo invertido)
            report.modifier |= buttons_custom[i].modifier;
            if (buttons_custom[i].keycode != 0 && buttons_custom[i].keycode != HID_KEY_NONE)
                report.keycode[kc_idx++] = buttons_custom[i].keycode;
        }
    }

    // Envia se mudou
    if (memcmp(&report, &last_report, sizeof(report)) != 0) {
        tud_hid_keyboard_report(0, report.modifier, report.keycode);
        last_report = report;
    }
}