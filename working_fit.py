"""Fit the real print meshes and simplified, unthreaded hardware in millimetres."""
from itertools import combinations
import numpy as np
import trimesh



def screw(length,head_depth,head_radius):
    profile = [[0,-length],[1.5,-length],[1.5,-head_depth],[head_radius,0],[0,0]]
    return trimesh.creation.revolve(profile,sections=36)


def nut():
    outer = trimesh.creation.cylinder(5.5/np.sqrt(3),2.4,sections=6)
    hole = trimesh.creation.cylinder(1.56,4,sections=36)
    return trimesh.boolean.difference([outer,hole],engine="manifold").apply_translation([0,0,1.2])


def wire_size(d):
    if d["kind"]=="gland":
        return d["diameter"]
    if d["count"]==0:
        return 0
    return min(d["diameter"]-.5,6 if d["count"]==4 else 8)


def examples(d):
    z = d["depth"]/2
    radius = wire_size(d)/2
    if d["kind"]=="gland":
        return trimesh.creation.cylinder(radius,segment=[[0,-16,z],[0,16,z]])
    wires = []
    half = d["width"]*7.5+9
    if d["count"]==1 and d["width"]==5:
        # A curved example path enters both diagonal ports along X.
        layers = np.linspace(-half,half,81)
        t = np.linspace(0,np.pi*2,32,endpoint=False)
        vertices,faces = [],[]
        for i,x in enumerate(layers):
            arg = np.clip(x/27,-1,1)*np.pi/2
            y = 15*np.sin(arg)
            a = np.arctan(15*np.cos(arg)*np.pi/54)
            for j,theta in enumerate(t):
                vertices.append([x-radius*np.cos(theta)*np.sin(a),y+radius*np.cos(theta)*np.cos(a),z+radius*np.sin(theta)])
                if i:
                    k,l = i*32+j,i*32+(j+1)%32
                    faces.extend([[k-32,l-32,k],[k,l-32,l]])
        last = len(vertices)-32
        for j in range(1,31):
            faces.extend([[0,j+1,j],[last,last+j,last+j+1]])
        tube = trimesh.Trimesh(vertices,faces)
        assert tube.is_volume
        return tube
    rows = [0] if d["count"]==1 else ([-7.5,7.5] if d["width"]==7 else [-22.5,-7.5,7.5,22.5])
    for y in rows:
        wires.append(trimesh.creation.cylinder(radius,segment=[[-half,y,z],[half,y,z]]))
    return trimesh.util.concatenate(wires)


def fitted(folder,d):
    z = d["depth"]
    back = trimesh.load_mesh(folder/"part_1/3dpr.stl")
    if len(d["printed_pieces"])==1:
        return dict(frame=back),{}
    front = trimesh.load_mesh(folder/"part_2/3dpr.stl")
    turn = np.diag([1,-1,-1,1])
    if d["kind"]=="gland":
        back.apply_transform(turn).apply_translation([0,0,z/2])
        front.apply_translation([0,0,z/2])
        return dict(lower=back,upper=front,wire=examples(d)),{}
    front.apply_transform(turn).apply_translation([0,0,z])
    x,y = (d["width"]-2)*7.5,(d["height"]-1)*7.5
    points = dict(wall=[(i*(x-15),j*y,z/2) for i in (-1,1) for j in (-1,1)],
                  bolt=[(i*x,j*y,z) for i in (-1,1) for j in (-1,1)],
                  nut=[(i*x,j*y,0) for i in (-1,1) for j in (-1,1)])
    meshes = dict(base=back,cover=front,nut=nut(),bolt=screw(z,1.6,3),wall=screw(z/2+10,2.3,3))
    if d["count"]:
        meshes["wire"] = examples(d)
    return meshes,points


def group(mesh,name,locs):
    return trimesh.util.concatenate([mesh.copy().apply_translation(point) for point in locs])


def check(folder,d):
    meshes,points = fitted(folder,d)
    for name,locs in points.items():
        meshes[name] = group(meshes[name],name,locs)
    checks = {}
    for (key,a),(other,b) in combinations(meshes.items(),2):
        hit = trimesh.boolean.intersection([a,b],engine="manifold")
        volume = abs(float(np.einsum("ij,ij->",hit.triangles[:,0],hit.triangles_cross)/6)) if len(hit.faces) else 0
        if volume>.0002:
            raise ValueError((folder.name,key,other,volume))
        checks[f"{key}/{other}"] = volume
    return checks
