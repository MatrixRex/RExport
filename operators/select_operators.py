import bpy
from bpy.types import Operator
from bpy.props import StringProperty

def find_layer_collection(layer_collection, collection_name):
    if layer_collection.collection.name == collection_name:
        return layer_collection
    for child in layer_collection.children:
        found = find_layer_collection(child, collection_name)
        if found:
            return found
    return None

class REXPORT_OT_SelectByName(Operator):
    bl_idname = "rexport.select_by_name"
    bl_label = "Select"
    bl_description = "Select the object by its name and open properties"
    
    name: StringProperty()
    type: StringProperty() # 'OBJECT' or 'COLLECTION'
    
    def execute(self, context):
        if self.type == 'OBJECT':
            obj = bpy.data.objects.get(self.name)
            if obj:
                bpy.ops.object.select_all(action='DESELECT')
                obj.select_set(True)
                context.view_layer.objects.active = obj
                
                # Open object properties
                for area in context.screen.areas:
                    if area.type == 'PROPERTIES':
                        area.spaces.active.context = 'OBJECT'
        
        elif self.type == 'COLLECTION':
            coll = bpy.data.collections.get(self.name)
            if coll:
                # Activate in outliner
                layer_coll = find_layer_collection(context.view_layer.layer_collection, self.name)
                if layer_coll:
                    context.view_layer.active_layer_collection = layer_coll
                
                # Optionally select all objects in collection
                bpy.ops.object.select_all(action='DESELECT')
                for o in coll.all_objects:
                    try: o.select_set(True)
                    except RuntimeError: pass
                if coll.all_objects:
                    context.view_layer.objects.active = coll.all_objects[0]
                    
                # Switch to collection properties tab
                for area in context.screen.areas:
                    if area.type == 'PROPERTIES':
                        area.spaces.active.context = 'COLLECTION'
                    
        return {'FINISHED'}

class REXPORT_OT_ClearExportPath(Operator):
    bl_idname = "rexport.clear_export_path"
    bl_label = "Clear"
    bl_description = "Remove the custom export location override"
    
    name: StringProperty()
    type: StringProperty()
    
    def execute(self, context):
        if self.type == 'COLLECTION':
            coll = bpy.data.collections.get(self.name)
            if coll:
                overrides = coll.rex_export_overrides
                overrides.override_path = False
                overrides.override_texture_copy_path = False
                overrides.override_format = False
                overrides.override_preset = False
                overrides.override_remove_armature_root = False
                overrides.override_rename_armature = False
                overrides.override_reset_transform = False
                overrides.override_pre_rotation = False
                overrides.override_pre_scale = False
                overrides.override_single_mesh = False
        return {'FINISHED'}


classes = (
    REXPORT_OT_SelectByName,
    REXPORT_OT_ClearExportPath,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
