"""A planted outside parry for the one-handed native sword.
Reuse the action's two-bone arm, fitted finger, garment and foot solvers.
Only the offline choreography changes. All coordinates are Blender meters.
"""
import math, sys
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'cut'))
import ash_pose as solver
from ash_pose import curve, basis, rotation, AshFall

# Sink into the front knee, turn the right shoulder into the bind,
# then recoil slightly on the rear heel before regaining the stance.
TORSO = [
 solver.BODY[0],
 (10, .020,-.034,.776,-9, 15,-14,-8,-6),
 (18, .018,-.049,.735,-3, 18,  6,-6, 1),
 (26, .010,-.067,.699, 3, 19, 19,-4, 4),
 (34, .014,-.060,.713, 0, 16, 14,-6, 3),
 (42, .007,-.040,.712,-1, 17, 12,-5, 2),
 (51, .005,-.022,.738,-8, 15, -4,-5, 1),
 solver.BODY[-1]
]
# Guard center and edge, then a small give in the wrist.
STEEL = [
 solver.PATH[0][:7],
 (10,-.396,-.363,1.107,-39,68,-124),
 (18,-.312,-.490,1.092, 26,66,-115),
 (26,-.257,-.561,1.019, 69,44, -89),
 (34,-.261,-.518,.997, 74,40, -85),
 (42,-.268,-.515,1.036, 72,42, -92),
 (51,-.316,-.459,1.111, 35,61,-110),
 solver.PATH[-1][:7]
]
OFF_HAND = [
 solver.FREE[0],(11,.366,-.476,1.19),(24,.416,-.228,1.063),
 (41,.415,-.289,1.107),(52,.372,-.462,1.15),solver.FREE[-1]
]

def guard_poses(arm):
    originals=solver.BODY,solver.STEP,solver.PATH,solver.FREE
    solver.BODY=TORSO
    solver.FREE=OFF_HAND
    solver.STEP=[(0,0,0),(64,0,0)]
    try:
        solver.PATH=[(0,*STEEL[0][1:],-.38,.04,1.106),(64,*STEEL[-1][1:],-.38,.04,1.106)]
        # Estimate the shoulder location independently of the weapon curves.
        path=[]
        for i in range(65):
            hx,hy,hz,az,el,roll=curve(STEEL,i)
            shoulder_frame=next(j for j in range(65) if curve([(0,0),(10,13),(18,21),(24,25.45),(28,28),(34,32.74),(42,43.71),(48,50.24),(57,57.62),(62,62.43),(64,64)],j)[0]>=i)
            _,bones=arm.pose_cut(shoulder_frame)
            sh=bones['upper_arm.R'].translation
            # Rotate the steel about its long axis to preserve the glove grip
            # and minimize wrist deflection as the blade changes direction.
            a,b=math.radians(az),math.radians(el)
            shaft=basis((math.cos(a),math.sin(a),0),(math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
            origin=V((hx,hy,hz))
            best=None
            for k in range(-200,201):
                turn=roll+k*.5
                q=shaft@rotation('y',-turn)
                wrist=origin+q@V((.0683,0,-.0351))
                middle=origin+q@V((.0127,.0083,.0205))
                elbow=wrist+(wrist-middle).normalized()*arm.length['forearm.R']
                length=(elbow-sh).length
                cost=abs(length-arm.length['upper_arm.R'])**2+.0000015*k*k+.22*max(0,elbow.z-wrist.z-.075)**2
                if best is None or cost<best[0]:
                    best=cost,turn,elbow
            path.append((i,hx,hy,hz,az-.426*math.exp(-(((i-28)/4.5)**2)),el,best[1],*best[2]))
        solver.PATH=path
        for e in arm.error.values():e.clear()
        return [arm.pose_cut(i) for i in range(65)]
    finally:
        solver.BODY,solver.STEP,solver.PATH,solver.FREE=originals
