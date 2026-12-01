[README.md](https://github.com/user-attachments/files/35683383/README.md)
# File-Agnostic Li-Fi / Visible Light Communication (VLC) Telemetry System (OPA857 + STM32 + Python)

**Author:** Abolfazl Alizadeh (*Optical Communications Laboratory, Ferdowsi University of Mashhad*)  
**Associated Manuscript:** *"Low-cost Li-Fi telemetry system for IoT using an OPA857 analogue front-end and an STM32 microcontroller"* (Submitted to *Microprocessors and Microsystems*, Elsevier)

---

## System Architecture
This repository contains the embedded C firmware (`STM32F1xx` HAL/bare-metal) and Python host application suite for a complete, file-agnostic Visible Light Communication (VLC / Li-Fi) transceiver link designed for short-range IoT telemetry and binary file transfer (text, images, sensor payloads).

### Key Technical Features
1. **Optoelectronic Front-End & Differential ADC Calibration (`Receiver/Src/main.c`):**
   - Interfaces an **OPA857** wideband transimpedance amplifier (TIA) and photodiode front-end with dual synchronous STM32 ADCs (`ADC1` and `ADC2`).
   - Performs an automated 16-sample differential dark-level and light-level calibration sequence (`sig = v_out - v_outn`) at startup to cancel common-mode noise and ambient background illumination, computing an optimal decision threshold:
     $$T_{\text{light}} = \frac{\mu_{\text{dark}} + \mu_{\text{light}}}{2}$$
2. **Interrupt-Driven Clock & Data Recovery (`Receiver/Src/stm32f1xx_it.c`):**
   - Detects the falling edge of the asynchronous optical Start Bit via external interrupt `EXTI0` (`PA0`).
   - Schedules hardware Output Compare timer `TIM3` at $1.5 \times T_{\text{bit}}$ ($1500\ \mu\text{s}$ for $1\text{ kbps}$ OOK) to sample directly at the center eye of the first data bit, followed by $1.0 \times T_{\text{bit}}$ intervals across the remaining 7 bits.
3. **HDLC-Style Byte Stuffing for Binary Transparency (`0x7E` / `0x7D`):**
   - Encapsulates arbitrary binary chunks using `FRAME_BYTE = 0x7E`, `ESCAPE_BYTE = 0x7D`, and `ESCAPE_XOR = 0x20` so raw image files (`.png`, `.jpg`) or compressed archives containing control bytes are transmitted without framing collisions.
4. **DMA-Assisted UART & Stop-and-Wait ARQ Host Protocol (`Host_Python/`):**
   - Uses `HAL_UARTEx_ReceiveToIdle_DMA` on the transmitter MCU (`115200 baud`) and hardware register bit-banding (`GPIOB->BSRR`) for deterministic OOK LED switching on `PB12`.
   - The Python transmitter (`lifi_transmitter_host.py`) segments files into 64-byte chunks and enforces a Stop-and-Wait Automatic Repeat Request (`ACK = 0x06`, `NACK = 0x15`) handshake with the MCU after each optical frame completion.

---

## Repository Structure
```text
├── Firmware_STM32/
│   ├── Transmitter/
│   │   ├── Inc/main.h              # OOK bit timing (1000 us), HDLC framing macros, state enums
│   │   └── Src/
│   │       ├── main.c              # UART ReceiveToIdle DMA, HDLC byte-stuffing encoder, calibration preamble
│   │       └── stm32f1xx_it.c      # TIM2 1 kHz bit-level OOK modulation state machine
│   └── Receiver/
│       ├── Inc/main.h              # Receiver state machine and buffer definitions
│       └── Src/
│           ├── main.c              # Dual-ADC (ADC1/ADC2) differential dark/light threshold calibration
│           └── stm32f1xx_it.c      # EXTI0 start-bit trigger & TIM3 output-compare mid-bit sampling
└── Host_Python/
    ├── lifi_transmitter_host.py    # PySerial Stop-and-Wait ARQ chunked file transmitter
    └── lifi_receiver_logger.py     # Non-blocking serial stream parser and binary file reconstructor
```
