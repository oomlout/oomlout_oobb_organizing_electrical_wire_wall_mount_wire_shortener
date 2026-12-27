"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "project_github_oomlout_oomlout_oobb_organizing_electrical_wire_end_cap_5_width_5_height_25_mm_depth_4_wire_diameter_1_wire_count_extra"


def arrange(**kwargs):
    bench(220,pad=False)
    for role,x in (("base",-45),("wire",-45),("cover",45)):
        mesh(ROOT/"build/showcase"/(role+".stl"),"wire" if role=="wire" else "teal",(x,0,0))
    mesh(ROOT/"build/showcase/base.stl",pos=(45,0,0))
    for x in (-22.5,22.5):
        for y in (-30,30):
            hardware("nut3",(x-45,y,0))
            hardware("cs25",(x+45,y,25),shade="black")
    cable("Incoming cable","wire",[(-91.5,-15,12.5),(-106,-15,12.5),(-135,-45,3)],1.7)
    camera(235,(0,0,9),(.41,-1.4,1.55))
