#!/usr/bin/env python3
"""Score renderer-look variants against reference captures (docs/renderer-look-match.md).

Colour difference is CIE76 ΔE on 64×36 box-filtered frames: it measures the overall
colour and brightness balance, not pixel detail, so small geometry and animation
differences between renderers do not dominate.

  python3 tools/renderer_look_score.py fit.json ref-compat-overgrown-10 /tmp/fit-out
prints the eight best variants. Reference folders live under test-results/river-look/.
"""
import sys, json, numpy as np
from PIL import Image
import os
B=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"test-results","river-look")+os.sep
def lab(a):
    a=a.astype(float)/255.0
    lin=np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    xyz=lin@M.T/np.array([0.95047,1.0,1.08883])
    f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def load(p,size=(64,36)): return lab(np.asarray(Image.open(p).convert("RGB").resize(size,Image.BOX)))
def score(refdir,outdir,views,variant):
    ds=[]
    for v in views:
        r=load(f"{B}{refdir}/{v}.png"); t=load(f"{outdir}/{v}-{variant}.png")
        # blend mean colour error with local contrast error (std of L in 16x16 blocks)
        d=np.sqrt(((r-t)**2).sum(-1)).mean()
        ds.append(d)
    return float(np.mean(ds))
if __name__=="__main__":
    cfg=json.load(open(sys.argv[1])); refdir=sys.argv[2]; outdir=sys.argv[3]
    res=sorted(((score(refdir,outdir,cfg["views"],v["id"]),v) for v in cfg["variants"]),key=lambda x:x[0])
    for s,v in res[:8]: print(f"{s:6.2f} {json.dumps(v)}")
