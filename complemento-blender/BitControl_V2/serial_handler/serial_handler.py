# Tries to import the pyserial library.
try:
    import serial
    import serial.tools.list_ports
except ImportError:
    raise ImportError("Module 'pyserial' not found. Check installation instructions.")

# Class to manage the serial connection
class SerialManager:
    def __init__(self):
        self.ser = None
        self.port = None
        self.data_callback = None  # Callback for processing received data

    def connect(self, port):
        if self.ser and self.ser.is_open:
            self.disconnect()
        try:
            self.port = port
            self.ser = serial.Serial(port, 9600, timeout=0.1)
            print(f"Successfully connected to port {port}")
            return True
        except serial.SerialException as e:
            print(f"Error connecting: {e}")
            self.ser = None
            return False

    def disconnect(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
            print(f"Disconnected from port {self.port}")
        self.ser = None

    def send(self, data):
        """Sends data over serial with guaranteed flush"""
        if self.ser and self.ser.is_open:
            try:
                # FIX: Ensures data ends with \n and forces uppercase for MODE commands
                if data.startswith("MODE:"):
                    data = data.upper()
                
                if not data.endswith('\n'):
                    data += '\n'
                
                self.ser.write(data.encode('utf-8'))
                self.ser.flush()  # CRITICAL: Forces immediate transmission
                print(f"[SerialManager] ✓ Sent: '{data.strip()}'")
                return True
            except Exception as e:
                print(f"[SerialManager] ❌ Error sending: {e}")
                return False
        else:
            print("[SerialManager] ⚠ Serial not connected")
            return False

    def read(self):
        """Reads a line from the serial port"""
        if self.ser and self.ser.is_open and self.ser.in_waiting > 0:
            try:
                line = self.ser.readline().decode('utf-8').strip()
                # Calls callback if set
                if line and self.data_callback:
                    self.data_callback(line)
                return line
            except Exception as e:
                print(f"Error reading data: {e}")
                return None
        return None

    def read_all_lines(self):
        """Reads all available lines from the buffer"""
        lines = []
        while self.ser and self.ser.is_open and self.ser.in_waiting > 0:
            line = self.read()
            if line:
                lines.append(line)
        return lines

    def set_data_callback(self, callback):
        """Registers callback to process received data"""
        self.data_callback = callback
        print(f"[SerialManager] Callback registered: {callback.__name__}")

# Global instance used by the entire addon
serial_manager = SerialManager()
