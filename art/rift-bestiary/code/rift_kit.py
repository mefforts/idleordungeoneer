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
def eye(name,c,w,h,bone,slant=0,iris=TEAL):
 # Fitted elliptical orbital recess. The dark pupil/small catchlight
 # contrast, not total emissive brightness, supplies expression.
 x,y,z=c;R=Matrix.Rotation(slant,3,'Y')
 ellipsoid(name+' • optic orbital rim',(x,y+.008,z),(w*1.10,.014,h*1.13),INK(),'#0c1329',bone,n=24,m=12,rot=R)
 ellipsoid(name+' • optic corneal lens',(x,y-.009,z),(w,.026,h),OPTIC(),'#182445',bone,n=24,m=14,rot=R)
 # Radially detailed iris disc on the original front surface.
 n=32;rings=8;V=[];F=[];C=[];UV=[]
 for i in range(rings+1):
  t=max(.001,i/rings)
  for j in range(n):
   a=j*2*pi/n;v=R@Vector((w*.75*t*cos(a),-.032-.009*(1-t*t),h*.83*t*sin(a)))
   V.append((x+v.x,y+v.y,z+v.z));UV.append((.5+.5*t*cos(a),.5+.5*t*sin(a)))
   fibre=.75+.22*cos(a*19+.6*sin(a*5))**2;paint=mix(iris,IVORY,.24*gauss(t,.47,.29))
   C.append(grade(paint,fibre*(1-.53*smooth((t-.70)/.30))))
 for i in range(rings):
  for j in range(n):
   a=i*n+j;b=i*n+(j+1)%n;F.append((a,a+n,b+n,b))
 mesh(name+' • optic radially carved iris',V,F,OPTIC(),bone,C,UV,closed=False)
 ellipsoid(name+' • optic pupil',(x,y-.043,z),(w*.28,.009,h*.44),INK(),'#101027',bone,n=20,m=12,rot=R)
 ellipsoid(name+' • optic catchlight',(x-w*.17,y-.052,z+h*.21),(w*.11,.003,h*.10),LIGHT(),'#f1f5e9',bone,n=12,m=8)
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
 # True folded, closed wing. The distinctive outer silhouette is supplied
 # as a hand-shaped contour; separate vein paths reinforce the membrane.
 r=Vector(root);pts=[Vector(p) for p in outline];no=Vector(normal).normalized();V=[];F=[];C=[];UV=[];n=len(pts);rings=11
 for back in (False,True):
  for i in range(rings):
   t=max(.006,i/(rings-1))
   for j,p in enumerate(pts):
    a=j/n*2*pi;fold=.052*sin(pi*t)*(.65+.35*cos(j*.9+pattern))
    q=r+(p-r)*t+no*(fold+(.004 if back else -.004))
    V.append(tuple(q));UV.append((j/n,t))
    # Dark leading edge, cobalt midfield, violet distal spots with a
    # star-shaped light-pigment center. Patterns are actual vertex color.
    wingc=mix(base,accent,.34+.35*gauss(t,.72,.25)*(.7+.3*sin(a*3+pattern)))
    ring=gauss(t,.79+.05*sin(a*3),.075)*(.4+.6*cos(a*2+pattern)**6)
    vein=.12*gauss(t,.42,.25)*(1+cos(a*5))
    C.append(grade(mix(wingc,BLUE,ring*.54+vein),(.70+.32*sin(pi*t)+.24*gauss(t,1,.09))*(.82 if back else 1)))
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
