"""Point taxonomy paths to one canonical download and refresh changed legacy geometry."""
from pathlib import Path
import shutil

from PIL import Image
from catalogue import ROOT,records
from working_oomp import write_text
from working_render import stage_for
from working_scad import digest


def leaf(p):
    return ROOT/"navigation_oobb"/Path(*(p[f"taxonomy_{i}"] for i in range(1,7)))


def legacy(p):
    d = p["oobb_details"]
    if d["kind"]=="gland":
        return []
    old = ROOT/"navigation_oobb"/("name_"+d["kind"])/f"width_{d['width']}"/f"height_{d['height']}"
    old = old/f"thickness_{d['depth']}"/f"wire_count_{d['count']}"/f"wire_diameter_{d['diameter']}"
    return [old,ROOT/"scad_output"/(p["description_main"]+"_"+p["description_extra"])]


def main(**kwargs):
    selected = kwargs.get("filter","")
    for folder,p in records(ROOT,selected):
        path = leaf(p)
        prefix = "../"*len(path.relative_to(ROOT).parts)
        write_text(path/"oomp_id.txt",folder.name+"\n")
        write_text(path/"README.md",f'# {p["name_proper"]}\n\n[Print guide and downloads]({prefix}parts/{folder.name}/)\n')
        targets = [other for other in legacy(p) if other.is_dir()]
        changed = [dest for dest in targets if not (dest/"3dpr.stl").exists() or digest(dest/"3dpr.stl")!=digest(folder/"3dpr.stl")]
        if changed or not (folder/"3dpr.png").exists() or p["oobb_details"]["kind"]=="gland":
            with Image.open(stage_for(folder)/"raw/book_cover.png") as image:
                image.save(folder/"3dpr.png")
                for n in (140,300,600,1000):
                    image.resize((n,n),Image.Resampling.LANCZOS).save(folder/f"3dpr_{n}.png")
        for dest in changed:
            for file in folder.glob("3dpr*"):
                if file.name!="3dpr_presentation.png":
                    shutil.copyfile(file,dest/file.name)
    if not selected:
        write_text(ROOT/"navigation_oobb/README.md",
                   "# Wall wire shorteners\n\n[Size picker](../readme.md) | [Full taxonomy](project/github/oomlout/oomlout_oobb_organizing_electrical_wire/)\n")


if __name__=="__main__":
    main()
