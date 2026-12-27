"""Wire storage cases, spacing frames and split inserts."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent
FAMILY = "oomlout_oobb_organizing_electrical_wire"
PROJECT = FAMILY+"_wall_mount_wire_shortener"
URL = "https://github.com/oomlout/"+PROJECT


def fields(d):
    descriptor = f"{d['kind']}_{d['width']}_width_{d['height']}_height_{d['depth']}_mm_depth"
    extra = (f"{d['diameter']:g}_id_{d['outside']}_od" if d["kind"]=="gland"
             else f"{d['diameter']:g}_wire_diameter_{d['count']}_wire_count")
    return ("project","github","oomlout",FAMILY,descriptor,extra.replace(".","_")+"_extra")


def identity(d):
    return "_".join(fields(d))


def title(d):
    if d["kind"]=="gland":
        return f"Split insert for {d['diameter']:g} mm cable"
    shape = dict(double="Double",extender="Extender",end_cap="Case")[d["kind"]]
    ports = "blank" if not d["count"] else f"pattern {d['count']}"
    return f"{shape} {d['width']} x {d['height']} / {d['depth']} mm / {ports} / {d['diameter']} mm"


def instructions(d):
    steps = []
    hardware = {}
    if d["kind"]=="gland":
        steps.append(dict(title="Seat the cable",add=["lower"],
                          action="Set the first half groove up. Rest the cable along the channel. Leave the flat split faces clear."))
        steps.append(dict(title="Match the flanges",add=["upper"],
                          action="Align the two tongues and both collars. Close around the cable and test the barrel in an 8 mm case entry before fixing the cover."))
    elif d["kind"]=="end_cap":
        length = d["depth"]
        hardware["nut"] = dict(source="nut",quantity=4,name="M3 nut")
        hardware["wall"] = dict(source="support",quantity=4,name="Support screw (example)")
        hardware["bolt"] = dict(source=f"bolt{length}",quantity=4,name=f"M3 x {length} countersunk")
        routing = "Keep the seams clear. This blank pair has no external cable route."
        if d["count"]:
            routing = "Lay the cable in the matching grooves. Keep slack clear of the screw holes and rim."
            if d["count"]==4 and d["width"]==7:
                routing = "Use only the inner two grooves. The outer scallops end in the rails."
        steps.append(dict(title="Load the rear pockets",add=["base","nut"],
                          action="Press four M3 nuts flush into the rear hex pockets. Hold them in place as you turn the base over."))
        steps.append(dict(title="Fix the base",add=["wall"],
                          action="Pick fixings to suit the support. Use the four inner countersunk seats. Seat each head flush so the cover can meet the rails."))
        steps.append(dict(title="Lower the cover",add=["cover"],
                          action=routing+" Lower the cover with the cavity facing the base."))
        steps.append(dict(title="Close the case",add=["bolt"],
                          action=f"Test the {length} mm screw reach first. Check thread engagement and rear clearance. Start all four screws and tighten evenly."))
    else:
        steps.append(dict(title="Orient the frame",add=["frame"],
                          action="Check the diagonal deep screw wells face the cover. Test fit a matching end cap pair separately."))
    return dict(hardware=hardware,steps=steps)


def definition(path):
    d = yaml.safe_load(path.read_bytes())
    kind = d["kind"]
    if kind not in ("double","extender","gland","end_cap") or path.parent.name!=identity(d):
        raise ValueError(path)
    if kind=="gland":
        if (d["width"],d["height"],d["depth"],d["outside"])!=(1,1,12,8) or not 0<d["diameter"]<7:
            raise ValueError(path)
        roles,names = ["lower","upper"],["Lower half","Upper half"]
    else:
        if ((d["width"],d["height"]) not in ((5,5),(7,3)) or d["depth"] not in (12,25,60,120)
                or d["count"] not in (0,1,4) or d["diameter"] not in (4,8)):
            raise ValueError(path)
        roles,names = (["base","cover"],["Wall base","Cover"]) if kind=="end_cap" else (["frame"],["Spacer frame"])
    pieces = d["printed_pieces"]
    if len(pieces)!=len(roles):
        raise ValueError(path)
    for i,(role,name,spec) in enumerate(zip(roles,names,pieces),1):
        if spec!=dict(index=i,role=role,quantity=1,slot=1,plate=1) or type(spec["index"])!=int:
            raise ValueError(path)
        spec.update(name=name,source=f"part_{i}/3dpr")
    segments = fields(d)
    item = dict(name=kind,classification="project",type="github",size="oomlout",color=FAMILY,
                description_main=segments[4],description_extra=segments[5],manufacturer="",part_number="",
                width=d["width"],height=d["height"],depth=d["depth"],thickness=d["depth"],
                full_rotations=[0,0,0],full_shift=[0,0,0],oobb_details=d,assembly_details=instructions(d))
    for i,segment in enumerate(segments,1):
        item[f"taxonomy_{i}"] = segment
    return item


def definitions(**kwargs):
    kwargs.setdefault("root",ROOT)
    kwargs.setdefault("filter","")
    parts = []
    for p in sorted((Path(kwargs["root"])/"config/part_details").glob("*/working.yaml")):
        if kwargs["filter"] in p.parent.name:
            parts.append(definition(p))
    if not parts:
        raise ValueError(f"No matching mount for {kwargs['filter']!r}")
    return parts
