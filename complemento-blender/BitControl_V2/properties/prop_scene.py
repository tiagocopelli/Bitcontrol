import bpy
from bpy.types import PropertyGroup
from bpy.props import (
    StringProperty, BoolProperty, FloatProperty,
    CollectionProperty, EnumProperty, PointerProperty
)

class SerialPortItem(bpy.types.PropertyGroup):
    name: StringProperty(name="Port")
    description: StringProperty(name="Description")

class PicoControllerProperties(bpy.types.PropertyGroup):
    # Property for the user to select the COM port
    com_port: bpy.props.StringProperty(
        name="COM Port",
        description="Serial port to connect (e.g., COM3 on Windows, /dev/ttyACM0 on Linux)",
        default="COM3",
    )

    selected_port: StringProperty(
        name="Selected Port",
        default=""
    )

    command_text: StringProperty(
        name="Command",
        description="Command to send to the device",
        default=""
    )

    is_connected: BoolProperty(
        name="Connected",
        description="Connection status",
        default=False
    )

    control_mode: EnumProperty(
        name="Control Mode",
        items=[
            ('VIEWPORT', "Viewport", "Control the viewport camera"),
            ('OBJECT', "Object", "Control the rotation of the selected object"),
        ],
        default='VIEWPORT'
    )

    target_object: PointerProperty(
        name="Target Object",
        type=bpy.types.Object
    )

    rotation_speed: FloatProperty(
        name="Sensitivity",
        default=0.1,
        min=0.01,
        max=1.0
    )

    poll_interval: FloatProperty(
        name="Poll Interval",
        default=0.016,
        min=0.001,
        max=0.1
    )

    smoothing_factor: FloatProperty(
        name="Smoothing",
        default=0.3,
        min=0.1,
        max=0.9
    )

    zoom_speed: FloatProperty(
        name="Zoom Speed",
        default=0.05,
        min=0.01,
        max=1.00,
        subtype='PERCENTAGE'
    )

    text_buffer: StringProperty(
        name="Text Buffer",
        default=""
    )

    rename_target: bpy.props.EnumProperty(
        name="Target",
        description="Choose what you want to rename or send a command to",
        items=[
            ('OBJECT', "Object", ""),
            ('MATERIAL', "Material", ""),
            ('COLLECTION', "Collection", ""),
            ('TEXTURE', "Texture", ""),
            ('COMMAND', "Command", ""),  
        ],
        default='COMMAND'
    )

    command_type: bpy.props.StringProperty(
        name="Command Type",
        description="Type of command to be executed",
        default='KEYSTROKE'
    )

    def move_camera(self, x_norm, y_norm):
        try:
            camera = bpy.context.scene.camera
            if not camera:
                return
            camera.location.x += x_norm * self.rotation_speed * 2.0
            camera.location.y += y_norm * self.rotation_speed * 2.0
            bpy.context.view_layer.update()
        except Exception as e:
            print(f"Error moving camera: {e}")
