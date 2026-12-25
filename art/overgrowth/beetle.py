from sculpt_kit import *
def build_beetle():
    bones={'root':((0,0,0),(0,0,.13),None),'body':((0,.10,.23),(0,.10,.53),'root'),'head':((0,-.25,.29),(0,-.49,.35),'body'),'antenna':((.04,-.13,.53),(.07,-.09,.75),'body')}
    legpoints={}
    for s,k in [(-1,'L'),(1,'R')]:
        bones['jaw'+k]=((s*.14,-.42,.27),(s*.21,-.64,.24),'head')
        for j,(y,z,dy,dx) in enumerate([(-.24,.29,-.24,.52),(.035,.30,-.015,.56),(.28,.26,.22,.51)]):
            a=(s*.225,y,z);b=(s*(.39+(.025 if j==1 else 0)),y+dy*.55,z+.075);c=(s*dx,y+dy,.065);d=(s*(dx+.065),y+dy-.024,.012)
            legpoints[k,j]=[a,b,c,d]
            bones[f'leg{k}{j}']= (a,b,'body');bones[f'shin{k}{j}']=(b,c,f'leg{k}{j}');bones[f'toe{k}{j}']=(c,d,f'shin{k}{j}')
    rig=make_rig('moss_beetle',bones)
    # Lower insect body is a continuous abdomen with distinct ribbed flank.
    def torso(x,y,z,a,t):
        q=1+.025*sin(y*18+a*3)
        return (x*q,y,z+.006*cos(a*6+t*6))
    loft('black cuticle abdomen',[(.13,0,.09,.08,.18),(.19,0,.10,.25,.41),(.29,0,.12,.32,.46),(.42,0,.12,.29,.42),(.57,0,.12,.17,.28),(.61,0,.10,.023,.025)],CHITIN(),'#40332b','body',n=48,m=36,sculpt=torso,relief=.08)
    for j in range(5):
        y=-.18+j*.13
        for s in [-1,1]:
            path('abdominal interlocking rib '+str(j)+'.'+str(s),[(s*.14,y,.20),(s*.255,y+.025,.235),(s*.30,y+.025,.305),(s*.25,y+.045,.37)],[.025,.037,.043,.019],[.014,.025,.022,.011],BARK(),['#5d402e','#7a5035','#513a2b'][j%3],'body',steps=18,n=13,relief=.13)
    # Bilateral raised elytra are continuous, warped, sculpted carapace shells.
    def shell(sign):
        vs=[];fs=[];cs=[];uv=[];nt=38;na=22
        ys=[-.30,-.23,-.06,.14,.33,.49,.59];widths=[.08,.24,.337,.382,.352,.22,.025];top=[.39,.48,.59,.65,.58,.45,.26];sidez=[.30,.30,.30,.29,.26,.24,.22]
        for layer in range(2):
            for i in range(nt+1):
                t=i/nt;y=ys[0]+(ys[-1]-ys[0])*t;w=sample(ys,widths,y);z=sample(ys,top,y);edge=sample(ys,sidez,y)
                for j in range(na+1):
                    a=j/na*pi*.51;rr=1+.025*sin(t*23+a*8+sign)+.016*cos(a*19-t*8)
                    # slight twist and segmented longitudinal ridges. Centre seam remains split.
                    x=sign*(.012+w*sin(a)*rr);yy=y+.027*sin(a)*sin(t*8+sign)
                    zz=edge+(z-edge)*cos(a)**.81 if cos(a)>=0 else edge+.003
                    ridge=.007*(.5+.5*cos(a*21+t*8))**7
                    zz+=ridge+.009*sin(t*16+sign)*sin(a)
                    if layer:zz-=.022;xx=x-sign*.007*sin(a)
                    else:xx=x
                    vs.append((xx,yy,zz));uv.append((j/na,t))
                    base=mix('#534136','#8f6242',.26+.40*(1-sin(a))+.11*sin(t*16+sign))
                    cs.append(grade(base,(.83+.23*(1-sin(a))+.12*cos(a*7+t*8)**2)*(.68 if layer else 1)))
        span=(nt+1)*(na+1);stride=na+1
        for layer in range(2):
            off=layer*span
            for i in range(nt):
                for j in range(na):
                    a=off+i*stride+j;b=a+1;c=b+stride;d=a+stride;fs.append((a,b,c,d) if layer==0 else (d,c,b,a))
        for i in range(nt):
            for j in [0,na]:
                a=i*stride+j;b=a+stride;fs.append((a,b,b+span,a+span))
        for i in [0,nt]:
            for j in range(na):
                a=i*stride+j;b=a+1;fs.append((a,a+span,b+span,b))
        mesh('sculpted divided elytron '+str(sign),vs,fs,CHITIN(),'body',cs,uv)
    shell(-1);shell(1)
    # Large armor scales follow the dome from central split to lateral edge.
    for s in [-1,1]:
        for row in range(4):
            y=-.20+row*.19;z=[.51,.615,.595,.48][row]
            for j in range(2):
                a=(s*(.025+j*.13),y,z-(.07 if j else 0))
                b=(s*(.19+j*.15),y+.135,z-.15-(.055 if j else 0))
                leaf('laminated chitin shield '+str(s)+'.'+str(row)+'.'+str(j),a,b,.085+j*.011,CHITIN(),['#99704a','#73513d','#80543c','#5d4235'][(row+j)%4],'body',bend=(s*.045,.01,.029),normal=(s*.45,0,.9),lobe=1,step=20,n=13,thickness=.020)
                p=Vector(a);q=Vector(b);delta=q-p
                path('carved elytron edge '+str(s)+'.'+str(row)+'.'+str(j),[tuple(p+delta*.20+Vector((s*.022,.004,.032))),tuple(p+delta*.47+Vector((s*.045,.010,.039))),tuple(p+delta*.75+Vector((s*.025,.009,.025)))],[.004,.007,.002],[.003,.004,.001],BARK(),'#a17a53','body',steps=13,n=7)
    # Low armored head with intentional cheek plates, horn crest and amber eyes.
    loft('sculpted armored stag head',[(.17,0,-.30,.055,.06),(.21,0,-.36,.16,.13),(.28,0,-.375,.22,.18),(.36,0,-.33,.21,.15),(.44,0,-.27,.16,.12),(.52,0,-.24,.035,.029)],CHITIN(),'#54372a','head',n=46,m=34,relief=.10)
    for s,k in [(-1,'L'),(1,'R')]:
        eye('amber chitin eye '+k,s*.15,-.467,.34,.048,.052,'head','#d3832b','#30160d')
        leaf('sloping head brow '+k,(s*.035,-.23,.51),(s*.19,-.51,.35),.091,CHITIN(),'#8b5c3c','head',bend=(s*.04,-.055,.037),normal=(s*.3,-.4,1),lobe=1,step=22,n=13,thickness=.024)
        leaf('cheek plate '+k,(s*.15,-.32,.39),(s*.22,-.52,.22),.055,BARK(),'#96663f','head',bend=(s*.039,-.045,.005),normal=(s*.7,-.7,.15),step=17,n=10,thickness=.018)
        path('curved carved mandible '+k,[(s*.14,-.48,.276),(s*.23,-.57,.26),(s*.27,-.69,.22),(s*.22,-.80,.19),(s*.090,-.86,.185)],[.069,.076,.061,.043,.002],[.050,.043,.030,.021,.002],CREAM(),'#c49a67','jaw'+k,steps=34,n=22,normal=(0,0,1),relief=.15,paint=lambda v,a,t,g:grade(mix('#a77743','#e2c197',.22+.67*t),.83+.19*(1-g)))
        for j,(x,y,z) in enumerate([(.21,-.61,.247),(.24,-.70,.219),(.21,-.77,.197)]):
            path('inner tooth '+k+str(j),[(s*x,y,z),(s*(x-.047),y-.022,z+.007),(s*(x-.063),y-.042,z+.002)],[.022,.017,.002],[.021,.014,.002],CREAM(),'#e0b67b','jaw'+k,steps=12,n=10,normal=(0,0,1))
        # actual six articulated curved limbs; upper and tibia deformations
        # share skin weights at each mechanical joint.
        for j in range(3):
            a,b,c,d=map(Vector,legpoints[k,j]);mid=a.lerp(b,.40)+Vector((s*.016,0,.022));mid2=b.lerp(c,.54)+Vector((s*.022,.008,-.002))
            def weight(v,t,k=k,j=j):
                if t<.56:return mixbone(f'leg{k}{j}',f'shin{k}{j}',(t-.30)/.24)
                return mixbone(f'shin{k}{j}',f'toe{k}{j}',(t-.78)/.20)
            path('articulated leg '+k+str(j),[a,mid,b,mid2,c,d],[.063,.061,.049,.043,.025,.003],[.051,.056,.041,.036,.022,.003],CHITIN(),'#624633',weight,steps=36,n=18,normal=(0,-1,.4),relief=.16)
            leaf('leg dorsal shield '+k+str(j),tuple(a.lerp(b,.22)+Vector((s*.012,-.014,.012))),tuple(b.lerp(c,.30)+Vector((s*.022,-.014,.024))),.046,BARK(),'#95683e',f'leg{k}{j}',bend=(s*.026,-.005,.018),normal=(s*.65,0,.8),lobe=1,step=16,n=10,thickness=.014)
            leaf('tibia blade '+k+str(j),tuple(b.lerp(c,.2)+Vector((s*.014,-.010,.008))),tuple(c.lerp(d,.30)+Vector((s*.011,-.008,.014))),.032,BARK(),'#8d5d36',f'shin{k}{j}',bend=(s*.014,-.003,.012),normal=(s*.55,0,.8),lobe=1,step=14,n=10,thickness=.012)
            path('needle root toe '+k+str(j),[tuple(c),tuple(c.lerp(d,.68)),tuple(d)],[.027,.020,.002],[.021,.014,.002],CREAM(),'#ac7949',f'toe{k}{j}',steps=13,n=11,normal=(0,0,1),relief=.12)
        twig('jointed antenna '+k,[(s*.11,-.43,.40),(s*.18,-.54,.48),(s*.21,-.61,.55),(s*.18,-.65,.58)],.018,'#967642','head')
    # Thick patches of real leafy moss along the elytron seam, torn edge and
    # raised fern fronds. Leave enough of the carved body exposed to read.
    for s in [-1,1]:
        for j in range(15):
            y=-.18+(j%5)*.145+.018*sin(j*2.1);x=s*(.035+(j//5)*.079);z=.60-.11*(j//5)/2-.11*abs(y-.09)
            q=(x+s*.055,y+.035+.045*sin(j),z-.035-.014*(j%3))
            mossier('elytron moss '+str(s)+'.'+str(j),(x,y,z),q,.038+(.010 if j%3==0 else 0),['#607536','#849344','#54652d','#71853d'][j%4],'body',bend=(s*.012,.012,.027),normal=(s*.3,0,1),segments=18)
    twig('dorsal fern stem',[(.03,-.09,.57),(.025,-.075,.69),(.075,-.026,.79),(.11,-.003,.735)],.023,'#7e8540','antenna')
    for j in range(3):
        y=-.06+j*.033;z=.68+j*.034
        for s in [-1,1]:mossier('small dorsum fern '+str(j)+'.'+str(s),(.04,y,z),(.04+s*(.095-j*.012),y-.02,z+.022),.029,'#819444','antenna',bend=(s*.009,0,.016),normal=(0,0,1),segments=17)
    def idle(i,t):
        a=2*pi*t;pose(rig,'body',(0,0,.015*sin(a)),location=(0,0,.009*sin(a)));pose(rig,'head',(.033*sin(a),.025*cos(a),0));pose(rig,'antenna',(.10*sin(a-.4),.12*cos(a),.06*sin(a)))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'jaw'+k,(0,0,s*.045*sin(a+.2)))
    def travel(i,t):
        a=2*pi*t;pose(rig,'body',(.021*sin(a),0,.036*sin(a)),location=(0,0,.018*abs(sin(a))));pose(rig,'head',(.025*cos(a),0,-.022*sin(a)));pose(rig,'antenna',(.12*sin(a-.5),.12*cos(a),.07*sin(a)))
        for s,k in [(-1,'L'),(1,'R')]:
            for j in range(3):
                wave=sin(a+j*pi+(0 if s<0 else pi));pose(rig,f'leg{k}{j}',(.23*wave,.09*wave,s*.16*wave));pose(rig,f'shin{k}{j}',(-.32*max(0,wave),0,-s*.09*wave));pose(rig,f'toe{k}{j}',(.15*max(0,-wave),0,0))
    def attack(i,t):
        a=sin(pi*t);hit=sin(pi*clamp((t-.35)/.65));pose(rig,'body',(-.08*a+.20*hit,0,0),location=(0,0,-.015*a));pose(rig,'head',(.09*a-.20*hit,0,0));pose(rig,'antenna',(.22*a-.25*hit,0,.05*hit))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'jaw'+k,(0,0,s*(.50*a-.32*hit)));pose(rig,f'leg{k}0',(-.14*a,0,s*.11*a))
    for name,fn,frames in [('idle',idle,[0,12,24,36,48]),('travel',travel,[0,5,10,15,20,25,30]),('attack',attack,[0,6,12,18,24,30])]:anim(rig,name,frames,fn)
    return rig
