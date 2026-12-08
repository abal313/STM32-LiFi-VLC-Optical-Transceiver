import argparse
import os
import serial

# Protocol framing markers (must match STM32 Transmitter/Src/main.c)
SOT_MSG = b"START"
EOT_MSG = b"EXITTTTT"
ACK_BYTE = b"\x06"
NACK_BYTE = b"\x15"


def send_file(ser, file_path, chunk_size=64):
    """Send any binary file in chunks over UART to the STM32 Li-Fi transmitter using Stop-and-Wait ARQ."""
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return

    file_size = os.path.getsize(file_path)
    print(f"Ready to send '{os.path.basename(file_path)}' ({file_size} bytes)")

    with open(file_path, "rb") as f:
        print("Sending START marker...")
        ser.write(SOT_MSG)
        ack = ser.read(1)
        if ack != ACK_BYTE:
            print(f"Error: Expected initial ACK (0x06) after START, received: {ack!r}")
            return

        bytes_sent = 0
        chunk_idx = 0
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            chunk_idx += 1
            ser.write(chunk)
            ack = ser.read(1)
            if ack == ACK_BYTE:
                bytes_sent += len(chunk)
                pct = (bytes_sent / file_size) * 100.0 if file_size > 0 else 100.0
                print(f"Chunk {chunk_idx}: ACK received ({bytes_sent}/{file_size} bytes, {pct:.1f}%)")
            else:
                print(f"Error: Invalid ACK on chunk {chunk_idx}: {ack!r}")
                return

        print("All chunks acknowledged. Sending EXITTTTT end marker...")
        ser.write(EOT_MSG)
        print("File transfer completed.")


def main():
    parser = argparse.ArgumentParser(description="STM32 Li-Fi Stop-and-Wait ARQ binary file transmitter.")
    parser.add_argument("--port", default="COM14", help="Serial port (e.g., COM14 on Windows or /dev/ttyUSB0 on Linux)")
    parser.add_argument("--baud", type=int, default=115200, help="UART baud rate (default: 115200)")
    parser.add_argument("--file", default="sample_payload.bin", help="Path to file to transmit")
    parser.add_argument("--chunk-size", type=int, default=64, help="Payload bytes per optical frame (default: 64)")
    parser.add_argument("--timeout", type=float, default=30.0, help="ACK timeout in seconds (default: 30)")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"File '{args.file}' not found; creating a 64-byte random test payload...")
        with open(args.file, "wb") as fh:
            fh.write(os.urandom(64))

    try:
        with serial.Serial(args.port, args.baud, timeout=args.timeout) as ser:
            print(f"Connected to {ser.name} at {args.baud} baud.")
            send_file(ser, args.file, chunk_size=args.chunk_size)
    except serial.SerialException as exc:
        print(f"Serial port error on {args.port}: {exc}")


if __name__ == "__main__":
    main()
