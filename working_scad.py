"""Regenerate the original layouts and align each printable component on Z zero."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(d,index=0):
    values = dict(part=index,kind=d["kind"],width=d["width"],height=d["height"],depth=d["depth"],
                  diameter=d["diameter"],outside=d.get("outside",8),count=d.get("count",1))
    return "".join(f"{k} = {json.dumps(v)};\n" for k,v in values.items())+"\n"+(ROOT/"source_file/case.scad").read_text(encoding="utf-8")


def compile_mesh(code):
    exe = os.getenv("OPENSCAD_EXE") or shutil.which("openscad") or "C:/Program Files/OpenSCAD (Nightly)/openscad.exe"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"part.scad").write_text(code,encoding="utf-8")
        cmd = [exe,"--hardwarnings","--export-format","binstl","-o","part.stl","part.scad"]
        result = subprocess.run(cmd,cwd=root,capture_output=True,timeout=75,
                                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if result.returncode or b"ERROR:" in result.stderr or b"WARNING:" in result.stderr:
            raise RuntimeError(result.stderr.decode(errors="replace")[-550:])
        mesh = trimesh.load_mesh(root/"part.stl")
        if not mesh.is_volume:
            mesh.update_faces(mesh.area_faces>0)
            mesh.remove_unreferenced_vertices()
        if not mesh.is_volume:
            raise ValueError("OpenSCAD produced an open mesh")
        return mesh


def pieces(mesh,d):
    count = 2 if d["kind"] in ("end_cap","gland") else 1
    if mesh.body_count!=count or not mesh.is_volume:
        raise ValueError(f"Expected {count} bodies, found {mesh.body_count}")
    parts = sorted(mesh.split(only_watertight=False),key=lambda m:m.bounds[0,0])
    if len(parts)!=count:
        raise ValueError("Disconnected faces")
    for i,part in enumerate(parts):
        part.apply_translation([-i*(d["width"]+1)*15,0,0])
        if d["kind"]=="gland":
            part.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
        else:
            part.apply_translation([0,0,d["depth"]/2])
        if not part.is_volume or abs(part.bounds[0,2])>.0001:
            raise ValueError(part.bounds)
    return parts


def compare(a,b):
    if (a.euler_number!=b.euler_number or not np.allclose(a.bounds,b.bounds,atol=.001)
            or not np.isclose(a.volume,b.volume,rtol=.0001) or not np.isclose(a.area,b.area,rtol=.0001)):
        raise ValueError((a.euler_number,b.euler_number,round(a.volume-b.volume,4),round(a.area-b.area,4),a.bounds,b.bounds))



def main(**kwargs):
    from catalogue import records
    from working_oomp import write_text
    kwargs.setdefault("filter","")
    kwargs.setdefault("workers",3)
    kwargs.setdefault("rebuild_stl",False)
    production = json.loads((ROOT/"config/production.json").read_bytes())

    def make(record):
        folder,p = record
        d = p["oobb_details"]
        code = source(d)
        file = folder/"3dpr.stl"
        hashes = production.get(folder.name,{})
        reuse = (file.exists() and hashes.get("stl")==digest(file)
                 and hashes.get("scad")==hashlib.sha256(code.encode()).hexdigest())
        if reuse:
            mesh = trimesh.load_mesh(file)
            if kwargs["rebuild_stl"]:
                compare(mesh,compile_mesh(code))
        else:
            mesh = compile_mesh(code)
            mesh.export(file)
        write_text(folder/"3dpr.scad",code)
        for spec,part in zip(d["printed_pieces"],pieces(mesh,d),strict=True):
            out = folder/spec["source"]
            write_text(out.with_suffix(".scad"),source(d,spec["index"]))
            part.export(out.with_suffix(".stl"))

    with ThreadPoolExecutor(max_workers=kwargs["workers"]) as pool:
        list(pool.map(make,records(ROOT,kwargs["filter"])))


if __name__=="__main__":
    main()
