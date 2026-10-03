extends SceneTree

func _initialize() -> void:
    call_deferred("_audit")

func _audit() -> void:
    var reports: Array[Dictionary] = []
    var errors: Array[String] = []
    for assembly in ["HoverScout", "Station"]:
        var packed: PackedScene = load("res://assets/4910-%s.glb" % assembly)
        if packed == null:
            errors.append("missing GLB: " + assembly)
            continue
        var instance: Node3D = packed.instantiate()
        root.add_child(instance)
        var parts: Array[Node3D] = []
        var orphan_meshes: Array[String] = []
        _collect(instance, null, parts, orphan_meshes)
        var changed_mesh_count := 0
        var printed: Dictionary = {}
        var unique: Dictionary = {}
        for part in parts:
            var name_string := str(part.name)
            if unique.has(name_string):
                errors.append("duplicate part: " + name_string)
            unique[name_string] = true
            if str(part.get_parent().name) != "SourceFrame_LDraw_to_Godot":
                errors.append("wrong parent: " + name_string)
            var meshes: Array[MeshInstance3D] = []
            _meshes(part, meshes)
            if meshes.is_empty():
                errors.append("empty part: " + name_string)
                continue
            var before: Array[Vector3] = []
            for mesh_node in meshes:
                before.append(mesh_node.global_transform.origin)
            part.position.x += 10.0
            var first_delta := meshes[0].global_transform.origin - before[0]
            if first_delta.length() < 0.001:
                errors.append("parent does not move mesh: " + name_string)
            for i in range(meshes.size()):
                var delta := meshes[i].global_transform.origin - before[i]
                if delta.distance_to(first_delta) > 0.00001:
                    errors.append("mesh left behind: " + name_string)
                changed_mesh_count += 1
            part.position.x -= 10.0
            if name_string.contains("3069bpc1") or name_string.contains("3039pc6"):
                var materials: Dictionary = {}
                var triangles := 0
                for mesh_node in meshes:
                    for surface in range(mesh_node.mesh.get_surface_count()):
                        var arrays: Array = mesh_node.mesh.surface_get_arrays(surface)
                        var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
                        var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
                        var count: int = indices.size() if not indices.is_empty() else vertices.size()
                        var n := int(count / 3)
                        triangles += n
                        var material: Material = mesh_node.mesh.surface_get_material(surface)
                        var key := material.resource_name if material != null else "MISSING"
                        materials[key] = int(materials.get(key, 0)) + n
                printed[name_string] = {"mesh_nodes": meshes.size(), "triangles": triangles, "material_triangles": materials}
        var expected := 29 if assembly == "HoverScout" else 19
        if parts.size() != expected:
            errors.append("part count %s: %d != %d" % [assembly, parts.size(), expected])
        if not orphan_meshes.is_empty():
            errors.append("orphan meshes " + assembly + ": " + ",".join(orphan_meshes))
        reports.append({"assembly": assembly, "parts": parts.size(), "moved_meshes": changed_mesh_count, "orphan_meshes": orphan_meshes, "printed_parts": printed})
        instance.queue_free()
    var report := {"status": "PASS" if errors.is_empty() else "FAIL", "assemblies": reports, "errors": errors}
    print("T084_STRUCTURE_AUDIT:" + JSON.stringify(report))
    quit(0 if errors.is_empty() else 1)

func _collect(node: Node, owning_part: Node3D, parts: Array[Node3D], orphan_meshes: Array[String]) -> void:
    var current := owning_part
    if str(node.name).begins_with("Part_"):
        if node is Node3D:
            current = node
            parts.append(node)
    if node is MeshInstance3D and current == null:
        orphan_meshes.append(str(node.name))
    for child in node.get_children():
        _collect(child, current, parts, orphan_meshes)

func _meshes(node: Node, meshes: Array[MeshInstance3D]) -> void:
    if node is MeshInstance3D:
        meshes.append(node)
    for child in node.get_children():
        _meshes(child, meshes)
