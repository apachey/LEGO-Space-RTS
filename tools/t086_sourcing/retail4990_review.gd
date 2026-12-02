extends Control
# Focused, quarantined HQ alternatives. Geometry decisions never grant rights or gameplay integration.
var entries:Array
var index:int=0
var camera:Camera3D
var viewport:SubViewport
var world:Node3D
var model:Node3D
var outline:ShaderMaterial
var title:Label
var note:Label
var status:Label
var ref_image:TextureRect
var cad_image:TextureRect
var live_image:TextureRect
var cad_label:Label
var reference_choice:OptionButton
var reference_index:int=0
var comment:TextEdit
var yaw:float=225
var pitch:float=40
var span:float=44
var lod:String="Close"
var view_key:String="elevated"
var focus:Vector3
var automatic:bool=false
var artifact_dir:String
var journal:String
var footprint:MeshInstance3D
var unit:Node3D
var selector:OptionButton
const PRESETS={"front":[0,20],"right":[90,20],"rear":[180,20],"left":[270,20],"elevated":[225,40],"official":[45,35],"24":[225,35],"44":[225,35],"72":[225,35],"chain":[45,20],"hoses-gantry":[45,25],"hoses-pad":[45,30],"laser":[45,25],"foundation":[225,20]}
func label(value:String,parent:Node)->Label:
 var n=Label.new();n.text=value;n.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;parent.add_child(n);return n
func row(parent:Node)->HBoxContainer:
 var n=HBoxContainer.new();parent.add_child(n);return n
func button(value:String,parent:Node,action:Callable):
 var b=Button.new();b.text=value;b.pressed.connect(action);parent.add_child(b);return b
func nodes(n:Node)->Array:
 var result=[n]
 for c in n.get_children():result.append_array(nodes(c))
 return result
func image_panel(parent:Node,caption:String)->TextureRect:
 var box=VBoxContainer.new();box.size_flags_horizontal=Control.SIZE_EXPAND_FILL;box.size_flags_vertical=Control.SIZE_EXPAND_FILL;parent.add_child(box)
 label(caption,box).add_theme_font_size_override("font_size",18)
 var im=TextureRect.new();im.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;im.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;im.custom_minimum_size=Vector2(240,280);im.size_flags_horizontal=Control.SIZE_EXPAND_FILL;im.size_flags_vertical=Control.SIZE_EXPAND_FILL;box.add_child(im);return im
func _ready():
 entries=JSON.parse_string(FileAccess.get_file_as_string("res://manifest.json"));artifact_dir=ProjectSettings.globalize_path("res://..");journal=artifact_dir+"/director-4990-reconstruction.jsonl"
 automatic=OS.get_cmdline_user_args().has("--capture") or OS.get_cmdline_user_args().has("--audit")
 var margin=MarginContainer.new();margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);add_child(margin)
 for side in ["left","right","top","bottom"]:margin.add_theme_constant_override("margin_"+side,12)
 var body=VBoxContainer.new();margin.add_child(body)
 title=label("T086 · LEGO4990 · РЕКОНСТРУКЦІЯ ШТАБУ",body);title.add_theme_font_size_override("font_size",22)
 var controls=row(body);selector=OptionButton.new();controls.add_child(selector)
 for e in entries:selector.add_item(e["nameUa"])
 selector.select(index);selector.item_selected.connect(choose)
 for key in ["front","rear","left","right","elevated","official"]:
  button({"front":"Спереду","rear":"Ззаду","left":"Зліва","right":"Справа","elevated":"Згори ¾","official":"Ракурс фото4990"}[key],controls,func():set_view(key))
 var bands=row(body)
 for key in ["24","44","72"]:button(key+" клітин",bands,func():set_view(key))
 button("Контур M7 / нейтрально",bands,func():outline.set_shader_parameter("outline_enabled",not outline.get_shader_parameter("outline_enabled")))
 button("Площа 8×8 + вихід 2×2",bands,func():footprint.visible=not footprint.visible)
 button("Масштаб · Hover Scout4910",bands,func():unit.visible=not unit.visible)
 reference_choice=OptionButton.new();bands.add_child(reference_choice)
 for value in ["LEGO4990 · фінальна збірка","LEGO4990 · фото1999","Ціль T082 · дослідження","Вихідна мініатюра LXF"]:reference_choice.add_item(value)
 reference_choice.item_selected.connect(func(_v):save_pending();show_reference())
 var details=row(body)
 for key in ["chain","hoses-gantry","hoses-pad","laser","foundation"]:
  button({"chain":"Ланцюг / захват","hoses-gantry":"Шланги каретки","hoses-pad":"Шланги платформи","laser":"Лазер / принти","foundation":"Основа / посадки"}[key],details,func():set_view(key))
 note=label("",body)
 var panels=row(body);panels.size_flags_vertical=Control.SIZE_EXPAND_FILL
 ref_image=image_panel(panels,"РЕФЕРЕНС · походження підписано")
 cad_image=image_panel(panels,"SOURCE CAD · Blender · без LOD")
 live_image=image_panel(panels,"GODOT · справжня інтерактивна3D")
 cad_label=label("",body)
 label("Ракурси CAD і Godot синхронізовані кнопками. Фото та T082 мають інші камери: точного попіксельного суміщення немає. Миша над3D — вільне обертання.",body).add_theme_font_size_override("font_size",12)
 comment=TextEdit.new();comment.custom_minimum_size.y=62;comment.placeholder_text="Коментар до цієї точної версії4990: архітектура, деталі, принти, з’єднання…";body.add_child(comment)
 var decisions=row(body)
 button("ACCEPT · вигляд",decisions,func():record("ACCEPT_APPEARANCE_ONLY"))
 button("PROBLEM · вигляд",decisions,func():record("PROBLEM"))
 button("Зберегти коментар",decisions,func():record("COMMENT"))
 status=label("Жодного автоматичного прийняття. Права, точність деталей, анімація та інтеграція — окремо.",body)
 viewport=SubViewport.new();viewport.size=Vector2i(1024,768);viewport.own_world_3d=true;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;add_child(viewport);live_image.texture=viewport.get_texture()
 world=Node3D.new();viewport.add_child(world)
 camera=Camera3D.new();camera.fov=36;camera.near=.05;camera.far=600;camera.current=true;world.add_child(camera)
 var env=Environment.new();env.background_mode=Environment.BG_COLOR;env.background_color=Color("aeb8c4");env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.ambient_light_color=Color("dce4ea");env.ambient_light_energy=.6
 var we=WorldEnvironment.new();we.environment=env;world.add_child(we)
 var sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-50,-25,0);sun.light_energy=1.1;sun.shadow_enabled=true;world.add_child(sun)
 var fill=DirectionalLight3D.new();fill.rotation_degrees=Vector3(-35,140,0);fill.light_energy=.5;world.add_child(fill)
 outline=ShaderMaterial.new();outline.shader=load("res://M7Post.gdshader");outline.render_priority=-128
 for key in {"outline_enabled":false,"outline_color":Color.BLACK,"outline_width":3.1,"outline_opacity":1.0,"depth_threshold":.0026,"normal_threshold":1.78,"silhouette_strength":1.5,"crease_strength":.98,"distance_fade":0.0,"film_grain":0.0}:
  var values={"outline_enabled":false,"outline_color":Color.BLACK,"outline_width":3.1,"outline_opacity":1.0,"depth_threshold":.0026,"normal_threshold":1.78,"silhouette_strength":1.5,"crease_strength":.98,"distance_fade":0.0,"film_grain":0.0};outline.set_shader_parameter(key,values[key])
 if DisplayServer.get_name()!="headless":
  var post=MeshInstance3D.new();var q=QuadMesh.new();q.size=Vector2(2,2);q.flip_faces=true;post.mesh=q;post.material_override=outline;post.extra_cull_margin=16384;post.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;world.add_child(post)
 var ground=MeshInstance3D.new();var plane=PlaneMesh.new();plane.size=Vector2(800,800);ground.mesh=plane;ground.position.y=-.02
 var m=StandardMaterial3D.new();m.albedo_color=Color(.65,.68,.7).srgb_to_linear();m.roughness=.85;ground.material_override=m;world.add_child(ground)
 footprint=MeshInstance3D.new();world.add_child(footprint);footprint.visible=false
 var lines=ImmediateMesh.new();var lm=StandardMaterial3D.new();lm.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;lm.albedo_color=Color.CYAN;lines.surface_begin(Mesh.PRIMITIVE_LINES,lm)
 for corners in [[Vector3(-8,.04,-8),Vector3(8,.04,-8),Vector3(8,.04,8),Vector3(-8,.04,8)],[Vector3(-2,.04,8),Vector3(2,.04,8),Vector3(2,.04,12),Vector3(-2,.04,12)]]:
  for i in 4:lines.surface_add_vertex(corners[i]);lines.surface_add_vertex(corners[(i+1)%4])
 lines.surface_end();footprint.mesh=lines
 unit=(load("res://Models/accepted4910.glb") as PackedScene).instantiate();world.add_child(unit);unit.position=Vector3(10.8,0,0);unit.visible=false
 for n in nodes(unit):
  if n is Node3D and str(n.name).begins_with("LOD_"):n.visible=str(n.name)=="LOD_Close"
 show_model();reference_choice.select(0);show_reference();set_view("official")
 if OS.get_cmdline_user_args().has("--audit"):call_deferred("audit")
 if OS.get_cmdline_user_args().has("--capture"):call_deferred("capture")
func choose(value:int):
 save_pending();index=value;show_model();set_view(view_key)
func show_model():
 if is_instance_valid(model):world.remove_child(model);model.queue_free()
 var e:Dictionary=entries[index];model=(load(e["glb"]) as PackedScene).instantiate();world.add_child(model)
 title.text="T086 · "+e["nameUa"]
 note.text=e["classificationUa"]+" · "+e["limitationsUa"]+"\nGLB SHA256: "+e["glbSha256"]+" · версія "+e["assetVersion"].substr(0,16)
 show_reference();show_saved_comments()
func show_reference():
 var names=["official4990-final-assembly.png","official4990-photo.png","canonical-T082.png",entries[index]["originalThumbnail"]]
 ref_image.texture=load("res://References/"+str(names[reference_choice.selected]));reference_index=reference_choice.selected
func set_view(key:String):
 save_pending();view_key=key;var a=PRESETS[key];yaw=a[0];pitch=a[1];lod="Close" if key!="44" and key!="72" else "Combat" if key=="44" else "Strategic"
 var b:Dictionary=entries[index]["boundsBlender"]["Close"];var lo=b["min"];var hi=b["max"];focus=Vector3((lo[0]+hi[0])/2,(lo[2]+hi[2])/2,-(lo[1]+hi[1])/2)
 span=float(key)*2 if key in ["24","44","72"] else max(hi[0]-lo[0],max(hi[1]-lo[1],hi[2]-lo[2]))*1.65
 var path="res://SourceCADRenders/"+entries[index]["sourceKey"]+"-"+key+".png"
 if ResourceLoader.exists(path):cad_image.texture=load(path)
 cad_label.text="CAD/Godot: "+key+" · "+lod+" · незмінний масштаб0.32world/stud · "+entries[index]["sourceKey"]
 var details={"chain":[Vector3(-10.976,6.035,-2.56),5.5],"hoses-gantry":[Vector3(0,7.315,-.32),5.0],"hoses-pad":[Vector3(5.12,3.795,2.08),4.2],"laser":[Vector3(5.28,9.795,-2.56),5.0],"foundation":[Vector3(-.96,1.971,-2.24),9.0]}
 if details.has(key):focus=details[key][0];span=details[key][1]
 update_camera()
func update_camera():
 var d=span/(2*tan(deg_to_rad(18))*(1024.0/768.0));var a=deg_to_rad(yaw);var e=deg_to_rad(pitch)
 camera.position=focus+Vector3(sin(a)*cos(e),sin(e),cos(a)*cos(e))*d;camera.look_at(focus)
 for n in nodes(model):
  if n is Node3D and str(n.name).begins_with("LOD_"):n.visible=str(n.name)=="LOD_"+lod
func _input(event):
 if not is_instance_valid(live_image) or not live_image.get_global_rect().has_point(get_global_mouse_position()):return
 if event is InputEventMouseButton and event.pressed:
  if event.button_index==MOUSE_BUTTON_WHEEL_UP:span=max(5,span*.9);update_camera()
  if event.button_index==MOUSE_BUTTON_WHEEL_DOWN:span=min(216,span/0.9);update_camera()
 if event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_LEFT:
  yaw-=event.relative.x*.35;pitch=clamp(pitch+event.relative.y*.2,8,85);update_camera();cad_label.text="Вільна камера Godot. CAD залишається у вибраному ракурсі; кнопка ракурсу знову синхронізує."
func save_pending():
 if is_instance_valid(comment) and not comment.text.strip_edges().is_empty():record("COMMENT")
func _notification(what):
 if what==NOTIFICATION_WM_CLOSE_REQUEST:save_pending()
func record(decision:String):
 if automatic:return
 if decision=="COMMENT" and comment.text.strip_edges().is_empty():return
 var e:Dictionary=entries[index]
 if FileAccess.get_sha256(e["glb"])!=e["glbSha256"] or FileAccess.get_sha256("res://review.gd")!=e["reviewRuntimeSha256"]:
  status.text="Версія змінилася: запис не зроблено.";return
 var f=FileAccess.open(journal,FileAccess.READ_WRITE if FileAccess.file_exists(journal) else FileAccess.WRITE)
 if not f:status.text="Помилка запису коментаря.";return
 f.seek_end();f.store_line(JSON.stringify({"origin":"HUMAN_GODOT_4990_RECONSTRUCTION","stableId":"building.rock_raiders.hq","sourceKey":e["sourceKey"],"assetVersion":e["assetVersion"],"glbSha256":e["glbSha256"],"reviewRuntimeSha256":e["reviewRuntimeSha256"],"decision":decision,"aspect":"APPEARANCE_ONLY","viewKey":view_key,"yaw":yaw,"pitch":pitch,"lod":lod,"referenceIndex":reference_index,"outlineM7":outline.get_shader_parameter("outline_enabled"),"footprintOverlay":footprint.visible,"acceptedScaleUnitVisible":unit.visible,"comment":comment.text,"sourceFidelityStatus":e["sourceFidelityStatus"],"rightsAccepted":false,"animationAccepted":false,"manufacturabilityCertified":false,"normalGameIntegration":false,"fullT086Accepted":false,"utc":Time.get_datetime_string_from_system(true)}));f.flush();f.close();comment.text="";show_saved_comments()
func show_saved_comments():
 if not is_instance_valid(status):return
 var history=[]
 if FileAccess.file_exists(journal):
  for line in FileAccess.get_file_as_string(journal).split("\n"):
   var value=JSON.parse_string(line)
   if value is Dictionary and value.get("assetVersion","")==entries[index]["assetVersion"]:history.append(str(value.get("decision",""))+": "+str(value.get("comment","")))
 status.text="Збережені рішення цієї версії: "+("ще немає" if history.is_empty() else " | ".join(history.slice(max(0,history.size()-3))))
func audit():
 var errors=[];var before=FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT"
 for i in entries.size():
  index=i;show_model();var e:Dictionary=entries[i]
  if FileAccess.get_sha256(e["glb"])!=e["glbSha256"]:errors.append("GLB hash")
  if FileAccess.get_sha256("res://review.gd")!=e["reviewRuntimeSha256"]:errors.append("runtime hash")
  for key in PRESETS:
   set_view(key)
   if not ResourceLoader.exists("res://SourceCADRenders/"+e["sourceKey"]+"-"+key+".png"):errors.append("missing source CAD view")
  for k in 4:
   reference_choice.select(k);show_reference()
   if ref_image.texture==null:errors.append("missing reference")
  record("ACCEPT_APPEARANCE_ONLY")
 if before!=(FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT"):errors.append("automation changed journal")
 var f=FileAccess.open(artifact_dir+"/Evidence/godot-audit.json",FileAccess.WRITE);f.store_string(JSON.stringify({"status":"PASS" if errors.is_empty() else "FAIL","errors":errors,"models":entries.size(),"sourceCadViews":entries.size()*14,"bands":[24,44,72],"journalUnchanged":true},"  "));f.close();print("HQ AUDIT ",errors);get_tree().quit(0 if errors.is_empty() else 1)
func render_wait():
 await get_tree().process_frame;await get_tree().process_frame;RenderingServer.force_draw(false)
func capture():
 var paths=[];var dir=artifact_dir+"/GodotRenders";DirAccess.make_dir_recursive_absolute(dir)
 for i in entries.size():
  index=i;selector.select(i);show_model();unit.visible=false;footprint.visible=false;outline.set_shader_parameter("outline_enabled",false)
  for key in PRESETS:
   set_view(key);await render_wait();var path=dir+"/"+entries[i]["sourceKey"]+"-"+key+".png";viewport.get_texture().get_image().save_png(path);paths.append({"path":path,"view":key,"model":entries[i]["sourceKey"],"glbSha256":entries[i]["glbSha256"],"runtimeSha256":entries[i]["reviewRuntimeSha256"],"yaw":yaw,"pitch":pitch,"span":span,"cameraGodot":[camera.position.x,camera.position.y,camera.position.z]})
  outline.set_shader_parameter("outline_enabled",true)
  for key in ["24","44","72"]:
   set_view(key);await render_wait();var path=dir+"/"+entries[i]["sourceKey"]+"-M7-"+key+".png";viewport.get_texture().get_image().save_png(path);paths.append({"path":path,"view":"M7-"+key,"model":entries[i]["sourceKey"],"glbSha256":entries[i]["glbSha256"],"runtimeSha256":entries[i]["reviewRuntimeSha256"]})
  set_view("elevated");footprint.visible=true;unit.visible=true;reference_choice.select(0);show_reference();await render_wait();var path=dir+"/"+entries[i]["sourceKey"]+"-window.png";get_viewport().get_texture().get_image().save_png(path);paths.append({"path":path,"view":"window","model":entries[i]["sourceKey"],"runtimeSha256":entries[i]["reviewRuntimeSha256"]})
 var f=FileAccess.open(artifact_dir+"/Evidence/godot-captures.json",FileAccess.WRITE);f.store_string(JSON.stringify({"renderer":RenderingServer.get_current_rendering_method(),"frames":paths},"  "));f.close();print("HQ CAPTURE ",paths.size());get_tree().quit()
