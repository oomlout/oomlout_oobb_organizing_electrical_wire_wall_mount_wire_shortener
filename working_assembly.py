"""Publish labelled print leaves, landscape A4 books and self-contained viewers."""
import csv
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import yaml
from PIL import Image,ImageDraw,ImageFont

from catalogue import ROOT,records
from components.wire_assembly import assembly_booklet,assembly_viewer
from working_populate import URL,title
from working_fit import check,wire_size
from working_render import stage_for,TOOLS
from working_printed_pieces import describe,write_exports,book_part,digest
from working_oomp import write_text

NOTICE = "AI-generated CAD illustrations. Physical fit and load capacity are untested."


def notes(d):
    if d["kind"]=="gland":
        return (f"The bore is {d['diameter']+.25:g} mm. Test the 7.5 mm barrel and 4.25 mm gap across the wall. "
                "The tongue must clear the rail. This is a loose split insert, without a seal or strain relief.")
    if d["count"]==0:
        return "Blank walls. The 4 and 8 mm labels select identical parts. Use this pair alone for closed storage or test a separate ported frame."
    if d["count"]==1:
        position = "The ports are offset across opposite walls." if d["width"]==5 else "The ports face each other."
        return f"{position} Check the {d['diameter']} mm channel and the bend area with your actual cable."
    narrow = d["width"]==7
    count = "Only the middle two routes reach the cavity." if narrow else "All four routes reach the cavity."
    rail = "At 8 mm nominal, a 7.5 mm jacket hits the inner rail. Test a smaller cable." if d["diameter"]==8 else "Test the 4 mm openings for print variation."
    return count+" "+rail


def print_note(d):
    if d["kind"]=="gland":
        return "Print both halves split face down. Check bridging in the bore. The two halves need an external holder to stay together."
    if d["kind"]!="end_cap":
        return "Print one open spacer on its broad rim. Inspect the nut slots and side openings for bridging."
    return "Print both cavities up. Clear the nut pockets and screw passages. Test screw reach before mounting."


def sample(d):
    size = wire_size(d)
    return f"Orange shows a {size:g} mm example cable." if size else "No cable shown."


def prepare_pieces(folder,p,raw):
    d = p["oobb_details"]
    steps = p["assembly_details"]["steps"]
    specs = []
    for piece in d["printed_pieces"]:
        number, = [i for i,step in enumerate(steps,1) if piece["role"] in step["add"]]
        specs.append(dict(piece,step=number))
    rows = describe(folder,specs)
    for row in rows:
        leaf = folder/row["folder"]
        with Image.open(raw/f"part_{row['role']}.png") as picture:
            picture.thumbnail((320,320),Image.Resampling.LANCZOS)
            picture.save(leaf/"3dpr.png")
        row.update(quantity=1,plate=1,filament=1,usage=print_note(d))
        for ext in ("png","stl","scad"):
            row[ext+"_sha256"] = digest(leaf/("3dpr."+ext))
        write_text(leaf/"piece.yaml",yaml.safe_dump(row,sort_keys=False))
    return write_exports(folder,rows)


def inventory(p,rows):
    hardware = json.loads((ROOT/"source_file/hardware.json").read_bytes())
    items = {}
    for row in rows:
        item = book_part(row,URL)
        item.update(md5=p["md5"],plate=1,step=row["step"],bip_url=row["links"]["bip"],
                    md5_url=row["links"]["md5"],oomp_url=row["links"]["oomp"])
        items[row["role"]] = item
    for key,spec in p["assembly_details"]["hardware"].items():
        item = dict(hardware.get(spec["source"],dict(id=spec["source"])),key=key,name=spec["name"],quantity=spec["quantity"])
        if "short_url" in item:
            item["short_label"] = item["short_url"].removeprefix("https://")
        items[key] = item
    steps = []
    added = []
    for i,step in enumerate(p["assembly_details"]["steps"],1):
        loose = {}
        for key in step["add"]:
            if items[key].setdefault("step",i)!=i:
                raise ValueError(key)
            loose[key] = items[key]["quantity"]
            added.append(key)
        steps.append(dict(step,key=f"step_{i:02d}",number=i,loose_parts=loose))
    if sorted(added)!=sorted(items):
        raise ValueError(f"Assembly inventory mismatch at {p['id']}")
    return items,steps


def sheet(folder,raw,d):
    page = Image.new("RGB",(1440,808),"#f6f4ef")
    draw = ImageDraw.Draw(page)
    ink = "#243a3b"
    def face(size):
        file = Path("C:/Windows/Fonts/segoeui.ttf")
        return ImageFont.truetype(str(file),size) if file.exists() else ImageFont.load_default(size=size)
    draw.text((38,18),title(d),fill=ink,font=face(30))
    labels = ("Assembled","Open view") if len(d["printed_pieces"])==2 else ("Cover side","Base side")
    for i,(key,label) in enumerate(zip(("book_cover","routing"),labels)):
        with Image.open(raw/(key+".png")) as picture:
            picture = picture.convert("RGBA")
            picture.thumbnail((630,630),Image.Resampling.LANCZOS)
            page.paste(picture,(i*720+(720-picture.width)//2,375-picture.height//2),picture)
        draw.text((38+i*720,690),label,fill=ink,font=face(25))
    draw.text((38,752),((sample(d)+" ") if len(d["printed_pieces"])==2 else "")+NOTICE,fill="#465f5c",font=face(20))
    page.save(folder/"3dpr_presentation.png")


def publish(item):
    folder,p = item
    d = p["oobb_details"]
    gland = d["kind"]=="gland"
    output = folder/"assembly"
    raw = stage_for(folder)/"raw"
    rows = prepare_pieces(folder,p,raw)
    if len(rows)==1:
        from working_frame_map import diagram
        diagram(folder,d)
        sheet(folder,raw,d)
        return folder.name
    output.mkdir(exist_ok=True)
    items,steps = inventory(p,rows)
    fields = ["part","quantity","identity","md5","md5_6_alpha","short_url","identity_source",
              "index","plate","step","bip_url","md5_url","oomp_url","key"]
    with (output/"parts.csv").open("w",newline="",encoding="utf-8") as stream:
        writer = csv.DictWriter(stream,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
        writer.writeheader()
        for obj in items.values():
            writer.writerow(dict(obj,part=obj["name"],identity=obj["id"]))
    details = [print_note(d),notes(d)]
    details.extend(f"{step['number']}. {step['action']}" for step in steps)
    if not gland:
        details.append("Support fixings must reach past the base. Select their length and thread for the support.")
    details.append(sample(d)+" "+NOTICE)
    book = dict(cover_title="Split cable insert" if gland else "Wall wire shortener",cover_subtitle=title(d),
                logo_svg="source_file/oomlout_logo_unshaded_original.svg",logo_symbol_subpaths=3,
                project_url=URL,project_name=p["id"],holder_url=p["link_github"],
                details_title="Fitting the split insert" if gland else "Mount the base before closing the case",
                details=details,parts_title="Parts",summary_title="Printed parts",hardware_title="Hardware",
                rear_caption="Match the flanges" if gland else "Rear face with nuts seated",
                front_caption="Cable in the open half" if gland else "Interior with the cover off",
                summary_step=True,summary_view="book_cover",signature_pages=4,
                viewer_layout="a4-landscape-four-step",viewer_start="page-01")
    data = dict(style=json.loads((TOOLS/"style.json").read_bytes()),parts=items,steps=steps,
                printed_keys=[r["role"] for r in rows],configuration_title=title(d),
                physical_item_count=sum(p["quantity"] for p in items.values()),book=book,
                intersections_mm3=check(folder,d),sample_cable_mm=wire_size(d),
                source_sha256={key:digest(folder/key) for key in
                               ("3dpr.stl","part_1/3dpr.stl","part_2/3dpr.stl","working.3mf")})
    assembly_booklet.publish(output=output,data=data,raw=raw)
    assembly_booklet.review_outputs(output=output,data=data)
    assembly_viewer.publish(output=output,data=data)
    sheet(folder,raw,d)
    return folder.name


def main(**kwargs):
    kwargs.setdefault("workers",2)
    items = records(ROOT,kwargs.get("filter",""))
    with ProcessPoolExecutor(max_workers=min(3,kwargs["workers"])) as pool:
        for i,name in enumerate(pool.map(publish,items),1):
            print(f"Assembly {i}/{len(items)} {name}",flush=True)


if __name__=="__main__":
    main()
