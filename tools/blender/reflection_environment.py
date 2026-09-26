"""Neutral directional reflection environment for review renders, with fixed mean energy."""
import bpy
import numpy as np

def apply(world):
    w,h=1024,512;u=(np.arange(w)+.5)/w*2*np.pi;v=(np.arange(h)+.5)/h*np.pi
    z=np.cos(v)[:,None]*np.ones((1,w));field=.22+.28*(z+1)/2
    for angle,strength,width in ((.3,2.0,.42),(3.3,1.2,.30)):
        delta=np.arctan2(np.sin(u-angle),np.cos(u-angle))
        field+=strength*np.exp(-(delta[None,:]/width)**8)*np.exp(-((v[:,None]-1.15)/.72)**8)
    weights=np.sin(v)[:,None];field/=np.sum(field*weights)/np.sum(np.broadcast_to(weights,field.shape))
    pixels=np.ones((h,w,4),np.float32);pixels[:,:,:3]=field[:,:,None]*np.array([.36,.40,.39])
    image=bpy.data.images.new('Neutral_reflection_environment',width=w,height=h,float_buffer=True)
    image.pixels.foreach_set(pixels.ravel());image.update()
    nt=world.node_tree;tex=nt.nodes.new('ShaderNodeTexEnvironment');tex.image=image
    nt.links.new(tex.outputs['Color'],nt.nodes['Background'].inputs['Color'])
