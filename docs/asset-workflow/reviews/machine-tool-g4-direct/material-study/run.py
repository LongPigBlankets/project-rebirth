from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[2];W=R/'worktree';sys.path.insert(0,str(W/'tools'));from asset_job import host_job
D=R/'review/material-study'
with host_job('G4 controlled material and reflection study'),(D/'render.log').open('w') as f:
 subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(D/'study.py'),'--','--project',str(W),'--glb',str(R/'artifacts/machine_tool_g4.glb'),'--out',str(D),'--target','0,0,2.8','--ortho-scale','14.5','--label','g4'],stdout=f,stderr=subprocess.STDOUT,check=True)
print(D)
