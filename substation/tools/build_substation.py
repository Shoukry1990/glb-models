"""Procedural 3D model of the desert GIS substation (from the reference aerial image).
Output: substation.glb (Y-up, metres) + colliders.json (for walkthrough collision)."""
import json, math, sys
import numpy as np, trimesh
from trimesh.transformations import rotation_matrix as RM
from PIL import Image, ImageDraw, ImageFont

S = 0.2            # metres per image pixel
CX, CZ = 640, 360  # image centre -> world origin
def X(px): return (px - CX) * S
def Z(py): return (py - CZ) * S

MATS = {  # name: (rgba, metallic, roughness)
 'sand':(  (214,168,118),0,1), 'asphalt':((58,60,64),0,.95), 'pad':((200,196,184),0,.9),
 'padbeige':((196,182,160),0,.9), 'gravel':((165,162,155),0,1),
 'wall':((196,190,178),0,.9), 'bluewall':((38,74,130),.1,.6), 'roofgrey':((150,156,164),.2,.7),
 'beige':((206,190,165),0,.85), 'white':((235,235,232),.1,.6), 'silver':((190,196,204),.9,.3),
 'black':((24,24,26),.2,.5), 'insul':((60,45,40),0,.4), 'tx':((62,78,76),.5,.45),
 'rad':((95,105,100),.5,.5), 'tank':((178,138,98),.5,.45), 'tankcap':((120,100,80),.6,.4),
 'steel':((120,126,134),.7,.45), 'red':((190,35,30),.2,.6), 'yellow':((220,190,40),0,.6),
 'bush':((120,110,70),0,1), 'lamp':((255,240,200),0,.3),
}
class Builder:
    def __init__(s): s.g={}; s.cols=[]
    def add(s,grp,mat,m):
        s.g.setdefault((grp,mat),[]).append(m)
    def box(s,grp,mat,x,z,y0,sx,sz,h,collide=False):
        m=trimesh.creation.box((sx,h,sz)); m.apply_translation((x,y0+h/2,z)); s.add(grp,mat,m)
        if collide: s.cols.append([x-sx/2,z-sz/2,x+sx/2,z+sz/2])
    def boxpx(s,grp,mat,x0,y0,x1,y1,yb,h,collide=False):
        s.box(grp,mat,X((x0+x1)/2),Z((y0+y1)/2),yb,(x1-x0)*S,(y1-y0)*S,h,collide)
    def cyl(s,grp,mat,x,y0,z,r,h,axis='y',sec=20,r2=None):
        m=trimesh.creation.cylinder(radius=r,height=h,sections=sec)
        if axis=='y': m.apply_transform(RM(-math.pi/2,[1,0,0]))
        elif axis=='x': m.apply_transform(RM(math.pi/2,[0,1,0]))
        m.apply_translation((x,y0 + (h/2 if axis=='y' else 0),z)); s.add(grp,mat,m)
    def pipe(s,grp,mat,a,b,r,sec=14):
        a=np.array(a,float); b=np.array(b,float); d=b-a; L=np.linalg.norm(d)
        m=trimesh.creation.cylinder(radius=r,height=L,sections=sec)
        m.apply_transform(trimesh.geometry.align_vectors([0,0,1],d/L))
        m.apply_translation((a+b)/2); s.add(grp,mat,m)
    def sphere(s,grp,mat,p,r):
        m=trimesh.creation.icosphere(subdivisions=1,radius=r); m.apply_translation(p); s.add(grp,mat,m)

B=Builder()

# ---------- ground, wall, roads ----------
B.box('Ground','sand',0,0,-0.3,500,340,0.3)
x0,x1,y0,y1=40,1255,45,615
B.boxpx('Roads','asphalt',x0,y0,x1,y1,0,0.06)
for (ax,ay,bx,by) in [(x0,y0,x1,y0),(x0,y1,x1,y1),(x0,y0,x0,y1),(x1,y0,x1,y1)]:
    t=0.7; hh=3.2
    if ay==by: B.box('PerimeterWall','wall',X((ax+bx)/2),Z(ay),0,(bx-ax)*S,t,hh)
    else:      B.box('PerimeterWall','wall',X(ax),Z((ay+by)/2),0,t,(by-ay)*S,hh)
    # collision strips
for r in [[X(x0)-1,Z(y0)-1,X(x1)+1,Z(y0)+0.5],[X(x0)-1,Z(y1)-0.5,X(x1)+1,Z(y1)+1],
          [X(x0)-1,Z(y0),X(x0)+0.5,Z(y1)],[X(x1)-0.5,Z(y0),X(x1)+1,Z(y1)]]: B.cols.append(r)
for (px,py) in [(x0,y0),(x1,y0),(x0,y1),(x1,y1)]:
    gx,gz=X(px),Z(py)
    B.box('GuardTowers','wall',gx,gz,0,3.6,3.6,6.5,True)
    B.box('GuardTowers','bluewall',gx,gz,6.5,4.6,4.6,2.4)
    B.box('GuardTowers','roofgrey',gx,gz,8.9,5.2,5.2,0.35)
# yellow road markings (inner ring)
B.boxpx('RoadMarks','yellow',x0+16,y0+12,x1-16,y0+12.6,0.06,0.02)
B.boxpx('RoadMarks','yellow',x0+16,y1-12,x1-16,y1-11.4,0.06,0.02)

# ---------- pads ----------
def pad(n,mat,a,b,c,d): B.boxpx('Pads',mat,a,b,c,d,0.06,0.08)
pad('sw','gravel',120,68,1150,262)
pad('left','padbeige',92,278,462,468)
pad('txp','pad',515,350,1100,475)
pad('bot1','pad',50,498,545,592)
pad('bot2','pad',550,488,1240,600)
pad('rt','padbeige',1068,265,1175,470)

# ---------- main blue GIS building ----------
B.boxpx('MainGISBuilding','bluewall',445,222,1055,330,0.14,12.5,True)
B.boxpx('MainGISBuilding','roofgrey',450,230,1048,322,12.6,0.35)
B.boxpx('MainGISBuilding','bluewall',445,214,1055,224,12.6,0.9)   # parapet front
B.boxpx('MainGISBuilding','bluewall',445,322,1055,331,12.6,0.9)
for vx in [588,688,818,945]:
    B.boxpx('MainGISBuilding','white',vx-9,262,vx+9,276,12.95,2.0)
for dx in range(470,1040,45):   # louvres / doors on the south facade
    B.boxpx('MainGISBuilding','steel',dx,329.2,dx+14,330.5,0.14,4.2)

# ---------- control building ----------
B.boxpx('ControlBuilding','beige',268,281,440,414,0.14,7.0,True)
B.boxpx('ControlBuilding','roofgrey',266,279,442,416,7.1,0.4)
for wx in range(285,430,28):
    B.boxpx('ControlBuilding','black',wx,413.2,wx+14,414.5,2.2,2.2)
B.boxpx('ControlBuilding','steel',350,413.2,364,414.6,0.14,3.0)

# ---------- lower blue building (workshop / auxiliary) ----------
B.boxpx('AuxBuilding','bluewall',575,500,920,563,0.14,6.5,True)
B.boxpx('AuxBuilding','roofgrey',578,503,917,557,6.6,0.3)
for vx in range(610,900,60): B.boxpx('AuxBuilding','white',vx-6,520,vx+6,530,6.9,1.2)

# small kiosks
B.boxpx('Kiosk_E','beige',1135,326,1170,365,0.14,3.6,True); B.boxpx('Kiosk_E','roofgrey',1133,324,1172,367,3.7,0.3)
B.boxpx('Kiosk_SE','beige',1192,505,1232,555,0.14,4.5,True); B.boxpx('Kiosk_SE','roofgrey',1190,503,1234,557,4.6,0.3)

# ---------- transformers ET1..ET8 ----------
def label(name,px,py,yh=4.0,facing=+1):
    img=Image.new('RGBA',(256,128),(245,245,240,255)); d=ImageDraw.Draw(img)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',84)
    except: f=ImageFont.load_default()
    d.rectangle([4,4,251,123],outline=(20,20,20,255),width=6); d.text((128,64),name,font=f,fill=(10,10,10,255),anchor='mm')
    m=trimesh.creation.box((2.6,1.3,0.12)); m.apply_translation((X(px),yh,Z(py)))
    # UV on all verts: planar from x/y
    v=m.vertices; uv=np.c_[(v[:,0]-X(px))/2.6+0.5,(v[:,1]-yh)/1.3+0.5]
    m.visual=trimesh.visual.TextureVisuals(uv=uv,material=trimesh.visual.material.PBRMaterial(baseColorTexture=img,metallicFactor=0,roughnessFactor=.8))
    LABELS.append((f'Label_{name}',m))
LABELS=[]
tx_x=[610,745,875,1010]
for i,tx in enumerate(tx_x):
    g=f'Transformer_ET{2*i+1}_ET{2*i+2}'; cx,cz=X(tx),Z(404)
    B.box(g,'pad',cx,cz,0.14,15.5*1,10.5,0.5)                         # plinth
    B.box(g,'tx',cx,cz,0.64,11.5,6.4,8.6,True)                        # tank
    B.box(g,'tx',cx,cz,9.24,10.2,5.6,0.6)                              # cover
    for sx in (-1,1):                                                  # radiator banks
        for k in range(6):
            B.box(g,'rad',cx+sx*(6.9+k*0.7),cz,1.0,0.28,4.6,7.2)
    for k in range(3):                                                 # HV bushings (GIS side, north)
        bx=cx+(k-1)*3.3
        B.cyl(g,'white',bx,9.8,cz-2.2,0.45,2.4); B.cyl(g,'insul',bx,12.2,cz-2.2,0.28,0.5)
    for k in range(4):                                                 # LV bushings (south)
        bx=cx+(k-1.5)*2.4
        B.cyl(g,'insul',bx,9.8,cz+2.3,0.30,1.9)
    B.cyl(g,'tankcap',cx-2.5,10.0,cz+0.3,0.9,5.5,axis='x',sec=18)       # conservator
    B.box(g,'rad',cx+4,cz+1,9.8,1.2,1.2,1.3)
    # GIS duct: 3 pipes from building south wall down to transformer HV bushings
    for k in range(3):
        px_=cx+(k-1)*3.3
        B.pipe(g,'silver',(px_,8.0,Z(331)),(px_,8.0,cz-8.0),0.85,18)
        B.pipe(g,'silver',(px_,8.0,cz-8.0),(px_,12.4,cz-2.2),0.65,16) if False else None
        B.pipe(g,'silver',(px_,8.0,cz-8.0),(px_,8.0,cz-2.2),0.85,18)
        B.pipe(g,'silver',(px_,8.0,cz-2.2),(px_,12.2,cz-2.2),0.6,16)
        B.sphere(g,'silver',(px_,8.0,cz-8.0),0.85); B.sphere(g,'silver',(px_,8.0,cz-2.2),0.85)
    # sealing-end box on building wall
    B.box(g,'steel',cx,Z(334),6.5,11,2.2,3.2)
    B.cols.append([cx-7.5,cz-6,cx+7.5,cz+6])
# fire walls
for fx in [538,673,808,940,1075]:
    B.boxpx('FireWalls','white',fx-4,358,fx+4,455,0.14,9.5,True)
# ET labels
for nm,px,py in [('ET1',530,383),('ET2',530,424),('ET3',688,383),('ET4',688,424),('ET5',828,383),('ET6',828,424),('ET7',1085,382),('ET8',1090,424)]:
    label(nm,px,py,4.2)
    B.box('LabelPosts','steel',X(px),Z(py),0.14,0.25,0.25,3.3)

# ---------- switchyard (north) ----------
def gantry(cx,cz,w=6.0,h=13.0):
    g='SwitchyardGantries'
    for dx in (-w/2,w/2):
        for dz in (-0.6,0.6): B.box(g,'steel',cx+dx,cz+dz,0.14,0.28,0.28,h)
    for k in range(5):
        y=0.14+ (h)*(k+0.5)/5
        B.pipe(g,'steel',(cx-w/2,y,cz-0.6),(cx-w/2,y+h/10,cz+0.6),0.07,6)
        B.pipe(g,'steel',(cx+w/2,y,cz-0.6),(cx+w/2,y+h/10,cz+0.6),0.07,6)
    B.box(g,'steel',cx,cz,h-0.5,w+1.6,0.5,0.5)
    B.box(g,'steel',cx,cz,h-3.2,w+1.0,0.35,0.35)
for gx in [387,507,620,740,858,973,1093]: gantry(X(gx),Z(118))
for bz,by in ((118,10.5),(138,8.6)):                  # busbars
    B.pipe('Busbars','silver',(X(380),by,Z(bz)),(X(1100),by,Z(bz)),0.12,8)
for py_ in (96,150):
    B.pipe('Busbars','silver',(X(380),11.2,Z(py_)),(X(1100),11.2,Z(py_)),0.1,8)
# insulator rows (disconnectors / CTs / CVTs)
for px in list(range(398,1085,32)):
    for py in (96,118,140,160):
        gx,gz=X(px),Z(py)
        B.cyl('SwitchyardInsulators','insul',gx,0.14,gz,0.30,1.0)
        B.cyl('SwitchyardInsulators','black',gx,1.1,gz,0.27,4.8,sec=12)
        B.cyl('SwitchyardInsulators','white',gx,5.9,gz,0.36,0.35,sec=12)
        B.box('SwitchyardInsulators','steel',gx,gz,0.14,0.7,0.7,0.9) if False else None
# small equipment left of switchyard
for px in range(180,350,22):
    gx,gz=X(px),Z(152); B.cyl('SwitchyardInsulators','black',gx,0.14,gz,0.28,4.2); B.cyl('SwitchyardInsulators','white',gx,4.3,gz,0.4,0.3)
for px in range(274,386,16):
    B.box('SwitchyardCabinets','white',X(px),Z(238),0.14,2.2,1.4,3.2)
B.boxpx('SwitchyardCabinets','steel',120,205,540,206.5,0.14,0.6)
# GIS ducts from building to switchyard (silver bus ducts)
def duct(x,y_from,y_to,y_h,n=3,sp=2.6):
    for k in range(n):
        dx=X(x)+(k-1)*sp
        B.pipe('GISDucts','silver',(dx,y_h,Z(y_from)),(dx,y_h,Z(y_to)),0.8,18)
        B.sphere('GISDucts','silver',(dx,y_h,Z(y_to)),0.8)
        B.pipe('GISDucts','silver',(dx,0.2,Z(y_from)-0),(dx,y_h,Z(y_from)),0.0001,3) if False else None
        B.cyl('GISDucts','steel',dx,0.14,Z(y_to),0.5,y_h-0.14)
for xx in (628,790,955): duct(xx,222,182,9.0)
for (xa,xb,yy) in ((436,640,182),(845,1065,176)):
    for k,off in enumerate((-2.2,0,2.2)):
        B.pipe('GISDucts','silver',(X(xa),9.0,Z(yy)+off),(X(xb),9.0,Z(yy)+off),0.75,18)
for xx in (440,452,1055,1068):
    B.cyl('GISDucts','steel',X(xx),0.14,Z(182),0.5,8.6)

# ---------- shunt reactor / capacitor groups (left & bottom) ----------
def tankgroup(name,cx_px,sy0,sy1,ty,tw=18):
    # shed + 3 vertical tanks
    B.boxpx(name,'white',cx_px-30,sy0,cx_px+30,sy1,0.14,3.0,True)
    B.boxpx(name,'roofgrey',cx_px-31,sy0-1,cx_px+31,sy1+1,3.14,0.2)
    for k in (-1,0,1):
        gx=X(cx_px+k*tw); gz=Z(ty)
        B.cyl(name,'tank',gx,0.14,gz,1.55,3.6,sec=24); B.cyl(name,'tankcap',gx,3.74,gz,1.6,0.25,sec=24)
        B.cyl(name,'insul',gx,3.99,gz,0.45,0.8,sec=12)
    B.cols.append([X(cx_px-30),Z(sy0),X(cx_px+30),Z(ty)+3])
tankgroup('ReactorGroup_A1',165,288,312,330)
tankgroup('ReactorGroup_A2',255,288,312,330)
tankgroup('ReactorGroup_B1',148,380,408,424)
for i,cx in enumerate([105,205,300,392,487]): tankgroup(f'CapBank_{i+1}',cx,512,540,560)
# water tank + red frame
B.cyl('WaterTank','white',X(272),0.14,Z(432),1.8,4.5,sec=24); B.cols.append([X(272)-2,Z(432)-2,X(272)+2,Z(432)+2])
B.cyl('WaterTank','steel',X(272),4.6,Z(432),1.9,0.2,sec=24)
B.boxpx('FireDeluge','red',312,430,368,433,0.14,3.8); B.boxpx('FireDeluge','red',312,452,368,455,0.14,3.8)
for fx in (312,366): B.boxpx('FireDeluge','red',fx,430,fx+3,455,0.14,3.8)
B.boxpx('FireDeluge','red',312,430,368,455,3.9,0.3)

# ---------- street lights ----------
lp=[(x,52) for x in range(80,1240,95)]+[(x,603) for x in range(80,1240,95)]+[(48,y) for y in range(110,600,100)]+[(1247,y) for y in range(110,600,100)]+[(497,280),(497,470),(1180,480),(1180,280)]
for (px,py) in lp:
    B.cyl('LightPoles','steel',X(px),0.0,Z(py),0.13,8.0,sec=8); B.box('LightPoles','lamp',X(px),Z(py),8.0,1.2,0.35,0.2)
# desert scrub outside
rng=np.random.default_rng(7)
for _ in range(90):
    px=rng.uniform(-120,1400)*1.0; py=rng.uniform(-90,780)
    if x0-30<px<x1+30 and y0-30<py<y1+30: continue
    B.sphere('DesertScrub','bush',(X(px),0.35,Z(py)),rng.uniform(.35,.8))

# ---------- export ----------
scene=trimesh.Scene()
for (grp,mat),ms in B.g.items():
    m=trimesh.util.concatenate(ms); m.unmerge_vertices()
    rgba,met,rou=MATS[mat]
    m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=[c/255 for c in rgba]+[1.0],metallicFactor=met,roughnessFactor=rou,doubleSided=False))
    scene.add_geometry(m,node_name=f'{grp}__{mat}',geom_name=f'{grp}__{mat}')
for n,m in LABELS: scene.add_geometry(m,node_name=n,geom_name=n)
out=sys.argv[1] if len(sys.argv)>1 else 'substation.glb'
scene.export(out)
json.dump({'colliders':[[round(v,2) for v in c] for c in B.cols]},open(out.replace('.glb','_colliders.json'),'w'))
print('ok',out,len(scene.geometry),'meshes',len(B.cols),'colliders')
