from pathlib import Path
import json
import FreeCAD as A, Part, MeshPart, Import
R=Path(__file__).resolve().parent;W=R/'rebuilt';W.mkdir(exist_ok=True)
P=json.loads((R/'parameters.json').read_text());ground=P['ground_Y'];zc=P['zc'];L1=P['stack']['L1_PCB_bottom'];L2=P['stack']['L2_carrier_bottom'];shift=P['electronics_shift_X_mm'];V=A.Vector;parts={};doc=A.newDocument('R11_Bracket_Only')
def box(x0,x1,y0,y1,z0,z1):return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def union(parts):return parts[0].multiFuse(parts[1:]) if len(parts)>1 else parts[0].copy()
def cyl(r,y0,y1,x,z):return Part.makeCylinder(r,y1-y0,V(x,y0,z),V(0,1,0))
def hx(r,x0,x1,y,z):return Part.makeCylinder(r,x1-x0,V(x0,y,z),V(1,0,0))
def put(n,s):
 s=s.removeSplitter();assert s.isValid() and len(s.Solids)==1;parts[n]=s;o=doc.addObject('PartDesign::Feature',n);o.Shape=s
mounts=[(-7.599049271253788,18.312075431647415),(-7.599049271253788,-13.545620075294337),(62.063712430763765,19.17079145577378),(62.063712430763765,-14.404336099420679)]
rim=P['pcb_support']['rim_width_each_edge_mm'];frame_t=P['pcb_support']['frame_thickness_mm']
def pcbframe(x0,x1,y):
 return box(x0,x1,y-frame_t,y,zc-18,zc+18).cut(box(x0+rim,x1-rim,y-frame_t-.1,y+.1,zc-18+rim,zc+18-rim))
# Open lower frame, retaining the original four base bolt axes.
floor=box(.6+shift,74.+shift,ground+.4,ground+1.2,zc-18,zc+18).cut(box(.8+shift+rim,73.8+shift-rim,ground,ground+2,zc-16.5,zc+16.5))
p=[floor,pcbframe(.8+shift,73.8+shift,L1)]
for x,z in mounts:p.append(cyl(3.,ground+.4,L1,x,z))
# Two broad end walls replace the four independent thin upright webs.
# Front lower wall also carries the inherited screen mount; step back above Y60.
frontwall=box(-11.8,-7.4,ground+.4,60.,zc-18,zc+18).fuse(box(-9.8,-7.4,59.8,L2-frame_t,zc-18,zc+18))
frontwall=frontwall.cut(box(-12.,-7.2,26.,46.5,zc-13.5,zc+13.5)).cut(box(-12.,-7.2,53.,65.,zc-13.5,zc+13.5))
rearwall=box(66.,69.3,ground+.4,L2-frame_t,zc-18,zc+18)
rearwall=rearwall.cut(box(65.9,69.4,26.,45.,zc-13.5,zc+13.5)).cut(box(65.9,69.4,47.2,65.,zc-13.5,zc+13.5))
p += [frontwall,rearwall]
upper=pcbframe(1.5+shift,71.5+shift,L2)
framebolts=[]
for cx,x0,x1,bx0,bx1 in [(-8.7,-10.7,-6.2,-10.7,-7.4),(67.3,63.2,69.3,66.,69.3)]:
 for sign in [-1,1]:
  zz=zc+sign*15.7;framebolts.append((cx,zz));p.append(box(bx0,bx1,L2-3.8,L2-frame_t,zz-2,zz+2));upper=upper.fuse(box(x0,x1,L2-frame_t,L2,zz-2,zz+2))
s=union(p)
for x,z in mounts:s=s.cut(cyl(1.2,ground,26.,x,z))
for x,z in framebolts:
 s=s.cut(cyl(.8,L2-4.4,L2-frame_t+.1,x,z));upper=upper.cut(cyl(1.1,L2-frame_t-.1,L2+.1,x,z))
put('UpperPCBFrame',upper)
fix=[(51.,zc-15.),(54.,zc+15.)]
for y,z in fix:s=s.cut(hx(1.1,-13,-9.9,y,z))
put('WallCradle',s)

doc.recompute();doc.saveAs(str(W/'Sesame-X-R11-Bracket.FCStd'));Import.export([doc.getObject(n) for n in parts],str(W/'Sesame-X-R11-Bracket.step'));stats={}
for n,s in parts.items():
 q=s.copy();q.rotate(V(),V(1,0,0),90);m=MeshPart.meshFromShape(Shape=q,LinearDeflection=.08,AngularDeflection=.15,Relative=False);assert m.isSolid() and m.countComponents()==1 and not m.hasNonManifolds() and not m.hasSelfIntersections();m.translate(0,0,-m.BoundBox.ZMin);m.write(str(W/(n+'.stl')));stats[n]={'volume_mm3':s.Volume,'bbox_mm':[s.BoundBox.XLength,s.BoundBox.YLength,s.BoundBox.ZLength]}
(W/'geometry.json').write_text(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))
