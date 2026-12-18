#include "flash.h"
#include "hardware/flash.h"
#include "hardware/sync.h"
#include <string.h>
#include <stdio.h>

#define FLASH_TARGET_OFFSET (1024 * 1024) // 1MB de offset do início do flash
#define PROFILE_MAGIC 0x50464331         // 'PFC1'

// Estrutura interna que representa o que é realmente salvo na flash.
typedef struct {
    uint32_t magic;
    Profile profiles[NUM_PROFILES];
} FlashBlob;

// Garante em tempo de compilação que nossa estrutura não é maior que um setor da flash.
_Static_assert(sizeof(FlashBlob) <= FLASH_SECTOR_SIZE, "FlashBlob too large for sector");

// --- Implementação das Funções Públicas ---

void flash_init(void) {
    printf("Flash inicializada\n");
}

bool flash_load_profiles(Profile profiles_out[NUM_PROFILES]) {
    // Aponta para o endereço onde os dados deveriam estar.
    const uint8_t *flash_ptr = (const uint8_t *)(XIP_BASE + FLASH_TARGET_OFFSET);
    
    // Cria uma estrutura temporária para receber os dados lidos.
    FlashBlob fb_from_flash;
    memcpy(&fb_from_flash, flash_ptr, sizeof(FlashBlob));

    // Verifica se o magic number corresponde.
    if (fb_from_flash.magic == PROFILE_MAGIC) {
        // Sucesso! Copia os perfis para a variável de saída.
        memcpy(profiles_out, fb_from_flash.profiles, sizeof(Profile) * NUM_PROFILES);
        printf("Perfis carregados da flash.\n");
        return true;
    } else {
        // Magic number não encontrado, perfis inválidos.
        printf("Nenhum perfil valido na flash.\n"); // Texto sem acentos
        return false;
    }
}

bool flash_save_profiles(const Profile profiles_in[NUM_PROFILES]) {
    printf("Salvando perfis na flash...\n");

    // Prepara a estrutura completa (blob) com o magic number e os dados.
    FlashBlob fb_to_save;
    fb_to_save.magic = PROFILE_MAGIC;
    memcpy(fb_to_save.profiles, profiles_in, sizeof(Profile) * NUM_PROFILES);

    // Salvar na flash requer desabilitar interrupções para segurança.
    uint32_t ints = save_and_disable_interrupts();

    // Apaga o setor da flash antes de escrever.
    flash_range_erase(FLASH_TARGET_OFFSET, FLASH_SECTOR_SIZE);

    // Escreve (programa) os novos dados.
    flash_range_program(FLASH_TARGET_OFFSET, (const uint8_t *)&fb_to_save, sizeof(FlashBlob));

    // Reabilita as interrupções.
    restore_interrupts(ints);

    // Verificação para garantir que a escrita funcionou.
    const uint8_t *verify_ptr = (const uint8_t *)(XIP_BASE + FLASH_TARGET_OFFSET);
    FlashBlob fb_verify;
    memcpy(&fb_verify, verify_ptr, sizeof(FlashBlob));
    
    if (fb_verify.magic == PROFILE_MAGIC && 
        memcmp(fb_verify.profiles, profiles_in, sizeof(Profile) * NUM_PROFILES) == 0) {
        printf("Perfis salvos e verificados com sucesso!\n");
        return true;
    } else {
        printf("ERRO: Falha na verificacao da flash apos a escrita!\n"); // Texto sem acentos
        return false;
    }
}

void flash_erase_profiles(void) {
    printf("Apagando a area de perfis da flash...\n");
    uint32_t ints = save_and_disable_interrupts();
    flash_range_erase(FLASH_TARGET_OFFSET, FLASH_SECTOR_SIZE);
    restore_interrupts(ints);
    printf("Flash apagada com sucesso\n");
}