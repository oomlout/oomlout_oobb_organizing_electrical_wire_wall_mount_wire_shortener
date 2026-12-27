"""Orthographic views of the production triangles with shared OOBB colours."""
import hashlib
import json
import numpy as np
from numba import njit
from PIL import Image
from scipy.ndimage import gaussian_filter
from catalogue import ROOT,records
from working_fit import fitted,group

TOOLS = ROOT/"components/wire_assembly"
STYLE = json.loads((TOOLS/"style.json").read_bytes())
COLORS = {"teal":(0,177,183),"wire":(244,148,25),"steel":(145,148,150),"fastener":(45,45,48)}


def stage_for(folder):
    return ROOT/"build/views"/hashlib.sha256(folder.name.encode()).hexdigest()[:16]


@njit(cache=True)
def draw(z,pixels,verts,faces,colors):
    h,w = z.shape
    for i in range(len(faces)):
        a,b,c = faces[i]
        x,y,d = verts[a]
        u,v,e = verts[b]
        s,t,f = verts[c]
        det = (u-x)*(t-y)-(s-x)*(v-y)
        if det>=-1e-8:
            continue
        for j in range(max(0,int(min(y,v,t))),min(h,int(max(y,v,t))+1)):
            for k in range(max(0,int(min(x,u,s))),min(w,int(max(x,u,s))+1)):
                m = ((k-x)*(t-y)-(j-y)*(s-x))/det
                n = ((u-x)*(j-y)-(v-y)*(k-x))/det
                if m>=-1e-8 and n>=-1e-8 and m+n<=1.00000001:
                    depth = d+m*(e-d)+n*(f-d)
                    if depth>z[j,k]:
                        z[j,k] = depth
                        pixels[j,k] = colors[i]


def render(target,objects,eye,size):
    view = np.asarray(eye,dtype=float)
    view /= np.linalg.norm(view)
    right = np.cross([0,0,1] if eye[0] else [0,1,0],view)
    right /= np.linalg.norm(right)
    matrix = np.column_stack((right,np.cross(right,view),view))
    batches = []
    for obj,rgb,offset in objects:
        verts = (obj.vertices+[0,0,offset])@matrix
        normals = obj.face_normals@matrix
        light = np.clip(normals@[-.38,-.78,.49],0,1)
        shade = .54+.39*light+.16*normals[:,2]-.1*normals[:,1]
        spec = np.clip(normals@[-.215,-.455,.864],0,1)**20
        color = np.clip(shade[:,None]*rgb+(spec*37+7)[:,None],0,255)
        batches.append((verts,obj.faces,color.astype(np.uint8)))
    low,high = np.array([np.vstack([v for v,_,_ in batches]).min(axis=0),
                         np.vstack([v for v,_,_ in batches]).max(axis=0)])
    n = size*2
    scale = (n*.94)/max((high-low)[:2])
    z = np.full((n,n),-1e6,np.float32)
    pixels = np.zeros((n,n,3),np.uint8)
    for v,f,c in batches:
        coords = (v-(low+high)/2)*scale+[n/2,n/2,0]
        draw(z,pixels,np.asarray(coords),np.asarray(f),c)
    # Soft contact shading around recesses. Transparent pixels cast no shadow.
    occlusion = np.zeros_like(z)
    for delta in (3,10,24):
        for axis in (0,1):
            for direction in (-1,1):
                diff = np.roll(z,delta*direction,axis=axis)-z
                occlusion += np.clip(diff/delta-.55,0,1)
    dark = 1-.064*gaussian_filter(occlusion,1.4)
    rgba = np.dstack(((pixels*dark[:,:,None]).astype(np.uint8),np.uint8(z>-1e6)*255))
    Image.fromarray(rgba).resize((size,size),Image.Resampling.LANCZOS).save(target)


def scene(folder,d):
    meshes,points = fitted(folder,d)
    raw = stage_for(folder)/"raw"
    raw.mkdir(parents=True,exist_ok=True)
    for key,locs in points.items():
        meshes["set_"+key] = group(meshes[key],key,locs)

    def obj(key,height=0):
        role = dict(wire="wire",nut="steel",bolt="fastener",wall="steel").get(key.removeprefix("set_"),"teal")
        return meshes[key],COLORS[role],height

    def job(name,objects,eye=STYLE["eye"],size=560):
        render(raw/(name+".png"),objects,eye,size)

    for key in meshes:
        if key!="wire" and not key.startswith("set_"):
            job("part_"+key,[obj(key)],STYLE["underside_eye"] if key in ("base","upper") else STYLE["eye"],360)
    if "frame" in meshes:
        job("book_cover",[obj("frame")],size=640)
        job("routing",[obj("frame")],STYLE["underside_eye"],640)
        return
    if "lower" in meshes:
        opened = [obj("lower"),obj("wire")]
        done = opened+[obj("upper")]
        job("step_01",[obj("lower"),obj("wire",5)])
        job("step_02",opened+[obj("upper",9)])
        job("winding",[obj("lower"),obj("upper",10)],(1.5,-1,.6))
    else:
        rear = [obj("base"),obj("set_nut")]
        mounted = rear+[obj("set_wall")]
        opened = mounted+([obj("wire")] if "wire" in meshes else [])
        closed = opened+[obj("cover")]
        done = closed+[obj("set_bolt")]
        job("step_01",[obj("base"),obj("set_nut",-10)],STYLE["underside_eye"])
        job("step_02",rear+[obj("set_wall",17)])
        job("step_03",opened+[obj("cover",max(20,d["depth"]*.45))])
        job("step_04",closed+[obj("set_bolt",d["depth"]+5)])
        job("winding",rear,(0,0,-1))
    job("routing",opened,(0,0,1))
    job("book_cover",done,size=720)


def main(**kwargs):
    for folder,p in records(ROOT,kwargs.get("filter","")):
        scene(folder,p["oobb_details"])
        print("Views",folder.name,flush=True)


if __name__=="__main__":
    main()
