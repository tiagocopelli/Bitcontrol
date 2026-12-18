// profile.h
#ifndef PROFILE_H
#define PROFILE_H

#include <stdint.h>

// Definir NUM_BUTTONS apenas uma vez
#define NUM_BUTTONS 16  // 16 botões personalizados
#define NUM_PROFILES 3

typedef struct {
    uint8_t modifier;
    uint8_t keycode;
} ButtonConfig;

typedef struct {
    ButtonConfig buttons[NUM_BUTTONS];
} Profile;

#endif