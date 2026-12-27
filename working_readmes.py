"""Generate the illustrated picker and each print guide from the same definitions."""
import csv
import io
from catalogue import ROOT,records
from working_populate import PROJECT,identity,title,URL
from working_oomp import write_text
from working_assembly import notes,print_note,sample,NOTICE

RAW = f"https://raw.githubusercontent.com/oomlout/{PROJECT}/main/parts"


def companion(d):
    pattern = d["count"]
    if pattern==1 and d["depth"]>12:
        pattern = 0
    return identity(dict(d,kind="end_cap",count=pattern,depth=12))


def routes(d):
    if d["kind"]=="gland":
        return 1
    if d["count"]==4 and d["height"]==3:
        return 2
    return d["count"]


def frame_note(d):
    if not d["count"]:
        return "Solid side walls. The two diameter labels and both frame names select the same blank geometry."
    if d["count"]==1:
        if d["depth"]==12:
            return ("The bore centre lies 1.5 mm below the lower face. This leaves only a shallow notch. "
                    "Try a smaller cable against a matching grooved base. Both frame names give this same print.")
        return (f"Both names give one identical pair of ports, {d['depth']/2-7.5:g} mm above the base rim. "
                "Thread the lead before closing. Check the plug can pass through.")
    faces = "both rims" if d["kind"]=="double" else "the base rim only"
    return f"Grooves on {faces}. "+notes(d)


def row(p):
    d = p["oobb_details"]
    key = p["id"]
    insert = d["kind"]=="gland"
    book = len(d["printed_pieces"])==2
    return dict(id=key,style=d["kind"],pieces=len(d["printed_pieces"]),
                width_mm="" if insert else 15*d["width"]-1,height_mm="" if insert else 15*d["height"]-1,
                depth_mm="" if insert else d["depth"],pattern=d.get("count",""),routes_per_level=routes(d),
                nominal_diameter_mm=d["diameter"],insert_bore_mm=d["diameter"]+.25 if insert else "",
                notes=notes(d) if book else frame_note(d),guide=p["link_github"],
                stl=f"{RAW}/{key}/3dpr.stl",project=f"{RAW}/{key}/working.3mf",
                pdf=f"{RAW}/{key}/assembly/assembly_instructions.pdf" if book else "",
                offline=f"{RAW}/{key}/assembly/assembly_instructions.html" if book else "")


def csv_text(items):
    stream = io.StringIO()
    writer = csv.DictWriter(stream,fieldnames=list(row(items[0][1])),lineterminator="\n")
    writer.writeheader()
    for _,p in items:
        writer.writerow(row(p))
    return stream.getvalue()


def frame_fit(d):
    reach = (12+d["depth"])/2
    return f"""## Trial fit with separate caps

![Cover side with both screw diagonals marked](fasteners.png)

[Matching 12 mm cap pair]({URL}/tree/main/parts/{companion(d)}) adds 6 mm at each end for a total of {12+d['depth']} mm. The frame replaces the direct four-screw joint in the cap guide. The cap hardware list applies to the pair on its own.

1. Put the deep screw wells toward the cover. Match the outline and check the cable exits. Leave unused openings clear.
2. Fit two M3 nuts behind the base on the diagonal aligned with the deep wells. Use the separate inner seats for support fixings. Check that their heads sit flush.
3. Slide two M3 nuts from the cavity into the opposite diagonal pockets in the frame. Check that the nuts line up with the through holes.
4. Fasten the frame to the base with two countersunk M3 screws through the deep wells. Route the cable if applicable and attach the cover to the other diagonal with two M3 screws.

The nominal distance from the recessed screw seat to the back of this base is {reach:g} mm. Check actual screw reach, nut engagement and rear clearance on a loose test stack before mounting. Check that a long driver can reach the recessed heads."""


def guide(p):
    d = p["oobb_details"]
    key = p["id"]
    record = row(p)
    parts = d["printed_pieces"]
    intro = f"{record['width_mm']} x {record['height_mm']} mm outside, {d['depth']} mm deep."
    if d["kind"]=="gland":
        intro = "15 mm overall length. The 12 mm taxonomy field reflects the flange diameter."
    text = f"""# {title(d)}

[Size picker]({URL}#choose-a-print) | [Print project](working.3mf) | [Layout STL](3dpr.stl) | [OpenSCAD](3dpr.scad) | [Label](label_oomp.svg)

![{title(d)}](3dpr_presentation.png)

{intro} {record['notes']}

## Print one plate

{print_note(d)} Use the separate STL files below for bed-aligned pieces.

| Piece | Quantity | Files |
| --- | --- | --- |
"""
    for spec in parts:
        idx = spec["index"]
        text += f"| [{spec['name']}](part_{idx}/) | 1 | [STL](part_{idx}/3dpr.stl) / [CAD](part_{idx}/3dpr.scad) |\n"
    if len(parts)==1:
        text += "\n"+frame_fit(d)
    else:
        text += f"""
## Assembly

[Illustrated PDF](assembly/assembly_instructions.pdf) | [Save offline viewer]({record['offline']}) | [Parts list](assembly/parts.csv) | [All pages](assembly/contact_sheet.png)

{sample(d)}

"""
        for hardware in p["assembly_details"]["hardware"].values():
            text += f"- {hardware['quantity']} x {hardware['name']}\n"
        if d["kind"]=="end_cap":
            x,y = (d["width"]-4)*7.5,(d["height"]-1)*7.5
            text += f"\nSupport holes are {2*x:g} x {2*y:g} mm apart. The screws must pass through {d['depth']/2:g} mm of base before reaching the support. Check availability of long M3 screws before printing.\n"
        text += "\n"
        for i,step in enumerate(p["assembly_details"]["steps"],1):
            text += f"{i}. **{step['title']}**. {step['action']}\n"
    return text+f"\n\n{NOTICE} Check bend clearance with a loose lead. This organizer provides no rated electrical protection.\n"


def selector(items):
    groups = ("end_cap","extender","double","gland")
    labels = ("Case pairs","Extender frames","Double frames","Split inserts")
    counts = [sum(p["oobb_details"]["kind"]==k for _,p in items) for k in groups]
    example = next(f for f,p in items if "end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_" in f.name)
    text = f"""# Wall-mounted wire shorteners

Store spare cable in a hollow case on a flat support. Start with a **case pair**. For a winding post see the [inline wire shortener](https://github.com/oomlout/oobb_part_holder_electronic_wire_shortener_organize_version_5).

[![Open the 74 mm square case](parts/{example.name}/3dpr_presentation.png)](parts/{example.name}/)

[Example assembly PDF](parts/{example.name}/assembly/assembly_instructions.pdf) | [Measurements and downloads](sizes.csv) | [Combined 3MF projects](output/main/README.md) | [Rebuild](CATALOGUE_BUILD.md)

## Choose a print

- [{counts[0]} case pairs](#case-pairs) include a wall base and cover. Allow for two 1.5 mm floors. Check closure screw availability before printing deep cases.
- [{counts[1]} extenders](#extender-frames) and [{counts[2]} doubles](#double-frames) each print one open frame. Each guide links a separate cap pair. The four-entry double has grooves on both rims. The extender has them on the base rim. Blank and one-entry versions are identical across both names.
- [{counts[3]} split inserts](#split-inserts) fit around a cable for a trial fit in an 8 mm port.

**Pattern 0** has no entries. Both diameter options give identical geometry. **Pattern 1** has offset entries on the 74 x 74 mm square and opposing entries on the 104 x 44 mm rectangle. The 12 mm frames have shallow notches.

**Pattern 4** gives four routes on the square and two on the rectangle. The outer scallops on the rectangle stop in the rails. At 8 mm nominal, a straight 7.5 mm jacket hits the rail on both shapes. The illustrated cases use 6 mm examples for that pattern.

Each row links to the actual print files. Save the HTML viewer and open it locally for offline instructions, PDF and parts list. Indexed short links depend on the OOMP redirect service.

{NOTICE}

"""
    for kind,label in zip(groups,labels):
        text += f"## {label}\n\n"
        text += "| Design | Outside (mm) | Depth (mm) | Routes per level | Downloads |\n| --- | --- | --- | --- | --- |\n"
        def order(item):
            d = item[1]["oobb_details"]
            return (d["width"],d["depth"],d.get("count",0),d["diameter"])
        for f,p in sorted(items,key=order):
            d = p["oobb_details"]
            if d["kind"]!=kind:
                continue
            r = row(p)
            size = f"{r['width_mm']} x {r['height_mm']}" if kind!="gland" else "7.5 barrel"
            links = f"[3MF]({r['project']}) / [STL]({r['stl']})"
            if r["pdf"]:
                links += f" / [PDF](parts/{f.name}/assembly/assembly_instructions.pdf) / [HTML]({r['offline']})"
            text += f"| [{title(d)}](parts/{f.name}/) | {size} | {r['depth_mm'] or '15 long'} | {routes(d)} | {links} |\n"
        text += "\n"
    return text.rstrip()+"\n"


def main(**kwargs):
    selected = kwargs.get("filter","")
    items = records(ROOT,selected)
    for f,p in items:
        write_text(f/"README.md",guide(p))
        if p["oobb_details"]["kind"]=="gland" and p["oobb_details"]["diameter"]==4:
            old = f.parent/(f.name.split("_depth_")[0]+"_depth_{id}_id_{od}_od_extra")
            if old.exists():
                write_text(old/"README.md",f"# Historical insert\n\nThis placeholder used the 4 mm setting. [Open the matched halves](../{f.name}/) or [choose another bore](../../readme.md#split-inserts).\n")
    if not selected:
        write_text(ROOT/"readme.md",selector(items))
        write_text(ROOT/"sizes.csv",csv_text(items))


if __name__=="__main__":
    main()
