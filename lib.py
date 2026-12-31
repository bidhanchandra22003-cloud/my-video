import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise as mn
R = random.Random(7)
FOG = {'col':(.3,.3,.32), 'start':8, 'end':70}

def reset(fog, sky_top, sun_rot, sun_col, sun_e, amb=1.0, lens=35, cam=(0,-8,2), look=(0,0,1), dof=None, fstop=2.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); FOG.update(fog)
    s = bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.samples=40; s.cycles.use_denoising=True
    s.cycles.transparent_max_bounces=24; s.cycles.max_bounces=4
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    N,L=w.node_tree.nodes,w.node_tree.links
    tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0])
    mr=N.new('ShaderNodeMapRange'); L.new(sp.outputs['Z'],mr.inputs[0]); mr.inputs[2].default_value=.45
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.5,1.5,5); L.new(tc.outputs['Generated'],mp.inputs[0])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2; nz.inputs['Detail'].default_value=8; L.new(mp.outputs[0],nz.inputs['Vector'])
    m=N.new('ShaderNodeMix'); m.data_type='RGBA'; L.new(mr.outputs[0],m.inputs[0]); m.inputs[6].default_value=(*FOG['col'],1); m.inputs[7].default_value=(*sky_top,1)
    cl=N.new('ShaderNodeMix'); cl.data_type='RGBA'; cl.blend_type='MULTIPLY'; cl.inputs[0].default_value=.8
    cr=N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'],cr.inputs[0]); cr.inputs[1].default_value=.35; cr.inputs[2].default_value=.7; cr.inputs[3].default_value=.45; cr.inputs[4].default_value=1.7
    L.new(m.outputs[2],cl.inputs[6]); L.new(cr.outputs[0],cl.inputs[7])
    bg=N['Background']; L.new(cl.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=amb
    sun=bpy.data.lights.new('sun','SUN'); sun.energy=sun_e; sun.color=sun_col; sun.angle=.03
    o=link(sun); o.rotation_euler=[math.radians(a) for a in sun_rot]
    c=bpy.data.cameras.new('c'); c.lens=lens; co=link(c); co.location=cam
    co.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); s.camera=co
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=fstop

def link(data, name='o'):
    o=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(o); return o

MATS={}
def mat(name, col, rough=.85, metal=0, var=.35, scale=8, bump=.3, emit=0):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links
    b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    g=N.new('ShaderNodeNewGeometry'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=6
    L.new(g.outputs['Position'],nz.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'],mr.inputs[0]); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-var; mr.inputs[4].default_value=1+var
    mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=col; L.new(mr.outputs[0],mx.inputs['Scale'])
    L.new(mx.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; L.new(nz.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    fog_wrap(m, b.outputs[0]); MATS[name]=m; return m

def fog_wrap(m, shader):
    N,L=m.node_tree.nodes,m.node_tree.links
    cd=N.new('ShaderNodeCameraData'); mr=N.new('ShaderNodeMapRange'); L.new(cd.outputs['View Distance'],mr.inputs[0])
    mr.inputs[1].default_value=FOG['start']; mr.inputs[2].default_value=FOG['end']; mr.inputs[4].default_value=.97
    e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*FOG['col'],1)
    mix=N.new('ShaderNodeMixShader'); L.new(mr.outputs[0],mix.inputs[0]); L.new(shader,mix.inputs[1]); L.new(e.outputs[0],mix.inputs[2])
    L.new(mix.outputs[0],N['Material Output'].inputs[0])

def mesh(bm, m, smooth=True):
    me=bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    me.materials.append(m); return link(me)

def ball(p, r, m, s=(1,1,1), sub=3, rot=None, rough=0):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r)
    for v in bm.verts:
        if rough: v.co*=1+rough*mn.noise(v.co*(2.5/r)+Vector(p))
    o=mesh(bm,m,not rough or rough<.25); o.location=p; o.scale=s
    if rot: o.rotation_euler=rot
    return o

def tube(a,b,r1,r2,m,n=12,cap=True):
    a,b=Vector(a),Vector(b); d=b-a; bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=cap,segments=n,radius1=r1,radius2=r2,depth=d.length)
    o=mesh(bm,m); o.location=(a+b)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o

def box(p,s,m,rot=(0,0,0),bev=.02):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    o=mesh(bm,m,False); o.location=p; o.rotation_euler=rot
    md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=2; return o

def limb(pts, radii, m):
    for i in range(len(pts)-1):
        tube(pts[i],pts[i+1],radii[i],radii[i+1],m,cap=False)
    for p,r in zip(pts,radii): ball(p,r*1.02,m,sub=2)

def soldier(pos, yaw=0, pose='stand', step=0, look=0, gun=True, legs_=None, hands_=None, noarm=False):
    """faces +Y in local space"""
    before=set(bpy.data.objects)
    uni=mat('uni',(.085,.072,.035),scale=25,bump=.6); uni2=mat('uni2',(.065,.058,.032),scale=25,bump=.6)
    skin=mat('skin',(.36,.19,.11),rough=.55,var=.2,scale=30,bump=.1); boot=mat('boot',(.035,.022,.012),rough=.6)
    helm=mat('helm',(.06,.062,.035),rough=.5,metal=.4,scale=40); web=mat('web',(.16,.13,.07),scale=40)
    wood=mat('wood',(.09,.035,.012),rough=.45,scale=18); steel=mat('steel',(.06,.06,.065),rough=.35,metal=.9,var=.2)
    if pose=='stand':
        hip=Vector((0,0,.95)); chest=Vector((0,.1,1.38)); head=Vector((0,.17,1.68))
        legs=[[(sx*.11,0,.95),(sx*.12,sx*step*.3+.04,.52),(sx*.12,sx*step*.55-.02,.09)] for sx in (-1,1)]
    else:  # kneel
        hip=Vector((0,-.05,.52)); chest=Vector((0,.12,.92)); head=Vector((0,.22,1.2))
        legs=[[(-.11,-.05,.52),(-.16,.38,.55),(-.16,.36,.08)],[(.11,-.05,.52),(.15,.2,.08),(.15,-.28,.1)]]
    if legs_: legs=legs_
    for l in legs:
        limb(l,[.105,.08,.055],uni2)
        f=Vector(l[2]); tube(f+Vector((0,0,.2)),f,.065,.072,web)
        ball(f+Vector((0,.06,-.03)),.075,boot,s=(.95,1.7,.75))
    limb([hip,(hip+chest)/2,chest],[.17,.175,.2],uni)
    tube(hip+Vector((0,0,.05)),hip+Vector((0,.012,.12)),.19,.19,web)
    box(chest+Vector((0,-.21,-.05)),(.3,.14,.34),web,bev=.05)
    for sx in (-1,1):
        box(chest+Vector((sx*.11,.17,-.02)),(.045,.04,.38),web,rot=(-.2,0,0))
        box(hip+Vector((sx*.1,.17,.1)),(.1,.08,.12),web)
    tube(chest+Vector((0,.03,.1)),head,.06,.055,skin)
    hz=Matrix.Rotation(look,3,'Z')
    H=lambda x,y,z: head+hz@Vector((x,y,z))
    ball(head,.105,skin,s=(.92,1,1.15)); ball(H(0,.103,-.01),.022,skin,s=(.8,1,1.4))
    for sx in (-1,1):
        ball(H(sx*.038,.095,.018),.013,mat('eye',(.012,.008,.006),rough=.2))
        tube(H(sx*.065,.093,.043),H(sx*.015,.103,.04),.009,.009,boot)
        ball(H(sx*.097,0,0),.028,skin,s=(.5,1,1.3))
    tube(H(-.028,.098,-.05),H(.028,.098,-.05),.007,.007,mat('lip',(.12,.04,.03)))
    ball(H(0,.005,.085),.14,helm,s=(1,1.08,.62)); tube(H(0,.005,.075),H(0,.005,.09),.19,.155,helm,n=24)
    if gun=='basket':
        hands=[Vector((-.2,.55,chest.z-.22)),Vector((.2,.55,chest.z-.22))]
    elif gun=='up':
        hands=[Vector((-.22,.4,chest.z+.28)),Vector((.3,.1,chest.z+.45))]
    else:
        hands=[Vector((-.1,.42,chest.z-.14)),Vector((.16,.18,chest.z-.3))]
    if hands_: hands=[Vector(h) for h in hands_]
    for sx,h in zip((-1,1),hands):
        if noarm and sx==1: continue
        sh=chest+Vector((sx*.22,0,.08)); el=(sh+h)/2+Vector((sx*.14,-.08,-.12))
        limb([sh,el,h],[.078,.058,.038],uni); ball(h,.045,skin,s=(1,1.1,.8))
    if gun is True or gun=='up':
        a,b=(hands[1]+Vector((.09,-.08,-.04)), hands[0]+Vector((-.2,.28,.14)))
        d=(b-a).normalized()
        tube(a,a+d*.28,.045,.028,wood); tube(a+d*.25,b-d*.2,.027,.024,wood); tube(a+d*.3,b+d*.18,.012,.012,steel)
        tube(b+d*.18,b+d*.45,.008,.002,steel)
    new=[o for o in bpy.data.objects if o not in before]
    e=link(None,'root')
    for o in new: o.parent=e
    e.location=pos; e.rotation_euler.z=yaw; return e

def ground(fn, size=120, n=220, col=(.045,.03,.016)):
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=n,y_segments=n,size=size/2)
    for v in bm.verts:
        x,y=v.co.x,v.co.y
        v.co.z=fn(x,y)+.12*mn.noise(Vector((x*.9,y*.9,0)))+.04*mn.noise(Vector((x*4,y*4,1)))
    return mesh(bm,mat('soil',col,rough=.95,var=.7,scale=2.5,bump=1))

def forest(fn, count, area, clear=3.0, broken=.25, keep=lambda x,y:True):
    bark=mat('bark',(.05,.035,.024),var=.6,scale=14,bump=1)
    lv=[mat('leaf%d'%i,c,rough=.8,var=.4,scale=3) for i,c in enumerate([(.04,.065,.016),(.11,.075,.012),(.13,.04,.008)])]
    protos=[]
    for m in lv:
        bm=bmesh.new()
        for i in range(260):
            c=Vector((R.gauss(0,.45),R.gauss(0,.45),R.gauss(0,.35))); a=Matrix.Rotation(R.uniform(0,6.3),3,'Z')@Matrix.Rotation(R.uniform(-1,1),3,'X')
            bm.faces.new([bm.verts.new(c+a@Vector(p)) for p in ((0,.11,0),(.055,0,0),(0,-.11,0),(-.055,0,0))])
        me=bpy.data.meshes.new('clump'); bm.to_mesh(me); bm.free(); me.materials.append(m); protos.append(me)
    def clump(p,s):
        o=link(R.choice(protos)); o.location=p; o.scale=(s,s,s*.8); o.rotation_euler=(R.random(),R.random(),R.random()*6)
    made=0; tries=0
    while made<count and tries<count*30:
        tries+=1
        x=R.uniform(area[0],area[1]); y=R.uniform(area[2],area[3])
        if not keep(x,y) or math.hypot(x,y)<clear: continue
        made+=1; z=fn(x,y)-.1; r=R.uniform(.11,.3); br=R.random()<broken
        h=R.uniform(1.2,3.5) if br else R.uniform(7,12)
        top=Vector((x+R.uniform(-.4,.4),y+R.uniform(-.4,.4),z+h))
        tube((x,y,z),top,r,r*(.7 if br else .3),bark,n=9)
        tube((x,y,z),(x,y,z+.4),r*1.7,r,bark,n=9,cap=False)
        if br:
            for i in range(4):
                tube(top,top+Vector((R.uniform(-.2,.2),R.uniform(-.2,.2),R.uniform(.2,.7))),r*.3,0,mat('splint',(.3,.17,.07)),n=4)
            continue
        for i in range(6):
            u=R.uniform(.35,.95); p=Vector((x,y,z)).lerp(top,u); a=R.uniform(0,6.3); l=R.uniform(.8,2.2)
            q=p+Vector((math.cos(a)*l,math.sin(a)*l,l*R.uniform(.2,.7)))
            tube(p,q,r*.28,.015,bark,n=5,cap=False); clump(q,R.uniform(.7,1.3))
        for i in range(3): clump(top+Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.5,.8))),R.uniform(1,1.5))

def scatter(fn, n, area):
    rock=mat('rock',(.09,.08,.07),var=.5,scale=10); leaf=mat('dead',(.14,.06,.012),var=.5); grass=mat('grass',(.07,.085,.02),var=.5)
    def proto(m, verts_list):
        bm=bmesh.new()
        for f in verts_list: bm.faces.new([bm.verts.new(v) for v in f])
        me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); me.materials.append(m); return me
    tuft=proto(grass,[[(a-.012,b,0),(a+.012,b,0),(a*2.2,b*2.2,R.uniform(.18,.42))] for a,b in [(R.gauss(0,.07),R.gauss(0,.07)) for _ in range(26)]])
    lf=proto(leaf,[[(0,.06,.01),(.035,0,0),(0,-.06,.02),(-.035,0,0)]])
    st=ball((0,0,-50),.1,rock,sub=2,rough=.5).data
    for i in range(n):
        x=R.uniform(area[0],area[1]); y=R.uniform(area[2],area[3]); k=R.random()
        o=link(tuft if k<.25 else lf if k<.85 else st); o.location=(x,y,fn(x,y)+.03)
        o.rotation_euler=(R.uniform(-.2,.2),R.uniform(-.2,.2),R.uniform(0,6.3)); s=R.uniform(.5,1.4); o.scale=(s,s,s)

def puff(p, size, col, alpha=.8, seed=0, emit=1.0):
    """camera-facing smoke / fire card"""
    m=bpy.data.materials.new('puff'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links
    N.remove(N['Principled BSDF'])
    tc=N.new('ShaderNodeTexCoord')
    ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L.new(tc.outputs['Object'],ln.inputs[0])
    mp=N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(seed*3.7,seed*1.3,seed); L.new(tc.outputs['Object'],mp.inputs[0])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.4; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.65; L.new(mp.outputs[0],nz.inputs['Vector'])
    def math_(op,a,b):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    d=math_('SUBTRACT',1.0,ln.outputs['Value'])
    a=math_('ADD',d,math_('MULTIPLY',math_('SUBTRACT',nz.outputs['Fac'],.5),3.2))
    a=math_('MULTIPLY',math_('MULTIPLY',a,2.0),1.0); a.node.use_clamp=True
    fall=math_('MULTIPLY',d,3.0); fall.node.use_clamp=True
    a=math_('MULTIPLY',math_('MULTIPLY',a,fall),alpha)
    sh=N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'],sh.inputs[0]); sh.inputs[1].default_value=.35; sh.inputs[2].default_value=.68; sh.inputs[3].default_value=.35; sh.inputs[4].default_value=1.8
    c=N.new('ShaderNodeVectorMath'); c.operation='SCALE'; c.inputs[0].default_value=col; L.new(sh.outputs[0],c.inputs['Scale'])
    e=N.new('ShaderNodeEmission'); L.new(c.outputs[0],e.inputs[0]); e.inputs[1].default_value=emit
    t=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader')
    L.new(a,mx.inputs[0]); L.new(t.outputs[0],mx.inputs[1]); L.new(e.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs[0])
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1); o=mesh(bm,m,False)
    o.location=p; o.scale=(size,size,size)
    cam=bpy.context.scene.camera
    o.rotation_euler=(cam.location-Vector(p)).to_track_quat('Z','Y').to_euler()
    o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    return o

def light(p, col, e, size=.3):
    l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=col; l.shadow_soft_size=size; o=link(l); o.location=p; return o

def explosion(p, s, seed=0):
    p=Vector(p)
    for i in range(9):
        puff(p+Vector((R.uniform(-1,1),R.uniform(-.5,.8),R.uniform(.2,2.4)))*s*.7,s*R.uniform(.7,1.4),(.045,.035,.028),.92,seed+i)
    for i in range(4):
        puff(p+Vector((R.uniform(-.4,.4),-.35-i*.05,R.uniform(0,.9)))*s,s*R.uniform(.45,.8),(1,.22+.08*i,.015+.02*i),.95,seed+20+i,emit=3.5+i)
    light(p+Vector((0,-s,s*.7)),(1,.42,.1),350*s*s,.5)
    dirt=mat('clod',(.03,.02,.01))
    for i in range(160):
        a=R.uniform(0,6.3); u=R.random(); h=R.uniform(.2,3.2)*s
        ball(p+Vector((math.cos(a)*u*1.8*s,math.sin(a)*u*s,h*(1-u*.4))),R.uniform(.012,.06),dirt,sub=1,rough=.6)
    for i in range(30):
        v=Vector((R.uniform(-1,1),R.uniform(-.6,.6),R.uniform(0,1))).normalized(); q=p+v*R.uniform(.8,2.6)*s
        tube(q,q+v*.22*s,.008,.001,mat('spark',(1,.45,.08),emit=25),n=4)

def render(path):
    s=bpy.context.scene; s.render.filepath=path; bpy.ops.render.render(write_still=True)
