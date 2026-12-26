"""Original Fractured Firmament creature sculpt tools. Native closed,
weighted surfaces, individually designed mineral silhouettes, incised
chitin, silk membranes and selective small luminous anatomical features."""
import bpy,bmesh,sys,os,math,random
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt,exp
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent.parent/'overgrowth'))
sys.path.insert(0,str(here.parent.parent/'ember-bestiary'/'code'))
import sculpt_kit as sk
from sculpt_kit import clamp,smooth,gauss,mix,grade,col,mesh,loft,path,ellipsoid,leaf,pose,mixbone
from ember_kit import native_anim,tracks,action_curves,unify_anatomy
# These are original material families, deliberately not the Ember
# colors or game assets from a third-party title.
sk.TEXDIR=str(here.parent/'materials')
TEXTURE_MAP={'midnight living skin':'living-skin','tempered astral chitin':'astral-chitin','deep-cut opalescent crystal':'opal-crystal','worn moonstone porcelain':'moonstone','starlit silk pinion':'star-silk','living bell membrane':'living-skin','worn celestial alloy':'celestial-alloy'}
def material(name,rough=.64,metal=0,emission=0):
 return sk.material('Firmament bestiary • '+name,rough,metal,emission,texture=TEXTURE_MAP.get(name))
SKIN=lambda:material('midnight living skin',.67)
CHITIN=lambda:material('tempered astral chitin',.43,.22)
GLASS=lambda:material('deep-cut opalescent crystal',.24,.13)
PORCELAIN=lambda:material('worn moonstone porcelain',.59,.02)
SILK=lambda:material('starlit silk pinion',.63)
MEMBRANE=lambda:material('living bell membrane',.46,.04)
INK=lambda:material('deep unlit recess',.90)
METAL=lambda:material('worn celestial alloy',.39,.73)
OPTIC=lambda:material('polished optic surface',.25,.03)
LUMEN=lambda:material('cyan inner lumen',.36,.06,.38)
VIOLET=lambda:material('violet inner lumen',.40,.04,.30)
LIGHT=lambda:material('small ivory eye catchlight',.32,0,.10)
NIGHT='#242840';SLATE='#485a7c';BLUE='#6e91b4';TEAL='#72c7c0';VIO='#a188bf';IVORY='#d0d7cf'
def shaded(v,a,t,g,base=NIGHT,light=SLATE):
 p=Vector(v);f=.20+.40*max(0,sin(a))+.18*gauss(t,.70,.30)
 return grade(mix(base,light,f),.75+.29*(1-g)+.12*sin(a*2+t*7))
def shard(name,root,tip,wx,wy,bone,hue=TEAL,seed=0,profile=None,bend=(0,0,0)):
 # Hand-defined angled lapidary profile: a broad broken shoulder, narrow
 # anisotropic basal cut and an asymmetric terminal facet.
 root=Vector(root);tip=Vector(tip);axis=(tip-root).normalized();side=axis.cross(Vector((0,1,0)))
 if side.length<.06:side=axis.cross(Vector((1,0,0)))
 side.normalize();no=axis.cross(side).normalized();V=[];F=[];C=[];UV=[]
 profile=profile or [(0,.43),(.12,.78),(.34,1.),(.71,.83),(.88,.47),(1.,.016)]
 n=7;curve=Vector(bend);offset=seed*.51
 for i,(t,r) in enumerate(profile):
  center=root+(tip-root)*t+curve*sin(pi*t)
  for j in range(n):
   a=j*2*pi/n+offset+.11*sin(t*3+offset)
   f=1+.15*sin(a*3+seed)+.05*cos(a*5-t*4)
   vv=center+side*wx*r*f*cos(a)+no*wy*r*f*sin(a)
   # Alternating broken planes and a cool core, with faint saturated
   # inclusions at the geometric shoulder rather than a uniform neon gem.
   tint=mix('#28314f',hue,.35+.52*gauss(t,.67,.42))
   tint=mix(tint,IVORY,.17*gauss(t,.86,.20)*(j%3==0))
   C.append(grade(tint,.54+.49*(.50+.50*sin(a+.7))+.10*t))
   V.append(tuple(vv));UV.append((j/n,t))
 for i in range(len(profile)-1):
  for j in range(n):
   a=i*n+j;b=i*n+(j+1)%n;q=(a,b,b+n,a+n)
   if (j+i+seed)%4==0:F.extend((q[:3],(q[0],q[2],q[3])))
   else:F.append(q)
 F.extend([tuple(reversed(range(n))),tuple((len(profile)-1)*n+j for j in range(n))])
 return mesh(name,V,F,GLASS(),bone,C,UV,smooth_face=False)
def plate(name,outline,normal,bone,base=NIGHT,edge=BLUE,depth=.035,impression=.78,mat=None):
 # A real closed convex plate, shaped by a unique polygon outline,
 # layered bevel and an undersurface. Pigment follows the physical ridge.
 pts=[Vector(p) for p in outline];no=Vector(normal).normalized();c=sum(pts,Vector())/len(pts)
 n=len(pts);V=[];C=[];F=[];UV=[]
 for i,(r,h) in enumerate(((.10,1.),(.40,.94),(.72,.67),(.90,.22),(1.,.02),(.94,-.30),(.10,-.38))):
  for j,p in enumerate(pts):
   q=c+(p-c)*r+no*depth*h*(.93+.07*sin(j*2.1));V.append(tuple(q))
   lip=gauss(r,.98,.065)*.77
   pigment=mix(base,edge,lip)
   C.append(grade(pigment,(.72+.30*h+.15*sin(j*.77+.3))*(.84 if i>4 else 1)))
   UV.append((j/n,r))
 for i in range(6):
  for j in range(n):
   a=i*n+j;b=i*n+(j+1)%n;F.append((a,b,b+n,a+n))
 F.extend([tuple(reversed(range(n))),tuple(6*n+j for j in range(n))])
 return mesh(name,V,F,mat or CHITIN(),bone,C,UV)
def filament(name,pts,width,bone,base=TEAL,mat=None):
 return path(name,pts,[width*(.20+.80*sin(pi*i/(len(pts)-1))**.74) for i in range(len(pts))],
  [width*(.14+.52*sin(pi*i/(len(pts)-1))**.74) for i in range(len(pts))],mat or LUMEN(),base,bone,steps=max(12,len(pts)*5),n=8,relief=.015)
def surface_tree(skin):
 from mathutils.bvhtree import BVHTree
 return BVHTree.FromPolygons([v.co for v in skin.data.vertices],[tuple(p.vertices) for p in skin.data.polygons])
def surface_point(tree,p,no):
 p=Vector(p);no=Vector(no).normalized()
 h,n,_,_=tree.ray_cast(p+no*.63,-no,1.26)
 if h is None:
  near,n,_,_=tree.find_nearest(p)
  # Preserve the original facial outline, only solve depth along the
  # local surface normal. Nearest projection is tolerated at the rim.
  h=p+no*(near-p).dot(no) if near is not None else p
 return h
def fitted_mask(name,skin,outline,bone,base='#7d92ad',edge='#b8cbd3',depth=.021,mat=None):
 # Closed sculpted continuous mask. Every surface point is individually
 # ray seated against the underlying native head, eliminating the
 # intersecting flat islands in first-pass review.
 tree=surface_tree(skin);no=Vector((0,-1,0));pts=[Vector(q) for q in outline]
 c=sum(pts,Vector())/len(pts);# softly sampled hand-drawn boundary
 boundary=[]
 for j in range(len(pts)):
  a,b,d,e=[pts[(j+k)%len(pts)] for k in (-1,0,1,2)]
  for i in range(3):
   u=i/3;boundary.append(.5*(2*b+(-a+d)*u+(2*a-5*b+4*d-e)*u*u+(-a+3*b-3*d+e)*u*u*u))
 N=len(boundary);R=10;V=[];F=[];C=[];UV=[]
 for back in (False,True):
  for row in range(R+1):
   t=max(.002,row/R)
   for j,p in enumerate(boundary):
    q=c.lerp(p,t);h=surface_point(tree,q,no)
    sculpt=.004+depth*(1-t*t)**.58+.007*gauss(q.z,c.z-.06,.085)*(1-t)
    V.append(tuple(h+no*(-.004 if back else sculpt)))
    u=(q.x-c.x)/max(.01,max(abs(x.x-c.x) for x in pts));v=(q.z-c.z)/max(.01,max(abs(x.z-c.z) for x in pts))
    blush=.10*gauss(abs(u),.72,.21)*gauss(v,-.30,.40)
    paint=mix(base,edge,.14+.28*gauss(t,.86,.14)+.15*gauss(v,.5,.5));paint=mix(paint,'#ad91b4',blush)
    C.append(grade(paint,.88+.16*(1-t)+.045*sin(j*.63+row*.2)));UV.append((.5+u*.48,.5+v*.48))
 S=(R+1)*N
 for back in (False,True):
  off=S if back else 0
  for row in range(R):
   for j in range(N):
    a=off+row*N+j;b=off+row*N+(j+1)%N;q=(a,b,b+N,a+N);F.append(q[::-1] if back else q)
 # Close the tiny center rings separately, and the actual outer rim.
 F.extend([tuple(reversed(range(N))),tuple(S+j for j in range(N))])
 for j in range(N):
  a=R*N+j;b=R*N+(j+1)%N;F.append((a,b,b+S,a+S))
 return mesh(name,V,F,mat or PORCELAIN(),bone,C,UV)
def face_curve(name,mask,points,width,bone,base=TEAL,mat=None,raise_by=.007):
 tree=surface_tree(mask);no=Vector((0,-1,0));n=[surface_point(tree,p,no)+no*raise_by for p in points]
 return filament(name,n,width,bone,base,mat)
def eye(name,c,w,h,bone,slant=0,iris=TEAL,skin=None,side=0,predatory=False,sclera_colors=('#b9c3c9','#7a90ae'),iris_width=None):
 # Thin closed almond optic with a continuously sculpted radial iris,
 # vertex pigment, eyelid and limbus built into the SAME surface. The
 # first pass's separate protruding eye discs are deliberately gone.
 c=Vector(c);R=Matrix.Rotation(side,3,'Z')@Matrix.Rotation(slant,3,'Y')
 no=(R@Vector((0,-1,0))).normalized();tree=surface_tree(skin) if skin else None
 def q(x,z,d):
  p=c+R@Vector((x,0,z))
  if tree:p=surface_point(tree,p,no)
  return p+no*d
 N=60;nr=18;V=[];F=[];C=[];UV=[]
 for back in (False,True):
  for i in range(nr+1):
   r=max(.002,i/nr)
   for j in range(N):
    a=j*2*pi/N;ux=r*cos(a);vz=r*sin(a)*(.62+.38*abs(sin(a)))
    x=w*ux;z=h*vz
    # True depth is under one hundredth of a model unit, and tapers to the eyelid.
    d=-.003 if back else .004+.010*(1-r*r)**.7
    V.append(tuple(q(x,z,d)));UV.append((.5+.5*ux,.5+.5*vz))
    ir=sqrt(((ux+.035)/(iris_width if iris_width is not None else (.46 if predatory else .54)))**2+((vz+.015)/.88)**2)
    ang=math.atan2(vz,ux+.035);fiber=.85+.15*cos(ang*21+.6*sin(ang*5))**2
    sclera=mix(sclera_colors[0],sclera_colors[1],.43*gauss(vz,.75,.24)+.14*gauss(r,.96,.17))
    pigment=mix(iris,IVORY,.26*gauss(ir,.49,.33));pigment=grade(pigment,fiber*(1-.60*smooth((ir-.73)/.27)))
    pigment=mix(pigment,sclera,smooth((ir-.94)/.12))
    pr=sqrt(((ux+.035)/(.13 if predatory else .245))**2+((vz+.015)/(.67 if predatory else .49))**2)
    pigment=mix('#111727',pigment,smooth((pr-.82)/.28))
    rim=smooth((r-.84)/.15);pigment=mix(pigment,'#182339',rim)
    C.append(grade(pigment,.90+.1*(1-r)))
 S=(nr+1)*N
 for back in (False,True):
  off=S if back else 0
  for i in range(nr):
   for j in range(N):
    a=off+i*N+j;b=off+i*N+(j+1)%N;f=(a,b,b+N,a+N);F.append(f[::-1] if back else f)
 F.extend([tuple(reversed(range(N))),tuple(S+j for j in range(N))])
 for j in range(N):
  a=nr*N+j;b=nr*N+(j+1)%N;F.append((a,b,b+S,a+S))
 mesh(name+' • optic continuous fitted almond',V,F,OPTIC(),bone,C,UV)
 # Narrow eyelid shadow overlaps the upper rim rather than a raised
 # round ring. It is seated into the actual local corneal projection.
 pts=[q(w*u,h*sqrt(max(0,1-u*u))*(.70+.3*sqrt(max(0,1-u*u))),.011) for u in (-1,-.70,-.28,.16,.58,1)]
 filament(name+' • optic sculpted upper lid',pts,.0055 if predatory else .0065,bone,'#25334b',INK())
 # Tiny actual catchlight; framed on the same local surface rather than
 # appearing as a separate raised button.
 p=q(-w*.16,h*.25,.015)
 ellipsoid(name+' • optic eye catchlight',p,(w*.085,.0018,h*.090),LIGHT(),'#e9f2f0',bone,n=12,m=8,rot=R)
def crescent(name,center,radius,a0,a1,bone,base=BLUE,twist=0,thick=.035):
 # Open solid sweeping arc with tapered chiseled ends, faceted inner
 # bevel and asymmetric cross section. Not a torus/line sprite.
 c=Vector(center);R=Matrix.Rotation(twist,3,'X');V=[];F=[];C=[];UV=[];N=28;M=8
 for i in range(N+1):
  t=i/N;a=a0+(a1-a0)*t;r=radius*(1+.035*sin(t*7));width=thick*(.12+.88*sin(pi*t)**.64)
  for j in range(M):
   b=j*2*pi/M;v=Vector(((r+width*cos(b))*cos(a),width*.62*sin(b),(r+width*cos(b))*sin(a)))
   V.append(tuple(c+R@v));UV.append((j/M,t))
   C.append(grade(mix(base,IVORY,.22*max(0,sin(b))),.58+.45*abs(cos(b))+.13*sin(t*7)))
 for i in range(N):
  for j in range(M):
   a=i*M+j;b=i*M+(j+1)%M;F.append((a,b,b+M,a+M))
 F.extend([tuple(reversed(range(M))),tuple(N*M+j for j in range(M))])
 return mesh(name,V,F,METAL(),bone,C,UV)
def strip(name,points,widths,bone,base=NIGHT,highlight=BLUE,twist=None,normal=(0,-1,0)):
 # Twisted weighted closed veils; a real edge and inner fold, never cards.
 pts=[Vector(p) for p in points];steps=30;cols=11;V=[];F=[];C=[];UV=[];W=[]
 for back in (False,True):
  for i in range(steps+1):
   t=i/steps;c=sk.cat(pts,t);tan=(sk.cat(pts,min(1,t+.004))-sk.cat(pts,max(0,t-.004))).normalized()
   no=Vector(normal)-tan*Vector(normal).dot(tan)
   if no.length<.04:no=Vector((1,0,0))-tan*tan.x
   no.normalize();side=tan.cross(no).normalized()
   R=Matrix.Rotation(sk.cat(twist,t) if twist else .24*sin(t*pi*2),3,tan);no=R@no;side=R@side
   width=max(.003,sk.cat(widths,t))
   for j in range(cols):
    u=2*j/(cols-1)-1;fold=.23*width*(1-u*u)+.08*width*sin(u*6+t*5)*sin(pi*t)
    q=c+side*(width*u)+no*(fold+(.005 if back else -.005));V.append(tuple(q));UV.append((j/(cols-1),t))
    paint=mix(base,highlight,.17+.45*gauss(u,.68,.25)+.21*gauss(t,.52,.37))
    C.append(grade(paint,(.73+.28*(1-u*u)+.10*sin(t*12+u))*(.80 if back else 1)))
    W.append(bone(q,t) if callable(bone) else {bone:1})
 n=(steps+1)*cols
 for back in (False,True):
  off=n if back else 0
  for i in range(steps):
   for j in range(cols-1):
    a=off+i*cols+j;q=(a,a+1,a+1+cols,a+cols);F.append(q[::-1] if back else q)
 boundary=list(range(cols))+[i*cols+cols-1 for i in range(1,steps+1)]+[steps*cols+j for j in range(cols-2,-1,-1)]+[i*cols for i in range(steps-1,0,-1)]
 for a,b in zip(boundary,boundary[1:]+boundary[:1]):F.append((a,b,b+n,a+n))
 return mesh(name,V,F,SILK(),W,C,UV)
def wing(name,root,outline,normal,bone,base=NIGHT,accent=VIO,pattern=0):
 # Four true closed pinions. Preserve original artist-controlled
 # pointed silhouette, with actual curved scallops between contour
 # handles, a rich ocellus and fine directional painted membranes.
 r=Vector(root);handles=[Vector(p) for p in outline];no=Vector(normal).normalized()
 samples=4;pts=[];indices=[]
 for j in range(len(handles)):
  A,B,C,D=[handles[(j+k)%len(handles)] for k in (-1,0,1,2)]
  for i in range(samples):
   u=i/samples;cat=.5*(2*B+(-A+C)*u+(2*A-5*B+4*C-D)*u*u+(-A+3*B-3*C+D)*u*u*u)
   # Keep the point controls sharp at the most distal apex.
   pts.append(B.lerp(C,u)*.33+cat*.67);indices.append(j+u)
 V=[];F=[];C=[];UV=[];n=len(pts);rings=23
 maxx=max(abs(p.x-r.x) for p in handles);zlo=min(p.z-r.z for p in handles);zhi=max(p.z-r.z for p in handles)
 for back in (False,True):
  for i in range(rings):
   t=max(.004,i/(rings-1))
   for j,p in enumerate(pts):
    idx=indices[j];a=idx/len(handles)*2*pi;fold=.052*sin(pi*t)*(.65+.35*cos(idx*.9+pattern))
    q=r+(p-r)*t+no*(fold+(.004 if back else -.004))
    V.append(tuple(q));UV.append((j/n,t))
    x=abs(q.x-r.x)/maxx;z=((q.z-r.z)-zlo)/max(.01,zhi-zlo)
    # Designed ocellus: deep iris, lilac chased ring and asymmetric
    # ivory star. Smaller secondary flecks repeat the visual language.
    cx,cz=(.70,.67) if pattern<.3 else (.70,.50)
    uu=(x-cx)/(.18 if pattern<.3 else .21);vv=(z-cz)/.22
    rr=sqrt(uu*uu+vv*vv);theta=math.atan2(vv,uu)
    star=.25+.21*abs(cos(theta*2))**7
    wingc=mix(base,accent,.43+.30*gauss(t,.70,.29)*(.75+.25*sin(a*3+pattern)))
    wingc=mix(wingc,'#141c38',.54*gauss(t,.99,.12)+.40*gauss(rr,1.05,.23))
    wingc=mix(wingc,'#82b3ad',.76*gauss(rr,.72,.18)+.20*gauss(t,.51,.16)*abs(cos(a*5))**5)
    wingc=mix(wingc,'#cfa674',.43*gauss(rr,.94,.06)+.22*gauss(t,.94,.065))
    wingc=mix(wingc,'#222b4d',.79*gauss(rr,.34,.30))
    wingc=mix(wingc,IVORY,.92*smooth((star-rr)/.15))
    for fx,fz,sz in ((.46,.41,.043),(.58,.28,.031),(.86,.48,.033)):
     d=sqrt(((x-fx)*.95)**2+((z-fz)*.66)**2);wingc=mix(wingc,BLUE,.50*gauss(d,0,sz))
    C.append(grade(wingc,(.70+.31*sin(pi*t)+.14*gauss(t,.84,.10))*(.82 if back else 1)))
 nlayer=n*rings
 for back in (False,True):
  off=nlayer if back else 0
  for i in range(rings-1):
   for j in range(n):
    a=off+i*n+j;b=off+i*n+(j+1)%n;q=(a,b,b+n,a+n);F.append(q[::-1] if back else q)
 for i in (0,rings-1):
  for j in range(n):
   a=i*n+j;b=i*n+(j+1)%n;F.append((a,b,b+nlayer,a+nlayer))
 return mesh(name,V,F,SILK(),bone,C,UV)
