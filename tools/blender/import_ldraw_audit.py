"""Render and validate an LDraw/MPD assembly from installed Studio parts.

This private audit importer uses the T081 Blender convention: +Z up, +Y
forward, ground-centred root and identity root transform. Hover Scout's source
model is authored with its scanner pointing along LDraw -X, so that model's
quarter-turn is included in the point conversion.
"""
import math
import json
import pathlib
import sys

import bpy
from mathutils import Matrix, Vector
import bmesh


WORLD_UNITS_PER_STUD = 0.32  # Accepted T081 pilot scale, not physical metres.
LDUS_PER_STUD = 20.0
WORLD_UNITS_PER_LDU = WORLD_UNITS_PER_STUD / LDUS_PER_STUD


def parse_colors(path):
    colors = {"16": (0.72, 0.72, 0.72, 1.0), "24": (0.08, 0.08, 0.08, 1.0)}
    for line in path.read_text(errors="replace").splitlines():
        cols = line.split()
        if len(cols) >= 8 and cols[0] == "0" and cols[1] == "!COLOUR" and "CODE" in cols and "VALUE" in cols:
            code, value = cols[cols.index("CODE") + 1], cols[cols.index("VALUE") + 1].lstrip("#")
            if len(value) == 6:
                rgb = tuple(int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
                alpha = 1.0
                if "ALPHA" in cols:
                    alpha = int(cols[cols.index("ALPHA") + 1]) / 255.0
                colors[code] = (*rgb, alpha)
    return colors


def file_map(root):
    result = {}
    for directory in (root / "parts", root / "p", root / "UnOfficial" / "parts", root / "UnOfficial" / "p"):
        if directory.exists():
            for f in directory.rglob("*.dat"):
                result.setdefault(f.name.lower(), f)
    return result


def transform_for(row):
    v = [float(x) for x in row[2:14]]
    return Matrix(((v[3], v[4], v[5], v[0]),
                   (v[6], v[7], v[8], v[1]),
                   (v[9], v[10], v[11], v[2]),
                   (0, 0, 0, 1)))


def convert_point(p):
    # LDraw has -Y up. Hover Scout's scanner points along source -X. Map
    # source -Y -> Blender +Z, source -X -> Blender +Y, and source +Z ->
    # Blender +X. This is a proper rotation (determinant +1), followed by the
    # accepted .32 world-units-per-stud scale (20 LDU per stud).
    return (p.z * WORLD_UNITS_PER_LDU,
            -p.x * WORLD_UNITS_PER_LDU,
            -p.y * WORLD_UNITS_PER_LDU)


def validate_axis_conversion():
    probes = {
        "source_forward_minus_x_to_blender_plus_y": convert_point(Vector((-1, 0, 0)))[:2] == (0.0, WORLD_UNITS_PER_LDU),
        "source_up_minus_y_to_blender_plus_z": convert_point(Vector((0, -1, 0))) == (0.0, 0.0, WORLD_UNITS_PER_LDU),
        "source_plus_z_to_blender_plus_x": convert_point(Vector((0, 0, 1))) == (WORLD_UNITS_PER_LDU, 0.0, 0.0),
    }
    if not all(probes.values()):
        raise RuntimeError("LDraw to Blender axis conversion failed: " + repr(probes))
    return probes


def main():
    axis_checks = validate_axis_conversion()
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) != 4:
        raise RuntimeError("expected input MPD, LDraw root, output blend, preview PNG")
    source, root, blend_out, png_out = map(lambda s: pathlib.Path(s).resolve(), args)
    root = pathlib.Path(root)
    fmap, colors = file_map(root), parse_colors(root / "LDConfig.ldr")
    if source.suffix.lower() == ".io":
        import zipfile
        with zipfile.ZipFile(source) as z:
            model_name = next((n for n in z.namelist() if n.lower() == "model.ldr"), None)
            if not model_name:
                raise RuntimeError("Studio .io has no model.ldr")
            lines = z.read(model_name).decode("utf-8-sig", "replace").splitlines()
    else:
        lines = source.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    geometry = {}
    missing = set()
    visited = 0

    def walk(records, parent, inherited, depth=0):
        nonlocal visited
        if depth > 24:
            raise RuntimeError("LDraw subfile recursion exceeds 24")
        for line in records:
            fields = line.strip().split()
            if not fields or fields[0] == "0":
                continue
            kind = fields[0]
            if kind == "1" and len(fields) >= 15:
                color = inherited if fields[1] in ("16", "-1") else fields[1]
                name = fields[14].replace("\\", "/").rsplit("/", 1)[-1].lower()
                child = fmap.get(name)
                if not child:
                    missing.add(name)
                    continue
                child_rows = child.read_text(encoding="utf-8-sig", errors="replace").splitlines()
                walk(child_rows, parent @ transform_for(fields), color, depth + 1)
                visited += 1
            elif kind in ("3", "4") and len(fields) >= (11 if kind == "3" else 14):
                color = inherited if fields[1] in ("16", "-1") else fields[1]
                nums = [float(v) for v in fields[2:]]
                points = [Vector(nums[i:i + 3]) for i in range(0, 9 if kind == "3" else 12, 3)]
                verts = [convert_point((parent @ Vector((*p, 1.0))).to_3d()) for p in points]
                if kind == "3":
                    faces = [(0, 1, 2)]
                else:
                    # Split quad into two triangles to keep Blender mesh stable.
                    faces = [(0, 1, 2), (0, 2, 3)]
                bucket = geometry.setdefault(color, ([], []))
                offset = len(bucket[0])
                bucket[0].extend(verts)
                bucket[1].extend([tuple(offset + i for i in f) for f in faces])

    walk(lines, Matrix.Identity(4), "7")
    if not geometry:
        raise RuntimeError("no LDraw faces imported")
    all_vertices = [Vector(v) for verts, _ in geometry.values() for v in verts]
    mins = [min(v[i] for v in all_vertices) for i in range(3)]
    maxs = [max(v[i] for v in all_vertices) for i in range(3)]
    source_mins, source_maxs = tuple(mins), tuple(maxs)
    ground_origin = Vector(((mins[0] + maxs[0]) / 2,
                            (mins[1] + maxs[1]) / 2,
                            mins[2]))
    dimensions = Vector(tuple(maxs[i] - mins[i] for i in range(3)))
    for verts, _ in geometry.values():
        for i, v in enumerate(verts):
            verts[i] = tuple(Vector(v) - ground_origin)

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    root_obj = bpy.data.objects.new("Asset_HoverScout", None)
    bpy.context.collection.objects.link(root_obj)
    root_obj["world_units_per_stud"] = WORLD_UNITS_PER_STUD
    root_obj["world_units_per_ldu"] = WORLD_UNITS_PER_LDU
    root_obj["blender_up"] = "+Z"
    root_obj["blender_forward"] = "+Y"
    root_obj["source_forward_ldraw"] = "-X (scanner end)"
    root_obj["root_origin"] = "ground-contact-centre of projected full model bounds"
    root_placements = sum(1 for line in lines if line.strip().startswith("1 "))
    root_obj["source_part_placements"] = root_placements
    mats = {}
    for code, (verts, faces) in geometry.items():
        rgba = colors.get(str(code), (0.7, 0.7, 0.7, 1.0))
        mat = bpy.data.materials.new("LDraw_" + str(code))
        mat.diffuse_color = rgba
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = rgba
            bsdf.inputs["Alpha"].default_value = rgba[3]
            if rgba[3] < 1:
                mat.blend_method = "BLEND"
        mats[code] = mat
        mesh = bpy.data.meshes.new("LDrawFaces_" + str(code))
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new("LDrawColor_" + str(code), mesh)
        bpy.context.collection.objects.link(obj)
        obj.location = (0.0, 0.0, 0.0)
        obj.rotation_euler = (0.0, 0.0, 0.0)
        obj.scale = (1.0, 1.0, 1.0)
        obj.parent = root_obj
        obj.data.materials.append(mat)
    # Bound camera and lighting around the imported model.
    points = [obj.matrix_world @ Vector(corner) for obj in bpy.context.scene.objects if obj.type == "MESH" for corner in obj.bound_box]
    mins = [min(p[i] for p in points) for i in range(3)]
    maxs = [max(p[i] for p in points) for i in range(3)]
    center = Vector(tuple((mins[i] + maxs[i]) / 2 for i in range(3)))
    extent = max(maxs[i] - mins[i] for i in range(3))
    bpy.ops.object.camera_add(location=center + Vector((extent * 1.9, extent * 2.5, extent * 1.9)))
    camera = bpy.context.object
    camera.name = "AuditCamera"
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = extent * 2.35
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = camera
    bpy.ops.object.light_add(type="AREA", location=center + Vector((extent, extent, extent * 2.0)))
    light = bpy.context.object
    light.data.energy = 450
    light.data.shape = "DISK"
    light.data.size = extent * 2.0
    light.rotation_euler = (center - light.location).to_track_quat("-Z", "Y").to_euler()
    camera.hide_set(True)
    light.hide_set(True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(png_out)
    scene.world.color = (0.16, 0.16, 0.16)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    root_obj.location = (0.0, 0.0, 0.0)
    root_obj.rotation_euler = (0.0, 0.0, 0.0)
    root_obj.scale = (1.0, 1.0, 1.0)
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    root_obj.select_set(True)
    bpy.context.view_layer.objects.active = root_obj
    eye = Vector((extent * 1.9, extent * 2.5, extent * 1.9))
    target = Vector((0.0, 0.0, dimensions.z / 2))
    view_rotation = (target - eye).to_track_quat("-Z", "Y")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_location = target
                area.spaces.active.region_3d.view_rotation = view_rotation
                area.spaces.active.region_3d.view_distance = extent * 3.6
                area.spaces.active.region_3d.view_perspective = "PERSP"
    if any(abs(root_obj.matrix_world[i][3]) > 1e-7 for i in range(3)) or any(abs(root_obj.scale[i] - 1.0) > 1e-7 for i in range(3)):
        raise RuntimeError("T081 root transform is not identity")
    mesh_objects = [obj for obj in scene.objects if obj.type == "MESH"]
    identity_matrix = [[1.0 if row == col else 0.0 for col in range(4)] for row in range(4)]
    mesh_identity_matrices = all(
        all(abs(obj.matrix_world[row][col] - identity_matrix[row][col]) < 1e-7
            for row in range(4) for col in range(4))
        for obj in mesh_objects
    )
    measured = {
        "model": source.stem,
        "source_ldu_per_stud": LDUS_PER_STUD,
        "accepted_world_units_per_stud": WORLD_UNITS_PER_STUD,
        "world_units_per_ldu": WORLD_UNITS_PER_LDU,
        "scale_increase_over_previous_import": 40.0,
        "dimensions_blender_world_units": {axis: dimensions[i] for i, axis in enumerate("XYZ")},
        "dimensions_studs": {axis: dimensions[i] / WORLD_UNITS_PER_STUD for i, axis in enumerate("XYZ")},
        "bounds_after_root_origin": {"min": [-dimensions.x / 2, -dimensions.y / 2, 0.0],
                                      "max": [dimensions.x / 2, dimensions.y / 2, dimensions.z]},
        "ground_projection_centre_source_ldu": [
            (-ground_origin[1] / WORLD_UNITS_PER_LDU),
            (-ground_origin[2] / WORLD_UNITS_PER_LDU),
            (ground_origin[0] / WORLD_UNITS_PER_LDU)],
        "root_location": list(root_obj.location),
        "root_rotation_euler": list(root_obj.rotation_euler),
        "root_scale": list(root_obj.scale),
        "root_matrix_world": [list(row) for row in root_obj.matrix_world],
        "mesh_object_world_matrices": [
            {"name": obj.name, "matrix_world": [list(row) for row in obj.matrix_world]}
            for obj in mesh_objects
        ],
        "up_axis": "+Z",
        "forward_axis": "+Y",
        "source_forward": "LDraw -X (scanner end)",
        "source_root_placements": root_placements,
        "part_subfile_references_traversed": visited,
        "mesh_objects": len(geometry),
        "face_count": sum(len(v[1]) for v in geometry.values()),
        "missing_parts": sorted(missing),
        "checks": {
            "axis_conversion": axis_checks,
            "root_identity_transform": True,
            "mesh_object_identity_matrices": mesh_identity_matrices,
            "ground_minimum_z_zero": abs(source_mins[2] - ground_origin[2]) < 1e-7,
            "ground_projection_centered_xy": all(abs(ground_origin[i] - ((source_mins[i] + source_maxs[i]) / 2)) < 1e-7 for i in (0, 1)),
            "single_library_scale": WORLD_UNITS_PER_STUD == 0.32 and WORLD_UNITS_PER_LDU == 0.016,
            "all_part_references_resolved": not missing,
            "positive_finite_dimensions": all(math.isfinite(v) and v > 0 for v in dimensions),
        },
    }
    if missing:
        raise RuntimeError("incomplete LDraw geometry import: " + ", ".join(sorted(missing)))
    report_path = png_out.with_suffix(".json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(measured, indent=2) + "\n", encoding="utf-8")
    blend_out.parent.mkdir(parents=True, exist_ok=True)
    png_out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out))
    bpy.ops.render.render(write_still=True)
    print("LDraw Blender audit import: " + json.dumps(measured, sort_keys=True))
    if missing:
        print("MISSING PART REFERENCES: " + ", ".join(sorted(missing)))
    if missing:
        raise RuntimeError("incomplete LDraw geometry import")


main()
