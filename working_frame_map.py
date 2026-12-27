"""Mark the two screw diagonals on an orthographic view of the actual frame."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import trimesh
from working_render import render,COLORS,stage_for


def diagram(folder,d):
    target = stage_for(folder)/"raw/face.png"
    frame = trimesh.load_mesh(folder/"part_1/3dpr.stl")
    render(target,[(frame,COLORS["teal"],0)],(0,0,1),720)
    page = Image.new("RGB",(1440,880),"#f6f4ef")
    draw = ImageDraw.Draw(page)
    ink = "#193d3d"
    def font(size,bold=False):
        path = Path("C:/Windows/Fonts")/("segoeuib.ttf" if bold else "segoeui.ttf")
        return ImageFont.truetype(str(path),size) if path.exists() else ImageFont.load_default(size=size)

    with Image.open(target) as picture:
        page.paste(picture,(48,80),picture)
    a,b = "#a4440d","#294488"
    def badge(x,y,text,color):
        draw.ellipse((x-22,y-22,x+22,y+22),fill=color)
        draw.text((x,y-2),text,anchor="mm",fill="white",font=font(26,True))

    scale = 720*.94/(15*d["width"]-1)
    for i in (-1,1):
        for j in (-1,1):
            label,color = ("A",a) if i!=j else ("B",b)
            x = 408+i*scale*(d["width"]-2)*7.5
            y = 440-j*scale*(d["height"]-1)*7.5
            radius = scale*(4.2 if i!=j else 2.6)
            draw.ellipse((x-radius,y-radius,x+radius,y+radius),outline=color,width=4)
            draw.line([(x,y-j*radius),(x,y-j*108)],fill=color,width=4)
            badge(x,y-j*108,label,color)
    draw.text((815,105),"Cover side",fill=ink,font=font(48,True))
    draw.text((817,179),f"{15*d['width']-1} x {15*d['height']-1} mm   /   {d['depth']} mm deep",fill=ink,font=font(28))
    draw.line((818,255,1370,255),fill="#b9c9c4",width=2)
    for label,color,y,heading,body in (
        ("A",a,330,"Frame to base","Drive two screws through the deep\nwells into nuts behind the base."),
        ("B",b,530,"Cover to frame","Slide nuts in from the cavity. Fit two\nscrews through the separate cover.")):
        badge(840,y,label,color)
        draw.text((885,y-24),heading,font=font(30,True),fill=color)
        draw.multiline_text((818,y+35),body,font=font(26),fill=ink,spacing=9)
    draw.line((818,695,1370,695),fill="#b9c9c4",width=2)
    draw.multiline_text((818,724),"Test the screw reach and nut fit\nbefore mounting.",font=font(25),fill=ink,spacing=7)
    page.quantize(colors=192,dither=Image.Dither.NONE).save(folder/"fasteners.png")
