extends SceneTree

# Isolated import gate for 4970/7646 derived diagnostic GLBs. No game scenes.
func _initialize() -> void:
    call_deferred("_audit")

func _audit() -> void:
    var all: Dictionary = {}
    var failed := false
    for set_id in ["4970", "7646"]:
        var report_path := "res://reports/%s-diagnostic.json" % set_id
        var file := FileAccess.open(report_path, FileAccess.READ)
        if file == null:
            all[set_id] = {"status": "FAIL", "error": "browser report missing"}
            failed = true
            continue
        var expected: Dictionary = JSON.parse_string(file.get_as_text())
        var packed := load("res://assets/%s-diagnostic.glb" % set_id) as PackedScene
        if packed == null:
            all[set_id] = {"status": "FAIL", "error": "Godot GLB import failed"}
            failed = true
            continue
        var model: Node3D = packed.instantiate()
        root.add_child(model)
        var parts: Array[Node3D] = []
        var meshes: Array[MeshInstance3D] = []
        _collect(model, parts, meshes)
        var errors: Array[String] = []
        var names: Dictionary = {}
        var flex_count := 0
        for part in parts:
            names[str(part.name)] = true
            if str(part.name).contains("Flexible"):
                flex_count += 1
            if str(part.get_parent().name) != "SourceFrame_LDraw_to_Godot":
                errors.append("part parent changed: " + str(part.name))
        if parts.size() != int(expected["sourceParts"]) or names.size() != parts.size():
            errors.append("source part count/uniqueness changed")
        if flex_count != int(expected["flexSourceParts"]):
            errors.append("flexible source grouping changed")
        var low := Vector3(1.0e9, 1.0e9, 1.0e9)
        var high := Vector3(-1.0e9, -1.0e9, -1.0e9)
        var triangles := 0
        var palette: Dictionary = {}
        for node in meshes:
            if node.mesh == null:
                errors.append("null mesh: " + str(node.name))
                continue
            var box := node.mesh.get_aabb()
            for x in [box.position.x, box.end.x]:
                for y in [box.position.y, box.end.y]:
                    for z in [box.position.z, box.end.z]:
                        var p := node.global_transform * Vector3(x, y, z)
                        low = low.min(p)
                        high = high.max(p)
            for surface in range(node.mesh.get_surface_count()):
                var arrays := node.mesh.surface_get_arrays(surface)
                var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
                var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
                triangles += int((indices.size() if not indices.is_empty() else vertices.size()) / 3)
                var material := node.mesh.surface_get_material(surface)
                if material is StandardMaterial3D:
                    palette[material.resource_name] = material.albedo_color.to_html(true)
        var dimension := high - low
        var wanted: Array = expected["dimensions"]
        var wanted_vector := Vector3(float(wanted[0]), float(wanted[1]), float(wanted[2]))
        if dimension.distance_to(wanted_vector) > 0.0005:
            errors.append("dimensions differ from Three.js")
        if abs(low.y) > 0.0005:
            errors.append("ground origin changed")
        if triangles != int(expected["triangles"]):
            errors.append("triangle count differs from Three.js")
        var status := "PASS" if errors.is_empty() else "FAIL"
        all[set_id] = {"status": status, "parts": parts.size(), "flex_parts": flex_count,
            "mesh_nodes": meshes.size(), "triangles": triangles,
            "dimensions": [dimension.x, dimension.y, dimension.z],
            "ground_y": low.y, "palette": palette, "errors": errors,
            "production_geometry_approved": false}
        if not errors.is_empty():
            failed = true
        model.queue_free()
    print("T084_BATCH_GODOT_AUDIT:" + JSON.stringify(all))
    quit(1 if failed else 0)

func _collect(node: Node, parts: Array[Node3D], meshes: Array[MeshInstance3D]) -> void:
    if str(node.name).begins_with("Part_") and node is Node3D:
        parts.append(node)
    if node is MeshInstance3D:
        meshes.append(node)
    for child in node.get_children():
        _collect(child, parts, meshes)
