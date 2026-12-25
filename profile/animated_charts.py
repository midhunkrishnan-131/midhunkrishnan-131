"""Render the 3D GitHub charts as looping GIFs from the profile's real API data."""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from PIL import Image as PILImage

payload=json.load(sys.stdin)
data=payload["data"]; streak=payload["streak"]; shares=payload["shares"]
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
root=out.parent.parent
cream="#f3e8c7"; dark="#104c49"; ink="#152d2c"
colors=["#309c87","#f5b52b","#f36b44","#1b5b58","#fff7db","#e5a264","#50c7b1"]

def font(n,bold=True):
    paths=[
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-"+("Bold" if bold else "ExtraLight")+".ttf",
        str(root/"profile/fonts"/("JetBrainsMono-Bold.ttf" if bold else "JetBrainsMono-Regular.ttf")),
        "DejaVuSans.ttf"
    ]
    for p in paths:
        try:return ImageFont.truetype(p,n)
        except OSError:pass
    return ImageFont.load_default(size=n)

def shade(c,f):
    rgb=tuple(int(c[i:i+2],16) for i in (1,3,5))
    return tuple(max(0,min(255,round(x*f))) for x in rgb)

def prism(draw,project,x,y,h,color,width=.86,depth=.86):
    a,b,c,d=[project(u,v,0) for u,v in [(x,y),(x+width,y),(x+width,y+depth),(x,y+depth)]]
    A,B,C,D=[project(u,v,h) for u,v in [(x,y),(x+width,y),(x+width,y+depth),(x,y+depth)]]
    draw.polygon([a,b,B,A],fill=shade(color,.73))
    draw.polygon([d,c,C,D],fill=shade(color,.86))
    draw.polygon([b,c,C,B],fill=shade(color,.98))
    draw.polygon([A,B,C,D],fill=shade(color,1.13))
    draw.line([D,C],fill=shade(color,1.27),width=1)
    draw.line([C,c],fill=shade(color,1.05),width=1)

def eased(t):
    t=max(0,min(1,t))
    return 1-(1-t)**3

def stats_frame(t):
    im=Image.new("RGB",(900,520),dark); d=ImageDraw.Draw(im)
    weekly=data["weeks"][-16:]
    total=sum(int(day.get("count",0)) for week in data["weeks"] for day in week)
    vals=[total,data["commits"],data["pullRequests"],streak]
    caps=["contributions","commits","pull requests","day streak"]
    col=["#fff5d6","#f6b830","#71d6bb","#ff875f"]
    for x,v,cap,c in zip([44,270,475,711],vals,caps,col):
        d.text((x,17),str(v),font=font(59),fill=c)
        d.text((x+3,78),cap,font=font(23),fill="#f6edd4")
    project=lambda x,y,z:(95+x*42+y*14,389-x*5.2+y*15-z)
    corners=[(-.28,-.28),(16,-.28),(16,7),(-.28,7)]
    top=[project(x,y,0) for x,y in corners];bot=[project(x,y,-13) for x,y in corners]
    d.polygon([(x+6,y+8) for x,y in bot],fill="#0b3636")
    d.polygon([bot[3],bot[2],top[2],top[3]],fill="#183e3d")
    d.polygon([bot[1],bot[2],top[2],top[1]],fill="#244744")
    d.polygon(top,fill="#345956")
    import datetime
    for j in range(7):
        for i in range(15,-1,-1):
            week=weekly[i] if i<len(weekly) else []
            day=next((a for a in week if (datetime.date.fromisoformat(a["date"]).weekday()+1)%7==j),None)
            n=day["count"] if day else 0
            corners=[project(x,y,0) for x,y in [(i,j),(i+.87,j),(i+.87,j+.86),(i,j+.86)]]
            d.polygon(corners,fill="#41857b" if n else "#426e65")
            if n:
                c="#f36b44" if n>=12 else "#f6b830" if n>=7 else "#75d7b8" if n>=4 else "#329d88"
                scale=eased((t-i*.019-j*.012)/.67)
                h=min(212,16+n*10.1)*max(.055,scale)
                prism(d,project,i,j,h,c)
    d.text((856,489),"last 16 weeks",font=font(18,False),fill="#b0d7c8",anchor="ra")
    return im

def language_frame(t):
    im=Image.new("RGB",(900,492),cream);d=ImageDraw.Draw(im)
    rows=[(r["name"],r["squares"]) for r in shares[:6]]
    if len(shares)>6:rows=[(r["name"],r["squares"]) for r in shares[:5]]+[("Other",sum(r["squares"] for r in shares[5:]))]
    mx=max([n for _,n in rows]+[1]); sp=850/max(1,len(rows))
    for i,(name,n) in enumerate(rows):
        x=25+sp*(i+.5);y=360;r=51
        c=colors[i%len(colors)]
        d.ellipse((x-38,y-11,x+74,y+22),fill="#c1b08c")
        d.ellipse((x-r-6,y-9,x+r+6,y+21),fill="#243a36")
        d.ellipse((x-r-3,y-14,x+r+3,y+14),fill="#52665a")
        h=max(25,290*n/mx)*max(.055,eased((t-i*.075)/.62))
        project=lambda u,v,z:(x-38+u*76+v*16,y-12-u*7+v*22-z)
        prism(d,project,0,0,h,c,1,1)
        d.text((x,389),f"{n}%",font=font(31),fill=ink,anchor="ma")
        name="Jupyter" if name=="Jupyter Notebook" else name
        size=20 if len(name)<13 else 15
        d.text((x,433),name,font=font(size),fill=ink,anchor="ma")
    return im

def render(fn,path):
    # Keep an accurate static summary first; lower and build the columns, then hold.
    # Each loop remains readable even on a client that displays the first frame only.
    stages=[1.0]+[max(0.0,1-i/7) for i in range(1,8)]+[i/13 for i in range(1,14)]
    ims=[fn(t) for t in stages]
    ims=[im.resize((720,round(im.height*720/im.width)),PILImage.Resampling.LANCZOS) for im in ims]
    pal=Image.new("RGB",(240*4,140*((len(ims)+3)//4)))
    for i,im in enumerate(ims):
        thumb=im.copy();thumb.thumbnail((240,140));pal.paste(thumb,((i%4)*240,(i//4)*140))
    pal=pal.quantize(colors=128,method=Image.Quantize.MEDIANCUT)
    frames=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in ims]
    delays=[1050]+[85]*7+[95]*12+[1250]
    assert len(delays)==len(frames)
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=delays,loop=0,optimize=True,disposal=1)

render(stats_frame,out/"artwork-stats.gif")
render(language_frame,out/"artwork-languages.gif")
