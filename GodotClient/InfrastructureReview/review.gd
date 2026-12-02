extends Control
# Isolated presentation fixture. No SimCore access, gameplay spawn or decisions.
var entries:Array=[]
var index:int=0
var decisions:Dictionary={}
var model:Node3D
var camera:Camera3D
var world:Node3D
var viewport:SubViewport
var title:Label
var status:Label
var source_label:Label
var purpose:Label
var ref_image:TextureRect
var comment:TextEdit
var accept:Button
var details:Label
var yaw:float=225
var pitch:float=35
var span:float=25
var lod_name:String="Close"
var mode:String="idle"
var lights:bool=false
var clock:float=0
var focus:Vector3=Vector3.ZERO
var rests:Dictionary={}
var journal:String
var artifact_dir:String
var capture_running:bool=false
var message:String=""
var variant:String="ground"
var reference_official:bool=false
var configuration_button:Button
var light_button:Button
var transition_from:Dictionary={}
var transition_progress:float=1.0
var footprint_overlay:MeshInstance3D
const FACTIONS_UA={"RockRaiders":"Rock Raiders · шахтарі", "Astronauts":"Астронавти", "Aliens":"Інопланетяни ETX", "Martians":"Марсіани"}
const APPROACH_UA={"OFFICIAL_RECONSTRUCTION":"Відтворення офіційної LEGO-конструкції", "ADAPTED_LEGO_CONSTRUCTION":"Адаптована LEGO-конструкція", "FAN_DERIVED_CONSTRUCTION":"Конструкція на основі фанатської моделі", "ORIGINAL_LEGO_CONSTRUCTION":"Оригінальна LEGO-конструкція"}

func arg(name:String,default_value:String="")->String:
 var args=OS.get_cmdline_user_args()
 var i=args.find(name)
 return args[i+1] if i>=0 and i+1<args.size() else default_value

func label(text:String,parent:Node,width:int=400)->Label:
 var l=Label.new();l.text=text;l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;l.custom_minimum_size.x=width;parent.add_child(l);return l
func button(text:String,parent:Node,action:Callable)->Button:
 var b=Button.new();b.text=text;parent.add_child(b);b.pressed.connect(action);return b
func row(parent:Node)->HBoxContainer:
 var r=HBoxContainer.new();parent.add_child(r);return r

func _ready():
 entries=JSON.parse_string(FileAccess.get_file_as_string("res://manifest.json"))
 artifact_dir=arg("--artifacts",ProjectSettings.globalize_path("res://../../Artifacts/T086-Infrastructure-2026-10-12"))
 journal=artifact_dir+"/director-review.jsonl"
 load_journal()
 var margin=MarginContainer.new();margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);add_child(margin)
 for side in ["left","right","top","bottom"]:margin.add_theme_constant_override("margin_"+side,14)
 var body=row(margin);body.add_theme_constant_override("separation",18)
 var left_column=VBoxContainer.new();left_column.custom_minimum_size.x=420;body.add_child(left_column)
 label("LEGO SPACE RTS · T085/T086",left_column).add_theme_font_size_override("font_size",18)
 title=label("",left_column);title.add_theme_font_size_override("font_size",25)
 status=label("",left_column);status.add_theme_font_size_override("font_size",16)
 var scroll=ScrollContainer.new();scroll.custom_minimum_size.x=420;scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL;scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED;left_column.add_child(scroll)
 var left=VBoxContainer.new();left.custom_minimum_size.x=410;scroll.add_child(left)
 ref_image=TextureRect.new();ref_image.custom_minimum_size=Vector2(410,260);ref_image.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;ref_image.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;left.add_child(ref_image)
 var reference_row=row(left);button("Образ T082",reference_row,func():reference_official=false;update_reference());button("Офіційний донор",reference_row,func():reference_official=true;update_reference())
 source_label=label("",left);source_label.add_theme_font_size_override("font_size",12)
 button("Відкрити первинне джерело LEGO ↗",left,func():OS.shell_open(entries[index]["primarySource"]))
 purpose=label("",left);purpose.add_theme_font_size_override("font_size",14)
 button("Технічні відомості / габарити",left,func():details.visible=not details.visible;footprint_overlay.visible=details.visible)
 details=label("",left);details.visible=false;details.add_theme_font_size_override("font_size",11)
 var nav=row(left_column);button("← Попередня",nav,func():change(-1));button("Наступна →",nav,func():change(1))
 label("Ваш коментар до цієї версії моделі:",left_column)
 comment=TextEdit.new();comment.custom_minimum_size=Vector2(410,80);comment.placeholder_text="Що виглядає неправильно або потребує зміни?";left_column.add_child(comment)
 var save_row=row(left_column);accept=button("ACCEPT · Прийняти",save_row,func():record("ACCEPT"));button("PROBLEM · Проблема",save_row,func():record("PROBLEM"))
 button("Зберегти коментар",left_column,func():record("COMMENT"))
 label("Коментар зберігається при переході й кнопками.\nПрийняття — лише вручну, для точної версії.\nПопередні T085 записи збережені окремо.",left_column).add_theme_font_size_override("font_size",11)
 var right=VBoxContainer.new();right.size_flags_horizontal=Control.SIZE_EXPAND_FILL;body.add_child(right)
 var controls=row(right);button("↶ 45°",controls,func():yaw-=45;update_camera());button("45° ↷",controls,func():yaw+=45;update_camera());button("Згори",controls,func():pitch=80;update_camera());button("Об’ємний",controls,func():pitch=35;update_camera())
 for distance in [24,44,72]:button(str(distance)+" кліт.",controls,func():span=distance*2;lod_name="Close" if distance==24 else "Combat" if distance==44 else "Strategic";update_camera())
 button("Детально",controls,func():detail_camera())
 var state_row=row(right);button("Спокій",state_row,func():set_mode("idle"));button("Робоча механіка",state_row,func():set_mode("work"));button("Зупинити",state_row,func():set_mode("disabled"));light_button=button("Лампи",state_row,func():lights=not lights;apply_lights());configuration_button=button("Наземна / ППО",state_row,func():variant="air" if variant=="ground" else "ground";show_current())
 label("3D у Godot · перетягніть мишею для обертання, колесо — масштаб. Робочий режим — демонстрація механіки, без впливу на гру.",right,800).add_theme_font_size_override("font_size",13)
 var container=SubViewportContainer.new();container.size_flags_vertical=Control.SIZE_EXPAND_FILL;container.size_flags_horizontal=Control.SIZE_EXPAND_FILL;container.stretch=true;right.add_child(container)
 viewport=SubViewport.new();viewport.size=Vector2i(960,740);viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;viewport.own_world_3d=true;container.add_child(viewport)
 world=Node3D.new();viewport.add_child(world)
 camera=Camera3D.new();camera.fov=36;camera.near=.05;camera.far=600;camera.current=true;world.add_child(camera)
 var environment=WorldEnvironment.new();var env=Environment.new();env.background_mode=Environment.BG_COLOR;env.background_color=Color("303c47");env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.ambient_light_color=Color("dce4ea");env.ambient_light_energy=.6;environment.environment=env;world.add_child(environment)
 var sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-50,-25,0);sun.light_energy=1.1;sun.shadow_enabled=true;world.add_child(sun)
 var fill=DirectionalLight3D.new();fill.rotation_degrees=Vector3(-35,140,0);fill.light_energy=.5;world.add_child(fill)
 if DisplayServer.get_name()!="headless":
  # Approved production reviews use the M7 screen-space composite, rather
  # than the separate Style Lab's expanded per-brick backface material.
  var post=ShaderMaterial.new();post.shader=load("res://M7Post.gdshader");post.render_priority=-128
  for key in {"outline_enabled":true,"outline_color":Color.BLACK,"outline_width":3.1,"outline_opacity":1.0,"depth_threshold":.0026,"normal_threshold":1.78,"silhouette_strength":1.5,"crease_strength":.98,"distance_fade":0.0,"film_grain":0.0}:
   post.set_shader_parameter(key,{"outline_enabled":true,"outline_color":Color.BLACK,"outline_width":3.1,"outline_opacity":1.0,"depth_threshold":.0026,"normal_threshold":1.78,"silhouette_strength":1.5,"crease_strength":.98,"distance_fade":0.0,"film_grain":0.0}[key])
  var composite=MeshInstance3D.new();var quad=QuadMesh.new();quad.size=Vector2(2,2);quad.flip_faces=true;composite.mesh=quad;composite.material_override=post;composite.extra_cull_margin=16384;composite.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;world.add_child(composite)
 var ground=MeshInstance3D.new();var plane=BoxMesh.new();plane.size=Vector3(80,.08,80);ground.mesh=plane;ground.position.y=-.06;var gmat=StandardMaterial3D.new();gmat.albedo_color=Color("53616a").srgb_to_linear();gmat.roughness=.85;ground.material_override=gmat;world.add_child(ground)
 footprint_overlay=MeshInstance3D.new();world.add_child(footprint_overlay);footprint_overlay.visible=false
 var selected=arg("--object");if not selected.is_empty():
  for i in entries.size():
   if entries[i]["stableId"]==selected:index=i
 show_current()
 if OS.get_cmdline_user_args().has("--audit"):call_deferred("audit")
 elif OS.get_cmdline_user_args().has("--capture-batch"):call_deferred("capture_batch")
 elif OS.get_cmdline_user_args().has("--capture-one"):call_deferred("capture_one")

func nodes(n:Node)->Array:
 var result=[n]
 for child in n.get_children():result.append_array(nodes(child))
 return result
func change(delta:int):
 var e:Dictionary=entries[index];var previous:Dictionary=decisions.get(e["stableId"]+"@"+e["version"],{})
 if comment.text!=previous.get("comment","") and not record("COMMENT"):return
 index=posmod(index+delta,entries.size());variant="ground";show_current()
func show_current():
 if is_instance_valid(model):world.remove_child(model);model.queue_free()
 var e:Dictionary=entries[index]
 var active:Dictionary=e["alternate"] if variant=="air" and e.get("alternate") is Dictionary else e
 var packed=load(active["glb"]) as PackedScene
 if packed==null:push_error("Missing import "+e["stableId"]);get_tree().quit(1);return
 model=packed.instantiate() as Node3D;world.add_child(model)
 rests.clear()
 transition_from.clear();transition_progress=1.0
 for n in nodes(model):
  if n is Node3D and str(n.name).begins_with("Pivot_"):rests[n]=n.transform
 title.text=str(index+1)+"/31 · "+e["nameUa"]+"\n"+FACTIONS_UA[e["faction"]]
 update_reference()
 configuration_button.disabled=not (e.get("alternate") is Dictionary)
 light_button.disabled=not nodes(model).any(func(n):return n is MeshInstance3D and str(n.name).begins_with("Lamp_"))
 purpose.text=e["purpose"]+"\n\n"+APPROACH_UA[e["constructionApproach"]]+" · LEGO "+", ".join(e["sourceSets"])
 details.text=e["mechanismDescription"]+"\n"+e["constraints"]+"\n"+"\n".join(e["notes"])+"\nSHA-256: "+e["glbSha256"]
 details.text+="\nБлакитне: канонічна зайнята площа. Помаранчеве: канонічний вихід; це контрольні лінії, не частини моделі."
 update_footprint(e)
 var saved:Dictionary=decisions.get(e["stableId"]+"@"+e["version"],{})
 comment.text=saved.get("comment","")
 accept.disabled=not e["ready"]
 var accepted=0;var problems=0;var commented=0
 for entry in entries:
  var decision:Dictionary=decisions.get(entry["stableId"]+"@"+entry["version"],{})
  if decision.get("decision","")=="ACCEPT":accepted+=1
  if decision.get("decision","")=="PROBLEM":problems+=1
  if not decision.get("comment","").is_empty():commented+=1
 status.text=("Завершений кандидат · очікує вашого рішення" if e["ready"] else "Побудовано · внутрішня перевірка / неповний кандидат")+"\nПрийнято "+str(accepted)+"/31 · проблем "+str(problems)+" · коментарів "+str(commented)+"\n"+str(saved.get("decision",""))
 status.text+="\nКонфігурація: "+("ППО" if variant=="air" else "основна")
 if not e["ready"] and e.get("reviewStatus","")=="INCOMPLETE_LOD_NORMALS":status.text+="\nНеповний: дефект нормалі Combat LOD. ACCEPT заблоковано."
 clock=0;detail_camera();apply_lights()
func update_reference():
 var e:Dictionary=entries[index]
 var reference_path=e["officialReference"] if reference_official else e.get("airReference",e["reference"]) if variant=="air" else e["reference"]
 ref_image.texture=load(reference_path)
 if reference_official and e.get("officialReferenceRotateClockwise",false):
  var source=ref_image.texture.get_image();source.rotate_90(CLOCKWISE);ref_image.texture=ImageTexture.create_from_image(source)
 source_label.text=e["officialReferenceLabel"] if reference_official else "Затверджений порівняльний образ T082 · не готова геометрія" if e["visualReferences"][0]["status"].begins_with("DIRECTOR_ACCEPTED") else "Історичний референс T082 · контекст джерела, не готова геометрія"
func rectangle_lines(mesh:ImmediateMesh,x:float,y:float,w:float,d:float,color:Color):
 var points=[Vector3(x,.03,-y),Vector3(x+w,.03,-y),Vector3(x+w,.03,-y-d),Vector3(x,.03,-y-d)]
 for i in 4:
  mesh.surface_set_color(color);mesh.surface_add_vertex(points[i]);mesh.surface_set_color(color);mesh.surface_add_vertex(points[(i+1)%4])
func update_footprint(e:Dictionary):
 var mesh=ImmediateMesh.new();var material=StandardMaterial3D.new();material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;material.vertex_color_use_as_albedo=true
 mesh.surface_begin(Mesh.PRIMITIVE_LINES,material)
 var mask=e["footprintMask"];var w=mask[0].length();var h=mask.size()
 for y in h:
  for x in w:
   if mask[y][x]=="1":rectangle_lines(mesh,x*2-w,y*2-h,2,2,Color("63d7e0"))
 if e["productionExit"] is Dictionary:
  var exit=e["productionExit"];var start=floor(float(w-int(exit["width"]))/2)*2-w
  rectangle_lines(mesh,start,h,exit["width"]*2,exit["depth"]*2,Color("ff9b36"))
 mesh.surface_end();footprint_overlay.mesh=mesh
func set_mode(value:String):
 transition_from.clear()
 for n in rests:transition_from[n]=n.transform
 mode=value;clock=0;transition_progress=0
func detail_camera():
 var active:Dictionary=entries[index]["alternate"] if variant=="air" and entries[index].get("alternate") is Dictionary else entries[index]
 var b:Dictionary=active["boundsBlender"]["Close"]
 var lo=b["min"];var hi=b["max"]
 focus=Vector3((lo[0]+hi[0])/2,(lo[2]+hi[2])/2,-(lo[1]+hi[1])/2)
 span=max(hi[0]-lo[0],max(hi[1]-lo[1],hi[2]-lo[2]))*1.65
 span=max(span,6);lod_name="Close";update_camera()
func update_camera():
 if not is_instance_valid(camera):return
 var aspect=float(viewport.size.x)/max(1,viewport.size.y)
 var distance=span/(2*tan(deg_to_rad(18))*aspect)
 var y=deg_to_rad(yaw);var p=deg_to_rad(pitch)
 camera.position=focus+Vector3(sin(y)*cos(p),sin(p),cos(y)*cos(p))*distance;camera.look_at(focus)
 if is_instance_valid(model):
  for n in nodes(model):
   if n is Node3D and str(n.name).begins_with("LOD_"):n.visible=str(n.name)=="LOD_"+lod_name
func _gui_input(event):
 if event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_LEFT:
  yaw-=event.relative.x*.35;pitch=clamp(pitch+event.relative.y*.2,8,85);update_camera()
 if event is InputEventMouseButton and event.pressed:
  if event.button_index==MOUSE_BUTTON_WHEEL_UP:span=max(4,span*.9);update_camera()
  if event.button_index==MOUSE_BUTTON_WHEEL_DOWN:span=min(144,span*1.1);update_camera()
func _input(event):
 if event is InputEventMouse and event.position.x>440:_gui_input(event)
 if event is InputEventKey and event.pressed and not comment.has_focus():
  if event.keycode==KEY_RIGHT:change(1)
  if event.keycode==KEY_LEFT:change(-1)
  if event.keycode==KEY_Q:yaw-=45;update_camera()
  if event.keycode==KEY_E:yaw+=45;update_camera()
func _process(delta):
 clock+=delta
 transition_progress=min(1.0,transition_progress+delta/.7)
 if not is_instance_valid(model):return
 var e:Dictionary=entries[index]
 for node in rests:
  if not is_instance_valid(node):continue
  node.transform=rests[node]
  var name=str(node.name);var suffix="_"+name.get_slice("_",name.get_slice_count("_")-1);var key=name.trim_suffix(suffix)
  if not e["mechanisms"].has(key):continue
  var j:Dictionary=e["mechanisms"][key]
  var idle=key.contains("Sensor") or key.contains("CommandArray") or key.contains("TrackerYaw") or key.contains("CutterYaw")
  if mode=="disabled" or (mode=="idle" and not idle):
   if transition_from.has(node):node.transform=transition_from[node].interpolate_with(rests[node],smoothstep(0,1,transition_progress))
   continue
  var phase=clock/float(j["period"])+(float(key.hash()%100)/100)
  # Slow scan at idle; staged ease-in / action / dwell / return at work.
  var cycle=fposmod(phase,1.0);var value=0.0
  if cycle<.2:value=smoothstep(0,.2,cycle)
  elif cycle<.5:value=1
  elif cycle<.85:value=1-smoothstep(.5,.85,cycle)
  value=(value-.35)*(float(j["amplitude"])*(.16 if mode=="idle" else 1))
  var axis=Vector3.RIGHT if j["axis"]=="X" else Vector3.FORWARD if j["axis"]=="Y" else Vector3.UP
  if j["mode"]=="spin":node.rotate_object_local(axis,deg_to_rad(clock/float(j["period"])*float(j["amplitude"])))
  elif j["mode"]=="translate":node.position+=axis*value*.32
  else:node.rotate_object_local(axis,deg_to_rad(value))
  if transition_from.has(node):node.transform=transition_from[node].interpolate_with(node.transform,smoothstep(0,1,transition_progress))
func apply_lights():
 if not is_instance_valid(model):return
 for n in nodes(model):
  if n is MeshInstance3D:
   for i in n.mesh.get_surface_count():
    var source=n.mesh.surface_get_material(i)
    if source is StandardMaterial3D and str(source.resource_name).begins_with("Lamp_"):
     var m=source.duplicate() as StandardMaterial3D;m.emission_enabled=lights;m.emission=m.albedo_color;m.emission_energy_multiplier=1.5 if lights else 0;n.set_surface_override_material(i,m)
func load_journal():
 if not FileAccess.file_exists(journal):return
 var f=FileAccess.open(journal,FileAccess.READ)
 while not f.eof_reached():
  var line=f.get_line();if line.is_empty():continue
  var r=JSON.parse_string(line)
  if r is Dictionary:
   var key=r.get("stableId","")+"@"+r.get("assetVersion","")
   if r.get("decision")=="COMMENT" and decisions.has(key):r["decision"]=decisions[key].get("decision","")
   decisions[key]=r
func append_receipt(path:String,r:Dictionary)->bool:
 if FileAccess.file_exists(path):
  for line in FileAccess.get_file_as_string(path).split("\n"):
   if not line.is_empty() and not (JSON.parse_string(line) is Dictionary):return false
 var file=FileAccess.open(path,FileAccess.READ_WRITE if FileAccess.file_exists(path) else FileAccess.WRITE)
 if file==null:return false
 file.seek_end();file.store_line(JSON.stringify(r));file.flush();file.close();return true
func record(choice:String)->bool:
 var e:Dictionary=entries[index]
 if choice=="ACCEPT" and not e["ready"]:return false
 if FileAccess.get_sha256("res://review.gd")!=e["reviewRuntimeSha256"]:status.text="Механічний перегляд змінився — потрібна актуальна версія пакета.";return false
 for file in e["renderFilesSha256"]:
  if FileAccess.get_sha256("res://"+file)!=e["renderFilesSha256"][file]:status.text="Оформлення перегляду змінилося — потрібна актуальна версія.";return false
 # Check exact canonical review bytes at click time, including stale imports.
 if FileAccess.get_sha256(e["glb"])!=e["glbSha256"]:status.text="Файл змінився — запустіть актуальний перегляд.";return false
 if e.get("alternate") is Dictionary and FileAccess.get_sha256(e["alternate"]["glb"])!=e["alternate"]["glbSha256"]:status.text="Конфігурація ППО змінилася — потрібен актуальний перегляд.";return false
 var r={"variant":variant,"stableId":e["stableId"],"assetVersion":e["version"],"designVersion":e["designVersion"],"decision":choice,"comment":comment.text,"utc":Time.get_datetime_string_from_system(true),"mode":mode,"lod":lod_name,"spanWorld":span,"renderer":RenderingServer.get_current_rendering_method(),"origin":"HUMAN_GODOT_3D_REVIEW"}
 if not append_receipt(journal,r):status.text="Не вдалося зберегти запис або історія пошкоджена. Рішення не прийнято.";return false
 load_journal();show_current()
 return true
func audit():
 var results=[];var failed=false
 var journal_hash=FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT"
 for i in entries.size():
  index=i;show_current();var e:Dictionary=entries[i];var errors=[]
  if FileAccess.get_sha256(e["glb"])!=e["glbSha256"]:errors.append("sha256")
  var names={}
  for n in nodes(model):names[str(n.name)]=true
  for lod in ["Close","Combat","Strategic"]:
   if not names.has("LOD_"+lod):errors.append("missing LOD "+lod)
   for joint in e["mechanisms"]:
    if not names.has(joint+"_"+lod):errors.append("missing joint "+joint+"_"+lod)
  for socket in e["sockets"]:
   if not names.has(socket):errors.append("missing socket "+socket)
  mode="work";_process(1);mode="disabled";_process(0)
  for node in rests:
   if not node.transform.is_equal_approx(rests[node]):errors.append("disabled rest")
  if e.get("alternate") is Dictionary:
   variant="air";show_current()
   if FileAccess.get_sha256(e["alternate"]["glb"])!=e["alternate"]["glbSha256"]:errors.append("alternate hash")
   variant="ground"
  for n in nodes(model):
   if e.get("socketParents",{}).has(str(n.name)) and str(n.get_parent().name)!=e["socketParents"][str(n.name)]+"_Close":errors.append("moving socket parent")
  if FileAccess.get_sha256("res://review.gd")!=e["reviewRuntimeSha256"]:errors.append("review runtime hash")
  for file in e["renderFilesSha256"]:
   if FileAccess.get_sha256("res://"+file)!=e["renderFilesSha256"][file]:errors.append("render configuration hash")
  results.append({"id":e["stableId"],"version":e["version"],"glbSha256":e["glbSha256"],"errors":errors,"meshNodes":nodes(model).filter(func(n):return n is MeshInstance3D).size()})
  if not errors.is_empty():failed=true
 var testfile=artifact_dir+"/temporary-receipt-test.jsonl"
 var sample={"stableId":"temporary-fixture","assetVersion":"test-only","decision":"COMMENT","comment":"Український запис","origin":"AUTOMATED_TEMPORARY_FIXTURE"}
 var durable=append_receipt(testfile,sample)
 var reread=JSON.parse_string(FileAccess.get_file_as_string(testfile).strip_edges().split("\n")[-1])
 durable=durable and reread==sample
 var journal_unchanged=journal_hash==(FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT")
 failed=failed or not journal_unchanged
 var result={"status":"FAIL" if failed or not durable else "PASS","entries":results,"count":results.size(),"temporaryJournalRoundTrip":durable,"humanJournalWritten":false,"humanJournalUnchanged":journal_unchanged}
 var f=FileAccess.open(artifact_dir+"/godot-audit.json",FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close()
 print("T086 GODOT AUDIT ",result["status"]," ",results.size(),"/31")
 get_tree().quit(1 if failed or not durable else 0)
func render_wait():
 await get_tree().process_frame;await get_tree().process_frame
 # macOS can suspend automatic redraw while this capture window is occluded.
 # Force the same real renderer to finish; this is not a headless image surrogate.
 RenderingServer.force_draw(false)
func save_image(path:String):
 viewport.get_texture().get_image().save_png(path)
func capture_one():
 await render_wait();save_image(artifact_dir+"/capture-one.png");get_viewport().get_texture().get_image().save_png(artifact_dir+"/review-window.png");get_tree().quit()
func capture_batch():
 capture_running=true;var captures=[]
 var dir=artifact_dir+"/Renders";DirAccess.make_dir_recursive_absolute(dir)
 for i in entries.size():
  index=i;variant="ground";show_current();mode="idle";lights=false;apply_lights()
  for angle in [45,135,225,315]:
   yaw=angle;pitch=35;detail_camera();await render_wait()
   var path=dir+"/"+entries[i]["stableId"]+"-"+str(angle)+".png";save_image(path);captures.append(path)
  for distance in [24,44,72]:
   span=distance*2;lod_name="Close" if distance==24 else "Combat" if distance==44 else "Strategic";update_camera();await render_wait()
   var path=dir+"/"+entries[i]["stableId"]+"-distance"+str(distance)+".png";save_image(path);captures.append(path)
  if entries[i].get("alternate") is Dictionary:
   variant="air";show_current();yaw=225;detail_camera();await render_wait();var alternate_path=dir+"/"+entries[i]["stableId"]+"-air.png";save_image(alternate_path);captures.append(alternate_path);variant="ground";show_current()
  mode="work";clock=2;lights=true;apply_lights();detail_camera();await render_wait()
  var path=dir+"/"+entries[i]["stableId"]+"-work.png";save_image(path);captures.append(path)
 index=0;show_current();await render_wait();get_viewport().get_texture().get_image().save_png(artifact_dir+"/review-window.png")
 var file=FileAccess.open(artifact_dir+"/renderer-captures.json",FileAccess.WRITE);file.store_string(JSON.stringify({"status":"CAPTURED_NOT_VISUALLY_ACCEPTED","renderer":RenderingServer.get_current_rendering_method(),"count":captures.size(),"files":captures,"versions":entries.map(func(e):return {"stableId":e["stableId"],"version":e["version"],"glbSha256":e["glbSha256"]})},"  "));file.close()
 print("T086 RENDERER CAPTURES ",captures.size());get_tree().quit()
