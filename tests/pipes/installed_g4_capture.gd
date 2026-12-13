extends "res://tests/installed_chains_capture.gd"
func run()->void:
 out="res://../review/water-system/pipes-g4/installed"
 DirAccess.make_dir_recursive_absolute(out)
 app=load("res://scenes/main.tscn").instantiate();root.add_child(app)
 app.speed=0;app.set_process(false);app.set_physics_process(false)
 root.content_scale_size=Vector2i(1600,1000);root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
 w=app.simulation._world;w.needs_enabled=false;w.elapsed=9*3600
 app.camera_controller.input_blocked=true;app.camera_controller.height_sampler=Callable()
 app.shadow_settings.lighting_look="balanced";app.shadow_settings.apply_to(app.view,30)
 stage();sync()
 var pieces:=["review_branching_network","review_connector_bank","review_pillars_2","clear_span_5m"]
 for i in pieces.size():
  var pipe:=preload("res://scripts/pipes/pipe_visual.gd").create(pieces[i],"water","near",4)
  check(pipe!=null,"Installed G4 "+pieces[i])
  if pipe:app.view.buildings_root.add_child(pipe);pipe.position=Vector3(80+i*8,0,64)
 await capture("g4-on-map",Vector3(92,2,64),36,"Installed G4 visuals in the game map.",.3)
 var f:=FileAccess.open(out+"/results.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"captures":captures},"  "));f.close()
 print("INSTALLED_G4_CAPTURE: %d checks, %d failures"%[checks,failures.size()]);app.queue_free();await process_frame;quit(1 if failures.size() else 0)
