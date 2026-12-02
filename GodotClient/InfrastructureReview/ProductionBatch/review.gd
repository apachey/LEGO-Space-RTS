extends "res://baseline_review.gd"
# Frozen successful camera/material renderer; this shell never spawns gameplay.
var aspect:String="GEOMETRY"
var aspect_selector:OptionButton
var target_image:TextureRect
var source_button:Button
var na_button:Button
var object_selector:OptionButton
var fit_unit:Node3D
var fit_mode:int=0
var fit_button:Button
var fit_selector:OptionButton
var fit_variant:int=0
var last_shown_id:String=""
const CLASS_UA={"DIRECTOR_ACCEPTED":"DIRECTOR ACCEPTED · точна схвалена версія", "COMPLETE_BUILDING":"COMPLETE BUILDING · очікує огляду", "PARTIAL_ASSEMBLY":"PARTIAL ASSEMBLY · діагностична збірка", "SOURCE_BLOCKED":"SOURCE BLOCKED · точна прогалина джерела", "NOT_RECONSTRUCTED":"НЕ ПОБУДОВАНО · є лише опис/джерела"}
const STATUS_UA={"DIRECTOR_CHAT_APPROVED_PILOT":"Схвалений пілот · точна версія з чату", "SOURCE_DATUM_BLOCKED":"Незавершено · посадка заводських деталей не підтверджена", "INCOMPLETE_SUBASSEMBLY":"Незавершено · лише документована підзбірка", "SOURCE_BLOCKED":"SOURCE BLOCKED · бракує відповідної конструкції", "INCOMPLETE_RECONSTRUCTION":"Реконструкцію ще не виконано", "INTERNAL_RENDER_QA":"Новий цілий кандидат · внутрішня перевірка", "NEW_COMPLETE_PENDING_REVIEW":"Завершений новий кандидат · очікує вашого огляду"}

func arg(name:String,default_value:String="")->String:
 if name=="--artifacts":default_value=ProjectSettings.globalize_path("res://../../../Artifacts/T086-Source-First-Wave-2026-10-14")
 return super.arg(name,default_value)

func key(e:Dictionary,which:String)->String:
 return e["stableId"]+"@"+e["version"]+"@"+which

func geometry_gate(e:Dictionary)->bool:
 var gate:Dictionary=e.get("functionalQuality",{})
 if not e.get("hasGeometry",false) or not e.get("ready",false):return false
 if gate.get("assetVersion")!=e["version"] or gate.get("glbSha256")!=e["glbSha256"]:return false
 if gate.get("classification")=="DIRECTOR_ACCEPTED":
  return e["stableId"]=="building.ast.mb01_eagle_command_base" and e["version"]=="cf0a1ada511fe81c104461f8b7caf57f3c053f509cfadbd9edfcf76306f2ff64" and e["glbSha256"]=="4475b9d2d2a9843277e6ba8ff696d22bb7ab360838cf2846950ce7af26b17f15"
 if gate.get("classification")!="COMPLETE_BUILDING":return false
 for field in ["assemblyValidity","architecturalCompleteness","functionalCredibility","referenceFidelity"]:
  if gate.get(field)!="PASS":return false
 return true

func _ready():
 get_tree().auto_accept_quit=false
 index=0
 super._ready()
 for i in entries.size():
  if entries[i]["stableId"]=="building.mar.settlement_station":index=i
 # Keep the shared human journal when capture/validation artifacts use a new folder.
 journal=ProjectSettings.globalize_path("res://../../../Artifacts/T086-Source-First-Wave-2026-10-14/director-review.jsonl")
 load_journal()
 configuration_button.hide()
 for n in nodes(self):
  if n is Label and n.text.begins_with("LEGO SPACE RTS · НОВИЙ МЕТОД"):
   n.text="LEGO SPACE RTS · T086 · МОДУЛЬНА LEGO-ІНФРАСТРУКТУРА"
  if n is Label and n.text.begins_with("Три нові кандидати"):
   n.text="31 канонічний об’єкт. Незавершені об’єкти не мають ACCEPT.\nЧатове схвалення пілота й нові кандидати позначені окремо."
 var column=comment.get_parent()
 object_selector=OptionButton.new();column.add_child(object_selector);column.move_child(object_selector,0)
 for e in entries:object_selector.add_item(e["nameUa"])
 object_selector.item_selected.connect(func(selected):
  if save_pending_comment():index=selected;variant="ground";show_current()
  else:object_selector.select(index))
 var area=row(column)
 aspect_selector=OptionButton.new()
 aspect_selector.add_item("GEOMETRY · Вигляд і конструкція")
 aspect_selector.add_item("ANIMATION · Механічна поведінка")
 area.add_child(aspect_selector)
 column.move_child(area,column.get_children().find(comment)-1)
 aspect_selector.item_selected.connect(switch_aspect)
 na_button=button("ANIMATION · NOT APPLICABLE",column,func():
  if save_pending_comment():
   aspect="ANIMATION";record("NOT_APPLICABLE"))
 source_button=button("Інструкції LEGO ↗",column,func():OS.shell_open(entries[index]["instructionSourceUrl"]))
 fit_button=button("Перевірка доступу Rapid Rider",column,func():
  fit_mode=(fit_mode+1)%3;show_fit_unit())
 fit_selector=OptionButton.new();column.add_child(fit_selector)
 fit_selector.item_selected.connect(func(selected):fit_variant=selected;fit_mode=2;show_fit_unit())
 ref_image.custom_minimum_size.y=190
 label("Ціль T082 · зображення нижче не є доказом LEGO-збірки",ref_image.get_parent()).add_theme_font_size_override("font_size",11)
 target_image=TextureRect.new();target_image.custom_minimum_size=Vector2(410,180)
 target_image.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;target_image.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
 ref_image.get_parent().add_child(target_image)
 show_current()
 if OS.get_cmdline_user_args().has("--capture-functional"):call_deferred("capture_functional")
 if OS.get_cmdline_user_args().has("--capture-engineering"):call_deferred("capture_engineering")
 if OS.get_cmdline_user_args().has("--capture-designer"):call_deferred("capture_designer")

func show_current():
 fit_mode=0
 set_review_outline(true)
 if is_instance_valid(fit_unit):fit_unit.queue_free();fit_unit=null
 var e:Dictionary=entries[index]
 if last_shown_id!=e["stableId"]:
  last_shown_id=e["stableId"];fit_variant=0
  yaw=e.get("preferredReviewYaw",45);pitch=e.get("preferredReviewPitch",35)
 if e["hasGeometry"]:
  super.show_current()
  reference_official=true;update_reference()
 else:
  if is_instance_valid(model):world.remove_child(model);model.queue_free()
  model=null;rests.clear();focus=Vector3.ZERO;span=48;update_camera()
  title.text=e["nameUa"]
  purpose.text=e["purpose"]
  details.text="Завершеної інструкційної геометрії немає.\n"+e["qualityNote"]
  update_reference();update_footprint(e);accept.disabled=true;light_button.disabled=true
 title.text=str(index+1)+"/31 · "+e["nameUa"]+"\n"+FACTIONS_UA[e["faction"]]
 if is_instance_valid(aspect_selector):aspect_selector.select(0 if aspect=="GEOMETRY" else 1)
 if is_instance_valid(object_selector):object_selector.select(index)
 if is_instance_valid(target_image):target_image.texture=load(e["reference"])
 if is_instance_valid(source_button):source_button.text="LEGO "+e["officialReferenceSet"]+" · інструкції ↗"
 if is_instance_valid(na_button):
  na_button.visible=aspect=="ANIMATION"
  na_button.disabled=not geometry_gate(e) or not e.get("animationApplicability","").begins_with("NOT_APPLICABLE")
 var saved:Dictionary=decisions.get(key(e,aspect),{})
 comment.text=saved.get("comment","")
 accept.disabled=not geometry_gate(e)
 status.text=("PENDING · функція будівлі ще не підтверджена" if e["batchStatus"]=="PENDING_FUNCTION_PROBLEM" else STATUS_UA.get(e["batchStatus"],e["batchStatus"]))+"\n"+e["qualityNote"]+"\n"+aspect+": "+str(saved.get("decision","Ще не оцінено"))
 status.text+="\nВерсія: "+e["version"].substr(0,16)+" · нові кандидати не прийняті автоматично."
 status.text=CLASS_UA.get(e.get("constructionClass",""),"НЕ ПОБУДОВАНО")+"\n"+status.text
 var gate:Dictionary=e.get("functionalQuality",{})
 details.text+="\n4 окремі перевірки: LEGO="+str(gate.get("assemblyValidity","NOT_VERIFIED"))+"; повнота="+str(gate.get("architecturalCompleteness","NOT_VERIFIED"))+"; функція="+str(gate.get("functionalCredibility","NOT_VERIFIED"))+"; ціль="+str(gate.get("referenceFidelity","NOT_VERIFIED"))+"."
 if is_instance_valid(fit_button):
  fit_button.visible=e.has("diagnosticUnit") and aspect=="GEOMETRY";fit_button.text="Тест габаритів · "+e.get("diagnosticName","")
 if is_instance_valid(fit_selector):
  fit_selector.clear();fit_selector.visible=e.has("diagnosticVariants") and aspect=="GEOMETRY"
  for d in e.get("diagnosticVariants",[]):fit_selector.add_item(d["nameUa"])
  if fit_selector.item_count>0:fit_selector.select(fit_variant)
 if e["hasGeometry"]:details.text+="\nАнімація: статичне подання; довільного руху немає." if e.get("animationApplicability","").begins_with("NOT_APPLICABLE") else "\nАнімація: ще потребує перевірки."
 if e.has("accommodationNoteUa"):details.text+="\n"+e["accommodationNoteUa"]

func show_fit_unit():
 # The inherited M7 depth-outline saturates shallow-angle CAD surfaces black.
 # Fit diagnostics show the same actual triangles/materials without that screen
 # composite; ordinary review and accepted Eagle keep their original M7 outline.
 set_review_outline(fit_mode==0)
 if is_instance_valid(fit_unit):world.remove_child(fit_unit);fit_unit.queue_free();fit_unit=null
 if fit_mode==0:
  fit_button.text="Тест габаритів · "+entries[index].get("diagnosticName","");return
 var e:Dictionary=entries[index]
 if not e.has("diagnosticUnit"):return
 var diagnostic:Dictionary={"glb":e["diagnosticUnit"],"nameUa":e.get("diagnosticName","")}
 if e.has("diagnosticVariants"):diagnostic=e["diagnosticVariants"][fit_variant]
 if is_instance_valid(fit_selector) and fit_selector.item_count>0:fit_selector.select(fit_variant)
 if diagnostic.get("kind","")=="CANON_PLAN_SOURCE_HEIGHT_ENVELOPE":
  fit_unit=Node3D.new()
  var wire=ImmediateMesh.new();var m=StandardMaterial3D.new();m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;m.albedo_color=Color(1,.7,.15)
  var w:float=diagnostic["planWorld"][0]/2.0;var d:float=diagnostic["planWorld"][1]/2.0;var h:float=diagnostic["sourceSceneHeightWorld"]
  var corners=[Vector3(-w,0,-d),Vector3(w,0,-d),Vector3(w,0,d),Vector3(-w,0,d),Vector3(-w,h,-d),Vector3(w,h,-d),Vector3(w,h,d),Vector3(-w,h,d)]
  wire.surface_begin(Mesh.PRIMITIVE_LINES,m)
  for pair in [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]]:
   wire.surface_add_vertex(corners[pair[0]]);wire.surface_add_vertex(corners[pair[1]])
  wire.surface_end();var mesh=MeshInstance3D.new();mesh.mesh=wire;mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;fit_unit.add_child(mesh)
 else:fit_unit=load(diagnostic["glb"]).instantiate()
 world.add_child(fit_unit)
 for n in nodes(fit_unit):
  if str(n.name).begins_with("LOD_"):n.visible=str(n.name)=="LOD_"+lod_name
 var p:Array=diagnostic.get("fitEntryPosition",e["fitEntryPosition"]) if fit_mode==1 else diagnostic.get("fitInsidePosition",e["fitInsidePosition"])
 fit_unit.position=Vector3(p[0],p[1],p[2])
 fit_unit.rotation.y=deg_to_rad(diagnostic.get("yawDegrees",0))
 fit_button.text=diagnostic["nameUa"]+(" · перед входом" if fit_mode==1 else " · всередині: перевірка перетинів")
 details.text+="\nLoader Dozer: контур6×6 за каноном і3,889 висоти всієї діагностичної сцени4950; прийнятої моделі немає." if diagnostic.has("kind") else "\nГабаритний тест: оригінальна прийнята GLB, без масштабу. Це діагностика доступу, не декорація будівлі."
 details.text+="\nУ діагностиці доступу вимкнено екранний контур M7 для видимості під дахом; геометрія, матеріали й масштаб ті самі."

func set_review_outline(enabled:bool):
 if not is_instance_valid(world):return
 for n in nodes(world):
  if n is MeshInstance3D and n.material_override is ShaderMaterial:
   var material:ShaderMaterial=n.material_override
   if material.shader.resource_path.ends_with("M7Post.gdshader"):material.set_shader_parameter("outline_enabled",enabled)

func update_reference():
 var e:Dictionary=entries[index]
 ref_image.texture=load(e["officialReference"] if reference_official else e["reference"])
 source_label.text=e["officialReferenceLabel"]+"\nОкремо від цілі T082 та справжньої 3D-геометрії." if reference_official else "Ціль T082 · історичний образ, не офіційні інструкції."

func detail_camera():
 if not entries[index]["hasGeometry"]:return
 super.detail_camera();span*=1.15;update_camera()

func save_pending_comment()->bool:
 var previous:Dictionary=decisions.get(key(entries[index],aspect),{})
 return comment.text==previous.get("comment","") or record("COMMENT")

func switch_aspect(selected:int):
 if not save_pending_comment():aspect_selector.select(0 if aspect=="GEOMETRY" else 1);return
 aspect="GEOMETRY" if selected==0 else "ANIMATION";show_current()

func change(delta:int):
 if not save_pending_comment():return
 index=posmod(index+delta,entries.size());variant="ground";show_current()

func _notification(what:int):
 if what==NOTIFICATION_WM_CLOSE_REQUEST and is_instance_valid(comment):
  if save_pending_comment():get_tree().quit()

func load_journal():
 decisions.clear()
 if not FileAccess.file_exists(journal):return
 var f=FileAccess.open(journal,FileAccess.READ)
 while not f.eof_reached():
  var line=f.get_line();if line.is_empty():continue
  var r=JSON.parse_string(line)
  if not (r is Dictionary) or not ["GEOMETRY","ANIMATION"].has(r.get("aspect")):continue
  var receipt_key=r.get("stableId","")+"@"+r.get("assetVersion","")+"@"+r["aspect"]
  if r.get("decision")=="COMMENT" and decisions.has(receipt_key):r["decision"]=decisions[receipt_key].get("decision","")
  decisions[receipt_key]=r

func package_errors()->Array:
 var e:Dictionary=entries[index];var errors=[]
 if e["hasGeometry"] and FileAccess.get_sha256(e["glb"])!=e["glbSha256"]:errors.append("Geometry changed")
 for name in e["reviewFilesSha256"]:
  if FileAccess.get_sha256("res://"+name)!=e["reviewFilesSha256"][name]:errors.append("Review changed: "+name)
 for name in e["referenceSha256"]:
  if FileAccess.get_sha256(name)!=e["referenceSha256"][name]:errors.append("Reference changed: "+name)
 if e.has("diagnosticUnit") and FileAccess.get_sha256(e["diagnosticUnit"])!=e["diagnosticUnitSha256"]:errors.append("Diagnostic unit changed")
 for diagnostic in e.get("diagnosticVariants",[]):
  if diagnostic.has("glb") and FileAccess.get_sha256(diagnostic["glb"])!=diagnostic["sha256"]:errors.append("Diagnostic variant changed")
 return errors

func append_receipt(path:String,r:Dictionary)->bool:
 if FileAccess.file_exists(path):
  for line in FileAccess.get_file_as_string(path).split("\n"):
   if line.is_empty():continue
   var parsed=JSON.new()
   if parsed.parse(line)!=OK or not (parsed.data is Dictionary):return false
 var f=FileAccess.open(path,FileAccess.READ_WRITE if FileAccess.file_exists(path) else FileAccess.WRITE)
 if f==null:return false
 f.seek_end();f.store_line(JSON.stringify(r));f.flush();f.close();return true

func record(choice:String)->bool:
 var e:Dictionary=entries[index]
 if not ["GEOMETRY","ANIMATION"].has(aspect) or not ["ACCEPT","PROBLEM","COMMENT","NOT_APPLICABLE"].has(choice):return false
 if ["ACCEPT","NOT_APPLICABLE"].has(choice) and not geometry_gate(e):return false
 if choice=="NOT_APPLICABLE" and (aspect!="ANIMATION" or not e.get("animationApplicability","").begins_with("NOT_APPLICABLE")):return false
 var errors=package_errors()
 if not errors.is_empty():status.text="Пакет змінився: "+str(errors);return false
 var r={"stableId":e["stableId"],"assetVersion":e["version"],"glbSha256":e["glbSha256"],"reviewVersion":e["reviewVersion"],"aspect":aspect,"decision":choice,"comment":comment.text,"utc":Time.get_datetime_string_from_system(true),"mode":mode,"lod":lod_name,"spanWorld":span,"renderer":RenderingServer.get_current_rendering_method(),"origin":"AUTOMATED_TEMPORARY_FIXTURE" if journal.ends_with("temporary-aspect-test.jsonl") else "HUMAN_GODOT_INSTRUCTION_REVIEW"}
 if not append_receipt(journal,r):status.text="Не вдалося зберегти запис.";return false
 load_journal();show_current();return true

func audit():
 var errors=[];var geometric=0;var unavailable=0
 var before=FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT"
 if entries.size()!=31:errors.append("Canonical count")
 for i in entries.size():
  index=i;show_current();errors.append_array(package_errors())
  var e:Dictionary=entries[i]
  var gate:Dictionary=e.get("functionalQuality",{})
  if e["ready"]!=geometry_gate(e):errors.append("Stale functional gate: "+e["stableId"])
  if not geometry_gate(e) and not accept.disabled:errors.append("Partial assembly ACCEPT enabled")
  if e["ready"] and e.get("constructionClass")!="DIRECTOR_ACCEPTED":
   for field in ["assemblyValidity","architecturalCompleteness","functionalCredibility","referenceFidelity"]:
    if gate.get(field)!="PASS":errors.append("Failed function gate ACCEPT enabled: "+e["stableId"])
  if not e["hasGeometry"]:
   unavailable+=1
   if e["ready"] or not accept.disabled:errors.append("Unfinished ACCEPT enabled")
   continue
  geometric+=1
  var names={}
  for n in nodes(model):names[str(n.name)]=true
  for lod in ["Close","Combat","Strategic"]:
   if not names.has("LOD_"+lod):errors.append("Missing LOD: "+e["stableId"])
  for socket in e["sockets"]:
   if not names.has(socket):errors.append("Missing socket: "+socket)
  var fixed={}
  for n in nodes(model):
   if n is Node3D:fixed[n]=n.transform
  for t in [0,.25,1,3,9]:
   clock=t;mode="work";_process(0)
   for n in fixed:
    if not n.transform.is_equal_approx(fixed[n]):errors.append("Unsupported static animation")
  mode="disabled";_process(1)
 var real_journal=journal;var real_decisions=decisions.duplicate(true)
 journal=artifact_dir+"/temporary-aspect-test.jsonl"
 if FileAccess.file_exists(journal):DirAccess.remove_absolute(journal)
 index=0;aspect="GEOMETRY";comment.text="Геометрія · тимчасова перевірка"
 if not record("COMMENT"):errors.append("Geometry comment persistence")
 aspect="ANIMATION";comment.text="Анімація · тимчасова перевірка"
 if not record("COMMENT"):errors.append("Animation comment persistence")
 load_journal()
 if decisions.size()!=2:errors.append("Aspect comments collided")
 var version=entries[0]["version"];entries[0]["version"]="temporary-other-version"
 aspect="GEOMETRY";comment.text="Інша версія"
 if not record("COMMENT"):errors.append("Version comment persistence")
 entries[0]["version"]=version;load_journal()
 if decisions.size()!=3:errors.append("Version comments collided")
 index=8;var expected=entries[index]["glbSha256"];entries[index]["glbSha256"]="stale"
 if record("COMMENT"):errors.append("Stale geometry wrote a receipt")
 entries[index]["glbSha256"]=expected
 var corrupt=artifact_dir+"/temporary-corrupt-test.jsonl"
 var cf=FileAccess.open(corrupt,FileAccess.WRITE);cf.store_string("not JSON\n");cf.close()
 if append_receipt(corrupt,{"decision":"COMMENT"}):errors.append("Corrupt journal appended")
 journal=real_journal;decisions=real_decisions
 var after=FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT"
 if before!=after:errors.append("Human journal changed")
 var result={"status":"PASS" if errors.is_empty() else "FAIL","errors":errors,"canonicalIdentities":entries.size(),"actualGeometries":geometric,"unavailable":unavailable,"staticPosesVerified":true,"separateAspectAndVersionCommentsVerified":true,"humanJournalUnchanged":before==after}
 var f=FileAccess.open(artifact_dir+"/godot-audit.json",FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close()
 print("T086 PRODUCTION REVIEW ",result["status"]);get_tree().quit(0 if errors.is_empty() else 1)

func capture_batch():
 capture_running=true;set_process(false);var captures=[]
 var dir=artifact_dir+"/Renders";DirAccess.make_dir_recursive_absolute(dir)
 for i in entries.size():
  if not entries[i]["hasGeometry"]:continue
  index=i;variant="ground";show_current();mode="idle";lights=false;apply_lights()
  for angle in [45,135,225,315]:
   yaw=angle;pitch=35;detail_camera();await render_wait()
   var path=dir+"/"+entries[i]["stableId"]+"-"+str(angle)+".png";save_image(path);captures.append(path)
  for distance in [24,44,72]:
   span=distance*2;lod_name="Close" if distance==24 else "Combat" if distance==44 else "Strategic";update_camera();await render_wait()
   var path=dir+"/"+entries[i]["stableId"]+"-distance"+str(distance)+".png";save_image(path);captures.append(path)
  mode="work";clock=2;_process(0);lights=true;apply_lights();detail_camera();await render_wait()
  var path=dir+"/"+entries[i]["stableId"]+"-work.png";save_image(path);captures.append(path)
 index=8;show_current();await render_wait();get_viewport().get_texture().get_image().save_png(artifact_dir+"/review-window.png")
 var file=FileAccess.open(artifact_dir+"/renderer-captures.json",FileAccess.WRITE);file.store_string(JSON.stringify({"status":"CAPTURED_NOT_VISUALLY_ACCEPTED","renderer":RenderingServer.get_current_rendering_method(),"count":captures.size(),"files":captures,"versions":entries.filter(func(e):return e["hasGeometry"]).map(func(e):return {"stableId":e["stableId"],"version":e["version"],"glbSha256":e["glbSha256"]})},"  "));file.close()
 print("T086 PRODUCTION CAPTURES ",captures.size());get_tree().quit()

func capture_functional():
 capture_running=true;set_process(false);var captures=[]
 var dir=artifact_dir+"/FunctionalRenders";DirAccess.make_dir_recursive_absolute(dir)
 for sid in ["building.mar.settlement_station","building.rock_raiders.hq","building.rock_raiders.vehicle_service_bay","building.mar.aero_tube_link"]:
  for i in entries.size():
   if entries[i]["stableId"]==sid:index=i
  show_current();lod_name="Close";yaw=45;pitch=30;detail_camera();await render_wait()
  var path=dir+"/"+sid+"-review-window.png";get_viewport().get_texture().get_image().save_png(path);captures.append(path)
  if not entries[index].has("diagnosticUnit"):continue
  for placement in [1,2]:
   fit_mode=placement;show_fit_unit()
   for angle in [45,135]:
    yaw=angle;lod_name="Close";detail_camera();await render_wait()
    path=dir+"/"+sid+"-fit"+str(placement)+"-"+str(angle)+".png";save_image(path);captures.append(path)
  for distance in [24,44,72]:
   span=distance*2;lod_name="Close" if distance==24 else "Combat" if distance==44 else "Strategic"
   fit_mode=2;show_fit_unit();update_camera();await render_wait()
   path=dir+"/"+sid+"-fit2-distance"+str(distance)+".png";save_image(path);captures.append(path)
  get_viewport().get_texture().get_image().save_png(dir+"/"+sid+"-fit2-window.png")
 var file=FileAccess.open(artifact_dir+"/functional-renderer-captures.json",FileAccess.WRITE)
 file.store_string(JSON.stringify({"status":"CAPTURED_NOT_ACCEPTED","renderer":RenderingServer.get_current_rendering_method(),"files":captures,"versions":entries.filter(func(e):return e["hasGeometry"]).map(func(e):return {"stableId":e["stableId"],"version":e["version"],"glbSha256":e["glbSha256"]}),"diagnosticUnit":"Unscaled protected Rapid Rider1195; no gameplay integration"},"  "));file.close()
 print("T086 FUNCTION CAPTURES ",captures.size());get_tree().quit()

func capture_engineering():
 capture_running=true;set_process(false);var captures=[];var versions=[]
 var dir=artifact_dir+"/EngineeringRenders";DirAccess.make_dir_recursive_absolute(dir)
 for sid in ["building.rock_raiders.hq","building.rock_raiders.vehicle_service_bay","building.mar.settlement_station","building.ast.mb01_eagle_command_base"]:
  for i in entries.size():
   if entries[i]["stableId"]==sid:index=i
  show_current();mode="idle";lights=false;apply_lights()
  versions.append({"stableId":sid,"version":entries[index]["version"],"glbSha256":entries[index]["glbSha256"]})
  for angle in [45,135,225,315]:
   yaw=angle;pitch=30;detail_camera();await render_wait()
   var path=dir+"/"+sid+"-"+str(angle)+".png";save_image(path);captures.append(path)
  for distance in [24,44,72]:
   span=distance*2;lod_name="Close" if distance==24 else "Combat" if distance==44 else "Strategic";update_camera();await render_wait()
   var path=dir+"/"+sid+"-distance"+str(distance)+".png";save_image(path);captures.append(path)
  if entries[index].has("diagnosticUnit"):
   for placement in [1,2]:
    fit_mode=placement;show_fit_unit()
    for angle in [45,135,225]:
     yaw=angle;pitch=14;detail_camera();await render_wait()
     var path=dir+"/"+sid+"-fit"+str(placement)+"-"+str(angle)+".png";save_image(path);captures.append(path)
   if entries[index].has("diagnosticVariants"):
    for selected in range(1,entries[index]["diagnosticVariants"].size()):
     fit_variant=selected;fit_mode=2;show_fit_unit()
     for angle in [135,225]:
      yaw=angle;pitch=18;detail_camera();await render_wait()
      var path=dir+"/"+sid+"-variant"+str(selected)+"-"+str(angle)+".png";save_image(path);captures.append(path)
  yaw=45;detail_camera();await render_wait()
  get_viewport().get_texture().get_image().save_png(dir+"/"+sid+"-window.png")
 var f=FileAccess.open(artifact_dir+"/engineering-renderer-captures.json",FileAccess.WRITE)
 f.store_string(JSON.stringify({"status":"CAPTURED_NOT_DIRECTOR_ACCEPTED","renderer":RenderingServer.get_current_rendering_method(),"files":captures,"versions":versions},"  "));f.close()
 print("T086 ENGINEERING CAPTURES ",captures.size());get_tree().quit()

func capture_designer():
 capture_running=true;set_process(false);var captures=[];var versions=[]
 var dir=artifact_dir+"/DesignerRenders";DirAccess.make_dir_recursive_absolute(dir)
 await render_wait();get_viewport().get_texture().get_image().save_png(dir+"/opening-window.png")
 for sid in ["building.mar.settlement_station","building.ast.solar_energy_array","building.rock_raiders.crystal_vault","building.mar.routing_laboratory"]:
  for i in entries.size():
   if entries[i]["stableId"]==sid:index=i
  show_current();mode="idle";lights=false;apply_lights()
  versions.append({"stableId":sid,"version":entries[index]["version"],"glbSha256":entries[index]["glbSha256"]})
  for angle in [45,135,225,315]:
   yaw=angle;pitch=28;detail_camera();await render_wait()
   var path=dir+"/"+sid+"-"+str(angle)+".png";save_image(path);captures.append(path)
  for distance in [24,44,72]:
   span=distance*2;lod_name="Close" if distance==24 else "Combat" if distance==44 else "Strategic";update_camera();await render_wait()
   var path=dir+"/"+sid+"-distance"+str(distance)+".png";save_image(path);captures.append(path)
  yaw=225;pitch=25;detail_camera();set_review_outline(false);await render_wait()
  var native_path=dir+"/"+sid+"-native-225.png";save_image(native_path);captures.append(native_path)
  set_review_outline(true)
  if sid=="building.mar.settlement_station":
   for placement in [1,2]:
    fit_mode=placement;show_fit_unit()
    for angle in [135,225]:
     yaw=angle;pitch=18;detail_camera();await render_wait()
     var path=dir+"/"+sid+"-fit"+str(placement)+"-"+str(angle)+".png";save_image(path);captures.append(path)
   fit_variant=1;fit_mode=2;show_fit_unit();yaw=135;pitch=18;detail_camera();await render_wait()
   var path=dir+"/"+sid+"-side-fit.png";save_image(path);captures.append(path)
  get_viewport().get_texture().get_image().save_png(dir+"/"+sid+"-window.png")
 var f=FileAccess.open(artifact_dir+"/designer-renderer-captures.json",FileAccess.WRITE)
 f.store_string(JSON.stringify({"status":"CAPTURED_NOT_DIRECTOR_ACCEPTED","renderer":RenderingServer.get_current_rendering_method(),"files":captures,"versions":versions,"nativeView":"Same actual geometry/materials with screen outline disabled for engineering inspection; ordinary M7 remains unchanged."},"  "));f.close()
 print("T086 DESIGNER CAPTURES ",captures.size());get_tree().quit()
