import bpy, math, os, sys, random
from mathutils import Vector, Quaternion
from math import sin,cos,pi
from pathlib import Path
OUT=Path(os.environ.get('PROFILE3D_OUT','/tmp/native3d'))/'renders';OUT.mkdir(parents=True,exist_ok=True)
FPS=60; N=120
MODE=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'preview'
ONLY=sys.argv[sys.argv.index('--')+2:] if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+2 else []
PALETTE={'teal': '#279b89','mint':'#91f2d9','deep':'#164e4b','navy':'#243b39','coral':'#ff6a43','cream':'#fff4d6','gold':'#fdbd39','peach':'#f5a96f','skin':'#8f4e33','hair':'#302927','white':'#fffdf3','dark':'#263430','bg':'#042c2c','yellowbg':'#ff9304','coralbg':'#ff3517','tealbg':'#007060','creambg':'#e8dbb0','devbg':'#124347'}
M={}
def rgb(h):
 h=h.lstrip('#');return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def col(n):
 return PALETTE.get(n,n)
def material(n):
 if n in M:return M[n]
 m=bpy.data.materials.new(n);v=rgb(col(n));m.diffuse_color=(*v,1);M[n]=m;return m
def setmat(o,c):
 if c and hasattr(o.data,'materials'):o.data.materials.append(material(c))
 return o
def smooth(o):
 if hasattr(o.data,'polygons'):
  for p in o.data.polygons:p.use_smooth=True
 return o
def bevel(o,amount=.06,segments=4):
 if amount:
  b=o.modifiers.new('Rounded edges','BEVEL');b.width=amount;b.segments=segments
  b.affect='EDGES'
  n=o.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL')
 return o
def box(loc,dims,c,be=.045,rot=None,name='box'):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dims
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if rot:o.rotation_euler=rot
 bevel(o,be);setmat(o,c);return o
def sphere(loc,scale,c,name='sphere'):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;setmat(o,c);smooth(o);return o
def cyl(loc,r,depth,c,axis=None,be=.025,name='cylinder',verts=40):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc);o=bpy.context.object;o.name=name
 if axis:o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 bevel(o,be);setmat(o,c);smooth(o);return o
def rod(a,b,r,c,be=.016):
 a,b=Vector(a),Vector(b);d=b-a
 return cyl((a+b)*.5,r,d.length,c,d,be)
def capsule(a,b,r,c):
 a,b=Vector(a),Vector(b);out=[rod(a,b,r,c,0),sphere(a,(r,r,r),c),sphere(b,(r,r,r),c)];return out
def torus(loc,major,minor,c,rot=None,scale=None):
 bpy.ops.mesh.primitive_torus_add(location=loc,major_radius=major,minor_radius=minor,major_segments=64,minor_segments=12);o=bpy.context.object
 if rot:o.rotation_euler=rot
 if scale:o.scale=scale
 setmat(o,c);smooth(o);return o
def line(pts,r,c):
 cu=bpy.data.curves.new('Path','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;s=cu.splines.new('POLY');s.points.add(len(pts)-1)
 for p,xyz in zip(s.points,pts):p.co=(*xyz,1)
 ob=bpy.data.objects.new('Tube',cu);bpy.context.collection.objects.link(ob);setmat(ob,c);return ob
def empty(loc=(0,0,0),name='Motion'):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=loc;bpy.context.view_layer.update();return o
def group(objects,loc=(0,0,0),name='Motion'):
 e=empty(loc,name)
 for o in objects:
  matrix=o.matrix_world.copy();o.parent=e;o.matrix_world=matrix
 return e
def panelpoly(points,y,thickness,c,be=.06):
 # Extruded sculpted slab in the x/z plane, toward camera at -Y.
 n=len(points);vs=[(x,y-thickness/2,z) for x,z in points]+[(x,y+thickness/2,z) for x,z in points]
 faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 me=bpy.data.meshes.new('PanelMesh');me.from_pydata(vs,[],faces);me.update();o=bpy.data.objects.new('Sculpted slab',me);bpy.context.collection.objects.link(o);setmat(o,c);bevel(o,be,4);return o
def txt3d(body,loc,size,c,width=None,rot=(0,0,0)):
 cu=bpy.data.curves.new('Crisp lettering','FONT');cu.body=body;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.006;cu.bevel_depth=.002
 try:cu.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',check_existing=True)
 except:pass
 ob=bpy.data.objects.new('Label '+body,cu);bpy.context.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=rot;setmat(ob,c);bpy.context.view_layer.update()
 if width and ob.dimensions.x>width:ob.scale=(width/ob.dimensions.x,)*3
 return ob
def setup(w,h,bg,campos,target,ortho):
 global M;M={}
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 d=sc.display.shading;d.color_type='MATERIAL';d.light='STUDIO';d.studio_light='paint.sl';d.show_shadows=True;d.show_cavity=True;d.cavity_type='BOTH';d.curvature_ridge_factor=1.12;d.curvature_valley_factor=.85;d.show_specular_highlight=False;d.background_type='WORLD';sc.display.render_aa=('FXAA' if h in (560,430,520,300) and w>=1140 else '8');sc.display.shadow_shift=.12;sc.display.shadow_focus=.5
 sc.world.color=rgb(col(bg));sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=20;sc.render.fps=FPS
 # ground plane with opaque colored background, true depth shadows
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.09));setmat(bpy.context.object,bg)
 bpy.ops.object.camera_add(location=campos);cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=ortho;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();sc.camera=cam
 return sc,cam

def hero():
 sc,cam=setup(1440,860,'bg',(3.0,-19,9),(0,0,2.0),14.3)
 # Chair and seated character facing right
 box((-4.1,0,1.36),(.31,1.10,1.63),'coral',.14,rot=(0,-.09,0))
 box((-3.48,0,1.08),(1.29,1.12,.25),'coral',.12)
 cyl((-3.48,0,.54),.13,.80,'navy');cyl((-3.48,0,.17),.42,.14,'navy')
 for a in range(5):
  ph=2*pi*a/5;ep=(-3.48+.63*cos(ph),.63*sin(ph),.13)
  rod((-3.48,0,.17),ep,.055,'navy');sphere(ep,(.10,.10,.10),'dark')
 # Leg trousers and sneakers
 for dy in [-.24,.24]:
  capsule((-3.48,dy,1.35),(-2.71,dy,1.23),.24,'deep')
  capsule((-2.74,dy,1.21),(-2.58,dy,.36),.18,'deep')
  box((-2.36,dy,.19),(.58,.34,.29),'cream',.13)
 # torso and hood
 sphere((-3.50,0,1.99),(.48,.51,.79),'gold')
 sphere((-3.41,0,2.40),(.51,.48,.31),'gold')
 torus((-3.40,0,2.48),.36,.10,'gold',scale=(1,1,.7))
 # head, face, hair
 head=[]
 head.append(sphere((-3.40,0,2.95),(.49,.44,.54),'skin'))
 head.append(sphere((-2.96,-.005,2.92),(.16,.11,.13),'skin'))
 for dy in [-.20,.20]:
  head.append(sphere((-3.00,dy,3.04),(.050,.055,.058),'hair'))
  head.append(torus((-2.965,dy,3.05),.151,.031,'navy',rot=(0,pi/2,0),scale=(1,1,.95)))
 head.append(rod((-2.96,-.045,3.06),(-2.96,.045,3.06),.025,'navy'))
 head.append(sphere((-3.52,0,3.29),(.47,.44,.30),'hair'))
 for x,y,z,r in [(-3.77,-.25,3.24,.23),(-3.54,-.31,3.42,.22),(-3.29,-.27,3.4,.23),(-3.12,-.10,3.29,.22),(-3.57,.22,3.43,.22),(-3.29,.18,3.42,.22),(-3.72,.15,3.32,.23)]:
  head.append(sphere((x,y,z),(r,r,r),'hair'))
 for yy in [-.48,.48]:
  head.append(cyl((-3.51,yy,2.98),.22,.17,'coral',(0,1,0),.045))
 hpts=[(-3.52,.46*cos(t),3.02+.52*sin(t)) for t in [i*pi/28 for i in range(29)]]
 head.append(line(hpts,.055,'cream'))
 he=group(head,(-3.4,0,2.95),'Head')
 # forearms / typing hands
 arms=[]
 for dy in [-.30,.30]:
  arms+=capsule((-3.13,dy,2.24),(-2.66,dy,1.91),.16,'gold')
  arms+=capsule((-2.66,dy,1.91),(-1.96,dy,1.97),.135,'gold')
  arms.append(sphere((-1.85,dy,1.99),(.14,.12,.10),'skin'))
 hand=group(arms,(-3.1,0,2.2),'Typing')
 # Work desk
 box((-1.17,0,1.86),(2.24,1.55,.20),'peach',.07)
 for xx in [-2.14,-.22]:
  for yy in [-.63,.63]:
   box((xx,yy,.87),(.11,.11,1.73),'cream',.015)
 # Keyboard / mug / widescreen monitor
 box((-1.68,-.13,1.997),(.72,.62,.07),'cream',.04)
 for i in range(4):
  for j in range(5):
   box((-1.95+j*.115,-.35+i*.11,2.039),(.082,.079,.028),'navy',.008)
 cyl((-1.32,-.58,2.16),.12,.34,'coral');cyl((-1.32,-.58,2.333),.088,.012,'navy',be=0)
 torus((-1.17,-.58,2.16),.085,.022,'coral',rot=(pi/2,0,0))
 cyl((-.63,.43,1.99),.31,.075,'navy')
 box((-.63,.43,2.23),(.095,.095,.47),'navy',.025)
 box((-.63,.39,2.82),(1.68,.13,1.05),'navy',.07)
 box((-.63,.315,2.82),(1.53,.022,.89),'deep',.025)
 bars=[]
 for i,(w,c,dx) in enumerate([(.39,'mint',0),(.67,'cream',.44),(.20,'gold',.16),(.60,'mint',.38),(.51,'mint',.16),(.30,'cream',.16),(.57,'mint',.44),(.23,'gold',0),(.40,'mint',.27)]):
  z=3.16-i*.085
  bars.append(box((-.63-.69+dx+w/2,.294,z),(w,.014,.039),c,.013))
 # GPU slab with three spinning fans
 gpu=box((2.55,-.56,.53),(3.78,1.42,.46),'navy',.12)
 box((2.55,-.56,.27),(3.70,1.35,.08),'gold',.03)
 fans=[]
 for x in [1.35,2.55,3.75]:
  cyl((x,-.56,.77),.51,.065,'dark',be=.02)
  torus((x,-.56,.81),.49,.053,'coral')
  parts=[]
  for j in range(7):
   a=2*pi*j/7;blade=box((x+.19*cos(a),-.56+.19*sin(a),.828),(.43,.12,.042),'mint',.024,rot=(0,0,a+.48))
   parts.append(blade)
  parts.append(cyl((x,-.56,.855),.115,.08,'cream',be=.025))
  fans.append(group(parts,(x,-.56,.81),'Spinning GPU fan'))
 line([(-.17,.35,1.77),(.05,.24,1.0),(.40,-.23,.56),(.77,-.48,.57)],.052,'coral')
 # Neural net on right, actual 3D node layers and links
 xs=[.90,2.05,3.22,4.47];zs=[[2.27,3.00,3.73],[2.14,2.85,3.56],[2.29,3.0,3.72],[2.55,3.45]]
 network=[]
 for layer,(xx,zzs) in enumerate(zip(xs,zs)):
  for zz in zzs:
   for zz2 in (zs[layer+1] if layer+1<len(zs) else []):
    line([(xx,.3,zz),(xs[layer+1],.3,zz2)],.010,'teal')
 for layer,(xx,zzs) in enumerate(zip(xs,zs)):
  for j,zz in enumerate(zzs):
   for k in range(3 if layer<3 else 1):
    base=(xx+k*.055,.3+k*.09,zz+k*.04)
    o=sphere(base,(.15,.15,.15),['gold','coral','mint','cream'][layer])
    network.append((o,Vector(o.scale),layer,j,k))
 # Plant at left
 bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=.22,radius2=.32,depth=.55,location=(-5.62,0,.285))
 pot=bpy.context.object;setmat(pot,'coral');bevel(pot,.03);smooth(pot)
 cyl((-5.62,0,.53),.27,.025,'skin',be=0)
 for i in range(7):
  a=i*2*pi/7;loc=(-5.62+.28*cos(a),.2*sin(a),.92+.13*(i%2));leaf=sphere(loc,(.17,.11,.58),'teal');leaf.rotation_euler=(.42*sin(a),.52*cos(a),a)
 def animate(t):
  phase=2*pi*t
  he.rotation_euler.y=.045*sin(phase)
  hand.rotation_euler.y=.024*sin(phase*2)
  for j,o in enumerate(fans):o.rotation_euler.z=phase*(j+3)
  for o,s,l,j,k in network:o.scale=s*(1+.10*sin(phase-1.1*l-.42*j-.2*k))
  for i,o in enumerate(bars):o.scale.x=.65+.35*(.5+.5*sin(phase*2+i*.8))
  # gentle cinematic parallax, preserving the fixed overall composition
  cam.location.x=3.0+.35*sin(phase);cam.rotation_euler=(Vector((0,0,2.0))-cam.location).to_track_quat('-Z','Y').to_euler()
 return sc,animate

def myx():
 sc,cam=setup(720,580,'coralbg',(2.8,-9,5),(0,0,1.65),4.8)
 outer=[(-1.45,2.82),(-.72,3.00),(0,3.26),(.72,3.00),(1.45,2.82),(1.33,1.80),(1.03,1.10),(.58,.56),(0,.22),(-.58,.56),(-1.03,1.10),(-1.33,1.80)]
 inner=[(x*.80,1.82+(z-1.82)*.80) for x,z in outer]
 objs=[panelpoly(outer,.0,.28,'cream',.09),panelpoly(inner,-.19,.20,'teal',.08)]
 objs+=capsule((-.51,-.35,1.63),(-.09,-.35,1.20),.135,'gold')
 objs+=capsule((-.09,-.35,1.20),(.65,-.35,2.13),.135,'gold')
 shield=group(objs,(0,0,1.7),'Shield')
 ring=torus((0,0,1.45),1.66,.064,'gold',scale=(1,1,.9))
 def animate(t):
  ph=2*pi*t;shield.rotation_euler.z=.10*sin(ph);shield.location.z=1.7+.07*sin(ph);ring.location.z=1.45+.65*sin(ph);ring.rotation_euler.x=.18*sin(ph+.6);ring.rotation_euler.y=.10*cos(ph)
 return sc,animate

def diya():
 sc,cam=setup(720,580,'yellowbg',(3,-9,4.8),(0,0,1.75),4.9)
 objs=[box((-.53,0,1.71),(1.40,.34,3.04),'navy',.14),box((-.53,-.182,1.71),(1.21,.028,2.80),'teal',.078),box((-.53,-.206,2.94),(.43,.018,.11),'dark',.025),sphere((-.53,-.235,.64),(.19,.065,.19),'coral')]
 waves=[]
 for i in range(7):
  x=-1.02+i*.157;h=.28+.72*sin((i+1)*pi/8)
  o=box((x,-.225,1.74),(.105,.045,h),'cream',.052);waves.append(o);objs.append(o)
 phone=group(objs,(-.53,0,1.7),'Phone')
 bub=[box((.90,.05,2.61),(1.56,.38,.90),'cream',.18),panelpoly([(.20,2.34),(.55,2.19),(.53,2.48)],.05,.28,'cream',.04)]
 dots=[]
 for i in range(3):dots.append(sphere((.45+i*.43,-.21,2.61),(.11,.072,.11),'coral'))
 bubble=group(bub+dots,(.9,.05,2.61),'Message')
 def animate(t):
  ph=2*pi*t;phone.rotation_euler.z=.10*sin(ph);phone.location.z=1.74+.06*sin(ph);bubble.location.z=2.61+.06*cos(ph)
  for i,o in enumerate(waves):o.scale.z=.64+.34*sin(ph*2-i*.65)
  for i,o in enumerate(dots):o.scale=(.11*(1+.18*sin(ph*2-i)),.072,.11*(1+.18*sin(ph*2-i)))
 return sc,animate

def lumo():
 sc,cam=setup(720,580,'tealbg',(2.4,-9,4.8),(0,0,1.65),5.1)
 orb=[]
 for r in range(5):
  theta=(r+1)*pi/6
  for j in range(7):
   phi=2*pi*j/7+r*.48
   loc=(1.25*sin(theta)*cos(phi),.83*sin(theta)*sin(phi)+.18,1.77+1.31*cos(theta))
   orb.append(sphere(loc,(.19,.19,.19),['gold','cream','coral','mint'][(j+r*2)%4]))
 balls=group(orb,(0,.18,1.77),'Search sources')
 # magnifier on front
 ring=torus((.30,-.69,1.67),.91,.13,'navy',rot=(pi/2,0,0))
 grip=capsule((.98,-.69,1.0),(1.80,-.69,.20),.17,'coral')
 lens=group([ring]+grip,(.30,-.69,1.67),'Magnifier')
 def animate(t):
  ph=2*pi*t;balls.rotation_euler.z=ph;lens.rotation_euler.y=.10*sin(ph);lens.location.z=1.67+.075*sin(ph+.5)
 return sc,animate

def codedoctor():
 sc,cam=setup(720,580,'creambg',(2.0,-9,4.2),(0,0,1.5),5.2)
 objs=[box((-.28,.1,2.03),(3.22,.24,1.97),'navy',.12),box((-.28,-.037,2.03),(2.99,.024,1.73),'deep',.035),box((-.28,.1,.65),(.20,.20,.95),'navy',.05),cyl((-.28,.1,.18),.73,.23,'navy',be=.08)]
 bars=[]
 for i,(w,c,dx) in enumerate([(1.0,'cream',0),(.87,'gold',1.1),(.55,'mint',.28),(.85,'mint',.92),(.65,'cream',.45),(.58,'gold',1.16),(.74,'coral',.68),(.96,'coral',.4),(.38,'cream',0),(.75,'gold',.42)]):
  z=2.72-i*.135;bars.append(box((-1.58+dx+w/2,-.055,z),(w,.02,.078),c,.024));objs.append(bars[-1])
 mon=group(objs,(-.28,.1,1.22),'Code monitor')
 plus=[box((1.25,-.46,.91),(1.07,.6,1.04),'teal',.19),box((1.25,-.779,.91),(.64,.08,.19),'cream',.06),box((1.25,-.779,.91),(.19,.08,.64),'cream',.06)]
 badge=group(plus,(1.25,-.46,.91),'Medical plus')
 def animate(t):
  ph=2*pi*t;mon.rotation_euler.z=.035*sin(ph);badge.location.z=.91+.11*sin(ph+.4);badge.rotation_euler.z=.06*sin(ph)
  for i,o in enumerate(bars):o.scale.x=.68+.32*(.5+.5*sin(ph*2-i*.6))
 return sc,animate

def devassist():
 sc,cam=setup(1280,500,'devbg',(2,-11,4.8),(0,0,1.35),8.8)
 objs=[box((1.9,.0,1.72),(3.7,.26,2.29),'cream',.12),box((1.9,-.15,1.65),(3.49,.018,1.91),'navy',.035)]
 for i,c in enumerate(['coral','gold','teal']):objs.append(sphere((.28+i*.27,-.155,2.70),(.075,.03,.075),c))
 objs.append(txt3d('>_',(.76,-.172,2.12),.45,'mint',rot=(pi/2,0,0)))
 lines=[]
 for i,c in enumerate(['cream','gold','teal','coral']):
  o=box((.95+i*.58,-.17,1.41),(.49,.045,.15),c,.055);lines.append(o);objs.append(o)
 term=group(objs,(1.9,0,1.7),'Terminal')
 coins=[]
 for i in range(4):
  coins.append(cyl((.36,-.52,.02+i*.13),.34,.105,'gold',be=.035))
 def animate(t):
  ph=2*pi*t;term.location.z=1.7+.08*sin(ph);term.rotation_euler.z=.045*sin(ph)
  for i,o in enumerate(lines):o.scale.x=.55+.45*(.5+.5*sin(ph*2-i*.7))
  for i,o in enumerate(coins):o.location.z=.12+i*.13+.09*max(0,sin(ph-i*.56))
 return sc,animate

def keyboard():
 sc,cam=setup(1280,560,'yellowbg',(0,-7,11),(0,0,.3),9.8)
 box((0,0,.17),(8.5,3.62,.35),'deep',.20)
 names=['Python','FastAPI','TypeScript','JavaScript','React','Node.js','Express','Vite','PostgreSQL','SQLite','Qdrant','Gemini','Groq','Ollama','Git']
 cols=['cream','coral','cream','cream','coral','coral','coral','coral','teal','teal','teal','navy','navy','navy','cream']
 keys=[]
 for i,(n,c) in enumerate(zip(names,cols)):
  x=(i%5-2)*1.6;y=(1-i//5)*1.05;z=.53
  k=box((x,y,z),(1.45,.92,.45),c,.105)
  t=txt3d(n,(x,y,z+.242),.35,'dark' if c=='cream' else 'cream',width=1.24)
  keys.append(group([k,t],(x,y,z),n))
 def animate(t):
  ph=2*pi*t
  for i,e in enumerate(keys):
   v=max(0,cos(ph-(i%5)*.68-i//5*.3));e.location.z=.53-.10*v**7
 return sc,animate

def achievements():
 sc,cam=setup(1280,430,'coralbg',(0,-11,4.2),(0,0,1.13),10.1)
 gs=[]
 for i in range(4):
  x=(i-1.5)*2.35;parts=[cyl((x,0,1.15),.89,.24,'gold',(0,1,0),.075),cyl((x,-.16,1.15),.75,.045,'deep' if i<2 else 'navy' if i==2 else 'cream',(0,1,0),.035)]
  if i==0:
   for dx,c in [(-.24,'cream'),(.23,'coral')]:
    parts.append(sphere((x+dx,-.23,1.38),(.16,.075,.16),c));parts.append(sphere((x+dx,-.23,1.02),(.24,.08,.25),c))
  elif i==1:
   pos=[(x-.33,-.23,.88),(x-.33,-.23,1.50),(x+.29,-.23,1.42)]
   parts += [rod(pos[0],pos[1],.045,'cream'),rod(pos[0],pos[2],.045,'cream')]
   for p in pos:parts.append(sphere(p,(.12,.07,.12),'gold'))
  elif i==2:
   die=box((x,-.27,1.15),(.61,.45,.61),'coral',.10,rot=(.20,0,.18));parts.append(die)
   for a,b in [(-.17,.17),(.17,-.17),(0,0)]:parts.append(sphere((x+a,-.522,1.15+b),(.058,.021,.058),'cream'))
  else:
   parts.append(panelpoly([(x-.18,1.70),(x+.32,1.70),(x+.06,1.25),(x+.39,1.25),(x-.27,.62),(x-.12,1.10),(x-.43,1.10)],-.24,.08,'coral',.025))
  gs.append(group(parts,(x,0,1.15),'Achievement'))
 def animate(t):
  for i,e in enumerate(gs):
   ph=2*pi*t-i*.45;e.rotation_euler.z=.27*sin(ph);e.location.z=1.15+.13*sin(ph)
 return sc,animate

def timeline(with_connectors=True):
 sc,cam=setup(1280,520,'creambg',(0,-11,6),(0,0,1.05),11.4)
 gs=[]
 # Left to right: first job, training, internship, current engineering role.
 for a,b in (zip([-4.1,-1.37,1.37],[-1.37,1.37,4.1]) if with_connectors else []):
  # Rounded 3D progression arrow bridging the floating clay pedestals.
  rod((a+.82,-.16,.29),(b-1.03,-.16,.29),.085,'deep',.015)
  bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.19,radius2=0,depth=.32,location=(b-.94,-.16,.29))
  arrow=bpy.context.object;arrow.rotation_euler=(0,pi/2,0);setmat(arrow,'deep');smooth(arrow)
 for i,x in enumerate([4.1,1.37,-1.37,-4.1]):
  pal=['gold','teal','coral','deep'][i];parts=[cyl((x,0,.19),.94,.34,pal,be=.13)]
  if i==0: # robot
   parts+=[box((x,0,1.19),(.80,.50,.76),'cream',.17),box((x,-.02,1.86),(.95,.68,.58),'cream',.16),box((x,-.38,1.86),(.76,.035,.38),'navy',.1),sphere((x-.20,-.41,1.86),(.09,.035,.09),'mint'),sphere((x+.20,-.41,1.86),(.09,.035,.09),'mint'),rod((x,0,2.18),(x,0,2.42),.043,'dark'),sphere((x,0,2.44),(.10,.10,.10),'coral')]
   parts+=capsule((x-.43,0,1.43),(x-.65,-.03,.98),.085,'teal');parts+=capsule((x+.43,0,1.43),(x+.63,-.04,1.92),.082,'teal')
  elif i==1:
   parts += [box((x,0,1.28),(1.45,.26,1.20),'cream',.11),box((x,-.15,1.78),(1.43,.07,.21),'coral',.05)]
   for j,h in enumerate([.32,.56,.81]):parts.append(box((x-.43+j*.38,-.185,1.0+h/2),(.24,.035,h),['gold','teal','coral'][j],.045))
   parts.append(torus((x+.48,-.30,1.06),.29,.056,'navy',rot=(pi/2,0,0)));parts+=capsule((x+.67,-.3,.86),(x+.95,-.3,.55),.07,'gold')
  elif i==2:
   parts +=[box((x,0,1.06),(.98,.75,.88),'navy',.12),cyl((x,0,1.55),.37,.32,'deep',be=.045)]
   cap=box((x,0,1.79),(1.37,1.37,.14),'deep',.05,rot=(0,0,pi/4));parts.append(cap)
   parts.append(line([(x,0,1.89),(x+.48,-.48,1.89),(x+.48,-.48,1.57)],.035,'gold'))
   for dx,z in [(-.22,1.2),(.22,1.2),(0,.96)]:parts.append(sphere((x+dx,-.395,z),(.07,.035,.07),'mint'))
   parts.append(rod((x-.22,-.395,1.2),(x,-.395,.96),.016,'mint'));parts.append(rod((x+.22,-.395,1.2),(x,-.395,.96),.016,'mint'))
  else:
   parts += [box((x,0,.79),(1.64,1.02,.15),'cream',.06),box((x,.39,1.38),(1.55,.14,1.12),'cream',.09),box((x,.303,1.39),(1.40,.025,.91),'teal',.05)]
   parts.append(torus((x,.286,1.40),.31,.054,'navy',rot=(pi/2,0,0)))
   for dx in [-.31,.31]:parts.append(box((x+dx,.245,1.32),(.14,.07,.28),'coral',.06))
  gs.append(group(parts,(x,0,.2),'Career icon'))
 def animate(t):
  for i,e in enumerate(gs):
   ph=2*pi*t-i*.7;e.location.z=.2+.10*sin(ph);e.rotation_euler.z=.09*sin(ph)
 return sc,animate

def links():
 sc,cam=setup(1140,300,'bg',(0,-4,9),(0,0,.3),9.4)
 groups=[]
 for i,(n,c) in enumerate([('LinkedIn','coral'),('Portfolio','gold'),('Email','teal')]):
  x=(i-1)*3.0
  cap=box((x,0,.37),(2.66,1.13,.50),c,.18);base=box((x,0,.12),(2.80,1.25,.18),'deep',.12)
  text=txt3d(n,(x,0,.63),.52,'dark' if c=='gold' else 'cream',width=2.37)
  groups.append(group([cap,text],(x,0,.37),n))
 def animate(t):
  ph=2*pi*t
  for i,e in enumerate(groups):e.location.z=.37-.16*max(0,cos(ph-i*1.4))**8
 return sc,animate

FUN={'hero':hero,'myx':myx,'diya':diya,'lumo':lumo,'codedoctor':codedoctor,'devassist':devassist,'stack':keyboard,'achievements':achievements,'journey':timeline,'journey-mobile':lambda:timeline(False),'links':links}
for name,fn in FUN.items():
 if ONLY and name not in ONLY:continue
 sc,animate=fn();folder=OUT/name;folder.mkdir(exist_ok=True)
 frames=1 if MODE=='preview' else (120 if name=='hero' else 90)
 for i in range(frames):
  t=(.22 if MODE=='preview' else i/frames);animate(t);bpy.context.view_layer.update()
  sc.render.filepath=str(folder/('preview.png' if MODE=='preview' else f'{i:04d}.png'))
  bpy.ops.render.render(write_still=True)
 print('DONE',name,frames,flush=True)
