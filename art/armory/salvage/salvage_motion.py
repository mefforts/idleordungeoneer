"""Excavation, restoration and lapidary motions for the original Iron Vigil."""
from pathlib import Path
import math,sys
from math import sin,cos,pi,sqrt
from mathutils import Vector as V,Matrix,Quaternion as Q
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"labor"))
from labor_motion import Swing,rotation,curve,clamp,matrix

KNEE=V((-.145,-.060,.080))
RTOE=.221
BEAM=V((0,.296,.178))
SOIL=V((-.034,-.780,.180))
FURROW=V((-.034,-.580,.180))
LOOP=V((.212,-.571,.482))
FOUND=V((.296,-.616,.631))
LIFT=[.5625,.8125,1.]
HINGE=-31.
PIVOT=-16.
BODY={
 'scavenge':[
 (0,-.011,-.045,0,12,25,36,-8,22),
 (.125,-.027,-.034,0,11,23,34,-12,19),
 (.234375,-.027,-.028,0,12,22,34,-14,20),
 (.3125,-.018,-.045,0,13,26,36,-10,23),
 (.421875,-.006,-.057,0,16,29,43,-1,26),
 (.5,.009,-.083,0,18,34,47,5,30),
 (.546875,.011,-.083,0,18,34,47,5,31),
 (.6875,-.017,-.065,0,16,31,43,2,29),
 (.8125,.004,-.037,0,12,25,34,4,17),
 (.9375,-.007,-.038,0,11,23,33,-3,20),
 (1,-.011,-.045,0,12,25,36,-8,22)]
}

def smooth(x):
 q=clamp(x)
 return q*q*(3-2*q)

def lift(t):
 a,b,c=LIFT
 return smooth((t-a)/(b-a))-smooth((t-b)/(c-b))

def salvage(t):
 # The edge breaks a crust, claws it back and clears it for the next cut.
 # During the draw the edge is locked to a horizontal groove in the soil.
 x,y,z,angle,twist=curve([
 (0,-.146,-.644,.455,8,13),
 (.125,-.161,-.623,.721,38,11),
 (.234375,-.227,-.586,.876,64,9),
 (.3125,-.153,-.648,.690,35,12),
 (.421875,-.088,-.769,.418,5,16),
 (.5,*SOIL,-22,19),
 (.6875,*FURROW,-22,19),
 (.75,-.069,-.544,.290,-11,15),
 (.875,-.112,-.597,.427,3,12),
 (1,-.146,-.644,.455,8,13)
 ],t)
 tip=V((x,y,z))
 if .5<=t<=.6875:
  tip=SOIL.lerp(FURROW,smooth((t-.5)/.1875))
 axis=rotation('z',twist)@rotation('x',180-angle)
 f=lift(t)
 hook=LOOP.lerp(FOUND,f)
 hold=rotation('z',HINGE)@rotation('x',PIVOT*f)@rotation('z',90)@rotation('x',180)
 return matrix(tip-axis@BEAM,axis),matrix(hook,hold)

SHARD=V((-.010,-.416,1.019))
REVEAL=V((.018,-.407,1.095))
SHARD_YAW=-.61
SHARD_TILT=-.868
TURN=.24
HANDLE=V((.151,0,-.014))
FACE=[(-.078,.036),(.078,.036),(.078,-.036),(-.078,-.036)]
DUST=[.125,.375,.5,.75]
REVEAL_PHASES=[.75,.9375,1.125]
BRUSH=V((0,.177,0))
BRUSH_TILT=.718
BODY["clean"]=[
 (0,.009,-.015,.824,5,8,10,-4,12),
 (.125,-.016,-.028,.814,7,11,16,-5,19),
 (.25,-.003,-.047,.805,10,13,19,4,20),
 (.375,.018,-.063,.790,12,18,23,10,21),
 (.5,.011,-.054,.799,11,15,21,8,18),
 (.625,-.009,-.035,.811,9,12,17,3,20),
 (.75,-.021,-.025,.818,7,10,15,-7,19),
 (.875,.003,-.016,.825,5,9,11,-3,14),
 (.9375,.013,-.013,.827,5,8,9,-1,11),
 (1,.009,-.015,.824,5,8,10,-4,12)]
def reveal(t):
 a,b,c=REVEAL_PHASES
 t=t if t>=.125 else t+1
 return smooth((t-a)/(b-a))-smooth((t-b)/(c-b))

def shard(t):
 f=reveal(t)
 q=rotation('z',math.degrees(SHARD_YAW))@rotation('x',90+math.degrees(SHARD_TILT+TURN*f))
 return matrix(SHARD.lerp(REVEAL,f),q)

def brushing(t):
 # Reposition only on the airborne return. Keep the bent bristle tips
 # together on the plane for both full passes.
 q=shard(t)
 rise=reveal(t)
 mark=V((FACE[0][0],FACE[0][1],0))
 for i,(a,b) in enumerate(zip(DUST,DUST[1:])):
  if a<=t<=b:
   mark=V((*V(FACE[i]).lerp(V(FACE[i+1]),smooth((t-a)/(b-a))),0))
   if i==1:mark.z+=.032*sin(pi*(t-a)/(b-a))**2
 if t>DUST[-1] or t<DUST[0]:
  r=(t-DUST[-1])%1/.375
  mark=V((-.078-rise*.098,-.036+.072*smooth(r),.051*rise))
 tip=q@mark
 phi=BRUSH_TILT-.31*rise
 axes=Matrix(((0,1,0),(sin(phi),0,-cos(phi)),(-cos(phi),0,-sin(phi)))).transposed()
 axis=q.to_quaternion()@axes.to_quaternion()
 return matrix(tip-axis@BRUSH,axis),matrix(q@HANDLE,q.to_quaternion()@rotation('x',124))

GEM=V((.018,-.515,1.094))
GEM_YAW=-.78
GEM_PITCH=.52
TWIST=-.51
TURN_KEYS=[.1875,.4375,.8125,1.]
HANDLE_DEPTH=.158
TABLE=[(-.041,.054,.008),(.041,.054,.008)]
CUT=[.625,.75]
FACET=V((0,.193,0))
CHISEL_BIAS=.64
BODY['polish']=[
 (0,-.010,-.037,.807,8,12,16,-5,17),
 (.1875,-.023,-.027,.813,7,10,15,-10,16),
 (.34375,-.026,-.027,.812,6,11,16,-8,14),
 (.4375,-.018,-.032,.808,8,14,18,-6,15),
 (.53125,-.001,-.038,.806,8,14,19,-1,17),
 (.625,.014,-.053,.792,11,15,21,6,21),
 (.71875,.025,-.060,.788,11,17,23,10,20),
 (.796875,.024,-.05,.796,10,16,21,7,18),
 (.875,.004,-.04,.807,9,14,18,3,16),
 (1,-.010,-.037,.807,8,12,16,-5,17)]

def turn(t):
 a,b,c,d=TURN_KEYS
 return 1-smooth((t-a)/(b-a))+smooth((t-c)/(d-c))

def vise(t):
 base=rotation('z',math.degrees(GEM_YAW))@rotation('x',90+math.degrees(GEM_PITCH))
 return matrix(GEM,base@rotation('y',math.degrees(turn(t)*TWIST)))

def polish(t):
 q=vise(t)
 x,y,z,bias=curve([
 (0,-.088,.115,.028,.62),
 (.1875,-.114,.149,.05,.53),
 (.375,-.125,.198,.083,.37),
 (.4375,-.114,.187,.077,.43),
 (.546875,-.060,.108,.028,.58),
 (.625,*TABLE[0],CHISEL_BIAS),
 (.75,*TABLE[1],CHISEL_BIAS),
 (.8125,.028,.081,.013,.68),
 (.90625,-.036,.114,.024,.65),
 (1,-.088,.115,.028,.62)
 ],t)
 mark=V((x,y,z))
 if CUT[0]<=t<=CUT[1]: mark=V(TABLE[0]).lerp(V(TABLE[1]),smooth((t-CUT[0])/(CUT[1]-CUT[0])))
 base=vise(.625).to_quaternion()
 tip=GEM+base@mark
 axes=Matrix(((0,0,-1),(cos(bias),-sin(bias),0),(-sin(bias),-cos(bias),0))).transposed()
 axis=base@axes.to_quaternion()
 return matrix(tip-axis@FACET,axis),matrix(q@V((0,-HANDLE_DEPTH,0)),q.to_quaternion())

class Salvage(Swing):
    def pose(self,kind,t):
        kneel=kind=="scavenge"
        I = Matrix.Identity(4)
        world = {None: I}

        def parent(key):
            return world[self.parents[key]]

        def anchor(key):
            return parent(key) @ self.local[key].translation

        def orient(key, q, pos=None):
            world[key] = matrix(anchor(key) if pos is None else pos, q @ self.rest[key].to_quaternion())

        def point(key, target, roll=0.0):
            delta = (target - anchor(key)).normalized()
            q = (self.rest[key].to_3x3() @ V((0, 1, 0))).rotation_difference(delta)
            orient(key, Q(delta, roll) @ q)

        def chain(start, mid, end, pole):
            shoulder = anchor(start)
            axis = end - shoulder
            reach = axis.length
            axis.normalize()
            u, v = self.length[start], self.length[mid]
            length = clamp(reach, abs(u - v) + 0.003, u + v - 0.002)
            self.error[start].append((abs(length - reach), kind, t))
            along = (u * u - v * v + length * length) / (2 * length)
            bend = V(pole) - shoulder
            bend -= axis * bend.dot(axis)
            if kind=="clean" and start=="upper_arm.L":
                # Rotate only the elbow plane during the reveal. The hand
                # keeps its grip on the bail as the forearm opens outward.
                bend = Q(axis, math.radians(-30 * reveal(t))) @ bend
            elbow = (
                shoulder + axis * along + bend.normalized() * sqrt(max(0.00001, u * u - along * along))
            )
            point(start, elbow)
            # Transport the upper limb orientation to the elbow/knee first.
            # Rotating the forearm straight from its bind direction risks a
            # near-antipodal flip partway through a steep downward strike.
            inherited = world[start].to_quaternion() @ self.rest[start].to_quaternion().inverted()
            forward = inherited @ (self.rest[mid].to_3x3() @ V((0, 1, 0)))
            swing = forward.rotation_difference((shoulder + axis * length - elbow).normalized())
            orient(mid, swing @ inherited)

        right,left={"scavenge":salvage,"clean":brushing,"polish":polish}[kind](t)
        x,y,z,hip,spine,pitch,yaw,gaze=curve(BODY[kind],t)
        world["root"]=self.rest["root"].copy()
        pelvis=rotation("z",yaw*.22)@rotation("x",hip)
        if kneel:
            # The resting knee carries the weight. Recover the height of
            # the hip from that knee and the exact femur length.
            offset=pelvis@(self.rest["thigh.R"].translation-self.rest["pelvis"].translation)
            h=V((x,y,0))+offset-KNEE
            z=KNEE.z+sqrt(self.length["thigh.R"]**2-h.x**2-h.y**2)-offset.z
        orient("pelvis",pelvis,V((x,y,z)))
        orient("spine",rotation("z",yaw*.6)@rotation("x",spine))
        chest=rotation("z",yaw)@rotation("x",pitch)@rotation("y",yaw*.14)
        orient("chest",chest)
        look=-8+22*lift(t) if kneel else -4+64*(right@BRUSH).x
        if kind=='polish':look=-7+65*(right@FACET).x
        orient("neck",rotation("z",yaw*.36+look*.31)@rotation("x",pitch*.61+gaze*.39))
        orient("head",rotation("z",look)@rotation("x",gaze))
        for side,sign in [("R",-1),("L",1)]:
            s="."+side
            if kneel and side=='R':
                point("thigh.R",KNEE)
                d=RTOE-KNEE.z
                boot=KNEE+V((-.033,sqrt(self.length['shin.R']**2-d*d-.033**2),d))
                point("shin.R",boot)
                orient("foot.R",rotation("z",8)@rotation("x",64))
            elif kneel:
                chain("thigh.L","shin.L",V((.318,-.326,.1074)),(.501,-.56,.57))
                orient("foot.L",rotation("z",32))
            else:
                ankle=V((sign*.15,-sign*.049,.112))
                chain("thigh"+s,"shin"+s,ankle,(sign*.255,-.62,.474))
                orient("foot"+s,rotation("z",sign*(14 if sign>0 else 21)))
            thrust=right if sign<0 else left
            reach=clamp((-thrust.translation.y-.278)/.25)
            orient("clavicle"+s,chest@rotation("z",-sign*(8+9*reach))@rotation("y",-sign*(1+2*reach)))
            roll=curve([(0,-11),(.203125,-28),(.3125,-21),(.390625,-12),(.5,-42),(.6875,-28),(.8125,-13),(1,-11)],t)[0] if sign<0 else 25
            if kind=="clean":roll=-233 if sign<0 else 43+49*reveal(t)
            if kind=="polish":roll=-251 if sign<0 else 70+25*turn(t)
            palm=thrust@rotation("y",roll).to_matrix().to_4x4()@self.grip[side]
            pole=V((sign*.59,.1,1.1))
            mid=self.rest["hand"+s].inverted()@self.rest["middle.01"+s].translation
            finger=palm.to_3x3()@mid.normalized()
            pole=pole.lerp(palm.translation-.46*finger,.80)
            chain("upper_arm"+s,"forearm"+s,palm.translation,pole)
            palm.translation=anchor("hand"+s)
            world["hand"+s]=palm
            world["weapon"+s]=thrust
        for key in self.names:
            if key in world:
                continue
            b = self.local[key]
            if key in self.digits:
                q = self.digits[key]
                world[key] = parent(key) @ b @ q
            elif key.startswith("cloth."):
                # A damped arc trails the shoulder and waist. Every existing
                # panel row, including the inset hem rails, moves on its own
                # follow-through, fixed at the sewn row.
                parts = key.split(".")
                row = int(parts[-2])
                col = int(parts[-1])
                cape = self.parents[key] == "chest"
                steps = 3 if "stream" in key else 5 if cape else 4
                w = clamp(row / steps)
                lag = (t - 0.100 * w) % 1
                _, _, _, old_hip, _, old_pitch, old_yaw, _ = curve(BODY[kind], lag)
                position = anchor(key)
                if cape:
                    v = self.rest[key].translation - self.rest["chest"].translation
                    partial = rotation("z", old_yaw * (1 - 0.50 * w)) @ rotation(
                        "x", old_pitch * (1 - 0.55 * w)
                    )
                    q = world["chest"].translation + partial @ v
                    q += (
                        V(
                            (
                                (0.013 if kneel else 0.008) * sin(2 * pi * lag + 0.3 * col),
                                0.041 + (0.014 if kneel else 0.009) * sin(pi * (t + 0.10)) ** 2,
                                0.005 * cos(2 * pi * lag + col),
                            )
                        )
                        * w
                    )
                    position = position.lerp(q, w)
                else:
                    left = "L" in key
                    sign = 1 if left else -1
                    suffix = "L" if left else "R"
                    knee = world["shin." + suffix].translation
                    thigh = world["thigh." + suffix].translation
                    # Seat the first row on the original waistband. Drape
                    # following rows around the posed thigh capsule and then
                    # release the frayed lower edge just below the knee.
                    weight = clamp(w * 2)
                    along = clamp((thigh.z - position.z) / max(0.10, thigh.z - knee.z))
                    bone = thigh.lerp(knee, along)
                    if "front" in key:
                        position.y += min(0, bone.y - 0.123 - position.y) * weight
                        position.z += (0.027 if left else 0.010) * w
                    else:
                        position.x += sign * max(0, abs(bone.x) + 0.057 - abs(position.x)) * weight
                        position.y += sign * 0.017 * w
                    position.x += sign * w * (0.017 + 0.011 * sin(2 * pi * lag))
                o = parent(key) @ b
                o.translation = position
                world[key] = o
            else:
                world[key] = parent(key) @ b
        return {k: parent(k).inverted() @ world[k] for k in self.names}, world
