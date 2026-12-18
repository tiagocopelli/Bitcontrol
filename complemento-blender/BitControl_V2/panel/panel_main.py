import bpy

class BITCONTROL_PT_MainPanel(bpy.types.Panel):
    bl_label = "BitControl"
    bl_idname = "BITCONTROL_PT_mainpanel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "BitControl"

    def draw(self, context):
        layout = self.layout
        props = context.scene.bitcontrol_props
        wm = context.window_manager

        # --- Connection ---
        box = layout.box()
        box.label(text="Pico Connection", icon='PLUGIN')
        row = box.row()
        row.prop(props, "com_port", text="COM Port")
        row.operator("bitcontrol.connect", text="Connect")
        row.operator("bitcontrol.disconnect", text="Disconnect")
        box.label(text=f"Status: {'Connected' if props.is_connected else 'Disconnected'}")

        # --- Control ---
        box = layout.box()
        box.label(text="Joystick Control", icon='TOOL_SETTINGS')
        box.prop(props, "control_mode", text="Control Mode")
        if props.control_mode == 'OBJECT':
            box.prop(props, "target_object", text="Target Object")
        box.prop(props, "rotation_speed", text="Sensitivity")
        box.prop(props, "zoom_speed", text="Zoom Speed")
        box.prop(props, "smoothing_factor", text="Smoothing")

        # --- Virtual Keyboard ---
        box = layout.box()
        box.label(text="Virtual Keyboard", icon='TEXT')
        box.operator("bitcontrol.virtual_keyboard_popup", text="Open Keyboard")

        # --- Extra shortcuts (CTRL+Z / CTRL+Y) ---
        box = layout.box()
        box.label(text="Extra Shortcuts", icon='SNAP_PEEL_OBJECT')
        row = box.row(align=True)
        row.operator("bitcontrol.undo_action", text="Undo", icon='LOOP_BACK')
        row.operator("bitcontrol.redo_action", text="Redo", icon='LOOP_FORWARDS')

        # --- Object Coordinates X, Y, Z ---
        box = layout.box()
        box.label(text="Object Coordinates", icon='EMPTY_AXIS')
        row = box.row(align=True)
        obj = context.object
        if obj:
            row.prop(obj, "location", index=0, text="X")
            row.prop(obj, "location", index=1, text="Y")
            row.prop(obj, "location", index=2, text="Z")
        else:
            row.label(text="No object selected")

        # --- Object Rotation ---
        box = layout.box()
        box.label(text="Object Rotation", icon='DRIVER_ROTATIONAL_DIFFERENCE')
        row = box.row(align=True)
        obj = context.object
        if obj:
            row.prop(obj, "rotation_euler", index=0, text="X")
            row.prop(obj, "rotation_euler", index=1, text="Y")
            row.prop(obj, "rotation_euler", index=2, text="Z")
        else:
            row.label(text="No object selected")

        # Voice system
        layout.separator()


class BITCONTROL_OT_UndoAction(bpy.types.Operator):
    bl_idname = "bitcontrol.undo_action"
    bl_label = "Undo"
    bl_description = "Executes the undo command (Ctrl+Z)"

    def execute(self, context):
        try:
            bpy.ops.ed.undo()
            self.report({'INFO'}, "Undo executed successfully.")
        except Exception as e:
            self.report({'ERROR'}, f"Error while undoing: {e}")
        return {'FINISHED'}


class BITCONTROL_OT_RedoAction(bpy.types.Operator):
    bl_idname = "bitcontrol.redo_action"
    bl_label = "Redo"
    bl_description = "Executes the redo command (Ctrl+Y)"

    def execute(self, context):
        try:
            bpy.ops.ed.redo()
            self.report({'INFO'}, "Redo executed successfully.")
        except Exception as e:
            self.report({'ERROR'}, f"Error while redoing: {e}")
        return {'FINISHED'}
