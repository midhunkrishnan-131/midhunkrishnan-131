from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from pathlib import Path
import numpy as np
import sys, math, os
ROOT=Path(os.environ.get('PROFILE3D_OUT','/tmp/native3d')); R=ROOT/'renders'; O=ROOT/'assets';O.mkdir(parents=True,exist_ok=True)
MOD='preview' if '--preview' in sys.argv else 'full'
NAMES=['hero','myx','diya','lumo','codedoctor','devassist','stack','achievements','journey','links']
only=[x for x in sys.argv[1:] if x in NAMES or x.endswith('-mobile')]
FONTROOT='/usr/share/fonts/truetype/artifacts/inter'
def font(size,bold=True):
 p=Path(FONTROOT)/('Inter_700Bold.ttf' if bold else 'Inter_400Regular.ttf')
 if not p.exists():p=Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
 return ImageFont.truetype(str(p),size)
def J(im):
 # Keep native pixels, rich clay palette and smooth shading rather than over-sharpening.
 a=np.asarray(im).astype(np.float32)
 base=np.median(a[-12:,:,:].reshape(-1,3),axis=0)
 sources=np.array([[30,101,101],[71,118,118],[149,148,140],[138,97,83],[175,153,81],[64,93,94],[138,137,130],[53,116,111],[143,125,65],[224,110,74]],dtype=np.float32)
 targets=np.array([[15,77,73],[21,85,80],[234,221,189],[239,112,72],[244,181,46],[21,82,80],[237,223,191],[20,140,119],[247,173,37],[244,92,57]],dtype=np.float32)
 kind=globals().get('CURRENT','').removesuffix('-mobile')
 by_name={'hero':0,'linkedin':1,'portfolio':1,'email':1,'links':1,'journey':2,'achievements':3,'stack':4,'devassist':5,'codedoctor':6,'lumo':7,'diya':8,'myx':9}
 k=by_name.get(kind,int(np.argmin(((sources-base)**2).sum(axis=1))));target=targets[k]
 # Restore the reference's bright clay palette while retaining real shadows and contours.
 chroma=a/np.maximum(a.sum(axis=2,keepdims=True),1)
 norm=base/max(base.sum(),1)
 dist=np.sqrt(((chroma-norm)**2).sum(axis=2))
 strength=np.exp(-(dist/.035)**2)*np.minimum(1,a.sum(axis=2)/(base.sum()*.45))
 relative=a/np.maximum(base,1)
 graded=a*(1-strength[...,None]) + (relative*target)*strength[...,None]
 return ImageEnhance.Color(Image.fromarray(np.clip(graded,0,255).astype(np.uint8))).enhance(1.13)
def bg_color(im,where='bottom'):
 a=np.asarray(im)
 sample=a[-12:,:,:] if where=='bottom' else a[:12,:,:]
 return tuple(int(v) for v in np.median(sample.reshape(-1,3),axis=0))
def paste_with_floor(im,w,h):
 bg=bg_color(im);out=Image.new('RGB',(w,h),bg);out.paste(im,(0,0));return out
def txt(d,xy,s,n=36,c='#162a28',bold=True,anchor=None):
 d.text(xy,s,font=font(n,bold),fill=c,anchor=anchor)
def fit(d,text,size,max_width,bold=True):
 while size>10 and d.textlength(text,font=font(size,bold))>max_width:size-=1
 return font(size,bold)
def center(d,x,y,s,sz,c='#152d2c',maxw=300,bold=True):
 d.text((x,y),s,font=fit(d,s,sz,maxw,bold),fill=c,anchor='mt')
def title3d(im,name,sub):
 w,h=im.size;d=ImageDraw.Draw(im)
 f=fit(d,name,123,w-92,True);f2=fit(d,sub,62,w-100,True)
 y=566;yy=705
 # extruded coral solid sides, then crisp cream face and soft contact shadow.
 shadow=Image.new('RGBA',im.size);sd=ImageDraw.Draw(shadow)
 sd.text((w/2+12,y+16),name,font=f,fill=(5,27,25,150),anchor='mt')
 sd.text((w/2+7,yy+10),sub,font=f2,fill=(5,27,25,120),anchor='mt')
 im=Image.alpha_composite(im.convert('RGBA'),shadow.filter(ImageFilter.GaussianBlur(7))).convert('RGB');d=ImageDraw.Draw(im)
 for i in range(16,0,-1):d.text((w/2+i*.73,y-i*.64),name,font=f,fill='#ec6844',anchor='mt')
 d.text((w/2,y),name,font=f,fill='#fff4d8',anchor='mt')
 for i in range(10,0,-1):d.text((w/2+i*.62,yy-i*.55),sub,font=f2,fill='#cf8920',anchor='mt')
 d.text((w/2,yy),sub,font=f2,fill='#ffc447',anchor='mt')
 return im
COPY={
 'myx':('MYX AI',['Security checks for sites','and Windows PCs'],'#13332f'),
 'diya':('Diya',['Answers calls from','your own docs'],'#15322f'),
 'lumo':('LUMO',['Private search with','cited AI answers'],'#fff3db'),
 'codedoctor':('CodeDoctor AI',['Runs your code,','explains the bug'],'#152d2b')
}
def card(im,name):
 im=J(im);o=paste_with_floor(im.crop((0,0,720,555)),720,720);d=ImageDraw.Draw(o)
 title,lines,c=COPY[name]
 f=fit(d,title,59,660,True);d.text((32,563),title,font=f,fill=c)
 for i,line in enumerate(lines):txt(d,(35,631+i*35),line,30,c,False)
 return o
def devassist(im):
 im=J(im);d=ImageDraw.Draw(im);c='#fff1d6';txt(d,(54,134),'DevAssist',79,c,True)
 for i,l in enumerate(['Terminal AI assistant that','counts every token and','what it costs']):txt(d,(58,260+i*53),l,35,c,False)
 return im
def achieves(im):
 im=J(im);out=paste_with_floor(im.crop((0,0,1280,368)),1280,460);d=ImageDraw.Draw(out)
 for x,n in zip([187,490,794,1098],['Pair Extraordinaire','Pull Shark x2','YOLO','Quickdraw']):center(d,x,395,n,29,'#152d2c',286)
 return out
dates=['Nov 2024, start','2026','Aug 2026','Dec 2026, now']
companies=[['ICICI','Prudential'],['BlackBox','Learning'],['PRCEPTION'],['Reach Us','Business Hub']]
roles=[['IT support, then','self-taught Python'],['Generative AI','Developer program'],['SEO & web','development intern'],['AI Systems Engineer']]
def journey(im,mobile=False):
 im=J(im);bg=bg_color(im)
 if not mobile:
  a=im.crop((0,48,1280,440));out=Image.new('RGB',(1280,592),bg);out.paste(a,(0,0));d=ImageDraw.Draw(out)
  for i,x in enumerate([170,480,795,1100]):
   center(d,x,400,dates[i],24,'#a44230',292)
   for j,s in enumerate(companies[i]):center(d,x,439+j*31,s,33,'#1c312e',292)
   for j,s in enumerate(roles[i]):center(d,x,512+j*28,s,24,'#29423c',292,bold=False)
  return out
 out=Image.new('RGB',(900,1010),bg);d=ImageDraw.Draw(out)
 for i in range(4):
  x=[0,450,450,0][i];y=(i//2)*510
  # same native 3D scene isolated into compact mobile cards
  cut=im.crop((i*320,50,(i+1)*320,437)).resize((350,340),Image.Resampling.LANCZOS)
  # clip neutral upper and lower whitespace to keep readable titles on small screens
  cut=cut.crop((0,20,350,305));out.paste(cut,(x+50,y+10))
  center(d,x+225,y+303,dates[i],25,'#a44230',425)
  for j,s in enumerate(companies[i]):center(d,x+225,y+337+j*35,s,36,'#1c312e',425)
  for j,s in enumerate(roles[i]):center(d,x+225,y+409+j*29,s,26,'#29423c',425,bold=False)
 # Mobile pathway follows the cards in a continuous snake: right, down, left.
 def arrow(a,b):
  import math
  x0,y0=a;x1,y1=b;dx=x1-x0;dy=y1-y0;l=math.hypot(dx,dy);u=(dx/l,dy/l);v=(-u[1],u[0]);d.line((x0,y0,x1-u[0]*12,y1-u[1]*12),fill='#175b54',width=12);d.line((x0,y0-2,x1-u[0]*12,y1-u[1]*12-2),fill='#328a7c',width=4);d.polygon([(x1,y1),(x1-u[0]*23+v[0]*13,y1-u[1]*23+v[1]*13),(x1-u[0]*23-v[0]*13,y1-u[1]*23-v[1]*13)],fill='#175b54')
 arrow((410,155),(490,155));arrow((675,475),(675,507));arrow((490,665),(410,665))
 return out
def stack_mobile(im):
 im=J(im);bg=bg_color(im);out=Image.new('RGB',(760,790),bg)
 # Reflow the animated physical keys into a 3-column keyboard for mobile.
 for i in range(15):
  col=i%5;row=i//5
  crop=im.crop((118+col*209,83+row*114,320+col*209,205+row*114))
  crop=crop.resize((228,140),Image.Resampling.LANCZOS)
  out.paste(crop,(25+(i%3)*240,25+(i//3)*151))
 return out
def achievements_mobile(im):
 im=J(im);bg=bg_color(im);out=Image.new('RGB',(760,830),bg);d=ImageDraw.Draw(out)
 for i,n in enumerate(['Pair Extraordinaire','Pull Shark x2','YOLO','Quickdraw']):
  x=(i%2)*380;y=(i//2)*415
  crop=im.crop((i*320,0,(i+1)*320,367)).resize((340,358),Image.Resampling.LANCZOS)
  out.paste(crop,(x+20,y+5));center(d,x+190,y+372,n,30,'#152d2c',354)
 return out
def devassist_mobile(im):
 im=J(im);bg=bg_color(im);out=Image.new('RGB',(760,755),bg)
 cut=im.crop((570,0,1280,500)).resize((760,535),Image.Resampling.LANCZOS)
 out.paste(cut,(0,0));d=ImageDraw.Draw(out);txt(d,(30,540),'DevAssist',66,'#fff1d6')
 for i,l in enumerate(['Terminal AI assistant that counts','every token and what it costs']):txt(d,(33,632+i*43),l,32,'#fff1d6',False)
 return out
def compose(im,name):
 if name in ('hero','hero-mobile'):
  im=J(im);a=im.crop((0,155,1440,860));o=paste_with_floor(a,1440,790);o=title3d(o,'Midhun Krishnan','AI Systems Engineer')
  return o.resize((900,494),Image.Resampling.LANCZOS) if name=='hero-mobile' else o
 if name in COPY:return card(im,name)
 if name=='devassist':return devassist(im)
 if name=='achievements':return achieves(im)
 if name=='journey':return journey(im)
 if name=='journey-mobile':return journey(im,True)
 if name=='stack-mobile':return stack_mobile(im)
 if name=='achievements-mobile':return achievements_mobile(im)
 if name=='devassist-mobile':return devassist_mobile(im)
 return J(im)
def frames_for(name):
 source='journey-mobile' if name=='journey-mobile' else name.removesuffix('-mobile') if name.endswith('-mobile') else 'links' if name in ('linkedin','portfolio','email') else name
 if MOD=='preview':return [R/source/'preview.png']
 return sorted(p for p in (R/source).glob('*.png') if p.name!='preview.png')
def transform(p,name):
 global CURRENT
 CURRENT=name
 im=Image.open(p).convert('RGB')
 if name in ('linkedin','portfolio','email'):
  # The three keys sit on a single source plane. Crop each native button for its own link.
  i=['linkedin','portfolio','email'].index(name);img=J(im)
  box=(i*380,0,(i+1)*380,300)
  return img.crop(box)
 return compose(im,name)
def encode(name):
 fs=frames_for(name)
 if MOD=='preview':
  transform(fs[0],name).save(O/(name+'-preview.png'));return
 frames=[transform(p,name) for p in fs]
 if len(frames)<90:raise RuntimeError(f'{name}: incomplete render {len(frames)} frames')
 # Timecodes alternate 17, 17, 16 ms, exactly sixty frames a second.
 durations=[17,17,16]*(len(frames)//3)+[17]*(len(frames)%3)
 path=O/(name.replace('journey','journey-connected')+'-60fps.webp')
 frames[0].save(path,format='WEBP',save_all=True,append_images=frames[1:],duration=durations,loop=0,quality=90 if name.endswith('-mobile') else 92,method=4,minimize_size=True)
 im=Image.open(path)
 print(name,len(frames),'native rendered frames /',im.n_frames,'encoded',im.size,path.stat().st_size,flush=True)
 im.seek(min(15,im.n_frames-1));im.convert('RGB').save(O/(name+'-check.png'))
selected=only or ['hero','hero-mobile','myx','diya','lumo','codedoctor','devassist','stack','achievements','journey','journey-mobile','stack-mobile','achievements-mobile','devassist-mobile','linkedin','portfolio','email']
for n in ['journey','stack','achievements','devassist']:
 if n in only and n+'-mobile' not in selected:selected+=[n+'-mobile']
if 'links' in only:selected.remove('links');selected+=['linkedin','portfolio','email']
for n in selected:encode(n)
