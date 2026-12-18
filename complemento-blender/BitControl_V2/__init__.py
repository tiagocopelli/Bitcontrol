import bpy
import threading
from mathutils import Vector, Quaternion
import queue
import time
import sys, os, importlib
import pyautogui

# Imports
from .panel.panel_main import BITCONTROL_PT_MainPanel, BITCONTROL_OT_UndoAction, BITCONTROL_OT_RedoAction

bl_info = {
    "name": "BitControl",
    "author": "Tiago Lauriano Copelli",
    "version": (3, 0),
    "blender": (4, 2, 0),
    "location": "3D Viewport > N Panel > BitControl",
    "description": "Controls and receives data from a Raspberry Pi Pico W via USB.",
    "warning": "",
    "category": "Interface",
}

# --- GLOBAL VARIABLES ---
addon_keymaps = []
LAST_BLENDER_MODE = ""

# --- MOVEMENT FUNCTIONS ---
def move_camera(x_norm, y_norm, sensitivity):
    try:
        if bpy.context.scene.camera:
            cam = bpy.context.scene.camera
            cam.location.x += x_norm * sensitivity * 2.0
            cam.location.y += y_norm * sensitivity * 2.0
            bpy.context.view_layer.update()
        else:
            # Rotate 3D viewport
            for area in bpy.context.screen.areas:
                if area.type == 'VIEW_3D':
                    for region in area.regions:
                        if region.type == 'WINDOW':
                            region_3d = area.spaces.active.region_3d
                            region_3d.view_rotation.rotate_axis('Z', -x_norm * sensitivity * 0.1)
                            region_3d.view_rotation.rotate_axis('X', y_norm * sensitivity * 0.1)
                            area.tag_redraw()
                            break
                    break
    except Exception as e:
        print(f"Error moving camera: {e}")

def process_joystick_movement(x_norm, y_norm, props):
    speed = props.rotation_speed
    
    if props.control_mode == 'VIEWPORT':
        for area in [a for a in bpy.context.screen.areas if a.type == 'VIEW_3D']:
            region_3d = area.spaces.active.region_3d
            if region_3d:
                dt = 0.016
                angle_z = -x_norm * speed * dt * 2.0
                angle_x = -y_norm * speed * dt * 2.0
                
                quat_z = Quaternion((0,0,1), angle_z)
                axis_x = region_3d.view_rotation @ Vector((1,0,0))
                quat_x = Quaternion(axis_x, angle_x)
                
                region_3d.view_rotation = quat_z @ quat_x @ region_3d.view_rotation
                
                if abs(angle_z) > 0.001 or abs(angle_x) > 0.001:
                    area.tag_redraw()

    elif props.control_mode == 'OBJECT':
        obj = bpy.context.active_object
        if obj:
            dt = 0.016
            rot_z = x_norm * speed * dt * 2.0
            rot_x = y_norm * speed * dt * 2.0
            
            if abs(rot_z) > 0.001:
                obj.rotation_euler.z -= rot_z
            if abs(rot_x) > 0.001:
                obj.rotation_euler.x -= rot_x
                
            if abs(rot_z) > 0.001 or abs(rot_x) > 0.001:
                obj.update_tag()

# --- MODE DETECTION SYSTEM ---
def get_current_blender_mode():
    """Robustly gets the current Blender mode"""
    try:
        obj = bpy.context.active_object
        if not obj:
            return "OBJECT"
        
        current_mode = obj.mode
        
        # Complete mapping of Blender modes
        mode_map = {
            "OBJECT": "OBJECT",
            "EDIT": "EDIT",
            "EDIT_MESH": "EDIT",
            "EDIT_CURVE": "EDIT",
            "EDIT_SURFACE": "EDIT",
            "EDIT_TEXT": "EDIT",
            "EDIT_ARMATURE": "EDIT",
            "EDIT_METABALL": "EDIT",
            "EDIT_LATTICE": "EDIT",
            "EDIT_GREASE_PENCIL": "EDIT",
            "SCULPT": "SCULPT",
            "SCULPT_CURVES": "SCULPT",
            "VERTEX_PAINT": "OBJECT",
            "WEIGHT_PAINT": "OBJECT",
            "TEXTURE_PAINT": "OBJECT",
            "POSE": "OBJECT",
            "PARTICLE": "OBJECT",
            "GPENCIL_EDIT": "EDIT",
            "GPENCIL_SCULPT": "SCULPT"
        }
        
        detected_mode = mode_map.get(current_mode, "OBJECT")
        return detected_mode
        
    except Exception as e:
        print(f"[BitControl] Error detecting mode: {e}")
        return "OBJECT"

def on_mode_change_handler():
    """Main handler for mode changes"""
    global LAST_BLENDER_MODE
    try:
        current_mode = get_current_blender_mode()
        
        if current_mode != LAST_BLENDER_MODE:
            LAST_BLENDER_MODE = current_mode
            
            # Late import to avoid circular dependency
            from .serial_handler.serial_handler import serial_manager
            
            if serial_manager.ser and serial_manager.ser.is_open:
                mode_cmd = f"MODE:{current_mode.upper()}"
                for i in range(3):
                    serial_manager.send(mode_cmd)
                    print(f"[BitControl] ✓ Attempt {i+1}: Sent '{mode_cmd}'")
                    time.sleep(0.05)
            else:
                print("[BitControl] ⚠ Serial not connected, skipping mode send")
                
    except Exception as e:
        print(f"[BitControl] ❌ Error in mode handler: {e}")
        import traceback
        traceback.print_exc()

def poll_mode_changes():
    """Periodic polling to detect mode changes"""
    on_mode_change_handler()
    return 0.5

# --- SERIAL PROCESSING ---
def process_serial_data(line: str):
    """Processes received serial data"""
    line = line.strip()
    print(f"[BitControl] Serial received: '{line}'")
    
    # Late import to avoid circular dependency
    from .serial_handler.serial_handler import serial_manager

    if line == "GET_MODE":
        current_mode = get_current_blender_mode()
        if serial_manager.ser and serial_manager.ser.is_open:
            mode_cmd = f"MODE:{current_mode.upper()}"
            serial_manager.send(mode_cmd)
            print(f"[BitControl] ✓ Sent '{mode_cmd}' in response to GET_MODE")
            
    elif line.startswith("Joystick:"):
        try:
            parts = line.split(":")
            if len(parts) >= 3:
                x = int(parts[1])
                y = int(parts[2])
                
                x_norm = (x - 2048) / 2048.0
                y_norm = (y - 2048) / 2048.0
                
                deadzone = 0.1
                if abs(x_norm) < deadzone: x_norm = 0.0
                if abs(y_norm) < deadzone: y_norm = 0.0
                
                props = bpy.context.scene.bitcontrol_props
                process_joystick_movement(x_norm, y_norm, props)
        except ValueError:
            print(f"Error processing joystick data: {line}")
            
    elif line == "HELLO_BLENDER":
        print("[BitControl] Pico connected and ready")
        if serial_manager.ser and serial_manager.ser.is_open:
            serial_manager.send("ACK_HELLO")
            time.sleep(0.1)
            current_mode = get_current_blender_mode()
            mode_cmd = f"MODE:{current_mode.upper()}"
            serial_manager.send(mode_cmd)
            print(f"[BitControl] ✓ Sent initial mode: {mode_cmd}")
            
    elif line.startswith("MODE:"):
        mode = line[5:].strip()
        print(f"[BitControl] Pico reported mode: {mode}")
        
    elif line == "OK MODE:0" or line == "OK MODE:1" or line == "OK MODE:2":
        print(f"[BitControl] ✓ Pico confirmed receipt: {line}")
        
    else:
        print(f"[BitControl] Unrecognized command: {line}")

def set_data_callback(self, callback):
    """Sets the callback function to process received data"""
    self.data_callback = callback

# --- VIRTUAL KEYBOARD ---
class BITCONTROL_OT_VirtualKeyboardPopup(bpy.types.Operator):
    bl_idname = "bitcontrol.virtual_keyboard_popup"
    bl_label = "Full Virtual Keyboard"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        return {'FINISHED'}

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=800)

    def draw(self, context):
        layout = self.layout
        props = context.scene.bitcontrol_props
        
        split = layout.split(factor=0.85)
        
        # -----------------------------
        # 🧩 LEFT SIDE — KEYBOARD
        # -----------------------------
        col_left = split.column()
        
        # --- Command Buttons ---
        col_left.label(text="Command for:")
        
        # First row
        row1 = col_left.row(align=True)
        op = row1.operator("bitcontrol.execute_command", text="Keystroke")
        op.command_type = 'KEYSTROKE'
        op = row1.operator("bitcontrol.execute_command", text="Object")
        op.command_type = 'RENAME_OBJECT'
        
        # Second row
        row2 = col_left.row(align=True)
        op = row2.operator("bitcontrol.execute_command", text="Texture")
        op.command_type = 'RENAME_TEXTURE'
        op = row2.operator("bitcontrol.execute_command", text="Collection")
        op.command_type = 'RENAME_COLLECTION'
        
        # Third row
        row3 = col_left.row(align=True)
        op = row3.operator("bitcontrol.execute_command", text="Material")
        op.command_type = 'RENAME_MATERIAL'
        
        # Show current command
        current_command = self.get_command_display_name(props.command_type)
        col_left.label(text=f"Mode: {current_command}")
        
        col_left.separator()
        col_left.label(text="Text:")
        col_left.prop(props, "text_buffer", text="")
        col_left.separator()
        
        # --- Alphanumeric Keyboard Rows ---
        key_rows = [
            "1234567890",
            "QWERTYUIOP",
            "ASDFGHJKL",
            "ZXCVBNM"
        ]
        
        for key_row_str in key_rows:
            row = col_left.row(align=True)
            for char in key_row_str:
                op = row.operator("bitcontrol.keyboard_press", text=char)
                op.key = char

        # --- Special Functions Row ---
        row = col_left.row(align=True)
        op = row.operator("bitcontrol.keyboard_press", text="Space")
        op.key = 'SPACE'
        # Larger backspace button
        op = row.operator("bitcontrol.keyboard_press", text="Backspace", icon='CANCEL')
        op.key = 'BACKSPACE'

        # --- Modifier Keys Row ---
        row = col_left.row(align=True)
        op = row.operator("bitcontrol.keyboard_press", text="CTRL")
        op.key = 'CTRL'
        op = row.operator("bitcontrol.keyboard_press", text="SHIFT")
        op.key = 'SHIFT'
        op = row.operator("bitcontrol.keyboard_press", text="ALT")
        op.key = 'ALT'
        op = row.operator("bitcontrol.keyboard_press", text="+")
        op.key = '+'

        col_left.separator()
        col_left.operator("bitcontrol.keyboard_send", text="Send", icon='EVENT_E')

        # -----------------------------
        # ⚡ RIGHT SIDE — SHORTCUTS
        # -----------------------------
        col_right = split.column()
        col_right.label(text="Quick Shortcuts")
        col_right.separator()
        
        shortcuts = [
            ("Vertex", "W"),
            ("Move", "G"),
            ("Rotate", "R"),
            ("Scale", "S"),
            ("Extrude", "E"),
            ("Duplicate", "SHIFT+D"),
            ("Delete", "X"),
            ("Loop Cut", "CTRL+R"),
            ("Proportional", "O"),
            ("Wireframe", "Z"),
            ("TAB Key", "TAB"),
        ]
        
        for name, key in shortcuts:
            op = col_right.operator("bitcontrol.keyboard_press", text=name)
            op.key = key
            
        col_right.separator()
        col_right.label(text="View/Vis")
        
        view_shortcuts = [
            ("Front", "NUMPAD_1"),
            ("Side", "NUMPAD_3"),
            ("Top", "NUMPAD_7"),
            ("Perspective", "NUMPAD_5"),
        ]
        
        for name, key in view_shortcuts:
            op = col_right.operator("bitcontrol.keyboard_press", text=name)
            op.key = key

    def get_command_display_name(self, command_type):
        names = {
            'KEYSTROKE': 'Keystroke',
            'RENAME_OBJECT': 'Rename Object',
            'RENAME_TEXTURE': 'Rename Texture',
            'RENAME_COLLECTION': 'Rename Collection',
            'RENAME_MATERIAL': 'Rename Material'
        }
        return names.get(command_type, 'Keystroke')

# Operator to execute commands
class BITCONTROL_OT_ExecuteCommand(bpy.types.Operator):
    bl_idname = "bitcontrol.execute_command"
    bl_label = "Execute Command"
    bl_description = "Defines the type of command to be executed"
    bl_options = {'REGISTER', 'UNDO'}

    command_type: bpy.props.StringProperty()

    def execute(self, context):
        props = context.scene.bitcontrol_props
        props.command_type = self.command_type
        
        # If it's a rename command, prepare the context
        if self.command_type.startswith('RENAME_'):
            self.prepare_rename_context(context, self.command_type)
        
        self.report({'INFO'}, f"Mode: {self.get_command_display_name()}")
        return {'FINISHED'}

    def prepare_rename_context(self, context, command_type):
        """Prepares the context for renaming based on the type"""
        props = context.scene.bitcontrol_props
        
        if command_type == 'RENAME_OBJECT' and context.active_object:
            props.text_buffer = context.active_object.name
        elif command_type == 'RENAME_COLLECTION' and context.collection:
            props.text_buffer = context.collection.name
        elif command_type == 'RENAME_MATERIAL' and context.active_object and context.active_object.active_material:
            props.text_buffer = context.active_object.active_material.name
        elif command_type == 'RENAME_TEXTURE':
            # For texture, try to find an active image
            for img in bpy.data.images:
                if img.users > 0:
                    props.text_buffer = img.name
                    break

    def get_command_display_name(self):
        names = {
            'KEYSTROKE': 'Keystroke',
            'RENAME_OBJECT': 'Rename Object',
            'RENAME_TEXTURE': 'Rename Texture',
            'RENAME_COLLECTION': 'Rename Collection',
            'RENAME_MATERIAL': 'Rename Material'
        }
        return names.get(self.command_type, 'Keystroke')

class BITCONTROL_OT_KeyboardPress(bpy.types.Operator):
    bl_idname = "bitcontrol.keyboard_press"
    bl_label = "Press Key"
    key: bpy.props.StringProperty()

    def execute(self, context):
        props = context.scene.bitcontrol_props
        if self.key == 'SPACE':
            props.text_buffer += ' '
        elif self.key == 'BACKSPACE':
            props.text_buffer = props.text_buffer[:-1]
        else:
            props.text_buffer += self.key
        return {'FINISHED'}

class BITCONTROL_OT_KeyboardSend(bpy.types.Operator):
    bl_idname = "bitcontrol.keyboard_send"
    bl_label = "Send Text"

    def execute(self, context):
        props = context.scene.bitcontrol_props
        text = props.text_buffer.strip()
        
        if not text:
            self.report({'WARNING'}, "Empty Text")
            return {'CANCELLED'}
        
        command_type = props.command_type
        executed = False
        
        # --- Blender Internal Commands Dictionary ---
        blender_commands = {
            # Selection and Navigation
            "W": lambda: bpy.ops.object.select_all(action='SELECT'),
            "A": lambda: bpy.ops.object.select_all(action='DESELECT'),
            "B": lambda: bpy.ops.view3d.select_box('INVOKE_DEFAULT'),
            "C": lambda: bpy.ops.view3d.select_circle('INVOKE_DEFAULT'),
            
            # Transforms
            "G": lambda: bpy.ops.transform.translate('INVOKE_DEFAULT'),
            "R": lambda: bpy.ops.transform.rotate('INVOKE_DEFAULT'),
            "S": lambda: bpy.ops.transform.resize('INVOKE_DEFAULT'),
            "O": lambda: bpy.ops.transform.vertex_random(offset=0.1),
            "CTRL+M": lambda: bpy.ops.transform.mirror('INVOKE_DEFAULT'),
            "ALT+G": lambda: bpy.ops.object.location_clear(),
            "ALT+R": lambda: bpy.ops.object.rotation_clear(),
            "ALT+S": lambda: bpy.ops.object.scale_clear(),
            
            # Mesh Editing
            "E": lambda: bpy.ops.mesh.extrude_region_move('INVOKE_DEFAULT') if bpy.context.object and bpy.context.object.mode == 'EDIT' else None,
            "F": lambda: bpy.ops.mesh.fill() if bpy.context.object and bpy.context.object.mode == 'EDIT' else None,
            "I": lambda: bpy.ops.mesh.inset('INVOKE_DEFAULT') if bpy.context.object and bpy.context.object.mode == 'EDIT' else None,
            "K": lambda: bpy.ops.mesh.loopcut_slide('INVOKE_DEFAULT') if bpy.context.object and bpy.context.object.mode == 'EDIT' else None,
            "P": lambda: bpy.ops.mesh.separate(type='SELECTED') if bpy.context.object and bpy.context.object.mode == 'EDIT' else None,
            "M": lambda: bpy.ops.mesh.merge(type='CENTER') if bpy.context.object and bpy.context.object.mode == 'EDIT' else None,
            "CTRL+J": lambda: bpy.ops.object.join(),
            "X": lambda: bpy.ops.mesh.delete('INVOKE_DEFAULT') if bpy.context.object and bpy.context.object.mode == 'EDIT' else (bpy.data.objects.remove(bpy.context.object, do_unlink=True) if bpy.context.object else None),
            "CTRL+E": lambda: bpy.ops.mesh.edge_face_add() if bpy.context.object and bpy.context.object.mode == 'EDIT' else None,
            
            # Modes
            "TAB": lambda: bpy.ops.object.editmode_toggle(),
            "Z": lambda: bpy.ops.object.mode_set(mode='WIREFRAME'),
            "SHIFT+TAB": lambda: bpy.ops.object.toggle_all_modifiers(),
            
            # Duplication and Manipulation
            "SHIFT+D": lambda: bpy.ops.object.duplicate_move('INVOKE_DEFAULT'),
            "ALT+D": lambda: bpy.ops.object.duplicate_linked(),
            
            # Undo / Redo
            "CTRL+Z": lambda: bpy.ops.ed.undo(),
            "CTRL+SHIFT+Z": lambda: bpy.ops.ed.redo(),
            
            # Visualization
            "NUMPAD_1": lambda: bpy.ops.view3d.view_axis(type='FRONT'),
            "NUMPAD_3": lambda: bpy.ops.view3d.view_axis(type='RIGHT'),
            "NUMPAD_7": lambda: bpy.ops.view3d.view_axis(type='TOP'),
            "NUMPAD_5": lambda: bpy.ops.view3d.view_persportho(),
            "NUMPAD_0": lambda: bpy.ops.view3d.camera_to_view(),
            "CTRL+NUMPAD_0": lambda: bpy.ops.view3d.camera_to_view_selected(),
            
            # Shading / Display
            "SHIFT+Z": lambda: bpy.ops.view3d.toggle_shading(type='SOLID'),
            "ALT+Z": lambda: bpy.ops.view3d.toggle_shading(type='MATERIAL'),
            "Z+Z": lambda: bpy.ops.view3d.toggle_shading(type='RENDERED'),
            
            # Other Utilities
            "CTRL+ALT+SHIFT+C": lambda: bpy.ops.object.origin_set(type='ORIGIN_CENTER_OF_MASS'),
            "CTRL+A": lambda: bpy.ops.object.transform_apply(location=True, rotation=True, scale=True),
        }
        
        # --- If it's a keystroke command (KEYSTROKE) ---
        if command_type == 'KEYSTROKE':
            if text in blender_commands:
                blender_commands[text]()
                executed = True
                self.report({'INFO'}, f"Executed command: {text}")
            else:
                # Key combinations via pyautogui
                if '+' in text:
                    keys = [k.strip().lower() for k in text.split('+')]
                    pyautogui.hotkey(*keys)
                else:
                    pyautogui.press(text.lower())
                executed = True
                self.report({'INFO'}, f"Key pressed: {text}")

        # --- 2️⃣ Rename target based on command_type ---
        elif command_type == 'RENAME_OBJECT' and context.object:
            context.object.name = text
            self.report({'INFO'}, f"Object renamed to: {text}")
            executed = True
        elif command_type == 'RENAME_MATERIAL' and context.object and context.object.active_material:
            context.object.active_material.name = text
            self.report({'INFO'}, f"Material renamed to: {text}")
            executed = True
        elif command_type == 'RENAME_COLLECTION' and context.collection:
            context.collection.name = text
            self.report({'INFO'}, f"Collection renamed to: {text}")
            executed = True
        elif command_type == 'RENAME_TEXTURE':
            # Rename the first texture (image) in use
            for img in bpy.data.images:
                if img.users > 0:
                    old_name = img.name
                    img.name = text
                    self.report({'INFO'}, f"Texture {old_name} renamed to: {text}")
                    executed = True
                    break
            if not executed:
                self.report({'WARNING'}, "No active texture found")

        # --- 3️⃣ Fallback: if not executed, send text as typing ---
        if not executed:
            bpy.context.window_manager.clipboard = text
            pyautogui.hotkey('ctrl', 'v')  # Paste text
            pyautogui.press('enter')
            self.report({'INFO'}, f"Text sent as keyboard input: {text}")
        
        props.text_buffer = ""
        return {'FINISHED'}

# --- PING ---
def send_ping():
    """Sends periodic ping to keep connection alive"""
    try:
        from .serial_handler.serial_handler import serial_manager
        if serial_manager.ser and serial_manager.ser.is_open:
            serial_manager.send("PING")
    except ImportError:
        pass
    return 2.0

# --- REGISTRATION ---
# Define classes inside register or globally (globally is better for validation)
classes = []

def register():
    global addon_keymaps
    serial_mod = importlib.import_module(".serial_handler.serial_handler", package=__name__)
    serial_manager = serial_mod.serial_manager
    
    # Import UI parts and operators
    from .ui.pie_menu import BITCONTROL_MT_PieMenu
    from .properties.prop_scene import PicoControllerProperties
    from .operators.op_connect import BITCONTROL_OT_Connect, BITCONTROL_OT_Disconnect, BITCONTROL_OT_SendData
    from .operators.op_modal_handler import BITCONTROL_OT_ModalHandler
    
    # Define classes now
    global classes
    classes = [
        PicoControllerProperties,
        BITCONTROL_OT_Connect,
        BITCONTROL_OT_Disconnect,
        BITCONTROL_OT_SendData,
        BITCONTROL_OT_ModalHandler,
        BITCONTROL_PT_MainPanel,
        BITCONTROL_MT_PieMenu,
        BITCONTROL_OT_VirtualKeyboardPopup,
        BITCONTROL_OT_KeyboardPress,
        BITCONTROL_OT_KeyboardSend,
        BITCONTROL_OT_UndoAction,
        BITCONTROL_OT_RedoAction,
        BITCONTROL_OT_ExecuteCommand,
        # Note: BITCONTROL_OT_KeyboardSend was listed twice in the original text, only needed once
    ]
    
    # --- REGISTER CLASSES ---
    for cls in classes:
        try:
            # Try to unregister first to avoid reload errors
            bpy.utils.unregister_class(cls)
        except RuntimeError:
            pass
        bpy.utils.register_class(cls)
        
    # --- SCENE PROPERTIES ---
    bpy.types.Scene.bitcontrol_props = bpy.props.PointerProperty(type=PicoControllerProperties)
    
    # --- SERIAL PING TIMER ---
    if not bpy.app.timers.is_registered(send_ping):
        bpy.app.timers.register(send_ping, persistent=True)

    # --- MODE CHANGE POLLING ---
    if not bpy.app.timers.is_registered(poll_mode_changes):
        bpy.app.timers.register(poll_mode_changes, persistent=True)
        
    # --- KEYBOARD SHORTCUT ---
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name='3D View', space_type='VIEW_3D')
        kmi = km.keymap_items.new('wm.call_menu_pie', type='F8', value='PRESS')
        kmi.properties.name = BITCONTROL_MT_PieMenu.bl_idname
        addon_keymaps.append((km, kmi))
        
    # --- SERIAL CALLBACK ---
    # Configure callback for serial data
    if hasattr(serial_manager, '__class__'):
        serial_manager.__class__.set_data_callback = set_data_callback
        serial_manager.set_data_callback(process_serial_data)
        
    print("[BitControl] ✅ Addon registered successfully\n")

def unregister():
    global addon_keymaps
    
    # --- STOP TIMERS ---
    if bpy.app.timers.is_registered(send_ping):
        bpy.app.timers.unregister(send_ping)
    if bpy.app.timers.is_registered(poll_mode_changes):
        bpy.app.timers.unregister(poll_mode_changes)
        
    # Remove properties
    if hasattr(bpy.types.Scene, "bitcontrol_props"):
        delattr(bpy.types.Scene, "bitcontrol_props")
        
    # Remove classes
    for cls in reversed(classes):
        try:
            bpy.utils.unregister_class(cls)
        except:
            pass
            
    # Remove keymaps
    for km, kmi in addon_keymaps:
        try:
            km.keymap_items.remove(kmi)
        except:
            pass
    addon_keymaps.clear()
    
    print("BitControl Addon unregistered")