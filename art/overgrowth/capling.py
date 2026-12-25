from sculpt_kit import *
def build_capling():
    bones={'root':((0,0,0),(0,0,.14),None),'body':((0,0,.15),(0,0,.43),'root'),'head':((0,0,.39),(0,0,.63),'body'),'cap':((0,0,.61),(.03,.02,.87),'head')}
    for s,k in [(-1,'L'),(1,'R')]:
        bones.update({f'arm{k}':((s*.18,-.01,.37),(s*.25,-.07,.25),'body'),f'hand{k}':((s*.25,-.07,.25),(s*.24,-.15,.20),f'arm{k}'),f'leg{k}':((s*.10,0,.16),(s*.15,-.03,.07),'root'),f'foot{k}':((s*.15,-.03,.07),(s*.17,-.14,.04),f'leg{k}')})
    rig=make_rig('capling',bones)
    # Slightly tilted, fluted bole. Broad root foot volumes blend into its torso.
    def torso(x,y,z,a,t):
        f=.013*cos(a*9+z*8)**3+.006*sin(a*5-z*17)
        return (x+f*cos(a),y+f*sin(a),z)
    def pigment(v,a,t,g):return grade(mix('#967156','#d3b994',.34+.47*t),.83+.14*(1-g)+.06*cos(a*8))
    loft('twisted fleshy stem',[(.05,0,.015,.10,.10),(.12,0,0,.19,.14),(.24,-.018,.01,.22,.16),(.35,.006,.03,.17,.15),(.47,.015,.015,.15,.14),(.57,.02,-.006,.19,.17),(.66,.04,.01,.21,.17),(.76,.05,.02,.07,.05)],CREAM(),'#d2b08c','body',n=50,m=38,sculpt=torso,paint=pigment)
    # Face is part of the stem anatomy, carved brow/cheek ridges.
    def face(x,y,z,a,t):
        f=max(0,-sin(a))**2
        y+=f*(.026*gauss(abs(x),.096,.065)*gauss(z,.49,.07)-.018*gauss(abs(x),.13,.06)*gauss(z,.43,.04)-.025*gauss(x,0,.045)*gauss(z,.437,.06)+.017*gauss(x,0,.085)*gauss(z,.375,.037))
        return (x,y,z)
    loft('soft mask stem face',[(.305,0,-.07,.04,.035),(.355,.002,-.085,.13,.09),(.42,.01,-.082,.196,.134),(.50,.016,-.07,.19,.15),(.58,.028,-.03,.15,.13),(.641,.03,.00,.06,.06)],CREAM(),'#dec4a0','head',n=44,m=32,sculpt=face,paint=lambda v,a,t,g:grade('#d7bb95',.88+.14*t+.12*sin(a*4)**2))
    for s in [-1,1]:
        x=s*.090+.006;y=-.195;z=.489+(.009 if s<0 else 0)
        eye('amber capling eye '+str(s),x,y,z,.057,.071,'head','#aa6b28','#261a16',look=.002*s)
        path('arched soft eyelid '+str(s),[(x-.053,-.214,z+.025),(x-.025,-.242,z+.062),(x+.025,-.239,z+.066),(x+.053,-.207,z+.036)],[.006,.016,.015,.005],[.006,.009,.011,.005],CREAM(),'#b69977','head',steps=14,n=10,relief=.01)
        for j in range(2):
            fissure('cheek crease '+str(s)+str(j),[(s*.126,-.201,.438-j*.017),(s*.153,-.186,.425-j*.017),(s*.166,-.164,.414-j*.013)],.003,'head','#805d48')
    ellipsoid('open crooked smile',(.012,-.217,.384),(.060,.013,.036),MATTE(),'#3e211b','head',n=32,m=18)
    ellipsoid('warm tongue',(.015,-.229,.370),(.030,.004,.010),CREAM(),'#b76e58','head',n=20,m=12)
    path('sculpted upper smile rim',[(-.058,-.211,.398),(-.021,-.237,.412),(.025,-.24,.410),(.071,-.205,.391)],[.009,.011,.011,.006],[.008,.008,.009,.004],CREAM(),'#e0c6a2','head',steps=18,n=12)
    # Layered flexible gill collar, broad organic flaps around neck and waist.
    for row in range(2):
        n=[13,14][row]
        for j in range(n):
            a=2*pi*j/n+row*.18;r=.135 if row==0 else .155;z=.425-row*.095
            if sin(a)<-.40 and row==0 and abs(cos(a))<.35:continue
            base=['#d0b494','#ad8569','#c6a481'][j%3]
            p=(cos(a)*r,.02+sin(a)*r*.83,z);q=(cos(a)*(r+.09),.02+sin(a)*(r+.048),z-.13-.040*sin(j*2))
            leaf('fluted collar lappet '+str(row)+'.'+str(j),p,q, .056,CREAM(),base,'body' if row else 'head',bend=(cos(a)*.048,sin(a)*.035,.015),normal=(cos(a),sin(a),.28),lobe=1,step=19,n=10,thickness=.015)
    # Russet mantle fragments and back shell, a little woodland charm.
    for j in range(10):
        a=.1+j*pi/9;r=.15;p=(cos(a)*r,.04+sin(a)*r,.34);q=(cos(a)*.25,.05+sin(a)*.19,.15+.018*sin(j*2))
        leaf('faded cap mantle '+str(j),p,q,.086,CAP(),['#9b4033','#6c302b','#834239'][j%3],'body',bend=(cos(a)*.034,sin(a)*.022,-.007),normal=(cos(a),sin(a),.1),lobe=2,step=20,n=10,thickness=.018)
    for s,k in [(-1,'L'),(1,'R')]:
        path('arm stem fold '+k,[(s*.17,0,.37),(s*.24,-.06,.30),(s*.25,-.12,.24),(s*.20,-.16,.21)],[.054,.059,.046,.043],[.05,.046,.039,.039],CREAM(),'#c6a27e',lambda v,t,k=k:mixbone('arm'+k,'hand'+k,(t-.45)/.35),steps=24,n=18,relief=.11)
        for j in range(3):
            x=s*(.19+j*.018);path('tiny finger '+k+str(j),[(x,-.164,.23),(x-.006*s,-.193,.208),(x-.022*s,-.204,.194)],[.016,.015,.005],[.014,.012,.004],CREAM(),'#dabd97','hand'+k,steps=12,n=10,relief=.05)
        path('short weight-bearing foot '+k,[(s*.095,.015,.17),(s*.13,-.006,.095),(s*.16,-.03,.045)],[.065,.069,.067],[.061,.063,.060],CREAM(),'#ae8968',lambda v,t,k=k:mixbone('leg'+k,'foot'+k,(t-.38)/.5),steps=20,n=16,relief=.04)
        for j in range(3):
            x=s*.14+(j-1)*.036
            path('root toe '+k+str(j),[(x,-.04,.045),(x+(j-1)*.020,-.116,.030),(x+(j-1)*.028,-.143,.008)],[.032,.030,.010],[.023,.022,.010],CREAM(),'#bc9870','foot'+k,steps=12,n=10)
    # Sculpted cap profile: off-center volume, scalloped and subtly cracked lip,
    # real drooping undergills. More than a sphere cap.
    rings=[(.004,.960),(.115,.956),(.235,.943),(.35,.913),(.43,.861),(.49,.802),(.54,.733),(.55,.686),(.53,.661),(.48,.655),(.39,.671),(.27,.695),(.16,.716),(.07,.725),(.002,.728)]
    n=80;v=[];f=[];cs=[];uv=[]
    for i,(r,z) in enumerate(rings):
        for j in range(n):
            a=2*pi*j/n;q=1+.044*sin(a*3+.3)+.022*cos(a*5-.4)+.018*sin(a*9);ctr=.028+(.018*cos(a))*r
            x=ctr+cos(a)*r*q;y=.04+sin(a)*r*.83*q;zz=z+(.025*sin(a*2+.7)+.016*cos(a*5))*min(1,r/.35) + .045*cos(a)*r
            v.append((x,y,zz));uv.append((j/n,i/(len(rings)-1)))
            base=('#8d332e' if i<7 else '#b69574' if i>=9 else '#9f5b42')
            cs.append(grade(base,.80+.22*(1-r/.55)+.10*cos(a*3+i*.28)))
    for i in range(len(rings)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;f.append((a,b,b+n,a+n))
    f.extend([tuple(reversed(range(n))),tuple((len(rings)-1)*n+j for j in range(n))])
    ob=mesh('asymmetric fluted russet cap',v,f,CAP(),'cap',cs,uv);ob.data.materials.append(CREAM())
    for p in ob.data.polygons:
        if p.index>=8*n and p.index<(len(rings)-1)*n:p.material_index=1
    # Thick, curved lamellae underneath the cap. Texture follows the curve and
    # the real silhouette reads from the ground-facing gameplay angle.
    for j in range(46):
        a=j*2*pi/46;spin=.045*sin(j*2.1);a2=a+spin
        inner=(.025+cos(a)*.095,.04+sin(a)*.079,.724)
        mid=(.025+cos(a2)*.31,.04+sin(a2)*.26,.674)
        outer=(.025+cos(a2+.025)*.495,.04+sin(a2+.025)*.414,.650+.018*sin(a*2))
        path('radial lamella '+str(j),[inner,mid,outer],[.004,.017,.005],[.008,.023,.006],CREAM(),['#c9a985','#af8e72','#d6b897'][j%3],'cap',steps=18,n=8,normal=(0,0,1),relief=.03)
    # Hand-placed flaky cream spots. Uneven sculpted edge and small raised ridges.
    # Fit the flaky cap scales to the actual analytic cap surface instead of
    # placing separate ellipsoids which can appear to float above it.
    def cap_height(x,y):
        x-=.028;y-=.04;y/=.83;a=math.atan2(y,x);q=1+.044*sin(a*3+.3)+.022*cos(a*5-.4)+.018*sin(a*9);r=sqrt(x*x+y*y)/q
        zs=[q[0] for q in rings[:8]];values=[q[1] for q in rings[:8]]
        return sample(zs,values,clamp(r,.004,.55))+(.025*sin(a*2+.7)+.016*cos(a*5))*min(1,r/.35)+.045*cos(a)*r
    spots=[(-.14,-.13,.065),(.12,-.04,.047),(.28,.12,.062),(-.31,.10,.070),(.01,.28,.072),(.36,-.15,.047),(-.29,-.28,.046),(.11,-.33,.061),(-.10,.04,.030)]
    for j,(x,y,r) in enumerate(spots):
        vs=[];fs=[];cs=[];uv=[];n=32;m=7
        for i in range(m+1):
            t=max(.005,i/m)
            for a1 in range(n):
                a=a1/n*2*pi;shape=1+.16*sin(a*5+j)+.09*cos(a*8+j*2)
                xx=x+cos(a)*r*t*shape;yy=y+sin(a)*r*t*.78*shape;zz=cap_height(xx,yy)+.003+.012*(1-t**1.4)+.003*sin(a*6+j)*(1-t)
                vs.append((xx,yy,zz));cs.append(grade('#d9c29e',.91+.09*(1-t)+.06*cos(a*5+j)));uv.append((.5+.5*cos(a)*t,.5+.5*sin(a)*t))
        for i in range(m):
            for j1 in range(n):
                a=i*n+j1;b=i*n+(j1+1)%n;fs.append((a,b,b+n,a+n))
        mesh('fitted cap wart scale '+str(j),vs,fs,CREAM(),'cap',cs,uv,closed=False)
    for j in range(16):
        a=j*2.399;r=.19+.23*((j*7%13)/13);x=.026+cos(a)*r;y=.04+sin(a)*r*.83;z=cap_height(x,y)+.004
        if any((x-q[0])**2+(y-q[1])**2<q[2]**2 for q in spots):continue
        ellipsoid('pale cap fleck '+str(j),(x,y,z),(.009,.008,.004),CREAM(),'#d7be94','cap',n=10,m=6)
    # One small moss frond at the base; contrast, not excess props.
    mossier('fern sprig on mantle',(-.155,.13,.34),(-.25,.17,.24),.037,'#71843e','body',bend=(-.02,.015,.015),normal=(-1,.15,.4))
    def idle(i,t):
        a=2*pi*t;pose(rig,'body',(0,.025*sin(a),0),scale=(1+.02*sin(a),1+.014*sin(a),1-.025*sin(a)));pose(rig,'head',(.02*sin(a),0,.035*sin(a)));pose(rig,'cap',(.035*sin(a-.5),.05*cos(a),.025*sin(a)))
    def travel(i,t):
        a=2*pi*t;b=abs(sin(a));pose(rig,'root',(0,0,0),location=(0,0,.053*b));pose(rig,'body',(.1,0,.06*sin(a)),scale=(1-.035*b,1-.035*b,1+.06*b));pose(rig,'cap',(.14*sin(a-.8),.06*cos(a),.06*sin(a-.5)))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'leg'+k,(.42*sin(a+s*pi/2),0,0));pose(rig,'arm'+k,(-.30*sin(a+s*pi/2),0,s*.06))
    def attack(i,t):
        a=sin(pi*t);b=sin(pi*clamp((t-.28)/.72));pose(rig,'body',(.08*a+.26*b,0,0),scale=(1+.16*a,1+.08*a,1-.14*a));pose(rig,'head',(-.08*a+.22*b,0,0));pose(rig,'cap',(-.24*a+.45*b,.08*sin(t*2*pi),0),scale=(1+.05*a,1+.05*a,1-.04*a))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(-.45*a,0,s*.37*a))
    for name,fn,frames in [('idle',idle,[0,12,24,36,48]),('travel',travel,[0,5,10,15,20,25,30]),('attack',attack,[0,6,12,18,24,30])]:anim(rig,name,frames,fn)
    return rig
