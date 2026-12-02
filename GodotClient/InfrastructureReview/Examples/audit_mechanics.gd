extends SceneTree
func _initialize():
 call_deferred("run")
func run():
 var review=load("res://review.tscn").instantiate();root.add_child(review)
 await process_frame
 review.capture_running=true;review.set_process(false)
 var directory=review.artifact_dir+"/Mechanics";DirAccess.make_dir_recursive_absolute(directory)
 for i in review.entries.size():
  review.index=i;review.show_current();review.mode="work";review.transition_progress=1.0;review.lights=true;review.apply_lights();review.yaw=225;review.detail_camera()
  for t in [0.0,.45,.9,1.6,2.3,3.6,4.1,4.5]:
   review.clock=t;review._process(0.0);await review.render_wait()
   review.save_image(directory+"/"+review.entries[i]["stableId"]+"-"+str(t)+".png")
 print("MECHANICAL AUDIT: 24 actual renderer poses; no decisions recorded")
 quit()
