# File-Agnostic Li-Fi / Visible Light Communication (VLC) Telemetry System (OPA857 + STM32 + Python)

**Author:** Abolfazl Alizadeh (*Optical Communications Laboratory, Ferdowsi University of Mashhad*)  

> **Context:** Open-source optoelectronic hardware & STM32F103 firmware testbed developed in the Optical Communications Laboratory (FUM) and during a 300-hour industrial internship at Ghavam Gostar Shargh Group (Outstanding Intern of the Year, AY 2024–2025). The follow-up flicker-robust receiver analysis is under review at *International Journal of Communication Systems* (Wiley, SCIE Q2; see [`vlc-ook-adaptive-threshold`](https://github.com/abal313/vlc-ook-adaptive-threshold)).

---

## System Architecture
This repository contains the embedded C firmware (`STM32F103` HAL/bare-metal) and Python host application suite for a complete, file-agnostic Visible Light Communication (VLC / Li-Fi) point-to-point transceiver designed for short-range IoT telemetry and binary file transfer (text, images, sensor payloads).

> **Note on Operating Bit Rate vs. OPA857 Front-End Bandwidth:** Although the **OPA857** wideband transimpedance amplifier supports $>100\text{ MHz}$ analog front-end bandwidth, this proof-of-concept firmware intentionally sets `BIT_PERIOD_US = 1000` ($R_b = 1\text{ kbps}$) to guarantee deterministic timer-interrupt Clock and Data Recovery (CDR) and UART bridge stability on a low-cost Cortex-M3 MCU without external FPGA/comparator hardware. For causal adaptive threshold tracking and equalization under $100\text{ Hz}$ indoor AC lamp flicker at this sampling rate, see the companion repository [`vlc-ook-adaptive-threshold`](https://github.com/abal313/vlc-ook-adaptive-threshold).

### Key Technical Features
1. **Optoelectronic Front-End & Differential ADC Calibration (`Receiver/Src/main.c`):**
   - Interfaces an **OPA857** wideband transimpedance amplifier (TIA) and **BPW34** silicon photodiode front-end with dual STM32 ADCs (`ADC1` and `ADC2`).
   - Performs an automated 16-sample differential dark-level and light-level calibration sequence (`sig = v_out - v_outn`) at startup to suppress common-mode noise and ambient illumination, setting the decision threshold:
     $$T_{\text{light}} = \frac{\mu_{\text{dark}} + \mu_{\text{light}}}{2}$$
2. **Interrupt-Driven Clock & Data Recovery (`Receiver/Src/stm32f1xx_it.c`):**
   - Detects the falling edge of the asynchronous optical Start Bit via external interrupt `EXTI0` (`PA0`).
   - Schedules hardware Output Compare timer `TIM3` at $1.5 \times T_{\text{bit}}$ ($1500\ \mu\text{s}$ for $1\text{ kbps}$ OOK) to sample at the center eye of the first data bit, followed by $1.0 \times T_{\text{bit}}$ intervals across the remaining 7 bits.
3. **HDLC-Style Byte Stuffing for Binary Transparency (`0x7E` / `0x7D`):**
   - Encapsulates arbitrary binary chunks using `FRAME_BYTE = 0x7E`, `ESCAPE_BYTE = 0x7D`, and `ESCAPE_XOR = 0x20` so raw image files (`.png`, `.jpg`) or compressed archives containing control bytes are transmitted without framing collisions.
4. **DMA-Assisted UART & Stop-and-Wait ARQ Host Protocol (`Host_Python/`):**
   - Uses `HAL_UARTEx_ReceiveToIdle_DMA` on the transmitter MCU (`115200 baud`) and direct GPIO set/reset register access (`GPIOB->BSRR`) for deterministic OOK LED switching on `PB12`.
   - The Python transmitter (`lifi_transmitter_host.py`) segments files into 64-byte chunks and enforces a Stop-and-Wait ARQ (`ACK = 0x06`, `NACK = 0x15`) handshake with the MCU after each optical frame (`START` / `EXITTTTT` session framing).

---

## Host Suite Usage

```bash
pip install -r Host_Python/requirements.txt

# Start receiver logger on COM12 (or /dev/ttyUSB1)
python3 Host_Python/lifi_receiver_logger.py --port COM12 --output received_files/output.png

# Transmit any binary file over COM14 (or /dev/ttyUSB0)
python3 Host_Python/lifi_transmitter_host.py --port COM14 --file path/to/image.png --chunk-size 64
```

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
├── Host_Python/
│   ├── requirements.txt            # pyserial dependency
│   ├── lifi_transmitter_host.py    # CLI PySerial Stop-and-Wait ARQ chunked file transmitter
│   └── lifi_receiver_logger.py     # CLI non-blocking serial parser and binary file reconstructor
└── LICENSE
```
