"""Bake and measure the three salvage skills on the existing armor rig."""
import math,sys
from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
sys.path.insert(0,str(here.parent/"timber"))
from salvage_motion import (Salvage,rotation,SOIL,FURROW,KNEE,LOOP,FOUND,LIFT,HINGE,PIVOT,salvage,lift,SHARD,REVEAL,SHARD_YAW,SHARD_TILT,TURN,HANDLE,FACE,DUST,REVEAL_PHASES,shard,brushing,GEM,GEM_YAW,GEM_PITCH,TWIST,TURN_KEYS,HANDLE_DEPTH,TABLE,CUT,vise,polish)
from salvage_tools import sculpt
from station_bake import bake
KINDS={"scavenge":"loosen and lift","clean":"dust and examine","polish":"turn and burnish"}
NAMES={"scavenge":"foxfire mattock","clean":"sable fan","polish":"facet chisel"}

def contact_ledger(kind):
 if kind=="scavenge":
  return dict(referencePhase=.5,referenceFrame=33,
    frame=dict(origin=gl(SOIL),normal=[0,1,0],u=[1,0,0],v=[0,0,1]),
    points=[gl(SOIL),gl(FURROW)],phases=[.5,.6875],
    relic=dict(fromPoint=gl(LOOP),toPoint=gl(FOUND),phases=LIFT,
      yaw=round(math.radians(HINGE),7),tilt=round(math.radians(PIVOT),7),
      pivot=[0,0,0],axis=[1,0,0],radius=.014,width=.15,depth=.303),
    easing="smoothstep")
 if kind=="clean":
  rest=shard(.125).to_quaternion()
  return dict(referencePhase=.125,referenceFrame=9,
    frame=dict(origin=gl(SHARD),normal=gl(rest@V((0,0,1))),u=gl(rest@V((1,0,0))),v=gl(rest@V((0,1,0)))),
    pointsUV=FACE,phases=DUST,
    shard=dict(fromPoint=gl(SHARD),toPoint=gl(REVEAL),phases=REVEAL_PHASES,
      yaw=SHARD_YAW,pitch=SHARD_TILT,tilt=TURN,
      grip=[round(v,7) for v in HANDLE],axis=[0,-.5591929,.8290376],radius=.014,width=.12),
    brushHalfWidth=.042,easing="smoothstep")
 if kind=="polish":
  q=vise(.625)
  axes=q.to_quaternion()
  return dict(referencePhase=.625,referenceFrame=41,
   frame=dict(origin=gl(q@V(TABLE[0])),normal=gl(axes@V((0,1,0))),u=gl(axes@V((1,0,0))),v=gl(axes@V((0,0,1)))),
   points=TABLE,phases=CUT,
   vise=dict(origin=gl(GEM),yaw=GEM_YAW,pitch=GEM_PITCH,twist=TWIST,phases=TURN_KEYS,
    grip=[0,-HANDLE_DEPTH,0],axis=[0,1,0],gripRadius=.0145,handleEnd=-.243,handleTop=-.078,
    radius=.091,tableRadius=.057,tableHeight=.054),
   easing="smoothstep")
 raise KeyError(kind)


def gl(point):
 # Right-handed Y-up coordinates as in the Oathbound runtime skeleton.
 return [round(q,7) for q in rotation("x",-90)@V(point)]

def pose_error(first,last):
 return max(abs(first[label][r][c]-last[label][r][c]) for label in first for r in range(4) for c in range(4))

def validate(kind,s,tool):
 poses=[]
 feet=[]
 grip=[]
 low=[]
 high=[]
 straight=[]
 bend=180
 wrist=0
 clearance=10
 steps=96 if kind=='polish' else 128
 for i in range(steps+1):
  t=i/steps
  local,world=s.pose(kind,t)
  poses.append(local)
  right=world["weapon.R"]
  left=world["weapon.L"].translation
  point=right@V(tool.tip)
  pts=[right@v for v in tool.pos]
  low.append(min(v.z for v in pts))
  high.append(max(v.z for v in pts))
  feet.append([world["foot."+side].translation for side in "LR"])
  if kind=="scavenge":
   a,b=salvage(t)
   grip.append((b.translation-left).length)
   grip.append((KNEE-world["shin.R"].translation).length)
   if .50<=t<=.6875:
    straight.append((point-a@V(tool.tip)).length)
   clearance=min(clearance,min(v.z-SOIL.z for v in pts))
  if kind=="clean":
   q=shard(t)
   grip.append((q@HANDLE-left).length)
   if DUST[0]<=t<=DUST[1] or DUST[2]<=t<=DUST[3]:
    expect=brushing(t)[0]@V(tool.tip)
    straight.append((point-expect).length)
    clearance=min(clearance,min((q.inverted()@p).z for p in pts))
  if kind=="polish":
   q=vise(t)
   grip.append((q@V((0,-HANDLE_DEPTH,0))-left).length)
   if CUT[0]<=t<=CUT[1]:
    mark=polish(t)[0]@V(tool.tip)
    straight.append((point-mark).length)
    clearance=min(clearance,min((q.inverted()@p).y-.054 for p in pts))
  for side in "LR":
   a,b,c=[world[n+"."+side].translation for n in ("upper_arm","forearm","hand")]
   palm=s.rest["hand."+side].inverted()@s.rest["middle.01."+side].translation
   forward=world["hand."+side].to_3x3()@palm.normalized()
   bend=min(bend,math.degrees((a-b).angle(c-b)))
   wrist=max(wrist,math.degrees((c-b).angle(forward)))
 drift=max((p[q]-feet[0][q]).length for p in feet for q in (0,1))
 closure=pose_error(poses[0],poses[-1])
 assert drift<.00001 and max(grip)<.00001 and max(straight)<.00001
 assert closure<.0001 and clearance>-.0001
 assert bend>37 and wrist<35
 return poses,dict(contact=contact_ledger(kind),top=max(high),bottom=min(low),bootDrift=drift,guideError=max(grip),contactError=max(straight),loopError=closure,minimumElbow=bend,maximumWrist=wrist,minimumClearance=clearance)
if __name__=="__main__":bake("salvage",Salvage,sculpt,KINDS,NAMES,validate)
