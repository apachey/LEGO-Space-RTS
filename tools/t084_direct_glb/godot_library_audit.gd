extends SceneTree

# Runs only in a disposable project. It never opens or changes the game.
func _initialize() -> void:
    call_deferred("_audit")

func _audit() -> void:
    var output: Dictionary = {}
    var manifest_file := FileAccess.open("res://manifest.json", FileAccess.READ)
    if manifest_file == null:
        print("T084_LIBRARY_GODOT_AUDIT:{}")
        quit(1)
        return
    var manifest: Dictionary = JSON.parse_string(manifest_file.get_as_text())
    var failed := false
    for set_id in manifest["sets"].keys():
        var model_info: Dictionary = manifest["sets"][set_id]
        if str(model_info["status"]) != "TECHNICAL_DIAGNOSTIC_READY":
            continue
        var report_file := FileAccess.open("res://reports/%s-report.json" % set_id, FileAccess.READ)
        if report_file == null:
            output[set_id] = {"status":"BLOCKED", "errors":["browser report absent"]}
            failed = true
            continue
        var expected: Dictionary = JSON.parse_string(report_file.get_as_text())
        var packed := load("res://assets/%s-diagnostic.glb" % set_id) as PackedScene
        if packed == null:
            output[set_id] = {"status":"BLOCKED", "errors":["GLB import failed"]}
            failed = true
            continue
        var model: Node3D = packed.instantiate()
        root.add_child(model)
        var parts: Array[Node3D] = []
        var meshes: Array[MeshInstance3D] = []
        _collect(model, parts, meshes)
        var errors: Array[String] = []
        var names: Dictionary = {}
        var flexible := 0
        for part in parts:
            names[str(part.name)] = true
            if str(part.name).contains("Flexible"):
                flexible += 1
            if str(part.get_parent().name) != "SourceFrame_LDraw_to_Godot":
                errors.append("named Part parent moved: " + str(part.name))
        if parts.size() != int(expected["sourceParts"]) or names.size() != parts.size():
            errors.append("source Part count or names differ")
        if flexible != int(expected["flexSourceParts"]):
            errors.append("flex source Part groups differ")
        var low := Vector3(1.0e9,1.0e9,1.0e9)
        var high := Vector3(-1.0e9,-1.0e9,-1.0e9)
        var triangle_count := 0
        var palette: Dictionary = {}
        for node in meshes:
            if node.mesh == null:
                errors.append("null mesh: " + str(node.name))
                continue
            var box := node.mesh.get_aabb()
            for x in [box.position.x,box.end.x]:
                for y in [box.position.y,box.end.y]:
                    for z in [box.position.z,box.end.z]:
                        var point := node.global_transform * Vector3(x,y,z)
                        low = low.min(point)
                        high = high.max(point)
            for surface in range(node.mesh.get_surface_count()):
                var arrays := node.mesh.surface_get_arrays(surface)
                var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
                var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
                triangle_count += int((indices.size() if not indices.is_empty() else vertices.size()) / 3)
                var material := node.mesh.surface_get_material(surface)
                if material is StandardMaterial3D:
                    var key := material.resource_name
                    palette[key] = {"rgb":material.albedo_color.to_html(false),
                                    "opacity":material.albedo_color.a}
                else:
                    errors.append("missing or unsupported material on " + str(node.name))
        if meshes.is_empty() or triangle_count <= 0:
            errors.append("empty mesh")
        if triangle_count != int(expected["triangles"]):
            errors.append("triangle total differs from browser")
        var dimensions := high-low
        var wanted: Array = expected["dimensions"]
        if dimensions.distance_to(Vector3(float(wanted[0]),float(wanted[1]),float(wanted[2]))) > 0.001:
            errors.append("dimensions differ from browser")
        if abs(low.y) > 0.001:
            errors.append("ground origin differs")
        var browser_palette: Dictionary = expected["palette"]
        for key in browser_palette.keys():
            if not palette.has(key):
                errors.append("material absent: " + str(key))
                continue
            if str(palette[key]["rgb"]).to_lower() != str(browser_palette[key]["rgb"]).to_lower():
                errors.append("material RGB differs: " + str(key))
            if abs(float(palette[key]["opacity"])-float(browser_palette[key]["opacity"])) > 0.001:
                errors.append("material opacity differs: " + str(key))
        if palette.size() != browser_palette.size():
            errors.append("material palette size differs")
        var status := "PASS" if errors.is_empty() else "BLOCKED"
        output[set_id] = {"status":status,"parts":parts.size(),"flex_parts":flexible,
                          "mesh_nodes":meshes.size(),"triangles":triangle_count,
                          "dimensions":[dimensions.x,dimensions.y,dimensions.z],
                          "ground_y":low.y,"palette":palette,"errors":errors,
                          "production_geometry_approved":false}
        if not errors.is_empty():
            failed = true
        model.free()
    print("T084_LIBRARY_GODOT_AUDIT:" + JSON.stringify(output))
    quit(1 if failed else 0)

func _collect(node: Node, parts: Array[Node3D], meshes: Array[MeshInstance3D]) -> void:
    if str(node.name).begins_with("Part_") and node is Node3D:
        parts.append(node)
    if node is MeshInstance3D:
        meshes.append(node)
    for child in node.get_children():
        _collect(child, parts, meshes)
