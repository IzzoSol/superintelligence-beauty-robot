#!/usr/bin/env python3
"""Generate SI-01 URDF + MJCF from mcp/data/joints.json (our own data/code).
PROPOSAL/SIM only: limits are placeholders except ankles (CAD sheet);
segment lengths/masses marked PROPOSAL except thigh/shin/ankle-height
(docs/gait.md) and total height 1.75 m (design spec v2). No hardware claim.
Frame: URDF/MJCF Z-up, X-forward, Y-left. Scene frame (+X left,+Y up,
+Z forward) axes map: scene x->y, scene y->z, scene z->x.
Credits: SI-01 created by Tetsuo (@tetsuoai); AgenC (@a_g_e_n_c) credited.
No microphone: mic is out.
"""
import json, math, pathlib, xml.etree.ElementTree as ET
ROOT = pathlib.Path(__file__).resolve().parent.parent
J = {d["name"]: d for g in json.load(open(ROOT/"mcp/data/joints.json"))["groups"] for d in g["dofs"]}
assert len(J) == 32, len(J)
AXIS = {"x": (0,1,0), "y": (0,0,1), "z": (1,0,0)}  # scene axis -> URDF axis
# link: (mass_kg PROPOSAL, box size m PROPOSAL) ; total ~32 kg per parts list
LINKS = {
 "pelvis": (6.0,(.30,.34,.20)), "waist_yaw_link":(.8,(.24,.30,.10)),
 "waist_pitch_link":(.8,(.24,.30,.10)), "torso":(7.0,(.26,.38,.42)),
 "neck_yaw_link":(.3,(.10,.10,.08)), "neck_pitch_link":(.3,(.10,.10,.08)),
 "head":(2.2,(.20,.18,.26)),
}
for s in "LR":
    LINKS.update({f"{s}_shoulder_pitch_link":(.6,(.12,.12,.12)),
      f"{s}_shoulder_roll_link":(.5,(.12,.12,.12)), f"{s}_upper_arm":(1.2,(.09,.09,.28)),
      f"{s}_forearm":(.9,(.08,.08,.26)), f"{s}_wrist_pitch_link":(.25,(.07,.07,.07)),
      f"{s}_wrist_roll_link":(.2,(.07,.07,.07)), f"{s}_hand":(.45,(.05,.09,.19)),
      f"{s}_hip_pitch_link":(.7,(.13,.13,.13)), f"{s}_hip_roll_link":(.6,(.13,.13,.13)),
      f"{s}_thigh":(2.6,(.13,.13,.355)), f"{s}_shin":(1.7,(.11,.11,.307)),
      f"{s}_ankle_pitch_link":(.35,(.09,.09,.09)), f"{s}_foot":(.8,(.26,.09,.178))})
_scale=32.0/sum(m for m,_ in LINKS.values())  # normalize to ~32 kg parts-list total
LINKS={k:(round(m*_scale,3),sz) for k,(m,sz) in LINKS.items()}
# joint: (name, parent, child, xyz offset m) offsets PROPOSAL except leg lengths
CH = [("Waist_Yaw","pelvis","waist_yaw_link",(0,0,.10)),
 ("Waist_Pitch","waist_yaw_link","waist_pitch_link",(0,0,.06)),
 ("Waist_Roll","waist_pitch_link","torso",(0,0,.06)),
 ("Neck_Yaw","torso","neck_yaw_link",(0,0,.46)),
 ("Neck_Pitch","neck_yaw_link","neck_pitch_link",(0,0,.05)),
 ("Neck_Roll","neck_pitch_link","head",(0,0,.05))]
for s,sgn in (("L",1),("R",-1)):
    CH += [(f"{s}_Shoulder_Pitch","torso",f"{s}_shoulder_pitch_link",(0,sgn*.23,.38)),
     (f"{s}_Shoulder_Roll",f"{s}_shoulder_pitch_link",f"{s}_shoulder_roll_link",(0,sgn*.05,0)),
     (f"{s}_Shoulder_Yaw",f"{s}_shoulder_roll_link",f"{s}_upper_arm",(0,sgn*.04,0)),
     (f"{s}_Elbow",f"{s}_upper_arm",f"{s}_forearm",(0,0,-.30)),
     (f"{s}_Wrist_Pitch",f"{s}_forearm",f"{s}_wrist_pitch_link",(0,0,-.28)),
     (f"{s}_Wrist_Roll",f"{s}_wrist_pitch_link",f"{s}_wrist_roll_link",(0,0,-.04)),
     (f"{s}_Wrist_Yaw",f"{s}_wrist_roll_link",f"{s}_hand",(0,0,-.04)),
     (f"{s}_Hip_Pitch","pelvis",f"{s}_hip_pitch_link",(0,sgn*.11,-.08)),
     (f"{s}_Hip_Roll",f"{s}_hip_pitch_link",f"{s}_hip_roll_link",(0,sgn*.04,0)),
     (f"{s}_Hip_Yaw",f"{s}_hip_roll_link",f"{s}_thigh",(0,0,-.04)),
     (f"{s}_Knee",f"{s}_thigh",f"{s}_shin",(0,0,-.355)),
     (f"{s}_Ankle_Pitch",f"{s}_shin",f"{s}_ankle_pitch_link",(0,0,-.307)),
     (f"{s}_Ankle_Roll",f"{s}_ankle_pitch_link",f"{s}_foot",(0,0,-.05))]
assert {c[0] for c in CH} == set(J), set(J) ^ {c[0] for c in CH}
def inertia(m,s):
    return [m*(s[1]**2+s[2]**2)/12, m*(s[0]**2+s[2]**2)/12, m*(s[0]**2+s[1]**2)/12]
# URDF
r = ET.Element("robot", {"name":"si01_super_intelligence_beauty"})
r.append(ET.Comment(" PROPOSAL/SIM. Placeholder limits except ankles (CAD sheet). "
  "SI-01 by Tetsuo @tetsuoai; AgenC @a_g_e_n_c credited. No microphone. "))
for name,(m,s) in LINKS.items():
    l=ET.SubElement(r,"link",{"name":name}); i=ET.SubElement(l,"inertial")
    ET.SubElement(i,"mass",{"value":str(m)})
    ix,iy,iz=inertia(m,s)
    ET.SubElement(i,"inertia",{"ixx":f"{ix:.5f}","iyy":f"{iy:.5f}","izz":f"{iz:.5f}",
                               "ixy":"0","ixz":"0","iyz":"0"})
    for tag in ("visual","collision"):
        g=ET.SubElement(ET.SubElement(l,tag),"geometry")
        ET.SubElement(g,"box",{"size":" ".join(map(str,s))})
for name,par,child,xyz in CH:
    d=J[name]; j=ET.SubElement(r,"joint",{"name":name,"type":"revolute"})
    ET.SubElement(j,"parent",{"link":par}); ET.SubElement(j,"child",{"link":child})
    ET.SubElement(j,"origin",{"xyz":" ".join(map(str,xyz)),"rpy":"0 0 0"})
    ET.SubElement(j,"axis",{"xyz":" ".join(str(d["sign"]*c) for c in AXIS[d["axis"]])})
    ET.SubElement(j,"limit",{"lower":str(d["min_rad"]),"upper":str(d["max_rad"]),
                             "effort":"50","velocity":"2.0"})  # PROPOSAL caps
ET.indent(r); ET.ElementTree(r).write(ROOT/"public/api/si01.urdf",xml_declaration=True,encoding="utf-8")
# MJCF: nested bodies from same tree
kids={}
for name,par,child,xyz in CH: kids.setdefault(par,[]).append((name,child,xyz))
mj=ET.Element("mujoco",{"model":"si01_super_intelligence_beauty"})
ET.SubElement(mj,"compiler",{"angle":"radian"})
# Explicit gravity + a PROPOSAL 2 ms step so a sim run is reproducible;
# neither is a tuned/controller rate (those stay TBD, docs/software.md).
ET.SubElement(mj,"option",{"gravity":"0 0 -9.81","timestep":"0.002"})
dft=ET.SubElement(mj,"default"); ET.SubElement(dft,"joint",{"limited":"true","damping":"0.5"})
wb=ET.SubElement(mj,"worldbody")
# Ground plane at z=0: without it the floating-base model falls through
# the void. No friction/contact parameters set (simulator defaults,
# TBD to measure) and no balance controller is implied. At the zero
# pose the foot soles sit ~29 mm above this plane (validator-checked),
# so the model settles/drops slightly on load -- PROPOSAL geometry.
ET.SubElement(wb,"geom",{"name":"floor","type":"plane","size":"5 5 0.1"})
def body(parent,name,pos):
    m,s=LINKS[name]; b=ET.SubElement(parent,"body",{"name":name,"pos":" ".join(map(str,pos))})
    ET.SubElement(b,"inertial",{"mass":str(m),"diaginertia":" ".join(f"{v:.5f}" for v in inertia(m,s))})
    ET.SubElement(b,"geom",{"type":"box","size":" ".join(str(v/2) for v in s)})
    for jname,child,xyz in kids.get(name,[]):
        cb=body(b,child,xyz); d=J[jname]
        cb.insert(0,ET.Element("joint",{"name":jname,"type":"hinge",
            "axis":" ".join(str(d["sign"]*c) for c in AXIS[d["axis"]]),
            "range":f'{d["min_rad"]} {d["max_rad"]}'}))
    return b
pelvis=body(wb,"pelvis",(0,0,0.95))  # PROPOSAL root height
pelvis.insert(0,ET.Element("freejoint",{"name":"root"}))  # floating base for gait sim
# One position actuator per joint so the model is drivable in sim.
# ctrlrange = joint limits (rad). No kp/kv/forcerange set: gains and
# force caps are TBD (simulator defaults apply) — PROPOSAL, not tuned,
# not a hardware rating. Actuator order follows CH (kinematic tree).
act=ET.SubElement(mj,"actuator")
for name,par,child,xyz in CH:
    d=J[name]
    ET.SubElement(act,"position",{"name":f"{name}_pos","joint":name,
        "ctrllimited":"true","ctrlrange":f'{d["min_rad"]} {d["max_rad"]}'})
for b in mj.iter("body"):
    if b.get("name")=="torso":
        ET.SubElement(b,"site",{"name":"imu_site","pos":"0 0 0"})
sens=ET.SubElement(mj,"sensor")
ACTOR=["Waist_Yaw","Waist_Pitch","Waist_Roll"]+[f"{s}_{j}" for s in ("L","R") for j in ("Hip_Pitch","Hip_Roll","Hip_Yaw","Knee","Ankle_Pitch","Ankle_Roll")]
for n in ACTOR:
    ET.SubElement(sens,"jointpos",{"name":f"{n}_pos","joint":n})
    ET.SubElement(sens,"jointvel",{"name":f"{n}_vel","joint":n})
ET.SubElement(sens,"gyro",{"name":"imu_gyro","site":"imu_site"})
ET.SubElement(sens,"accelerometer",{"name":"imu_accel","site":"imu_site"})
ET.SubElement(sens,"framequat",{"name":"imu_quat","objtype":"site","objname":"imu_site"})
ET.indent(mj); ET.ElementTree(mj).write(ROOT/"public/api/si01.xml",xml_declaration=True,encoding="utf-8")
print(f"OK 32 joints, {len(LINKS)} links, mass {sum(m for m,_ in LINKS.values()):.2f} kg (PROPOSAL)")
