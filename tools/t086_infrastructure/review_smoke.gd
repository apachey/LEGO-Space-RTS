extends SceneTree
# Exercise the isolated review using only a separate automated-test journal.
var review
var failures:Array=[]
func check(ok:bool,reason:String):
 if not ok:failures.append(reason)
func find_button(text:String)->Button:
 for n in review.nodes(review):
  if n is Button and n.text==text:return n
 return null
func _initialize():call_deferred("run")
func run():
 review=load("res://review.tscn").instantiate();root.add_child(review)
 await process_frame;review.set_process(false)
 var artifacts=review.artifact_dir
 var human=review.journal
 var initial=FileAccess.get_sha256(human) if FileAccess.file_exists(human) else "ABSENT"
 var tmp=artifacts+"/automated-review-smoke-"+str(Time.get_ticks_usec())+".jsonl"
 review.journal=tmp;review.decisions.clear()
 var rows:Array=[]
 for i in review.entries.size():
  review.index=i;review.show_current();review.set_mode("work")
  check(review.accept.disabled==not review.entries[i]["ready"],"Per-object ACCEPT eligibility")
  var before:Dictionary={}
  for n in review.rests:before[n]=n.transform
  var moved=false
  for step in 60:
   review._process(.1)
   for n in review.rests:
    check(n.transform.is_finite(),"Non-finite motion: "+review.entries[i]["stableId"])
    moved=moved or not n.transform.is_equal_approx(before[n])
  check(moved,"No working mechanism: "+review.entries[i]["stableId"])
  review.set_mode("disabled")
  for step in 10:review._process(.1)
  for n in review.rests:check(n.transform.is_equal_approx(review.rests[n]),"Failed settled stop: "+str(n.name))
  for band in [24,44,72]:
   find_button(str(band)+" кліт.").pressed.emit()
   check(is_equal_approx(review.span,float(band*2)),"Distance button "+str(band))
   for n in review.nodes(review.model):
    if n is Node3D and str(n.name).begins_with("LOD_"):check(n.visible==(str(n.name)=="LOD_"+review.lod_name),"LOD visibility")
  var yaw_before=review.yaw
  var key=InputEventKey.new();key.pressed=true;key.keycode=KEY_E;review._input(key)
  check(is_equal_approx(review.yaw,yaw_before+45),"Rotate key")
  var span_before=review.span;var mouse=InputEventMouseButton.new();mouse.position=Vector2(800,300);mouse.pressed=true;mouse.button_index=MOUSE_BUTTON_WHEEL_UP;review._input(mouse)
  check(review.span<span_before,"Wheel zoom")
  for enabled in [true,false]:
   review.lights=enabled;review.apply_lights()
   for n in review.nodes(review.model):
    if n is MeshInstance3D:
     for s in n.mesh.get_surface_count():
      var material=n.mesh.surface_get_material(s)
      if material is StandardMaterial3D:
       var override=n.get_surface_override_material(s)
       if str(material.resource_name).begins_with("Lamp_"):check(override is StandardMaterial3D and override.emission_enabled==enabled,"Lamp toggle")
       else:check(override==null,"Non-lamp incorrectly emits")
  if review.entries[i].get("alternate") is Dictionary:
   find_button("Наземна / ППО").pressed.emit();check(review.variant=="air","Air button");find_button("Наземна / ППО").pressed.emit();check(review.variant=="ground","Ground button")
  find_button("Офіційний донор").pressed.emit();check(review.ref_image.texture!=null,"Reference texture")
  find_button("Образ T082").pressed.emit()
  rows.append({"stableId":review.entries[i]["stableId"],"version":review.entries[i]["version"],"workingMotion":moved})
 review.index=0;review.show_current();review.comment.text="AUTOMATED TEMPORARY JOURNAL: navigation persistence"
 find_button("Наступна →").pressed.emit();check(review.index==1,"Next button")
 find_button("← Попередня").pressed.emit();check(review.index==0 and review.comment.text.begins_with("AUTOMATED TEMPORARY"),"Previous/comment persistence")
 var receipt=JSON.parse_string(FileAccess.get_file_as_string(tmp).strip_edges().split("\n")[-1]);check(receipt.get("decision")=="COMMENT" and receipt.get("assetVersion")==review.entries[0]["version"],"Exact-version comment")
 var hash_before=FileAccess.get_sha256(tmp)
 review.index=19;review.show_current();check(review.accept.disabled,"Incomplete ACCEPT disabled");check(not review.record("ACCEPT"),"Incomplete ACCEPT rejected");check(FileAccess.get_sha256(tmp)==hash_before,"Incomplete journal untouched")
 review.index=0;review.show_current();var old=review.entries[0]["glbSha256"];review.entries[0]["glbSha256"]="stale-test-version"
 check(not review.record("COMMENT"),"Stale GLB rejected");review.entries[0]["glbSha256"]=old;check(FileAccess.get_sha256(tmp)==hash_before,"Stale write untouched")
 var corrupt=artifacts+"/automated-corrupt-smoke-"+str(Time.get_ticks_usec())+".jsonl";var f=FileAccess.open(corrupt,FileAccess.WRITE);f.store_string("{incomplete-json\n");f.close();var corrupt_hash=FileAccess.get_sha256(corrupt)
 review.journal=corrupt;check(not review.record("COMMENT"),"Corrupt journal rejected");check(FileAccess.get_sha256(corrupt)==corrupt_hash,"Corrupt journal retained")
 check(initial==(FileAccess.get_sha256(human) if FileAccess.file_exists(human) else "ABSENT"),"Human journal unchanged")
 var result={"status":"PASS" if failures.is_empty() else "FAIL","objects":rows,"count":rows.size(),"failures":failures,"humanJournalWritten":false,"humanJournalUnchanged":true,"temporaryJournal":tmp}
 f=FileAccess.open(artifacts+"/review-smoke.json",FileAccess.WRITE);f.store_string(JSON.stringify(result,"  "));f.close();print("T086 REVIEW SMOKE ",result["status"]," ",rows.size(),"/31 ",failures);quit(0 if failures.is_empty() else 1)
