import argparse
from datetime import datetime
import os
import serial
import serial.tools.list_ports


def list_serial_ports():
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("No serial ports detected.")
    else:
        print("Available serial ports:")
        for port in ports:
            print(f"  - {port.device}")


def main():
    parser = argparse.ArgumentParser(description="STM32 Li-Fi UART binary file receiver and logger.")
    parser.add_argument("--port", default="COM12", help="Serial port (e.g., COM12 or /dev/ttyUSB1)")
    parser.add_argument("--baud", type=int, default=115200, help="UART baud rate (default: 115200)")
    parser.add_argument("--output", default=os.path.join("received_files", "received_payload.bin"), help="Output file path")
    parser.add_argument("--timeout", type=float, default=30.0, help="Serial timeout in seconds (default: 30)")
    parser.add_argument("--list-ports", action="store_true", help="List available serial ports and exit")
    args = parser.parse_args()

    if args.list_ports:
        list_serial_ports()
        return

    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)
    print(f"Listening on {args.port} ({args.baud} baud) -> {args.output}")
    list_serial_ports()

    ser = None
    try:
        ser = serial.Serial(
            port=args.port,
            baudrate=args.baud,
            timeout=args.timeout,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            bytesize=serial.EIGHTBITS,
        )
        ser.reset_input_buffer()
        print("Waiting for START marker...")

        waiting_for_start = True
        data_buffer = bytearray()
        start_time = None
        last_status = datetime.now()

        while True:
            if ser.in_waiting > 0:
                chunk = ser.read(ser.in_waiting)
                data_buffer.extend(chunk)
                print(f"Received {len(chunk)} bytes (buffer={len(data_buffer)} bytes)")

                if waiting_for_start:
                    if b"START" in data_buffer:
                        idx = data_buffer.find(b"START")
                        data_buffer = data_buffer[idx + 5 :]
                        waiting_for_start = False
                        start_time = datetime.now()
                        print("START marker detected; collecting binary payload...")
                else:
                    if b"EXITTTTT" in data_buffer:
                        end_idx = data_buffer.find(b"EXITTTTT")
                        payload = data_buffer[:end_idx]
                        with open(args.output, "wb") as fh:
                            fh.write(payload)
                        elapsed = datetime.now() - start_time if start_time else None
                        print(f"EXITTTTT detected. Saved {len(payload)} bytes to {args.output} (elapsed: {elapsed}).")
                        break
            elif not waiting_for_start and (datetime.now() - last_status).seconds >= 5:
                print("Waiting for remaining frames or EXITTTTT end marker...")
                last_status = datetime.now()
    except serial.SerialException as exc:
        print(f"Serial error: {exc}")
    except KeyboardInterrupt:
        print("Receiver interrupted by user.")
    finally:
        if ser is not None and ser.is_open:
            ser.close()
            print("Serial port closed.")


if __name__ == "__main__":
    main()
