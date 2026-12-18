import bpy
from bpy.types import Operator
from ..serial_handler.serial_handler import serial_manager
import time


class BITCONTROL_OT_Connect(Operator):
    bl_idname = "bitcontrol.connect"
    bl_label = "Connect"
    bl_description = "Connects to the serial device"

    def execute(self, context):
        props = context.scene.bitcontrol_props
        
        if not props.com_port:
            self.report({'ERROR'}, "Select a serial port")
            return {'CANCELLED'}

        if serial_manager.connect(props.com_port):
            props.is_connected = True
            
            # ===== FIX 1: SENDS HELLO_BLENDER TO ACTIVATE THE DISPLAY =====
            time.sleep(0.3)  # Wait for connection stabilization
            
            print("[BitControl] Sending HELLO_BLENDER...")
            serial_manager.send("HELLO_BLENDER")
            time.sleep(0.2)
            
            # Sends the current mode immediately
            from ..import get_current_blender_mode
            current_mode = get_current_blender_mode()
            mode_cmd = f"MODE:{current_mode.upper()}"
            serial_manager.send(mode_cmd)
            print(f"[BitControl] ✓ Initial mode sent: {mode_cmd}")
            
            # ===== FIX 2: STARTS THE MODAL HANDLER =====
            bpy.ops.bitcontrol.modal_handler('INVOKE_DEFAULT')
            print("[BitControl] ✓ Modal Handler started")
            
            self.report({'INFO'}, f"Connected to {props.com_port}")
        else:
            self.report({'ERROR'}, f"Failed to connect to {props.com_port}")
        
        return {'FINISHED'}


class BITCONTROL_OT_Disconnect(Operator):
    bl_idname = "bitcontrol.disconnect"
    bl_label = "Disconnect"
    bl_description = "Disconnects from the serial device"

    def execute(self, context):
        props = context.scene.bitcontrol_props
        
        serial_manager.disconnect()
        props.is_connected = False
        
        # Stops voice thread if running
        try:
            from ..voice.voice_handler import stop_voice_recognition
            stop_voice_recognition()
        except:
            pass
        
        self.report({'INFO'}, "Disconnected")
        
        return {'FINISHED'}


class BITCONTROL_OT_SendData(Operator):
    bl_idname = "bitcontrol.send_data"
    bl_label = "Send Command"
    bl_description = "Sends a command to the device"

    def execute(self, context):
        props = context.scene.bitcontrol_props
        
        if not props.is_connected:
            self.report({'ERROR'}, "Not connected")
            return {'CANCELLED'}
        
        if not props.command_text.strip():
            self.report({'ERROR'}, "Empty command")
            return {'CANCELLED'}
        
        if serial_manager.send(props.command_text):
            self.report({'INFO'}, f"Sent: {props.command_text}")
        else:
            self.report({'ERROR'}, "Failed to send command")
        
        return {'FINISHED'}


class BITCONTROL_OT_RefreshPorts(Operator):
    bl_idname = "bitcontrol.refresh_ports"
    bl_label = "Refresh Ports"
    bl_description = "Refreshes the list of available serial ports"

    def execute(self, context):
        props = context.scene.bitcontrol_props
        
        import serial.tools.list_ports
        ports = [port.device for port in serial.tools.list_ports.comports()]
        
        if ports:
            props.com_port = ports[0]
            self.report({'INFO'}, f"{len(ports)} ports found")
        else:
            self.report({'WARNING'}, "No serial ports found")
        
        return {'FINISHED'}
