extends Control
# Isolated static geometry review; no SimCore, production binder or automatic decision.
var entries:Array=[]
var index:int=0
var model:Node3D
var camera:Camera3D
var viewport:SubViewport
var world:Node3D
var heading:Label
var status:Label
var description:Label
var reference:TextureRect
var comment:TextEdit
var outline:ShaderMaterial
var footprint:MeshInstance3D
var unit:Node3D
var compare:bool=false
var reference_kind:String="manual"
var yaw:float=225
var pitch:float=35
var span:float=24
var lod_name:String="Close"
var focus:Vector3=Vector3.ZERO
var artifact_dir:String
var journal:String
var capture_running:bool=false
var stage:String="review"
var selector:OptionButton
var aspect:OptionButton
var accept_button:Button
var problem_button:Button
var compare_kind:String="candidate"

func text(value:String,parent:Node,width:int=360)->Label:
 var n=Label.new();n.text=value;n.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;n.custom_minimum_size.x=width;parent.add_child(n);return n
func row(parent:Node)->HBoxContainer:
 var n=HBoxContainer.new();parent.add_child(n);return n
func button(value:String,parent:Node,action:Callable)->Button:
 var n=Button.new();n.text=value;parent.add_child(n);n.pressed.connect(action);return n
func nodes(n:Node)->Array:
 var list=[n]
 for child in n.get_children():list.append_array(nodes(child))
 return list
func _ready():
 entries=JSON.parse_string(FileAccess.get_file_as_string("res://manifest.json"))
 stage=entries[0].get("reviewStage","review")
 artifact_dir=ProjectSettings.globalize_path("res://..");journal=artifact_dir+"/director-source-batch-review.jsonl"
 var margin=MarginContainer.new();margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);add_child(margin)
 for side in ["left","right","top","bottom"]:margin.add_theme_constant_override("margin_"+side,12)
 var body=row(margin);body.add_theme_constant_override("separation",14)
 var left=VBoxContainer.new();left.custom_minimum_size.x=370;body.add_child(left)
 text("T086 · ДЖЕРЕЛЬНІ LEGO-СПОРУДИ",left).add_theme_font_size_override("font_size",18)
 heading=text("",left);heading.add_theme_font_size_override("font_size",23)
 status=text("",left);status.add_theme_font_size_override("font_size",13)
 reference=TextureRect.new();reference.custom_minimum_size=Vector2(365,240);reference.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;reference.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;left.add_child(reference)
 var refs=row(left)
 button("Ціль / T082",refs,func():reference_kind="canonical";show_reference())
 button("Оригінал",refs,func():reference_kind="manual";show_reference())
 button("Джерело IO",refs,func():reference_kind="source";show_reference())
 var scroll=ScrollContainer.new();scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL;scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED;left.add_child(scroll)
 description=text("",scroll,355);description.add_theme_font_size_override("font_size",13)
 text("Ваш висновок для цієї точної версії:",left)
 aspect=OptionButton.new();aspect.add_item("Зовнішній вигляд");aspect.add_item("Анімація / механізми — лише коментар");left.add_child(aspect);aspect.item_selected.connect(func(_v):update_decisions())
 comment=TextEdit.new();comment.custom_minimum_size=Vector2(365,90);comment.placeholder_text="Силует, LEGO-конструкція, призначення, схожість…";left.add_child(comment)
 var verdict=row(left)
 accept_button=button("Прийняти вигляд",verdict,func():record("ACCEPT_APPEARANCE_ONLY"))
 problem_button=button("Потрібна правка",verdict,func():record("PROBLEM"))
 button("Зберегти коментар",left,func():record("COMMENT"))
 text("Рішення стосується лише вигляду. Права, робоча анімація та інтеграція в гру залишаються окремими перевірками. Нічого не приймається автоматично.",left).add_theme_font_size_override("font_size",11)
 var right=VBoxContainer.new();right.size_flags_horizontal=Control.SIZE_EXPAND_FILL;body.add_child(right)
 var select=row(right)
 selector=OptionButton.new();selector.custom_minimum_size.x=380;select.add_child(selector)
 for e in entries:selector.add_item(e["nameUa"]+(" · еталон" if e.get("readOnly",false) else ""))
 selector.item_selected.connect(choose)
 button("Імпорт",select,func():set_compare("candidate"))
 button("Донор 3D",select,func():set_compare("donor"))
 button("Старий прототип",select,func():set_compare("old"))
 button("Інший донор",select,func():set_compare("alternative"))
 var controls=row(right)
 button("↶45°",controls,func():yaw-=45;update_camera())
 button("45°↷",controls,func():yaw+=45;update_camera())
 for band in [24,44,72]:button(str(band)+" кліт.",controls,func():set_band(band))
 button("Детально",controls,detail_camera)
 button("Згори",controls,func():pitch=80;update_camera())
 var options=row(right)
 button("Канонічна площа",options,func():footprint.visible=not footprint.visible)
 button("Габарити юніта",options,func():unit.visible=not unit.visible)
 var unit_choice=OptionButton.new();unit_choice.add_item("Hover Scout ·4910");unit_choice.add_item("Rapid Rider ·4920");unit_choice.add_item("Granite Grinder ·4940");options.add_child(unit_choice);unit_choice.item_selected.connect(load_unit)
 button("Контур M7 / без контуру",options,func():if outline:outline.set_shader_parameter("outline_enabled",not outline.get_shader_parameter("outline_enabled")))
 text("Миша — обертання; колесо — масштаб. Нативний розмір LEGO · статична конструкція · без вигаданих робочих циклів.",right,800).add_theme_font_size_override("font_size",12)
 var container=SubViewportContainer.new();container.stretch=true;container.size_flags_horizontal=Control.SIZE_EXPAND_FILL;container.size_flags_vertical=Control.SIZE_EXPAND_FILL;right.add_child(container)
 viewport=SubViewport.new();viewport.size=Vector2i(1000,800);viewport.own_world_3d=true;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;container.add_child(viewport)
 world=Node3D.new();viewport.add_child(world)
 camera=Camera3D.new();camera.fov=36;camera.near=.05;camera.far=600;camera.current=true;world.add_child(camera)
 var env=Environment.new();env.background_mode=Environment.BG_COLOR;env.background_color=Color("303c47");env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.ambient_light_color=Color("dce4ea");env.ambient_light_energy=.6
 var environment=WorldEnvironment.new();environment.environment=env;world.add_child(environment)
 var sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-50,-25,0);sun.light_energy=1.1;sun.shadow_enabled=true;world.add_child(sun)
 var fill=DirectionalLight3D.new();fill.rotation_degrees=Vector3(-35,140,0);fill.light_energy=.5;world.add_child(fill)
 if DisplayServer.get_name()!="headless":
  outline=ShaderMaterial.new();outline.shader=load("res://M7Post.gdshader");outline.render_priority=-128
  var parameters={"outline_enabled":true,"outline_color":Color.BLACK,"outline_width":3.1,"outline_opacity":1.0,"depth_threshold":.0026,"normal_threshold":1.78,"silhouette_strength":1.5,"crease_strength":.98,"distance_fade":0.0,"film_grain":0.0}
  for key in parameters:outline.set_shader_parameter(key,parameters[key])
  var post=MeshInstance3D.new();var quad=QuadMesh.new();quad.size=Vector2(2,2);quad.flip_faces=true;post.mesh=quad;post.material_override=outline;post.extra_cull_margin=16384;post.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;world.add_child(post)
 var ground=MeshInstance3D.new();var plane=BoxMesh.new();plane.size=Vector3(800,.08,800);ground.mesh=plane;ground.position.y=-.06
 var material=StandardMaterial3D.new();material.albedo_color=Color("53616a").srgb_to_linear();material.roughness=.85;ground.material_override=material;world.add_child(ground)
 footprint=MeshInstance3D.new();world.add_child(footprint);footprint.visible=false
 load_unit(0);unit.visible=false
 show_current()
 if OS.get_cmdline_user_args().has("--audit"):call_deferred("audit")
 if OS.get_cmdline_user_args().has("--capture"):call_deferred("capture")

func load_unit(value:int):
 var visible_before=false
 if is_instance_valid(unit):
  visible_before=unit.visible;world.remove_child(unit);unit.queue_free()
 var file=["accepted-hover-scout.glb","accepted-rapid-rider.glb","accepted-granite-grinder.glb"][value]
 unit=(load("res://Models/"+file) as PackedScene).instantiate();world.add_child(unit);unit.visible=visible_before
 unit.position=Vector3(entries[index]["footprintWidth"]+2.8,0,0)
 for n in nodes(unit):
  if n is Node3D and str(n.name).begins_with("LOD_"):n.visible=str(n.name)=="LOD_Close"

func set_compare(value:String):
 if not comment.text.strip_edges().is_empty():record("COMMENT")
 compare_kind=value;show_current(false)

func choose(value:int):
 if not comment.text.strip_edges().is_empty():record("COMMENT")
 index=value;compare=false;compare_kind="candidate";show_current()
func show_reference():
 reference.texture=load(entries[index][reference_kind+"Reference"])
func show_current(reset_camera:bool=true):
 if is_instance_valid(model):world.remove_child(model);model.queue_free()
 var e:Dictionary=entries[index]
 compare=compare_kind!="candidate"
 var path=e["oldGlb"] if compare_kind=="old" else e.get("alternativeGlb",e["glb"]) if compare_kind=="alternative" else e.get("donorGlb",e["glb"]) if compare_kind=="donor" else e["glb"]
 model=(load(path) as PackedScene).instantiate();world.add_child(model)
 heading.text=e["nameUa"]
 status.text=("СТАРИЙ НЕПРИЙНЯТИЙ ПРОТОТИП" if compare_kind=="old" else "АЛЬТЕРНАТИВА · "+e.get("alternativeStatusUa","лише порівняння") if compare_kind=="alternative" else "ДОНОР 3D · ДО АДАПТАЦІЇ" if compare_kind=="donor" else e["statusUa"])+"\nЛише ізольований огляд · PERMISSION_REQUIRED"
 description.text=e["targetUa"]+"\n\n"+e["comparisonUa"]+"\n\n"+e["sourceCountsUa"]+"\n\n"+e["adaptationUa"]+"\n\nМеханізми: "+e["mechanismsUa"]+"\n\nМодель статична. Канонічна площа: "+str(e["footprintWidth"])+"×"+str(e["footprintDepth"])+" клітин.\n\nАвтор: "+e["sourceAuthor"]+". Поширення в грі: PERMISSION_REQUIRED.\n\nT082-зображення — історичний орієнтир; актуальні функціональні вимоги наведені вище."
 comment.text="";show_reference();draw_footprint(e)
 update_decisions()
 unit.position=Vector3(e["footprintWidth"]+2.8,0,0)
 if reset_camera:yaw=e.get("preferredViewYaw",225);pitch=35;detail_camera()
 else:update_camera()
func draw_footprint(e:Dictionary):
 var w=float(e["footprintWidth"]);var d=float(e["footprintDepth"])
 var mesh=ImmediateMesh.new();var material=StandardMaterial3D.new();material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;material.albedo_color=Color("63d7e0")
 mesh.surface_begin(Mesh.PRIMITIVE_LINES,material)
 var corners=[Vector3(-w,.03,-d),Vector3(w,.03,-d),Vector3(w,.03,d),Vector3(-w,.03,d)]
 for i in 4:mesh.surface_add_vertex(corners[i]);mesh.surface_add_vertex(corners[(i+1)%4])
 mesh.surface_end();footprint.mesh=mesh
func detail_camera():
 var e:Dictionary=entries[index]
 var bounds:Dictionary=e.get("alternativeBounds",e["boundsBlender"])["Close"] if compare_kind=="alternative" else e.get("donorBounds",e["boundsBlender"])["Close"] if compare_kind=="donor" else e["boundsBlender"]["Close"]
 var lo=bounds["min"];var hi=bounds["max"]
 focus=Vector3((lo[0]+hi[0])/2,(lo[2]+hi[2])/2,-(lo[1]+hi[1])/2)
 span=max(6,max(hi[0]-lo[0],max(hi[1]-lo[1],hi[2]-lo[2]))*2.2);lod_name="Close";update_camera()
func set_band(band:int):
 span=band*2;lod_name="Close" if band==24 else "Combat" if band==44 else "Strategic";update_camera()
func update_camera():
 if not camera:return
 var aspect=float(viewport.size.x)/max(1,viewport.size.y)
 var distance=span/(2*tan(deg_to_rad(18))*aspect)
 var angle=deg_to_rad(yaw);var elevation=deg_to_rad(pitch)
 camera.position=focus+Vector3(sin(angle)*cos(elevation),sin(elevation),cos(angle)*cos(elevation))*distance;camera.look_at(focus)
 if is_instance_valid(model):
  for n in nodes(model):
   if n is Node3D and str(n.name).begins_with("LOD_"):n.visible=str(n.name)=="LOD_"+lod_name
func _input(event):
 if event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_LEFT and event.position.x>395:
  yaw-=event.relative.x*.35;pitch=clamp(pitch+event.relative.y*.2,8,85);update_camera()
 if event is InputEventMouseButton and event.pressed and event.position.x>395:
  if event.button_index==MOUSE_BUTTON_WHEEL_UP:span=max(4,span*.9);update_camera()
  if event.button_index==MOUSE_BUTTON_WHEEL_DOWN:span=min(216,span*1.1);update_camera()
func update_decisions():
 if not accept_button:return
 accept_button.disabled=compare or entries[index].get("readOnly",false) or aspect.selected==1 or stage=="inspection"
 problem_button.disabled=compare or entries[index].get("readOnly",false) or aspect.selected==1 or stage=="inspection"
func decision_allowed(e:Dictionary,view:String,aspect_index:int,choice:String)->bool:
 if choice=="COMMENT":return true
 return view=="candidate" and not e.get("readOnly",false) and aspect_index==0
func record(choice:String):
 if capture_running or stage=="inspection":return
 var e:Dictionary=entries[index]
 if not decision_allowed(e,compare_kind,aspect.selected,choice):return
 if choice=="COMMENT" and comment.text.strip_edges().is_empty():return
 if FileAccess.get_sha256(e["glb"])!=e["glbSha256"] or FileAccess.get_sha256("res://review.gd")!=e["reviewRuntimeSha256"]:
  status.text="Версія змінилася. Рішення не збережено.";return
 var file=FileAccess.open(journal,FileAccess.READ_WRITE if FileAccess.file_exists(journal) else FileAccess.WRITE)
 if file==null:status.text="Не вдалося зберегти коментар.";return
 file.seek_end();file.store_line(JSON.stringify({"origin":"HUMAN_GODOT_RRU_SOURCE_BATCH_REVIEW","stableId":e["stableId"],"assetVersion":e["version"],"reviewRuntimeSha256":e["reviewRuntimeSha256"],"glbSha256":e["glbSha256"],"displayedComparison":compare_kind,"sourceKey":e.get("sourceKey","reviewed-example"),"decision":choice,"comment":comment.text,"aspect":"ANIMATION_MECHANISM_COMMENT_ONLY" if aspect.selected==1 else "APPEARANCE","referenceExample":e.get("readOnly",false),"shippingRightsAccepted":false,"physicalManufacturabilityCertified":false,"animationAccepted":false,"normalGameIntegrationAccepted":false,"fullT086Accepted":false,"utc":Time.get_datetime_string_from_system(true)}));file.flush();file.close()
 comment.text=""
 status.text="Збережено для цієї версії: "+choice+"\nПрава та інтеграцію в гру це не змінює."
func audit():
 capture_running=true;var errors=[]
 var old=FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT"
 for i in entries.size():
  index=i;compare=false;compare_kind="candidate";show_current()
  var e:Dictionary=entries[i]
  if FileAccess.get_sha256(e["glb"])!=e["glbSha256"]:errors.append("geometry hash "+e["stableId"])
  if FileAccess.get_sha256("res://review.gd")!=e["reviewRuntimeSha256"]:errors.append("runtime hash")
  var names=nodes(model).map(func(n):return str(n.name))
  for lod in ["Close","Combat","Strategic"]:
   if not names.has("LOD_"+lod):errors.append("missing LOD")
  for band in [24,44,72]:set_band(band)
  compare_kind="old";show_current(false)
  compare_kind="donor";show_current(false)
  compare_kind="alternative";show_current(false)
  compare_kind="candidate";show_current(false)
  aspect.select(1);update_decisions()
  if not accept_button.disabled:errors.append("animation acceptance enabled without animation")
  aspect.select(0);update_decisions()
  for view in ["candidate","donor","old","alternative"]:
   if not decision_allowed(e,view,0,"COMMENT"):errors.append("comparison comment lost")
   if decision_allowed(e,view,1,"ACCEPT_APPEARANCE_ONLY"):errors.append("animation could accept appearance")
   if view!="candidate" and decision_allowed(e,view,0,"ACCEPT_APPEARANCE_ONLY"):errors.append("comparison could accept candidate")
  record("ACCEPT_APPEARANCE_ONLY") # capture_running must forbid synthetic verdicts
 var unchanged=old==(FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT")
 if not unchanged:errors.append("human journal changed")
 var unit_dimensions=[]
 for i in 3:
  load_unit(i);unit.position=Vector3.ZERO;unit.visible=true
  var bounds:AABB;var first=true
  for n in nodes(unit):
   if n is MeshInstance3D and n.is_visible_in_tree():
    var b:AABB=n.global_transform*n.get_aabb()
    bounds=b if first else bounds.merge(b);first=false
  if first:errors.append("missing accepted unit geometry")
  unit_dimensions.append({"unit":["4910","4920","4940"][i],"sizeWorld":[bounds.size.x,bounds.size.y,bounds.size.z]})
 var result={"status":"PASS" if errors.is_empty() else "FAIL","errors":errors,"models":entries.size(),"humanJournalUnchanged":unchanged,"referenceUnitDimensions":unit_dimensions,"shippingOrGameIntegrationGranted":false}
 var file=FileAccess.open(artifact_dir+"/Evidence/"+stage+"-godot-audit.json",FileAccess.WRITE);file.store_string(JSON.stringify(result,"  "));file.close()
 print("T086 RRU AUDIT ",result["status"]);get_tree().quit(0 if errors.is_empty() else 1)
func render_wait():
 await get_tree().process_frame;await get_tree().process_frame;RenderingServer.force_draw(false)
func capture():
 capture_running=true;var paths=[];var dir=artifact_dir+("/InspectionRenders" if stage=="inspection" else "/RendersFinal");DirAccess.make_dir_recursive_absolute(dir)
 for i in entries.size():
  index=i;selector.select(i);compare=false;compare_kind="candidate";show_current();unit.visible=false;footprint.visible=false
  if outline:outline.set_shader_parameter("outline_enabled",true)
  for base_angle in [45,135,225,315]:
   var angle=base_angle+entries[index].get("previewYawOffset",0)
   yaw=angle;pitch=35;detail_camera();await render_wait()
   var path=dir+"/"+str(i)+"-detail-"+str(angle)+".png";viewport.get_texture().get_image().save_png(path);paths.append(path)
  for band in [24,44,72]:
   yaw=entries[index].get("preferredViewYaw",225);set_band(band);await render_wait()
   var path=dir+"/"+str(i)+"-distance"+str(band)+".png";viewport.get_texture().get_image().save_png(path);paths.append(path)
  yaw=entries[index].get("preferredViewYaw",225);detail_camera();if outline:outline.set_shader_parameter("outline_enabled",false)
  await render_wait();var path=dir+"/"+str(i)+"-native.png";viewport.get_texture().get_image().save_png(path);paths.append(path)
  if outline:outline.set_shader_parameter("outline_enabled",true)
  compare_kind="old";show_current(false);await render_wait();path=dir+"/"+str(i)+"-old-same-camera.png";viewport.get_texture().get_image().save_png(path);paths.append(path)
  compare_kind="donor";show_current(false);await render_wait();path=dir+"/"+str(i)+"-donor-same-camera.png";viewport.get_texture().get_image().save_png(path);paths.append(path)
  compare_kind="alternative";show_current(false);await render_wait();path=dir+"/"+str(i)+"-alternative-same-camera.png";viewport.get_texture().get_image().save_png(path);paths.append(path)
  compare=false;compare_kind="candidate";show_current();unit.visible=true;footprint.visible=true;await render_wait()
  path=dir+"/"+str(i)+"-review-window.png";get_viewport().get_texture().get_image().save_png(path);paths.append(path)
 var file=FileAccess.open(artifact_dir+"/Evidence/"+stage+"-renderer-captures.json",FileAccess.WRITE);file.store_string(JSON.stringify({"status":"CAPTURED_NOT_ACCEPTED","renderer":RenderingServer.get_current_rendering_method(),"reviewRuntimeSha256":FileAccess.get_sha256("res://review.gd"),"files":paths,"models":entries.map(func(e):return {"stableId":e["stableId"],"sourceKey":e.get("sourceKey","reviewed-example"),"glbSha256":e["glbSha256"]})},"  "));file.close()
 print("T086 RRU CAPTURES ",paths.size());get_tree().quit()
