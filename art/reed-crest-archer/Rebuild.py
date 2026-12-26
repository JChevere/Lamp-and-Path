import bpy, math, json, csv, os
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
b=bpy; b.ops.wm.read_factory_settings(use_empty=True)
out=Path(__file__).resolve().parent
verts=[]; faces=[]; slots=[]; groups=[]
palette=[('Honeywood',(.64,.30,.095)),('Weathered teal',(.032,.124,.124)),('Ochre',(.72,.31,.052)),('Cut shadow',(.28,.12,.036))]
mats=[]
for name,color in palette:
 m=b.data.materials.new(name); m.diffuse_color=(*color,1); mats.append(m)
def mesh(name,v,f):
 me=b.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=b.data.objects.new(name,me);b.context.collection.objects.link(o)
 for m in mats:me.materials.append(m)
 return o
N=40
def ring(z,x,y,c=0,mat=0,w=0,tilt=0,shape=1):
 start=len(verts)
 for i in range(N):
  a=i*2*pi/N; sx=sin(a);cy=cos(a)
  verts.append((x*math.copysign(abs(sx)**shape,sx),c-y*math.copysign(abs(cy)**shape,cy),z+w*(-cos(a+.38))+tilt*sx))
 if start:
  for i in range(N):
   j=(i+1)%N;faces.append((start-N+i,start-N+j,start+j,start+i));slots.append(mat)
 else:faces.append(tuple(reversed(range(N))));slots.append(0)
# millimetres. Surface profile proceeds from floor to cap.
for args in [(0,9.6,9.6),(.45,10,10),(9.5,10,10,0,0,2),(9.65,9.78,9.78,0,0,2),(9.88,10,10,0,1,2),(13,8.75,8.75,0,1), (13.25,8.5,8.5,0,1),(13.62,9.25,9.25,0,1),(14.35,9.45,9.45,0,1),(15,9.15,9.15,0,1),(15.35,8.4,8.4,0,1),(15.55,8.75,8.75,0,1),(16.2,8.88,8.88,0,1),(16.9,8.55,8.55,0,1),(17.15,8,8,0,1),(17.15,5.75,6,.6),(20,5.75,6,.6),(20.35,6.8,7.7,-.5,0,0,0,.68),(21.5,7.5,8,-.6,0,0,0,.67),(25,8,8.4,-.45,0,0,0,.67),(29,8.9,8.6,-.1,0,0,0,.7),(32.5,9.05,8.7,.1,0,0,0,.72),(35.7,9,8.8,.25,0,0,0,.8),(36.4,9.1,8.9,.25,0,0,0,.85),(36.6,10.1,9.7,.25,1),(37.2,10.25,9.85,.25,1),(39.6,9.65,9.35,.25,1),(41.6,8.2,8,.25,1),(43.15,5.9,5.65,.25,1),(44,2.7,2.55,.25,1),(44.16,.9,.85,.25,1)]:ring(*args)
faces.append(tuple(range(len(verts)-N,len(verts))));slots.append(1)
o=mesh('Reed-Crest Archer',verts,faces)
for p,s in zip(o.data.polygons,slots):p.material_index=s
def mod(part,operation):
 m=o.modifiers.new('Carve','BOOLEAN');m.operation=operation;m.solver='EXACT';m.object=part;b.context.view_layer.objects.active=o;b.ops.object.modifier_apply(modifier=m.name);b.data.objects.remove(part,do_unlink=True)
def wedge(name,points,tip,op,mat):
 v=points+[tip];n=len(points);f=[tuple(range(n))]+[(i,n,(i+1)%n) for i in range(n)]
 p=mesh(name,v,f)
 import bmesh
 bm=bmesh.new();bm.from_mesh(p.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(p.data);bm.free()
 for face in p.data.polygons:face.material_index=mat
 mod(p,op)
# Five tapered, corner-chamfered reeds fan around the Y axis.
for k in range(-2,3):
 angle=math.radians(k*19)
 x0=k*2.75
 z0=42.8-abs(k)**1.6*.85
 length=9.2-.38*abs(k)
 reed=[]
 for h,width,depth in [(0,2.30,2.20),(length-.25,3.65,2.75),(length,3.35,2.45)]:
  x=width/2; y=depth/2; c=.22
  for u,w in [(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c),(-x+c,-y)]:
   reed.append((x0+u*cos(angle)+h*sin(angle),w+.15,z0-u*sin(angle)+h*cos(angle)))
 polygons=[tuple(reversed(range(8))),tuple(range(16,24))]
 for row in [0,8]:
  for i in range(8):
   j=(i+1)%8;polygons.append((row+i,row+j,row+8+j,row+8+i))
 blade=mesh('Reed',reed,polygons)
 for face in blade.data.polygons:face.material_index=2
 mod(blade,'UNION')
# convex nose merges into front face
wedge('nose',[(-1.6,-7.7,34.6),(1.6,-7.7,34.6),(2.1,-7.7,27.4),(-2.1,-7.7,27.4)],(.05,-12.1,28),'UNION',0)
for side in [-1,1]:
 wedge('eye',[(side*x,-10.3,z) for x,z in [(1.15,33.6),(6.55,33.85),(2.6,30.45)]],(side*3.55,-5.65,32.75),'DIFFERENCE',3)
wedge('mouth',[(-2.75,-10,24.1),(2.65,-10,24.15),(2.45,-10,23.1),(-2.6,-10,23.05)],(0,-7.2,23.65),'DIFFERENCE',3)
wedge('slash',[(-2,-11,1.25),(-.95,-11,1.3),(2.45,-11,7.2),(1.4,-11,7.15)],(.2,-7.1,4.2),'DIFFERENCE',3)
import bmesh
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume()>0;bm.to_mesh(o.data);bm.free()
V=[list(v.co) for v in o.data.vertices];F=[list(p.vertices) for p in o.data.polygons]
json.dump(dict(units='mm',up='+Z',front='-Y',vertices=V,triangles=F,material_index=[p.material_index for p in o.data.polygons],materials=[x[0] for x in palette]),open(out/'Exact-mesh.json','w'))
for v in o.data.vertices:v.co*=.001
b.ops.export_scene.gltf(filepath=str(out/'Reed-Crest-Archer.glb'),export_format='GLB',export_yup=True)
print('VERIFIED',len(F))
