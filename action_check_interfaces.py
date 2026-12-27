"""Optional interface checks for the companion files in a full catalogue."""
from functools import lru_cache
import numpy as np
import trimesh
from catalogue import ROOT,records
from working_fit import fitted,nut,screw,group
from working_readmes import companion
from working_populate import identity


def clear(a,b,label):
    hit = trimesh.boolean.intersection([a,b],engine="manifold")
    volume = abs(float(np.einsum("ij,ij->",hit.triangles[:,0],hit.triangles_cross)/6)) if len(hit.faces) else 0
    if volume>.0002:
        raise ValueError((label,volume))


@lru_cache(maxsize=16)
def case(key):
    folder = ROOT/"parts"/key
    base,cover = [trimesh.load_mesh(folder/f"part_{i}/3dpr.stl") for i in (1,2)]
    cover.apply_transform(np.diag([1,-1,-1,1])).apply_translation([0,0,12])
    return base,cover


def stack(folder,d):
    base,top = case(companion(d))
    depth = d["depth"]
    front = top.copy().apply_translation([0,0,depth])
    frame = trimesh.load_mesh(folder/"part_1/3dpr.stl").apply_translation([0,0,6])
    reach = depth/2+6
    x,y = (d["width"]-2)*7.5,(d["height"]-1)*7.5
    lower = [(i*x,-i*y,0) for i in (-1,1)]
    upper = [(i*x,i*y,reach) for i in (-1,1)]
    down = group(nut(),"nut",lower)
    side = group(nut().apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1])),"nut",upper)
    bolts = group(screw(reach,1.6,3),"bolt",[(i,j,k+reach) for i,j,k in lower+upper])
    plastic = trimesh.util.concatenate([base,frame,front])
    fittings = trimesh.util.concatenate([down,side,bolts])
    clear(plastic,fittings,folder.name)
    assert abs(frame.bounds[0,2]-base.bounds[1,2])<.001
    assert abs(frame.bounds[1,2]-front.bounds[0,2])<.001


def insert(folder,d):
    meshes,_ = fitted(folder,d)
    pair = trimesh.util.concatenate([meshes["lower"],meshes["upper"]])
    pair.apply_translation([0,0,-6])
    pair.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1]))
    for w,h in ((5,5),(7,3)):
        key = identity(dict(kind="end_cap",width=w,height=h,count=1,diameter=8,depth=12))
        port = [7.5*w-.5-1.875,7.5*(h-3),6]
        clear(trimesh.util.concatenate(case(key)),pair.copy().apply_translation(port),key)


def main():
    for folder,p in records():
        d = p["oobb_details"]
        if d["kind"]=="gland":
            insert(folder,d)
        elif d["kind"]!="end_cap":
            stack(folder,d)
        print(folder.name,flush=True)


if __name__=="__main__":
    main()
