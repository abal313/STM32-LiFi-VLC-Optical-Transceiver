/* Define to prevent recursive inclusion -------------------------------------*/
#ifndef __MAIN_H
#define __MAIN_H

#ifdef __cplusplus
extern "C" {
#endif

/* Includes ------------------------------------------------------------------*/
#include "stm32f1xx_hal.h"
#include <stdbool.h>

/* USER CODE BEGIN EFP */

// ------------------- Li-Fi Transmission Parameters -------------------
#define BIT_PERIOD_US 1000
#define FRAME_BYTE      0x7E
#define ESCAPE_BYTE     0x7D
#define ESCAPE_XOR      0x20
#define LED_PIN GPIO_PIN_12
#define LED_GPIO_PORT GPIOB

#define LED_ON()  (LED_GPIO_PORT->BSRR = LED_PIN)
#define LED_OFF() (LED_GPIO_PORT->BSRR = (uint32_t)LED_PIN << 16)

// States for the Li-Fi bit-level transmission state machine
enum LifiTxState {
    LIFI_STATE_IDLE,
    LIFI_STATE_START_BIT,
    LIFI_STATE_DATA_BITS,
    LIFI_STATE_STOP_BIT
};

// ------------------- UART Protocol Parameters -------------------
#define RX_BUFFER_SIZE  2056 
#define ACK_BYTE        0x06 
#define NACK_BYTE       0x15 

// States for the UART file transfer protocol state machine
typedef enum {
  STATE_IDLE,
  STATE_WAITING_FOR_START,
  STATE_RECEIVING_DATA,
  STATE_TRANSMISSION_ENDED
} AppState;

// --- External variable declarations ---
extern volatile enum LifiTxState lifi_tx_state;
extern volatile uint8_t lifi_tx_completed;
extern AppState app_state;
extern volatile uint8_t ack_pending;
extern TIM_HandleTypeDef htim2;

// --- Function Prototypes ---
void Error_Handler(void);
void Lifi_SendMessage(const uint8_t* message, int length);

/* USER CODE END EFP */

#ifdef __cplusplus
}
#endif

#endif /* __MAIN_H */
