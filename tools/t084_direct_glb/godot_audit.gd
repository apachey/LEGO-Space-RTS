extends SceneTree

func _initialize() -> void:
    call_deferred("_audit")

func _audit() -> void:
    var report: Dictionary = {"godot_version": Engine.get_version_info().get("string"), "assemblies": []}
    var errors: Array[String] = []
    for model_name in ["HoverScout", "Station"]:
        var path := "res://assets/4910-%s.glb" % model_name
        var packed = load(path)
        if not packed is PackedScene:
            errors.append("load failed: " + path)
            continue
        var instance: Node = packed.instantiate()
        root.add_child(instance)
        var part_names: Array[String] = []
        var mesh_nodes: Array[MeshInstance3D] = []
        _collect(instance, part_names, mesh_nodes)
        var lower := Vector3(1.0e9, 1.0e9, 1.0e9)
        var upper := Vector3(-1.0e9, -1.0e9, -1.0e9)
        var triangles := 0
        var material_rows: Dictionary = {}
        for mesh_node in mesh_nodes:
            var mesh: Mesh = mesh_node.mesh
            if mesh == null:
                errors.append("null mesh: " + str(mesh_node.name))
                continue
            var local_bounds := mesh.get_aabb()
            for x in [local_bounds.position.x, local_bounds.end.x]:
                for y in [local_bounds.position.y, local_bounds.end.y]:
                    for z in [local_bounds.position.z, local_bounds.end.z]:
                        var point := mesh_node.global_transform * Vector3(x, y, z)
                        lower = lower.min(point)
                        upper = upper.max(point)
            for surface in range(mesh.get_surface_count()):
                var arrays: Array = mesh.surface_get_arrays(surface)
                var indices = arrays[Mesh.ARRAY_INDEX]
                var vertices = arrays[Mesh.ARRAY_VERTEX]
                triangles += int((indices.size() if indices.size() > 0 else vertices.size()) / 3)
                var material: Material = mesh.surface_get_material(surface)
                if material is StandardMaterial3D:
                    material_rows[material.resource_name] = {"rgba": material.albedo_color.to_html(true), "alpha": material.albedo_color.a, "transparency": material.transparency}
                elif material != null:
                    errors.append("unexpected material type: " + material.get_class())
        var expected_parts: int = 29 if model_name == "HoverScout" else 19
        if part_names.size() != expected_parts:
            errors.append("part count %s: %d != %d" % [model_name, part_names.size(), expected_parts])
        if lower.y < -0.002 or lower.y > 0.002:
            errors.append("ground origin %s: %.6f" % [model_name, lower.y])
        report["assemblies"].append({"name": model_name, "part_count": part_names.size(), "part_names": part_names, "mesh_nodes": mesh_nodes.size(), "triangles": triangles, "bounds_min": [lower.x, lower.y, lower.z], "bounds_max": [upper.x, upper.y, upper.z], "dimensions": [upper.x - lower.x, upper.y - lower.y, upper.z - lower.z], "materials": material_rows, "root_transform": str((instance as Node3D).transform)})
        instance.queue_free()
    report["errors"] = errors
    report["status"] = "PASS" if errors.is_empty() else "FAIL"
    print("T084_GODOT_AUDIT:" + JSON.stringify(report))
    quit(0 if errors.is_empty() else 1)

func _collect(node: Node, part_names: Array[String], mesh_nodes: Array[MeshInstance3D]) -> void:
    if str(node.name).begins_with("Part_"):
        part_names.append(str(node.name))
    if node is MeshInstance3D:
        mesh_nodes.append(node)
    for child in node.get_children():
        _collect(child, part_names, mesh_nodes)
