import serial
import serial.tools.list_ports
from datetime import datetime
import os

# ===== USER CONFIGURATION =====
PORT = 'COM12'               # Serial port (e.g., '/dev/ttyUSB0' on Linux)
BAUD_RATE = 115200          # Must match device settings
TIMEOUT = 30               # Serial port timeout (seconds)
OUTPUT_DIR = r"C:\Users\Mashadservice\Downloads\LIFI_PYTHON2"  # Raw string for Windows paths
OUTPUT_FILE = 'output3.png'  # Output filename
DEBUG = True                # Enable debug prints
# =============================

def list_serial_ports():
    """List all available serial ports"""
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("⚠ No serial ports found!")
    else:
        print("🔍 Available serial ports:")
        for port in ports:
            print(f"  - {port.device}")

def ensure_directory_exists(directory):
    """Create directory if it doesn't exist"""
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"📁 Created directory: {directory}")

def main():
    print("\n=== UART Data Logger ===")
    print(f"Port: {PORT} | Baud Rate: {BAUD_RATE}")
    
    # Ensure output directory exists
    ensure_directory_exists(OUTPUT_DIR)
    output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
    print(f"📄 Output will be saved to: {output_path}")
    
    list_serial_ports()

    try:
        # Initialize serial connection
        ser = serial.Serial(
            port=PORT,
            baudrate=BAUD_RATE,
            timeout=TIMEOUT,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            bytesize=serial.EIGHTBITS
        )
        ser.reset_input_buffer()
        print(f"\n✅ Connected to {ser.name}")
        print("⌛ Waiting for START...")

        # Protocol states
        WAITING_FOR_START = 0
        RECEIVING_DATA = 1
        state = WAITING_FOR_START
        
        # Data storage
        data_buffer = bytearray()
        packet_count = 0
        start_time = None
        last_print_time = datetime.now()

        while True:
            # Read all available bytes without blocking
            if ser.in_waiting > 0:
                chunk = ser.read(ser.in_waiting)
                if DEBUG:
                    #print(f"📥 Received {len(chunk)} bytes: {chunk.hex()}")
                    print(f"📥 Received {len(chunk)} bytes.")
                
                data_buffer.extend(chunk)
                
                # Process buffer based on current state
                if state == WAITING_FOR_START:
                    if b'START' in data_buffer:
                        start_idx = data_buffer.find(b'START')
                        data_buffer = data_buffer[start_idx+5:]  # Remove START
                        state = RECEIVING_DATA
                        start_time = datetime.now()
                        print("\n🚀 START detected! Begin data collection...")
                
                elif state == RECEIVING_DATA:
                    if b'EXITTTTT' in data_buffer:
                        end_idx = data_buffer.find(b'EXITTTTT')
                        payload = data_buffer[:end_idx]
                        
                        # Save to file
                        with open(output_path, 'wb') as f:
                            f.write(payload)
                        
                        print(f"\n🛑 END detected! Saved {len(payload)} bytes to {output_path}")
                        #print(f"\n🛑 END detected! Saved {217} bytes to {output_path}")
                        if start_time:
                            print(f"⏱ Total collection time: {datetime.now() - start_time}")
                        break
            
            # Reduced frequency of waiting messages
            elif state == RECEIVING_DATA and (datetime.now() - last_print_time).seconds >= 5:
                print("⏳ Still waiting for more data or END marker...")
                last_print_time = datetime.now()

    except serial.SerialException as e:
        print(f"\n❌ Serial error: {e}")
    except KeyboardInterrupt:
        print("\n🔌 User interrupted the process")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("Port closed.")

if __name__ == "__main__":
    main()