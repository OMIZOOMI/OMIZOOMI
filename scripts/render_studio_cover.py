"""Generate the original studio cover and accessible stills (macOS, Pillow).

Run from any directory: python3 scripts/render_studio_cover.py
The artwork uses project assets already stored in the profile repository.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import math

ROOT=Path(__file__).resolve().parent.parent / "assets"
W,H=1280,490
FONT=Path("/System/Library/Fonts")
def font(size, weight="regular", mono=False):
    if mono:
        return ImageFont.truetype(str(FONT/"Menlo.ttc"),size,index=0)
    return ImageFont.truetype(str(FONT/"HelveticaNeue.ttc"),size,index={"regular":0,"bold":1,"light":7,"medium":0}[weight])
def txt(d,xy,label,size,fill,weight="regular",mono=False,anchor=None):
    d.text(xy,label,font=font(size,weight,mono),fill=fill,anchor=anchor)
def tracked(d,xy,label,size,fill,spacing=2,mono=False):
    x,y=xy; f=font(size,"regular",mono)
    for c in label:
        d.text((x,y),c,font=f,fill=fill)
        x+=d.textlength(c,font=f)+spacing
def rounded_paste(dst,src,xy,r=10):
    src=src.convert("RGBA"); mask=Image.new("L",src.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,src.width-1,src.height-1),r,fill=255)
    dst.paste(src,xy,mask)

# An original, almost monochromatic studio identity: soft graphite, warm silver and a restrained mint accent.
# A fixed background means the content remains readable while only the project index moves.
bg=Image.new("RGB",(W,H)); px=bg.load()
for y in range(H):
    for x in range(W):
        # Two very broad pools of light across the graphite background.
        a=math.exp(-(((x-1010)/650)**2+((y-30)/420)**2))*8.2
        b=math.exp(-(((x-80)/700)**2+((y-460)/500)**2))*7.0
        c=(1-y/H)*2.1
        px[x,y]=(round(19+a+b+c),round(23+a*1.08+b*.81+c),round(24+a*.98+b*.61+c))
bg=bg.convert("RGBA")
d=ImageDraw.Draw(bg)
# precise inset stroke and subtle editorial rules
d.rounded_rectangle((1,1,W-2,H-2),radius=24,outline=(99,109,104,255),width=1)
d.line((56,80,W-55,80),fill="#404b48",width=1)
d.line((56,417,576,417),fill="#404b48",width=1)
# Identity mark: simple editorial bracket and studio name
d.rounded_rectangle((55,39,68,52),4,fill="#BFE6C8")
tracked(d,(83,35),"OM / PERSONAL STUDIO",15,"#C5CECA",1.7,True)
tracked(d,(642,35),"THE PROJECT INDEX",15,"#C5CECA",1.7,True)
txt(d,(1224,45),"01 — 03",15,"#A8B6AF",mono=True,anchor="rm")
# Large name, with native bold font kerning and natural tracking.
txt(d,(53,102),"Om",114,"#F3F1EA","bold")
txt(d,(51,213),"Sawkare.",105,"#F3F1EA","bold")
# compact statement, not a copy of Veyra’s headline
txt(d,(58,344),"I build software that makes",28,"#C9D2CB")
txt(d,(58,377),"complex things feel simple.",28,"#C9D2CB")
tracked(d,(56,441),"ENGINEERING   /   DESIGN   /   AI",14,"#A7B5AF",0.9,True)
# stage stack, drawn as physical file edges with no fake buttons.
for off,rectcolor,line in [(32,"#282F2E","#566760"),(16,"#303A36","#7D9285")]:
    d.rounded_rectangle((642+off,115-off,1170+off,408-off),radius=19,fill=rectcolor,outline=line,width=1)
    d.line((1114+off,121-off,1147+off,121-off),fill="#9AB0A2",width=1)
# right footer rule
d.line((643,437,1223,437),fill="#404b48",width=1)

# Actual images from the existing profile. Keep project artwork authentic.
def thumbnail(project):
    size=(478,165)
    if project==0:
        # Custom icon-led illustration of the personal workspace. Not represented as an app screenshot.
        im=Image.new("RGB",size,"#D9E0D6"); dr=ImageDraw.Draw(im)
        # understated technical notebook art with a distinct slate backdrop
        for xx in range(8,478,24):
            dr.line((xx,0,xx,165),fill="#CFD8CE",width=1)
        for yy in range(8,165,24):
            dr.line((0,yy,478,yy),fill="#CFD8CE",width=1)
        icon=Image.open(ROOT/"portfolio.png").convert("RGBA").resize((100,100),Image.Resampling.LANCZOS)
        im=im.convert("RGBA")
        rounded_paste(im,icon,(25,31),22)
        dr=ImageDraw.Draw(im)
        dr.text((148,28),"A SPACE TO",font=font(17,"bold",True),fill="#4B5D53")
        dr.text((146,54),"Explore.",font=font(46,"bold"),fill="#1B2924")
        dr.text((150,111),"3D workspace / web apps",font=font(20),fill="#4C6055")
        return im
    if project==1:
        raw=Image.open(ROOT/"veyra-home.png").convert("RGB")
        # Crop around the actual headline and preserve the original product colors.
        raw=raw.crop((340,510,2620,1370))
        return ImageOps.fit(raw,size,method=Image.Resampling.LANCZOS,centering=(.50,.38)).convert("RGBA")
    raw=Image.open(ROOT/"adobe-report.webp").convert("RGB")
    raw=raw.crop((25,115,1175,520))
    return ImageOps.fit(raw,size,method=Image.Resampling.LANCZOS,centering=(.5,.5)).convert("RGBA")

items=[
 ("01 / INTERACTIVE WEB","Interactive 3D Portfolio","A personal website built to explore.","portfolio.png","#9CBDA4"),
 ("02 / SOFTWARE QA","Veyra","Evidence-first website investigations.","veyra.png","#A5B6D5"),
 ("03 / APPLIED AI","Adobe Hackathon","Four analyses. One evidence-backed report.","adobe-brand-audit.png","#D8BFA3"),
]
def make_card(i):
    tag,title,subtitle,icon_name,accent=items[i]
    w,h=528,298
    im=Image.new("RGBA",(w,h),(0,0,0,0))
    dr=ImageDraw.Draw(im)
    dr.rounded_rectangle((0,0,w-1,h-1),radius=19,fill="#F3F2EC",outline="#D9DDD5",width=1)
    dr.rounded_rectangle((11,11,w-12,h-12),radius=13,outline="#E0E2D9",width=1)
    # graphically separated header
    dr.rounded_rectangle((24,20,35,31),3,fill=accent)
    tracked(dr,(44,17),tag,14,"#51615A",0.4,True)
    icon=Image.open(ROOT/icon_name).convert("RGBA").resize((29,29),Image.Resampling.LANCZOS)
    rounded_paste(im,icon,(472,13),7)
    rounded_paste(im,thumbnail(i),(25,51),10)
    dr=ImageDraw.Draw(im)
    txt(dr,(25,222),title,31,"#15221D","bold")
    txt(dr,(26,261),subtitle,19,"#52615A")
    return im
cards=[make_card(i) for i in range(3)]
# soft, restrained depth behind the card stack, fixed for GIF compression.
shadow=Image.new("RGBA",(W,H)); ImageDraw.Draw(shadow).rounded_rectangle((648,129,1172,415),22,fill=(0,0,0,115))
shadow=shadow.filter(ImageFilter.GaussianBlur(19))
bg=Image.alpha_composite(bg,shadow)
def place(im,card,x,y,scale,opacity):
    if opacity<=0:return
    if scale!=1:card=card.resize((round(card.width*scale),round(card.height*scale)),Image.Resampling.LANCZOS)
    if opacity<1:
        card=card.copy();card.putalpha(card.getchannel("A").point(lambda a:round(a*opacity)))
    im.alpha_composite(card,(round(x),round(y)))
def frame(i,t=0):
    # The index glides between folios, resting longer than it moves.
    j=(i+1)%3
    e=t*t*(3-2*t)
    scene=bg.copy()
    if t==0:
        place(scene,cards[i],642,115,1,1)
    elif t==1:
        place(scene,cards[j],642,115,1,1)
    else:
        # A single clipped, opaque mask, so text never double-exposes.
        # A horizontal push move resembles a smooth physical slide beneath glass.
        w,h=528,298
        slide=Image.new("RGBA",(w,h),"#29352F")
        gap=9
        left=-round((w+gap)*e)
        slide.alpha_composite(cards[i],(left,0))
        slide.alpha_composite(cards[j],(left+w+gap,0))
        rounded_paste(scene,slide,(642,115),19)
    dr=ImageDraw.Draw(scene)
    active=i if t<.5 else j
    # Dashes are position indicators, not controls; actual project navigation is below the cover.
    for k in range(3):
        x=644+k*37
        dr.rounded_rectangle((x,457,x+26,461),2,fill="#45524C")
    # The current segment is kept readable throughout.
    x=644+37*active
    dr.rounded_rectangle((x,456,x+26,462),3,fill="#BFE6C8")
    txt(dr,(1223,459),"SELECTED WORK / "+str(active+1).zfill(2),14,"#AFBCB3",mono=True,anchor="rm")
    return scene.convert("RGB")
still=frame(0)
still.save(ROOT/"studio-cover.png",optimize=True)
# One gentle sequence and return to the first card; no continuously running animation.
# 25 frames per second during transitions, long holds encoded as single GIF frames.
frames=[];duration=[]
for i in range(3):
    frames.append(frame(i));duration.append(1450)
    for step in range(1,16):
        frames.append(frame(i,step/16));duration.append(40)
frames.append(frame(0));duration.append(1450)
# Use a consistent palette derived from all three full cards, so no color jumping.
palette_sample=Image.new("RGB",(W,H*3))
for i in range(3):palette_sample.paste(frame(i),(0,H*i))
palette=palette_sample.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
gifs=[f.quantize(palette=palette,dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
gifs[0].save(ROOT/"studio-cover.gif",save_all=True,append_images=gifs[1:],duration=duration,optimize=True,disposal=1)
print("Generated",len(gifs),"frames",sum(duration),"milliseconds")

# Phone-first still. It retains the same identity and makes project details readable
# without requiring users to pinch-zoom a panoramic banner.
MW,MH=680,705
mobile=Image.new("RGBA",(MW,MH),"#1B211F")
md=ImageDraw.Draw(mobile)
md.rounded_rectangle((1,1,MW-2,MH-2),25,outline="#64716A",width=1)
md.rounded_rectangle((34,35,47,48),4,fill="#BFE6C8")
tracked(md,(61,31),"OM / PERSONAL STUDIO",16,"#C5CECA",1.4,True)
md.line((34,68,MW-34,68),fill="#404b48",width=1)
txt(md,(33,99),"Om Sawkare.",83,"#F3F1EA","bold")
txt(md,(37,199),"I build software that makes",31,"#C9D2CB")
txt(md,(37,238),"complex things feel simple.",31,"#C9D2CB")
tracked(md,(36,298),"ENGINEERING  /  DESIGN  /  AI",15,"#A7B5AF",0.7,True)
md.line((34,335,MW-34,335),fill="#404b48",width=1)
tracked(md,(35,354),"THE PROJECT INDEX",15,"#C5CECA",1.5,True)
# Each project is visible, rather than animating tiny screenshots on a phone.
for i,(_,title,_,icon_name,accent) in enumerate(items):
    y=395+i*91
    md.rounded_rectangle((34,y,646,y+76),15,fill="#F3F2EC",outline="#D9DDD5",width=1)
    icon=Image.open(ROOT/icon_name).convert("RGBA").resize((52,52),Image.Resampling.LANCZOS)
    rounded_paste(mobile,icon,(48,y+12),11)
    md=ImageDraw.Draw(mobile)
    txt(md,(116,y+15),title,28,"#15221D","bold")
    # Short labels fit even scaled down at 390px.
    short=["Interactive web","Website quality","Applied AI"][i]
    txt(md,(118,y+46),short,19,"#52615A")
    txt(md,(621,y+39),str(i+1).zfill(2),17,"#52615A",mono=True,anchor="rm")
mobile.convert("RGB").save(ROOT/"studio-cover-mobile.png",optimize=True)
