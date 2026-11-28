"""Procedural editable military-industry GLB masters. Python + trimesh + numpy.
Logical design axes Z up, front -Y; glTF export Y up, front +Z.
Run: python generate.py [--preview] (preview additionally requires VTK).
"""
import math, json, hashlib, sys
from pathlib import Path
import numpy as np
import trimesh as tm
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
from trimesh.transformations import rotation_matrix
P=Path(__file__).resolve().parent
# sRGB material values; consistent CUSTODIAN faction palette.
COLORS={
 'foundation':('#454b48',.15,.89),'edge':('#252e2f',.65,.65),'steel':('#707a77',.72,.48),
 'olive':('#59634c',.55,.65),'olive_light':('#788169',.50,.58),'olive_dark':('#414c3e',.55,.71),
 'graphite':('#303b3d',.65,.54),'gunmetal':('#485354',.80,.43),'concrete':('#84867a',.03,.95),
 'black':('#171f23',.10,.82),'rubber':('#252729',.02,.92),'gold':('#b8944d',.48,.59),
 'cyan':('#6fb9bc',.18,.31),'glass':('#294d55',.35,.27),'rust':('#78533a',.38,.85),
 'silver':('#a0a8a1',.79,.39),'white':('#c1c6ae',.12,.68),'red':('#a24d40',.22,.62),
 'crate':('#79704f',.32,.78),'roof':('#596463',.64,.62)}
M={}
for k,(h,metal,rough) in COLORS.items():
 rgb=[int(h[i:i+2],16) for i in (1,3,5)]
 M[k]=PBRMaterial(name=k,baseColorFactor=rgb+[255],metallicFactor=metal,roughnessFactor=rough,emissiveFactor=[.08,.25,.26] if k=='cyan' else None)
class Model:
 def __init__(self,name):self.name=name; self.scene=tm.Scene(); self.parts=[];self.i=0
 def add(self,mesh,name,mat):
  self.i+=1; name=f'{name}_{self.i:03d}'; mesh.visual=TextureVisuals(material=M[mat]); self.parts.append((mesh,mat)); local=mesh.copy(); center=local.bounds.mean(axis=0); local.apply_translation(-center); transform=np.eye(4); transform[:3,3]=center; self.scene.add_geometry(local,node_name=name,geom_name=name,transform=transform); return mesh
 def box(self,name,c,s,mat='steel',b=.014,rot=0):
  a=np.array(s)/2; b=min(b,min(a)*.48)
  if b>0:
   # bevelled rectangular solid: truncated edges/corners, not a texture trick
   pts=[]
   for i in range(3):
    for j in (-1,1):
     for k in (-1,1):
      for l in (-1,1):
       q=np.array([j,k,l])*a; q[i]-=np.sign(q[i])*b; pts.append(q)
   mesh=tm.convex.convex_hull(pts)
  else:mesh=tm.creation.box(extents=s)
  if rot:mesh.apply_transform(rotation_matrix(rot,[0,0,1]))
  mesh.apply_translation(c);return self.add(mesh,name,mat)
 def cyl(self,name,a,b,r,mat='steel',n=16):
  a,b=np.array(a),np.array(b);d=b-a; m=tm.creation.cylinder(radius=r,height=np.linalg.norm(d),sections=n);m.apply_transform(tm.geometry.align_vectors([0,0,1],d));m.apply_translation((a+b)/2);return self.add(m,name,mat)
 def pipe(self,name,pts,r=.025,mat='gunmetal'):
  for a,b in zip(pts,pts[1:]):self.cyl(name,a,b,r,mat)
  for p in pts[1:-1]:
   m=tm.creation.icosphere(subdivisions=2,radius=r);m.apply_translation(p);self.add(m,name+'_elbow',mat)
 def bolt(self,c,axis='z',r=.012):
  v=np.array({'x':[1,0,0],'y':[0,-1,0],'z':[0,0,1]}[axis])*.012;self.cyl('hex_fastener',np.array(c)-v/2,np.array(c)+v/2,r,'silver',6)
 def panel(self,name,c,s,mat='olive',axis='y',bolts=True):
  self.box(name,c,s,mat,.015)
  if bolts:
   x,y,z=c; w,d,h=s
   if axis=='y':
    for X in [-1,1]:
     for Z in [-1,1]:self.bolt((x+X*(w/2-.032),y-d/2-.006,z+Z*(h/2-.032)),'y',.009)
   elif axis=='z':
    for X in [-1,1]:
     for Y in [-1,1]:self.bolt((x+X*(w/2-.032),y+Y*(d/2-.032),z+h/2+.006),'z',.009)
 def hazard(self,x,y,z,w=.28,axis='z'):
  # physical alternating strips recessed into loading threshold
  for j in range(8):
   X=x-w/2+(j+.5)*w/8
   self.box('hazard_stripe',(X,y,z),(w/8-.003,.073,.006) if axis=='z' else (w/8-.003,.006,.065),'gold' if j%2==0 else 'black',0)
 def base(self):
  self.box('ground_plinth',(0,0,.055),(2,2,.11),'foundation',.045)
  self.box('recessed_floor',(0,0,.12),(1.91,1.91,.035),'concrete',.025)
  for x in (-.91,.91):
   self.box('edge_reinforcement',(x,0,.148),(.095,1.82,.045),'gunmetal')
   for y in (-.78,-.39,0,.39,.78):self.bolt((x,y,.176),r=.014)
  for y in (-.92,.92):self.box('edge_reinforcement',(0,y,.148),(1.72,.09,.045),'gunmetal')
  for x in (-.83,.83):
   for y in (-.83,.83):self.box('corner_foot',(x,y,.18),(.18,.18,.095),'edge',.025)
  # front grates and drainage lines
  for x in (-.67,.67):
   self.box('drain_recess',(x,-.86,.147),(.29,.12,.019),'black',.008)
   for i in range(7):self.box('drain_grille',(x-.12+i*.04,-.86,.163),(.012,.11,.012),'steel',0)
 def vent(self,x,y,z,w=.26,d=.18):
  self.box('vent_housing',(x,y,z),(w,d,.095),'graphite')
  for i in range(7):self.box('vent_louver',(x-w*.38+i*w*.125,y,z+.052),(.017,d*.76,.016),'silver',.003)
 def fan(self,x,y,z,r=.17):
  self.cyl('fan_housing',(x,y,z),(x,y,z+.055),r,'graphite',32)
  self.cyl('fan_recess',(x,y,z+.055),(x,y,z+.065),r*.85,'black',32)
  for j in range(7):
   t=j*2*math.pi/7; self.box('fan_blade',(x+math.cos(t)*r*.44,y+math.sin(t)*r*.44,z+.071),(r*.77,r*.23,.015),'steel',.004,t+.4)
  self.cyl('fan_hub',(x,y,z+.06),(x,y,z+.09),r*.24,'silver')
  for j in range(10):
   t=j*math.pi/10; self.box('protective_grille',(x,y,z+.1),(r*1.85,.007,.009),'gunmetal',0,t)
 def light(self,c,s=(.09,.018,.035)):
  self.box('lamp_bezel',c,tuple(v+.016 for v in s),'black',.006);self.box('status_emissive',(c[0],c[1]-s[1]/2-.009,c[2]),(s[0],.007,s[2]),'cyan',.002)
 def wall(self,x,y,z,w,d,h,mat='olive'):
  self.box('armored_wall',(x,y,z),(w,d,h),mat,.035)
 def crate(self,x,y,z,s=.22):
  self.box('ammunition_case',(x,y,z+s/2),(s,s*.82,s),'crate',.018)
  for X in (-.34,.34):self.box('case_steel_band',(x+X*s,y,z+s/2),(.023,s*.87,s*1.04),'gunmetal',.003)
  self.box('case_lid',(x,y,z+s+.01),(s*1.04,s*.85,.035),'olive_dark',.009)
  self.box('case_id_plate',(x,y-s*.43,z+s*.5),(s*.37,.009,.045),'gold',.003)
  self.box('case_handle',(x,y-s*.45,z+s*.73),(s*.30,.018,.025),'black',.004)
 def shell(self, w=1.62, d=1.33,h=.8, gap=.78,front=-.62):
  # rear and side walls with an actual recessed bay, dark inner bulkhead makes non-enterable role clear
  self.wall(0,front+d-.075,.17+h/2,w,.15,h,'olive_dark')
  for x in (-(w-.15)/2,(w-.15)/2):self.wall(x,front+d/2,.17+h/2,.15,d,h)
  for x in (-(w+gap)/4,(w+gap)/4):self.wall(x,front,.17+h/2,(w-gap)/2,.18,h,'olive_light')
  self.box('rear_bulkhead',(0,front+d-.19,.17+h*.46),(w-.31,.08,h*.83),'graphite',.01)
  self.box('portal_header',(0,front,.17+h-.08),(gap,.19,.16),'gunmetal',.025)
  for x in (-gap/2,gap/2):self.box('portal_column',(x,front-.045,.17+(h-.14)/2),(.085,.18,h-.14),'gunmetal',.012)
  for x in (-w/2+.07,w/2-.07):
   for y in (front+.11,front+d-.12):self.box('armored_buttress',(x,y,.17+h/2),(.14,.20,h+.055),'gunmetal',.025)
  for x in (-w/2-.008,w/2+.008):
   for y in np.linspace(front+.22,front+d-.22,4):self.box('side_armor_rib',(x,y,.17+h*.45),(.035,.09,h*.65),'olive_light',.009)
  self.hazard(0,front-.16,.15,gap)
 def roof_panel(self,x,y,z,w,d):
  self.panel('roof_armor',(x,y,z),(w,d,.11),'roof','z');self.box('roof_lip',(x,y-d/2,z-.015),(w,.045,.08),'gunmetal',.008)
 def markings(self,number):
  # Small common faction ID and paired maintenance labels on front plinth.
  self.box('identification_plate',(-.50,-.969,.19),(.32,.018,.10),'graphite',.006)
  segs={'0':'ab cdef'.replace(' ',''),'1':'bc','2':'abdeg','3':'abcdg'}
  for i,ch in enumerate(f'{number:02d}'):
   x=-.57+i*.10; z=.19; y=-.981
   for k in segs[ch]:
    dx,dz,sw,sh={'a':(0,.031,.047,.009),'b':(.025,.016,.009,.027),'c':(.025,-.016,.009,.027),'d':(0,-.031,.047,.009),'e':(-.025,-.016,.009,.027),'f':(-.025,.016,.009,.027),'g':(0,0,.047,.009)}[k]
    self.box('id_stencil',(x+dx,y,z+dz),(sw,.005,sh),'white',0)
  self.box('faction_band',(.66,-.973,.19),(.23,.01,.055),'gold',.003)
  for i in range(3):self.box('faction_mark',(.59+.05*i,-.981,.19),(.018,.005,.036),'graphite',0)
 def finish(self):
  # GLB convention is Y up. Named meshes remain editable; geometric coordinates are baked but node transforms can be edited.
  self.scene.apply_transform(rotation_matrix(-math.pi/2,[1,0,0])); path=P/(self.name+'.glb');path.write_bytes(self.scene.export(file_type='glb',include_normals=True))
  loaded=tm.load(path,force='scene'); b=loaded.bounds; assert np.isfinite(b).all() and abs(b[0,1])<1e-6 and np.max(np.abs(b[:,[0,2]]))<=1.0001
  return {'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'mesh_nodes':len(loaded.geometry),'triangles':sum(len(g.faces) for g in loaded.geometry.values()),'bounds_glb_y_up':b.round(5).tolist(),'materials':sorted(set(k for _,k in self.parts))}
def assembly():
 m=Model('S01-001-Vehicle-Assembly-Plant');m.base();m.shell(h=.85,gap=.88)
 # open-front fabrication lane, roof wings and raised back machinery
 for x in (-.57,.57):m.roof_panel(x,.07,1.08,.53,1.38)
 m.roof_panel(0,.49,1.08,.72,.54)
 m.box('central_raised_roof',(0,.51,1.20),(.70,.52,.19),'olive',.05)
 for x in (-.57,.57):
  m.box('gantry_rail',(x*.72,-.04,1.035),(.075,1.18,.075),'silver',.009)
  m.box('production_track',(x*.49,-.12,.179),(.085,1.20,.048),'gunmetal')
  for y in np.linspace(-.6,.4,8):m.box('track_sleeper',(x*.49,y,.172),(.16,.035,.026),'steel',.003)
 # overhead bridge, trolley, telescoping tool and gripper
 m.box('MOVING_gantry_bridge',(0,-.13,1.075),(.93,.19,.14),'gold',.025)
 for x in (-.43,.43):m.box('MOVING_gantry_motor',(x,-.13,1.13),(.14,.24,.15),'graphite',.016)
 m.box('MOVING_gantry_trolley',(.09,-.13,1.00),(.20,.23,.13),'gunmetal')
 m.cyl('MOVING_lift_ram',(.09,-.13,.69),(.09,-.13,.98),.045,'silver')
 m.box('MOVING_tool_head',(.09,-.13,.66),(.16,.16,.085),'gold')
 for x in (.02,.16):m.box('MOVING_gripper_jaw',(x,-.13,.60),(.035,.09,.10),'graphite')
 # door stored above bay, back enclosed machinery, input ports
 for j in range(5):m.box('rolled_shutter',(0,-.74,.94+j*.027),(.78,.05,.022),'steel',.004)
 for x in (-.63,.63):
  m.panel('input_port_panel',(x,-.735,.55),(.29,.065,.40),'graphite')
  m.box('input_port_recess',(x,-.775,.48),(.19,.025,.15),'black',.012)
  for j in range(3):m.box('input_roller',(x,-.795,.43+j*.035),(.15,.025,.012),'steel',.003)
  m.light((x,-.779,.67))
 m.fan(-.57,.36,1.14,.16);m.vent(.58,.32,1.17,.29,.35)
 for x in (-.25,.25):
  m.cyl('exhaust_stack',(x,.61,1.24),(x,.61,1.43),.065,'gunmetal');m.cyl('exhaust_cap',(x,.61,1.42),(x,.61,1.46),.085,'steel')
  m.pipe('coolant_line',[(x,.72,.36),(x,.78,.36),(x,.78,.93),(x,.69,.93)],.031,'rust')
 for x in (-.55,.55):m.panel('side_access_hatch',(x,-.74,.84),(.19,.045,.11),'olive_dark',bolts=False)
 return m

def warehouse():
 m=Model('S01-002-Munitions-Warehouse');m.base()
 # modular armored magazines with central loading aisle and sealed shutters
 for x in (-.55,.55):
  m.box('magazine_module',(x,.12,.52),(.74,1.38,.72),'olive',.055)
  m.box('magazine_roof',(x,.12,.94),(.79,1.43,.15),'olive_light',.045)
  for y in (-.43,-.06,.31,.68):
   m.box('armored_roof_rib',(x,y,1.025),(.76,.085,.055),'gunmetal',.014)
  m.panel('blast_door_frame',(x,-.60,.52),(.62,.11,.56),'graphite')
  m.box('blast_door',(x,-.671,.52),(.48,.045,.45),'gunmetal',.022)
  for z in (.38,.52,.66):m.box('blast_door_crossbar',(x,-.70,z),(.46,.035,.037),'steel',.006)
  m.box('locking_mechanism',(x,-.735,.53),(.15,.045,.12),'black')
  m.cyl('lock_wheel',(x,-.76,.53),(x,-.79,.53),.044,'gold',12)
  m.light((x,-.689,.82))
  for y in (-.42,.02,.45):m.box('external_blast_rib',(x+np.sign(x)*.375,y,.53),(.07,.11,.68),'graphite',.012)
  m.vent(x,.47,1.055,.26,.24)
  m.hazard(x,-.81,.15,.55)
 # loading hub and overhead rail between magazines
 m.box('loading_aisle',(0,.16,.19),(.35,1.46,.09),'gunmetal')
 for y in np.linspace(-.48,.72,14):m.cyl('loading_roller',(-.16,y,.25),(.16,y,.25),.028,'silver',12)
 for x in (-.18,.18):m.box('loading_rail',(x,.16,.29),(.035,1.46,.08),'edge')
 m.box('transfer_bridge',(0,.49,1.04),(.52,.26,.17),'graphite',.025)
 m.box('transfer_housing',(0,.49,1.17),(.36,.33,.13),'olive_dark')
 m.light((0,.34,1.17),(.12,.025,.045))
 # visible physical stock / individually named crates (review configuration: partial)
 for x,y in [(-.57,-.80),(-.28,-.80),(.46,-.80)]:m.crate(x,y,.17,.18)
 m.crate(-.57,-.80,.39,.18)
 # rear refrigeration and cabling
 for x in (-.55,.55):
  m.pipe('ventilation_pipe',[(x,.76,.43),(x,.89,.43),(x,.89,.79),(x,.76,.79)],.035,'silver')
 m.box('rear_distribution_cabinet',(0,.81,.52),(.28,.17,.45),'graphite')
 return m

def workshop():
 m=Model('S01-003-Maintenance-Workshop');m.base();m.shell(w=1.67,h=.68,gap=1.0)
 # asymmetrical garage, roof over equipment banks not service pit
 m.roof_panel(-.57,.03,.91,.51,1.39);m.roof_panel(.63,.03,.94,.43,1.39);m.roof_panel(0,.52,.95,.75,.48)
 m.box('service_pit',(0,-.17,.155),(.56,.92,.023),'black',.01)
 for x in (-.30,.30):
  m.box('vehicle_lift_rail',(x,-.16,.245),(.11,1.02,.16),'gold',.018)
  for y in (-.55,.20):m.box('lift_pad',(x,y,.35),(.17,.18,.055),'rubber')
 # articulated maintenance arm, all joints actual geometry
 a=np.array([-.57,.28,.27]);b=np.array([-.57,.28,.57]);c=np.array([-.44,.05,.94]);d=np.array([.05,-.13,.78]);e=np.array([.14,-.21,.53]);
 m.cyl('repair_arm_pedestal',a-[0,0,.10],b,.14,'graphite');m.cyl('MOVING_arm_swivel',b-[0,0,.04],b+[0,0,.055],.12,'gold')
 for q,r in ((b,c),(c,d),(d,e)):
  m.cyl('MOVING_arm_link',q,r,.062,'gold');m.cyl('MOVING_hydraulic_ram',q+[.045,0,0],r+[.045,0,0],.025,'silver')
  m.cyl('MOVING_joint_pin',r+[0,-.08,0],r+[0,.08,0],.075,'gunmetal')
 m.box('MOVING_tool_head',e,(.14,.12,.12),'graphite')
 for x in (.095,.185):m.box('MOVING_tool_jaws',(x,-.21,.44),(.031,.078,.08),'steel')
 # charger power bank, cooling, socket, flexible cables
 m.panel('charger_cabinet',(.64,-.18,.51),(.31,.42,.63),'graphite')
 m.panel('charger_front',(.64,-.42,.54),(.26,.045,.49),'olive_light')
 m.box('charger_display',(.64,-.449,.67),(.17,.018,.09),'glass',.009);m.light((.64,-.46,.64),(.12,.014,.025))
 for j in range(5):m.box('charger_louver',(.64,-.453,.37+j*.035),(.19,.02,.012),'gunmetal',.003)
 m.pipe('charging_cable',[(.70,-.45,.43),(.73,-.56,.30),(.67,-.69,.19),(.46,-.72,.19),(.38,-.63,.25)],.025,'rubber')
 m.box('charging_connector',(.37,-.62,.25),(.10,.09,.075),'gold')
 m.fan(.61,.38,1.01,.15);m.vent(-.57,.46,.98,.31,.28)
 m.box('tool_bench',(-.55,-.34,.39),(.30,.38,.22),'gunmetal')
 for y in (-.46,-.36,-.26):m.box('tool_drawer',(-.55,y,.43),(.29,.05,.075),'steel')
 m.box('spares_case',(-.63,-.46,.56),(.20,.18,.09),'olive_dark')
 for x in (-.68,.68):m.light((x,-.73,.75),(.13,.025,.05))
 return m

def preview(models):
 import vtk
 from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray, vtk_to_numpy
 from PIL import Image,ImageDraw,ImageFont
 cards=[]
 for model in models:
  ren=vtk.vtkRenderer();ren.SetBackground(.075,.095,.105);win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(750,750);win.SetMultiSamples(8);win.AddRenderer(ren)
  # meshes already transformed to glTF Y-up (scene.apply_transform may only affect graph; use source Z-up parts)
  groups={}
  for mesh,mat in model.parts:groups.setdefault(mat,[]).append(mesh)
  for mat,meshes in groups.items():
   g=tm.util.concatenate(meshes);pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.asarray(g.vertices),deep=True));faces=np.asarray(g.faces,dtype=np.int64);cells=vtk.vtkCellArray();cells.SetCells(len(faces),numpy_to_vtkIdTypeArray(np.column_stack([np.full(len(faces),3),faces]).ravel(),deep=True));poly=vtk.vtkPolyData();poly.SetPoints(pts);poly.SetPolys(cells);norm=vtk.vtkPolyDataNormals();norm.SetInputData(poly);norm.SplittingOn();norm.SetFeatureAngle(38);norm.Update();mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(norm.GetOutputPort());actor=vtk.vtkActor();actor.SetMapper(mapper);prop=actor.GetProperty();h,metal,rough=COLORS[mat];rgb=[int(h[i:i+2],16)/255 for i in (1,3,5)];prop.SetColor(*rgb);prop.SetAmbient(.32);prop.SetDiffuse(.77);prop.SetSpecular(.24);prop.SetSpecularPower(25);ren.AddActor(actor)
  cam=ren.GetActiveCamera();cam.SetPosition(3.1,-4.5,4.3);cam.SetFocalPoint(0,0,.60);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();cam.SetParallelScale(1.55);ren.ResetCameraClippingRange()
  ren.AutomaticLightCreationOff()
  for pos,intensity in [((-3,-4,7),1.05),((4,1,4),.45),((0,5,6),.35)]:
   l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.SetPosition(*pos);l.SetFocalPoint(0,0,.5);l.SetIntensity(intensity);ren.AddLight(l)
  win.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(win);cap.Update();v=cap.GetOutput();w,h,_=v.GetDimensions();im=Image.fromarray(vtk_to_numpy(v.GetPointData().GetScalars()).reshape(h,w,3)[::-1].copy());im.save(P/(model.name+'-preview.png'));cards.append(im);win.Finalize()
 out=Image.new('RGB',(2250,840),'#13191c');draw=ImageDraw.Draw(out);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',28)
 for i,(model,im) in enumerate(zip(models,cards)):out.paste(im,(i*750,0));draw.text((i*750+32,765),model.name.replace('-',' '),font=font,fill='#d5ded5')
 out.save(P/'Series-01-preview.jpg',quality=93)
if __name__=='__main__':
 models=[assembly(),warehouse(),workshop()];
 for i,m in enumerate(models,1):m.markings(i)
 records=[m.finish() for m in models];(P/'model-validation.json').write_text(json.dumps({'status':'GLB reload and bounds verified; Scene Composer review pending','coordinate_system':'glTF Y up, front +Z, base centered at origin','logical_footprint':[2,2],'models':records},indent=2)+'\n'); print(json.dumps(records,indent=2));
 if '--preview' in sys.argv:preview(models)
