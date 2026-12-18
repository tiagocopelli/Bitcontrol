import bpy
from mathutils import Vector, Quaternion
from bpy_extras import view3d_utils
import time

from ..serial_handler.serial_handler import serial_manager

class BITCONTROL_OT_ModalHandler(bpy.types.Operator):
    """Modal operator that listens to and processes Pico data in real time."""
    bl_idname = "bitcontrol.modal_handler"
    bl_label = "BitControl Real-time Handler"

    _timer = None
    mouse_pos = (0, 0)
    
    # Zoom smoothing variables
    zoom_target = None
    zoom_current = None
    zoom_start_time = 0
    zoom_duration = 0.3  # Animation duration in seconds

    def modal(self, context, event):
        props = context.scene.bitcontrol_props

        if not props.is_connected:
            self.cancel(context)
            return {'CANCELLED'}

        if event.type == 'MOUSEMOVE':
            self.mouse_pos = (event.mouse_region_x, event.mouse_region_y)

        if event.type == 'TIMER':
            # Process zoom smoothing
            if self.zoom_target is not None:
                self.smooth_zoom(context)
            
            lines = serial_manager.read_all_lines()
            
            for line in lines:
                try:
                    if line.startswith("Joystick:"):
                        self.handle_joystick(context, line, props)
                    
                    elif line.startswith("ZOOM:"):
                        self.handle_zoom(context, line, props)
                            
                    elif line == "ENC:CLICK":
                        bpy.ops.wm.call_menu_pie(name="BITCONTROL_MT_PieMenu")
                        print("[ModalHandler] Opening Pie Menu")

                    elif line in ["1", "1_BACK", "3", "3_LEFT", "7", "7_BOTTOM"]:
                        self.handle_view_change(context, line)

                except Exception as e:
                    print(f"[ModalHandler] ❌ ERROR while processing '{line}': {e}")
                    import traceback
                    traceback.print_exc()

        return {'PASS_THROUGH'}

    def handle_joystick(self, context, line, props):
        """Process joystick movement"""
        try:
            parts = line.split(':')
            if len(parts) != 3:
                return
            
            x_val = int(parts[1])
            y_val = int(parts[2])

            x_centered = x_val - 2048
            y_centered = y_val - 2048
            
            dead_zone = 150
            if abs(x_centered) < dead_zone:
                x_centered = 0
            if abs(y_centered) < dead_zone:
                y_centered = 0

            x_norm = x_centered / (2048.0 - dead_zone)
            y_norm = y_centered / (2048.0 - dead_zone)
            
            speed = props.rotation_speed
            
            if props.control_mode == 'VIEWPORT':
                if x_norm != 0 or y_norm != 0:
                    area = self.get_3d_area(context)
                    if area and area.spaces.active.region_3d:
                        region_3d = area.spaces.active.region_3d
                        
                        angle_z = -x_norm * speed * 0.05
                        angle_x = -y_norm * speed * 0.05
                        
                        quat_z = Quaternion((0, 0, 1), angle_z)
                        axis_x = region_3d.view_rotation @ Vector((1.0, 0.0, 0.0))
                        quat_x = Quaternion(axis_x, angle_x)
                        
                        region_3d.view_rotation = quat_z @ quat_x @ region_3d.view_rotation
                        area.tag_redraw()
            
            elif props.control_mode == 'OBJECT':
                target_obj = props.target_object if props.target_object else context.active_object
                if target_obj:
                    rot_z = x_norm * speed * 0.05
                    rot_x = y_norm * speed * 0.05
                    
                    if rot_z != 0:
                        target_obj.rotation_euler.z -= rot_z
                    if rot_x != 0:
                        target_obj.rotation_euler.x -= rot_x
                    
        except Exception as e:
            print(f"[ModalHandler] ❌ Error in handle_joystick: {e}")

    def get_3d_area(self, context):
        """Gets the active 3D View area in a reliable way"""
        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                return area
        return None

    def handle_zoom(self, context, line, props):
        """Processes encoder zoom with smoothing"""
        try:
            direction = line.split(':')[1].strip()
            zoom_speed = props.zoom_speed

            area = self.get_3d_area(context)
            if not area:
                return

            space_data = area.spaces.active
            region_3d = space_data.region_3d
            if not region_3d:
                return

            # ===== DETERMINE TARGET ZOOM VALUE =====
            if region_3d.view_perspective == 'ORTHO':
                current_zoom = region_3d.view_distance
                zoom_factor = 0.2 * zoom_speed
                
                if direction == "IN":
                    target_zoom = current_zoom * (1.0 - zoom_factor)
                else:
                    target_zoom = current_zoom * (1.0 + zoom_factor)
                
                target_zoom = max(0.1, min(target_zoom, 1000.0))
                
            else:  # PERSPECTIVE
                current_location = region_3d.view_location.copy()
                zoom_distance = region_3d.view_distance * 0.2 * zoom_speed
                forward = region_3d.view_rotation @ Vector((0.0, 0.0, -1.0))
                
                if direction == "IN":
                    target_location = current_location + forward * zoom_distance
                else:
                    target_location = current_location - forward * zoom_distance
                
                current_zoom = current_location
                target_zoom = target_location

            # ===== SETUP SMOOTH ZOOM ANIMATION =====
            self.zoom_target = target_zoom
            self.zoom_current = current_zoom
            self.zoom_start_time = time.time()
            self.zoom_perspective = region_3d.view_perspective
            self.zoom_area = area
            self.zoom_forward = forward if region_3d.view_perspective == 'PERSP' else None

            print(f"[Zoom] Direction: {direction} | Mode: {region_3d.view_perspective} | "
                  f"Current: {current_zoom:.2f} | Target: {target_zoom:.2f}")

        except Exception as e:
            print(f"[ModalHandler] ❌ Error in handle_zoom: {e}")
            import traceback
            traceback.print_exc()

    def smooth_zoom(self, context):
        """Applies smoothed zoom using interpolation"""
        try:
            if self.zoom_target is None or self.zoom_current is None:
                return

            current_time = time.time()
            elapsed = current_time - self.zoom_start_time
            progress = min(elapsed / self.zoom_duration, 1.0)
            
            # Smooth easing function (ease-out cubic)
            t = 1 - (1 - progress) ** 3
            
            if self.zoom_perspective == 'ORTHO':
                new_zoom = self.zoom_current + (self.zoom_target - self.zoom_current) * t
                
                area = self.zoom_area
                if area and area.spaces.active.region_3d:
                    area.spaces.active.region_3d.view_distance = new_zoom
                    area.tag_redraw()
            else:
                new_location = self.zoom_current.lerp(self.zoom_target, t)
                
                area = self.zoom_area
                if area and area.spaces.active.region_3d:
                    area.spaces.active.region_3d.view_location = new_location
                    area.tag_redraw()

            if progress >= 1.0:
                self.zoom_target = None
                self.zoom_current = None

        except Exception as e:
            print(f"[ModalHandler] ❌ Error in smooth_zoom: {e}")
            self.zoom_target = None
            self.zoom_current = None

    def handle_view_change(self, context, key):
        """Changes the 3D view orientation"""
        try:
            area = self.get_3d_area(context)
            if not area:
                return

            space_data = area.spaces.active
            region_3d = space_data.region_3d
            if not region_3d:
                return

            current_perspective = region_3d.view_perspective
            current_location = region_3d.view_location.copy()
            current_distance = region_3d.view_distance

            view_rotations = {
                "1": Quaternion((1.0, 0.0, 0.0, 0.0)),        
                "1_BACK": Quaternion((0.0, 1.0, 0.0, 0.0)),   
                "3": Quaternion((0.7071, 0.0, 0.0, 0.7071)),  
                "3_LEFT": Quaternion((0.7071, 0.0, 0.0, -0.7071)),
                "7": Quaternion((0.7071, -0.7071, 0.0, 0.0)),
                "7_BOTTOM": Quaternion((0.7071, 0.7071, 0.0, 0.0))
            }

            if key in view_rotations:
                region_3d.view_rotation = view_rotations[key]
                region_3d.view_perspective = current_perspective
                region_3d.view_location = current_location
                region_3d.view_distance = current_distance

                area.tag_redraw()
                print(f"[View] View changed to: {key} (mode: {current_perspective})")

        except Exception as e:
            print(f"[ViewHandler] ❌ Error changing view: {e}")

    def invoke(self, context, event):
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.016, window=context.window)  # ~60 FPS smoothing
        wm.modal_handler_add(self)
        
        self.zoom_target = None
        self.zoom_current = None
        
        print("[ModalHandler] ✓ BitControl Modal Operator started")
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        wm = context.window_manager
        if self._timer:
            wm.event_timer_remove(self._timer)
        print("[ModalHandler] ⚠ BitControl Modal Operator terminated")
