#ifndef FLASH_H
#define FLASH_H

#include <stdint.h>
#include <stdbool.h>
#include "profile.h" 

// Inicializa a flash
void flash_init(void);

// Carrega perfis da flash
bool flash_load_profiles(Profile profiles_out[NUM_PROFILES]);

// Salva perfis na flash
bool flash_save_profiles(const Profile profiles_in[NUM_PROFILES]);

// Apaga perfis da flash
void flash_erase_profiles(void);

#endif