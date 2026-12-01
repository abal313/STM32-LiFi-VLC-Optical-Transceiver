import serial
import time
import os

# --- Settings ---
SERIAL_PORT = 'COM14'  # Enter your serial port here (e.g., /dev/ttyUSB0 on Linux)
BAUD_RATE = 115200
CHUNK_SIZE = 64
TIMEOUT = 30  # T seconds to wait for acknowledgment
FileName = "text.txt"
# --- Protocol codes ---
SOT_MSG = b"START"
EOT_MSG = b"EXITTTTT"
ACK_BYTE = b'\x06'
NACK_BYTE = b'\x15'

def send_file(ser, file_path):
    """Sends the file in chunks and waits for acknowledgment."""

    # 1. Check if file exists and get its size
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return
    file_size = os.path.getsize(file_path)
    print(f"Ready to send file: '{os.path.basename(file_path)}', Size: {file_size} bytes")

    try:
        # Open file in binary mode
        with open(file_path, 'rb') as f:

            # 2. Send Start Of Transmission (SOT) message
            print("Sending START message...")
            ser.write(SOT_MSG)
            # Small delay for microcontroller processing
            #time.sleep(0.1)
            print("Waiting for initial ACK from receiver...")
            ack = ser.read(1)
            if ack != ACK_BYTE:
                print(f"Error: Did not receive initial ACK after START. Received: {ack}")
                return
            print("Initial ACK received. Starting file transmission...")
            # 3. Start sending chunks
            bytes_sent = 0
            while True:
                chunk = f.read(CHUNK_SIZE)
                if not chunk:
                    # Entire file has been read
                    break

                # Send a chunk
                print(f"Sending chunk {bytes_sent // CHUNK_SIZE + 1}...")
                ser.write(chunk)

                # 4. Wait for acknowledgment (ACK)
                ack = ser.read(1)  # Read one byte from microcontroller

                if ack == ACK_BYTE:
                    bytes_sent += len(chunk)
                    progress = (bytes_sent / file_size) * 100
                    print(f"ACK received. Progress: {progress:.2f}%")
                else:
                    # If acknowledgment is not received, stop the process
                    print(f"Error: Invalid acknowledgment received. Byte: {ack}")
                    # (In a more advanced protocol, we could resend the chunk)
                    return

            # 5. Send End Of Transmission (EOT) message
            print("All chunks sent. Sending END message...")
            ser.write(EOT_MSG)
            print("File transfer completed successfully.")

    except Exception as e:
        print(f"An error occurred during transmission: {e}")

if __name__ == '__main__':
    os.chdir(r"C:\Users\Mashadservice\Downloads\LIFI_PYTHON\LIFI_TX - python")
    # File to be sent (create a sample file)
    file_to_send = FileName
    print(os.path.abspath(FileName))
    # For testing, create a sample file with desired size
    if not os.path.exists(file_to_send):
        print(f"Creating sample file '{file_to_send}'...")
        with open(file_to_send, 'wb') as f:
            f.write(os.urandom(64))  # A 2KB random file

    try:
        # Connect to serial port
        with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=TIMEOUT) as ser:
            print(f"Successfully connected to {ser.name}.")
            send_file(ser, file_to_send)
    except serial.SerialException as e:
        print(f"Error opening serial port {SERIAL_PORT}: {e}")