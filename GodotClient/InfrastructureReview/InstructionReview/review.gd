extends "res://baseline_review.gd"
# Rendering, camera and material/light setup inherit the frozen successful
# presentation. The repair manifest explicitly suspends the unverified dish drive.
var aspect:String="GEOMETRY"
var aspect_selector:OptionButton
var verdict_label:Label

func detail_camera():
 super.detail_camera()
 # The detached pump increases diagonal depth. Leave a detail-view margin so
 # whole ground joiners remain in frame; exact24/44/72 controls stay unchanged.
 span*=1.15
 update_camera()

func arg(name:String,default_value:String="")->String:
 if name=="--artifacts":default_value=ProjectSettings.globalize_path("res://../../../Artifacts/T086-Eagle-Connection-Audit-2026-10-13")
 return super.arg(name,default_value)

func receipt_key(e:Dictionary,which:String)->String:
 return e["stableId"]+"@"+e["version"]+"@"+which

func _ready():
 get_tree().auto_accept_quit=false
 super._ready()
 configuration_button.hide()
 # Replace obsolete batch copy in the inherited UI without touching its renderer.
 for n in nodes(self):
  if n is Label and n.text.begins_with("LEGO SPACE RTS · НОВИЙ МЕТОД"):
   n.text="LEGO SPACE RTS · ІНСТРУКЦІЙНИЙ ОГЛЯД"
  if n is Label and n.text.begins_with("Три нові кандидати"):
   n.text="Astronaut Base · виправлені перетини насоса й трубних вузлів.\nДва відхилені пілоти не показані як готові моделі.\nОкремі рішення щодо геометрії та анімації."
 var left_column=comment.get_parent()
 var area=row(left_column)
 verdict_label=label("Оцінюємо:",area,100)
 aspect_selector=OptionButton.new();aspect_selector.add_item("GEOMETRY · Вигляд і конструкція");aspect_selector.add_item("ANIMATION · Механічна поведінка");area.add_child(aspect_selector)
 left_column.move_child(area,left_column.get_children().find(comment)-1)
 aspect_selector.item_selected.connect(switch_aspect)
 button("Інструкції LEGO 7690 ↗",left_column,func():OS.shell_open(entries[index]["instructionSourceUrl"]))
 var blocked=label("Завод і Resonance Core: неповне інструкційне обґрунтування.\nЇхню попередню геометрію та історію збережено.\nПеребудованих пілотів поки 0/2; прийняття для них недоступне.",left_column)
 blocked.add_theme_font_size_override("font_size",11)
 # Source photo remains visibly separate from instructions/context; no generated
 # image is labelled official. Both source image and actual building are visible.
 var photo=TextureRect.new();photo.custom_minimum_size=Vector2(410,125);photo.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;photo.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;photo.texture=load("res://References/official-7690.png")
 ref_image.get_parent().add_child(photo);ref_image.get_parent().move_child(photo,ref_image.get_parent().get_children().find(ref_image)+1)
 ref_image.custom_minimum_size.y=180
 show_current()

func show_current():
 super.show_current()
 title.text="1/1 · "+entries[index]["nameUa"]+"\nАстронавти · виправлення з’єднань · нова версія"
 if is_instance_valid(aspect_selector):aspect_selector.select(0 if aspect=="GEOMETRY" else 1)
 var saved:Dictionary=decisions.get(receipt_key(entries[index],aspect),{})
 comment.text=saved.get("comment","")
 status.text="Попередній вигляд Base успішний за рішенням директора.\nФормальний ACCEPT не створено автоматично.\n"+aspect+": "+str(saved.get("decision","Ще не оцінено"))+"\nЦе нова версія виправлень; попередню геометрію збережено окремо.\nДодана тарілка нерухома: інструкційний шарнір не підтверджений."

func update_reference():
 super.update_reference()
 if reference_official:
  source_label.text="Офіційні інструкції LEGO 7690 · опори й transfer-вузол.\nНижче: зображення офіційного набору. Адаптована база, точна копія не заявлена."
 else:
  source_label.text="Історичний образ T082 · порівняльний контекст.\nЦе не офіційна фотографія й не готовий 3D-asset."

func save_pending_comment()->bool:
 var prior:Dictionary=decisions.get(receipt_key(entries[index],aspect),{})
 return comment.text==prior.get("comment","") or record("COMMENT")

func switch_aspect(selected:int):
 if not save_pending_comment():
  aspect_selector.select(0 if aspect=="GEOMETRY" else 1);return
 aspect="GEOMETRY" if selected==0 else "ANIMATION";show_current()

func change(delta:int):
 if not save_pending_comment():return
 index=posmod(index+delta,entries.size());show_current()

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
  var key=r.get("stableId","")+"@"+r.get("assetVersion","")+"@"+r["aspect"]
  if r.get("decision")=="COMMENT" and decisions.has(key):r["decision"]=decisions[key].get("decision","")
  decisions[key]=r

func package_errors()->Array:
 var e:Dictionary=entries[index];var errors=[]
 if FileAccess.get_sha256(e["glb"])!=e["glbSha256"]:errors.append("Geometry changed")
 for name in e["reviewFilesSha256"]:
  if FileAccess.get_sha256("res://"+name)!=e["reviewFilesSha256"][name]:errors.append("Review changed: "+name)
 if FileAccess.get_sha256("res://baseline_review.gd")!=e["reviewRuntimeSha256"]:errors.append("Frozen presentation changed")
 for name in e["renderFilesSha256"]:
  if name=="review.gd":continue # original is now baseline_review.gd, checked above
  if FileAccess.get_sha256("res://"+name)!=e["renderFilesSha256"][name]:errors.append("Frozen render source changed: "+name)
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
 if not ["GEOMETRY","ANIMATION"].has(aspect) or not ["ACCEPT","PROBLEM","COMMENT"].has(choice):return false
 if e["stableId"]!="building.ast.mb01_eagle_command_base":return false
 if choice=="ACCEPT" and not e["ready"]:return false
 var errors=package_errors()
 if not errors.is_empty():status.text="Пакет змінився; запис заблоковано. "+str(errors);return false
 var r={"stableId":e["stableId"],"assetVersion":e["version"],"glbSha256":e["glbSha256"],"reviewVersion":e["reviewVersion"],"aspect":aspect,"decision":choice,"comment":comment.text,"utc":Time.get_datetime_string_from_system(true),"mode":mode,"lod":lod_name,"spanWorld":span,"renderer":RenderingServer.get_current_rendering_method(),"origin":"AUTOMATED_TEMPORARY_FIXTURE" if journal==artifact_dir+"/temporary-aspect-test.jsonl" else "HUMAN_GODOT_INSTRUCTION_REVIEW"}
 if not append_receipt(journal,r):status.text="Не вдалося зберегти запис; рішення не прийнято.";return false
 load_journal();show_current();return true

func audit():
 var before=FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT"
 var errors=package_errors()
 if entries.size()!=1 or not entries[0]["stableId"].ends_with("mb01_eagle_command_base"):errors.append("Unready pilot entered review")
 var names={}
 for n in nodes(model):names[str(n.name)]=true
 for lod in ["Close","Combat","Strategic"]:
  if not names.has("LOD_"+lod):errors.append("Missing LOD")
  for joint in entries[0]["mechanisms"]:
   if not names.has(joint+"_"+lod):errors.append("Missing mechanism")
 for socket in entries[0]["sockets"]:
  if not names.has(socket):errors.append("Missing socket")
 var static_verified=true
 if entries[0]["mechanicalScenario"]["kind"]=="static-instruction-repair":
  clock=0;mode="idle";_process(0)
  var attached_pose={}
  for n in rests:attached_pose[n]=n.transform
  clock=3;mode="work";_process(0)
  for n in rests:
   if not n.transform.is_equal_approx(attached_pose[n]):
    errors.append("Unsupported static dish was animated");static_verified=false
 clock=2;mode="work";_process(0)
 var pose={}
 for n in rests:pose[n]=n.transform
 mode="disabled";_process(1)
 for n in rests:
  if not n.transform.is_equal_approx(pose[n]):errors.append("Disabled did not freeze")
 var real_journal=journal;var real_decisions=decisions.duplicate(true)
 journal=artifact_dir+"/temporary-aspect-test.jsonl"
 if FileAccess.file_exists(journal):DirAccess.remove_absolute(journal)
 aspect="GEOMETRY";comment.text="Геометрія — тимчасова перевірка"
 # Only COMMENT fixtures are written, never automated ACCEPT/PROBLEM receipts.
 if not record("COMMENT"):errors.append("Geometry comment persistence")
 aspect="ANIMATION";comment.text="Анімація — тимчасова перевірка"
 if not record("COMMENT"):errors.append("Animation comment persistence")
 load_journal()
 if decisions.size()!=2:errors.append("Aspect comments collided")
 if decisions.get(receipt_key(entries[0],"GEOMETRY"),{}).get("comment")!="Геометрія — тимчасова перевірка":errors.append("Geometry comment was overwritten")
 # Stale package cannot create a receipt, even a comment.
 var expected=entries[0]["glbSha256"];entries[0]["glbSha256"]="stale-test-only"
 if record("COMMENT"):errors.append("Stale geometry accepted a receipt")
 entries[0]["glbSha256"]=expected
 var corrupt=artifact_dir+"/temporary-corrupt-test.jsonl"
 var cf=FileAccess.open(corrupt,FileAccess.WRITE);cf.store_string("not JSON\n");cf.close()
 if append_receipt(corrupt,{"decision":"COMMENT","origin":"AUTOMATED_TEMPORARY_FIXTURE"}):errors.append("Corrupt journal was appended")
 if FileAccess.get_file_as_string(corrupt)!="not JSON\n":errors.append("Corrupt journal was modified")
 var blocked:Variant=JSON.parse_string(FileAccess.get_file_as_string("res://blocked-pilots.json"))
 if not (blocked is Array) or blocked.size()!=2:errors.append("Blocked pilot count")
 for b in blocked:
  if b.get("ready",true) or b.get("acceptAllowed",true):errors.append("Incomplete pilot can receive ACCEPT")
 journal=real_journal;decisions=real_decisions
 var after=FileAccess.get_sha256(journal) if FileAccess.file_exists(journal) else "ABSENT"
 if before!=after:errors.append("Human journal changed")
 var result={"status":"PASS" if errors.is_empty() else "FAIL","errors":errors,"reviewCandidates":entries.size(),"blockedPilots":blocked.size(),"separateAspectCommentsVerified":true,"humanJournalUnchanged":before==after,"frozenPresentationSha256":FileAccess.get_sha256("res://baseline_review.gd"),"glbSha256":entries[0]["glbSha256"],"assetVersion":entries[0]["version"],"reviewVersion":entries[0]["reviewVersion"],"staticPresentationVerified":static_verified}
 var f=FileAccess.open(artifact_dir+"/godot-audit.json",FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close()
 print("T086 INSTRUCTION REVIEW ",result["status"]);get_tree().quit(0 if errors.is_empty() else 1)
