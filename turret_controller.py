"""
Turret Controller Module - STEP 6
Handles hardware communication with servos and firing mechanism via ESP32
"""

import serial
import time
from utils import log_event


class TurretController:
    """
    Controls physical turret hardware via serial communication with ESP32
    
    ESP32 Features:
    - Higher baud rate (115200) for faster communication
    - WiFi/Bluetooth capability for wireless control
    - Dual-core processor for better response time
    - More GPIO pins for additional sensors
    """
    
    def __init__(self, port='COM3', baudrate=115200, timeout=1):
        """
        Initialize turret controller for ESP32
        
        Args:
            port: Serial port (e.g., 'COM3' for Windows, '/dev/ttyUSB0' for Linux)
            baudrate: Communication speed (ESP32 default: 115200)
            timeout: Serial timeout in seconds
        """
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial = None
        self.connected = False
        self.armed = False
        
        # Current position tracking
        self.current_yaw = 0
        self.current_pitch = 0
        
        # Safety flags
        self.emergency_stopped = False
        
        log_event(f"Initializing TurretController on {port} at {baudrate} baud")
    
    def connect(self):
        """
        Establish serial connection to turret
        
        Returns:
            bool: True if connection successful
        """
        try:
            self.serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout
            )
            
            # Wait for ESP32 to boot (1-2 seconds)
            log_event("Waiting for ESP32 to initialize...")
            time.sleep(2)
            
            # Clear any startup messages
            if self.serial.in_waiting:
                startup_msg = self.serial.read(self.serial.in_waiting).decode('utf-8', errors='ignore')
                log_event(f"ESP32 startup: {startup_msg}")
            
            # Send handshake
            self.serial.write(b"STATUS\n")
            time.sleep(0.1)
            
            if self.serial.in_waiting:
                response = self.serial.readline().decode('utf-8', errors='ignore').strip()
                log_event(f"Handshake response: {response}")
            
            self.connected = True
            log_event("ESP32 connection established")
            return True
            
        except serial.SerialException as e:
            log_event(f"Failed to connect to ESP32: {e}")
            self.connected = False
            return False
    
    def aim(self, yaw, pitch):
        """
        Send aiming command to turret servos
        
        Args:
            yaw: Pan angle in degrees (-90 to 90)
            pitch: Tilt angle in degrees (-20 to 80)
            
        Returns:
            bool: True if command sent successfully
        """
        if not self.connected or self.emergency_stopped:
            return False
        
        try:
            # Convert angles to servo range (typically 0-180)
            # Assuming center position is 90 degrees
            servo_yaw = int(90 + yaw)
            servo_pitch = int(90 + pitch)
            
            # Constrain to servo range
            servo_yaw = max(0, min(180, servo_yaw))
            servo_pitch = max(0, min(180, servo_pitch))
            
            # Format command
            command = f"YAW:{servo_yaw},PITCH:{servo_pitch}\n"
            self.serial.write(command.encode())
            
            # Wait for acknowledgment
            time.sleep(0.01)
            if self.serial.in_waiting:
                response = self.serial.readline().decode('utf-8', errors='ignore').strip()
                if response == "OK":
                    self.current_yaw = yaw
                    self.current_pitch = pitch
                    return True
            
            return True  # Assume success even without ACK
            
        except Exception as e:
            log_event(f"Failed to send aim command: {e}")
            return False
    
    def fire(self):
        """
        Trigger firing mechanism
        
        Returns:
            bool: True if fire command sent successfully
        """
        if not self.connected or not self.armed or self.emergency_stopped:
            log_event("Fire command blocked - system not armed or emergency stopped")
            return False
        
        try:
            self.serial.write(b"FIRE\n")
            log_event(f"FIRED at yaw={self.current_yaw:.1f}, pitch={self.current_pitch:.1f}")
            
            time.sleep(0.01)
            if self.serial.in_waiting:
                response = self.serial.readline().decode('utf-8', errors='ignore').strip()
                return response == "OK"
            
            return True
            
        except Exception as e:
            log_event(f"Failed to send fire command: {e}")
            return False
    
    def arm(self):
        """
        Arm the system (enable firing)
        """
        if not self.emergency_stopped:
            self.armed = True
            log_event("System ARMED")
        else:
            log_event("Cannot arm - emergency stop active")
    
    def disarm(self):
        """
        Disarm the system (disable firing)
        """
        self.armed = False
        log_event("System DISARMED")
    
    def emergency_stop(self):
        """
        Emergency stop - return to safe position and disarm
        """
        log_event("EMERGENCY STOP ACTIVATED")
        self.emergency_stopped = True
        self.disarm()
        
        # Move to neutral position
        if self.connected:
            try:
                self.serial.write(b"YAW:90,PITCH:90\n")
                time.sleep(0.5)
            except:
                pass
    
    def reset_emergency_stop(self):
        """
        Reset emergency stop condition
        """
        self.emergency_stopped = False
        log_event("Emergency stop reset")
    
    def get_status(self):
        """
        Get current turret status
        
        Returns:
            Dictionary with connection status, position, armed state
        """
        return {
            'connected': self.connected,
            'armed': self.armed,
            'emergency_stopped': self.emergency_stopped,
            'yaw': self.current_yaw,
            'pitch': self.current_pitch
        }
    
    def close(self):
        """
        Close serial connection and cleanup
        """
        if self.connected:
            try:
                self.disarm()
                # Return to neutral position
                self.serial.write(b"YAW:90,PITCH:90\n")
                time.sleep(0.5)
                self.serial.close()
                log_event("Turret controller closed")
            except:
                pass
        
        self.connected = False
