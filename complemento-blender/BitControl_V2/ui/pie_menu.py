import bpy

class BITCONTROL_MT_PieMenu(bpy.types.Menu):
    bl_idname = "BITCONTROL_MT_pie_menu"
    bl_label = "Shortcut Menu by Mode"

    def draw(self, context):
        layout = self.layout
        pie = layout.menu_pie()
        
        obj = context.active_object
        
        if not obj:
            pie.operator("wm.doc_view_manual", text="No Active Object", icon='INFO').page = "editors/3dview/object"
            return

        mode = obj.mode

        # --- OBJECT MODE ---
        if mode == 'OBJECT':
            pie.operator("transform.translate", text="Move (G)", icon='GRIP')
            pie.operator("transform.rotate", text="Rotate (R)", icon='DRIVER_ROTATIONAL_DIFFERENCE')
            pie.operator("transform.resize", text="Scale (S)", icon='FIXED_SIZE')
            pie.operator("object.shade_smooth", text="Shade Smooth", icon='SHADING_RENDERED')
            pie.operator("object.duplicate_move", text="Duplicate (Shift+D)", icon='DUPLICATE')
            pie.operator("object.modifier_add", text="Add Modifier", icon='MODIFIER')
            pie.operator("object.transform_apply", text="Apply Transforms", icon='CHECKMARK').scale=True
            pie.operator("object.delete", text="Delete (X)", icon='TRASH')

        # --- EDIT MODE ---
        elif mode == 'EDIT':
            pie.operator("mesh.extrude_region_move", text="Extrude (E)", icon='OUTLINER_OB_SURFACE')
            pie.operator("mesh.bevel", text="Bevel (Ctrl+B)", icon='MOD_BEVEL')
            pie.operator("mesh.merge", text="Merge (M)", icon='AUTOMERGE_ON')
            pie.operator("mesh.loopcut_slide", text="Loop Cut", icon='MOD_EDGESPLIT')
            pie.operator("mesh.inset", text="Inset Faces (I)", icon='MOD_SOLIDIFY')
            pie.operator("wm.tool_set_by_id", text="Knife (K)").name = "builtin.knife"
            pie.operator("mesh.edge_face_add", text="Create Face (F)", icon='FACESEL')
            pie.operator("mesh.separate", text="Separate (P)", icon='MOD_MULTIRES')
            
        # --- SCULPT MODE (No Icons) ---
        elif mode == 'SCULPT':
            # As requested, all icons removed.
            op = pie.operator("wm.tool_set_by_id", text="Grab")
            op.name = "builtin_brush.Grab"

            op = pie.operator("wm.tool_set_by_id", text="Inflate")
            op.name = "builtin_brush.Inflate"
            
            op = pie.operator("wm.tool_set_by_id", text="Smooth")
            op.name = "builtin_brush.Smooth"

            op = pie.operator("wm.tool_set_by_id", text="Crease")
            op.name = "builtin_brush.Crease"

            op = pie.operator("wm.tool_set_by_id", text="Clay Strips")
            op.name = "builtin_brush.Clay Strips"

            pie.operator("sculpt.dynamic_topology_toggle", text="Dyntopo")

            op = pie.operator("paint.mask_flood_fill", text="Clear Mask")
            op.mode = 'VALUE'
            op.value = 0
            
            pie.operator("object.voxel_remesh", text="Remesh")
