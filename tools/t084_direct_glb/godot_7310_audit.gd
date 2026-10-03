extends SceneTree

func _initialize() -> void:
    call_deferred("_audit")

func _audit() -> void:
    var errors: Array[String] = []
    var packed: PackedScene = load("res://assets/7310-MonoJet-diagnostic.glb")
    if packed == null:
        print("T084_7310_AUDIT:{\"status\":\"FAIL\",\"error\":\"GLB did not import\"}")
        quit(1)
        return
    var model: Node3D = packed.instantiate()
    root.add_child(model)
    var parts: Array[Node3D] = []
    var meshes: Array[MeshInstance3D] = []
    _collect(model, parts, meshes)
    var names: Array[String] = []
    for part in parts:
        names.append(str(part.name))
        if str(part.get_parent().name) != "SourceFrame_LDraw_to_Godot":
            errors.append("wrong parent: " + str(part.name))
    var unique: Dictionary = {}
    for name_string in names:
        unique[name_string] = true
    if parts.size() != 39 or unique.size() != 39:
        errors.append("wrong part count")
    if not names.has("Part_19_3942b") or not names.has("Part_29_3626c"):
        errors.append("diagnostic exceptions not identifiable")
    var low := Vector3(1.0e9, 1.0e9, 1.0e9)
    var high := Vector3(-1.0e9, -1.0e9, -1.0e9)
    var triangles := 0
    var palette: Dictionary = {}
    for mesh_node in meshes:
        var box := mesh_node.mesh.get_aabb()
        for x in [box.position.x, box.end.x]:
            for y in [box.position.y, box.end.y]:
                for z in [box.position.z, box.end.z]:
                    var point := mesh_node.global_transform * Vector3(x, y, z)
                    low = low.min(point)
                    high = high.max(point)
        for surface in range(mesh_node.mesh.get_surface_count()):
            var arrays: Array = mesh_node.mesh.surface_get_arrays(surface)
            var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
            var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
            triangles += int((indices.size() if not indices.is_empty() else vertices.size()) / 3)
            var material: Material = mesh_node.mesh.surface_get_material(surface)
            if material is StandardMaterial3D:
                palette[material.resource_name] = material.albedo_color.to_html(true)
    var dimensions := high - low
    var expected := Vector3(3.5200004, 2.0598902, 4.0955337)
    if dimensions.distance_to(expected) > 0.0001:
        errors.append("dimensions differ from Three.js")
    if abs(low.y) > 0.0001:
        errors.append("ground origin differs")
    if triangles != 25493:
        errors.append("triangle count differs")
    var report := {"status": "PASS" if errors.is_empty() else "FAIL", "parts": parts.size(), "mesh_nodes": meshes.size(), "triangles": triangles, "dimensions": [dimensions.x, dimensions.y, dimensions.z], "bounds_min": [low.x, low.y, low.z], "palette": palette, "named_exceptions": ["Part_19_3942b", "Part_29_3626c"], "errors": errors}
    print("T084_7310_AUDIT:" + JSON.stringify(report))
    quit(0 if errors.is_empty() else 1)

func _collect(node: Node, parts: Array[Node3D], meshes: Array[MeshInstance3D]) -> void:
    if str(node.name).begins_with("Part_") and node is Node3D:
        parts.append(node)
    if node is MeshInstance3D:
        meshes.append(node)
    for child in node.get_children():
        _collect(child, parts, meshes)
