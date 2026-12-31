import sys, os, math, random, time
sys.path.insert(0,'/home/claude/doc')
exec(open('/home/claude/doc/shots.py').read().split("for n in sys.argv[1:]")[0])
from mathutils import Vector
FPS=15; DUR=22.0
T0=16.4
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def lerp(a,b,u): return Vector(a).lerp(Vector(b),u)

def grab(fn):
    before=set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in before]
def hide(objs,h):
    for o in objs: o.hide_render=h

def flyer(th):
    """pigeon in flight, wing elevation th (rad)"""
    def build():
        root=pigeon((0,0,0),1.0,False)
        for o in list(root.children):
            # drop the folded wings and standing legs
            c=o.location
            if (abs(c.y)>.07 and -.3<c.x<.1 and c.z<.09 and o.type=='MESH' and o.scale.z<.02): bpy.data.objects.remove(o)
            elif c.z<-.08: o.location.z+=.04; o.location.x-=.08
        body=mat('pg',(0,0,0)); dark=mat('pgd',(0,0,0))
        def feather(a,b,w,m):
            d=b-a; o=ball((a+b)/2,1,m,s=(d.length/2,w,.007),sub=2); o.rotation_euler=d.to_track_quat('X','Z').to_euler(); o.parent=root
        for y in (-1,1):
            sh=Vector((.05,y*.09,.04))
            wr=sh+Vector((.03,y*.31*math.cos(th),.31*math.sin(th)))
            t2=th*1.35+.15; tip=wr+Vector((-.1,y*.3*math.cos(t2),.3*math.sin(t2)))
            for a,b,r1,r2 in ((sh,wr,.03,.018),(wr,tip,.018,.007)): tube(a,b,r1,r2,body).parent=root
            for i in range(10):
                u=i/9; p=sh.lerp(wr,u); feather(p,p+Vector((-.21,y*.04*u,-.02)),.036,body)
                p=wr.lerp(tip,u); feather(p,p+Vector((-.26+.08*u,y*(.06+.16*u)*math.cos(t2),(.06+.16*u)*math.sin(t2))),.029,dark)
    objs=grab(build); root=[o for o in objs if o.type=='EMPTY'][0]; return root,objs

class Puff:
    def __init__(s,size,col,seed,emit=1.0):
        s.o=puff((0,0,-30),size,col,1,seed,emit); nt=s.o.data.materials[0].node_tree
        mx=[n for n in nt.nodes if n.type=='MIX_SHADER'][0]; s.a=mx.inputs[0].links[0].from_node.inputs[1]
        s.e=[n for n in nt.nodes if n.type=='EMISSION'][0].inputs[1]; s.size=size
    def set(s,p,scale,alpha,cam):
        o=s.o; o.hide_render=alpha<=.01
        o.location=p; o.scale=(scale,)*3; s.a.default_value=alpha
        o.rotation_euler=(cam-Vector(p)).to_track_quat('Z','Y').to_euler()

class Boom:
    def __init__(s,t0,p,sc,seed):
        r=random.Random(seed); s.t0,s.p,s.s=t0,Vector(p),sc
        s.smoke=[(Puff(1,(.04,.03,.022),seed+i),Vector((r.uniform(-.8,.8),r.uniform(-.4,.6),r.uniform(.1,1.9)))) for i in range(6)]
        s.fire=[(Puff(1,(1,.25+.1*i,.02+.03*i),seed+30+i,4),Vector((r.uniform(-.4,.4),-.3-.06*i,r.uniform(.1,.9)))) for i in range(3)]
        s.l=light(p,(1,.45,.12),0,.5)
        m=mat('clod',(.03,.02,.01))
        s.deb=[(ball((0,0,-30),r.uniform(.015,.07),m,sub=1,rough=.6),Vector((r.gauss(0,2.2),r.gauss(0,1.6),r.uniform(2,9)))) for i in range(55)]
    def update(s,t,cam):
        a=t-s.t0; k=s.s
        for pf,off in s.smoke:
            if a<0 or a>5: pf.o.hide_render=True; continue
            g=1-math.exp(-a*5)
            pf.set(s.p+off*k*g+Vector((0,0,a*.35*k)), k*(.25+.95*g+.12*a), max(0,.93*(1-a/5)),cam)
        for pf,off in s.fire:
            if a<0 or a>.9: pf.o.hide_render=True; continue
            g=1-math.exp(-a*9)
            pf.set(s.p+off*k*g, k*(.2+.8*g), max(0,1-a/.9),cam); pf.e.default_value=6*math.exp(-a*3)+.5
        s.l.location=s.p+Vector((0,-k,k*.8)); s.l.data.energy=(1500*k*k*math.exp(-a*5) if a>=0 else 0)
        for o,v in s.deb:
            z=v.z*a*k-4.9*a*a
            vis=a>0 and z>-.3 and a<2.5; o.hide_render=not vis
            if vis: o.location=s.p+Vector((v.x*a*k,v.y*a*k,z)); o.rotation_euler=(a*v.x,a*v.y,a*5)

def build():
    reset({'col':(.2,.15,.11),'start':7,'end':45},(.06,.07,.1),(52,0,-50),(1,.75,.5),2.6,amb=1.15,lens=45,cam=(1,-2,1.2),look=(0,0,.9),dof=2.3,fstop=2)
    g=lambda x,y: .85*min(1,max(0,(math.hypot(x,y-.3)-1.5)/1.2))
    G=globals(); G['g']=g
    ground(g,60,180); scatter(g,1100,(-8,8,-5,10))
    forest(g,48,(-18,16,2,32),clear=4.2,broken=.5)
    G['man']=soldier((0,.45,0),math.pi-.12,'kneel',gun='basket',look=.15)
    before=set(bpy.data.objects); basket((.04,-.13,.72))
    G['prop']=[(o,o.location.copy()) for o in bpy.data.objects if o not in before]
    perch=pigeon((.02,-.14,.85),.8,False,(0,-.12,-.45)); G['perch']=perch
    neck=link(None,'neck'); neck.parent=perch; neck.location=(.15,0,.06)
    bpy.context.view_layer.update()
    for o in list(perch.children):
        if o is not neck and o.location.x>.17: o.parent=neck; o.location=o.location-neck.location
    G['neck']=neck
    G['m2']=soldier((-2.1,2.3,.2),math.pi*.8,'kneel'); G['m3']=soldier((2.4,3.0,.45),math.pi*1.15,'kneel')
    def legs(ph):
        out=[]
        for sx,off in ((-1,0),(1,math.pi)):
            p=ph+off; th=.75*math.sin(p); be=.25+1.15*max(0,math.cos(p))
            h=Vector((sx*.11,0,.95)); k=h+Vector((sx*.01,.44*math.sin(th),-.44*math.cos(th)))
            an=k+Vector((0,.43*math.sin(th-be),-.43*math.cos(th-be))); an.z=max(an.z,.09)
            out.append([h,k,an])
        return out
    G['run']=[soldier((0,0,-30),0,'stand',legs_=legs(2*math.pi*i/8)) for i in range(8)]
    bpy.context.view_layer.update()
    hd=link(None,'head'); hd.parent=man; hd.location=(0,.2,1.12); G['head']=hd
    for o in list(man.children):
        if o is not hd and o.type=='MESH' and o.location.z>1.135 and abs(o.location.x)<.21 and o.location.y>.05: o.parent=hd; o.location=o.location-hd.location
    bark=mat('bark',(.05,.035,.024))
    def ftree():
        e=link(None,'ft'); r=random.Random(4)
        tube((0,0,0),(0,0,6),.2,.09,bark).parent=e
        for i in range(9):
            z=r.uniform(2.5,6); a=r.uniform(0,6.3)
            tube((0,0,z),(math.cos(a)*1.3,math.sin(a)*1.3,z+.8),.05,.01,bark,n=5).parent=e
        e.location=(-4.2,6.5,.7); return e
    G['ftree']=ftree()
    G['booms']=[Boom(t,p,s,n*40) for n,(t,p,s) in enumerate([
        (4.9,(-3.4,6.5,.6),1.5),(6.5,(2.6,6,.8),1.5),(7.9,(-4.5,8,.8),1.6),(9.0,(-5.5,7,.8),1.4),(9.9,(3.8,9,.8),1.7),
        (11.2,(-1.5,-8,.8),1.6),(12.0,(2.5,-10,.8),1.9),(13.0,(-5,6,.8),1.6),(14.2,(4.5,8,.8),1.5),(15.6,(-3.0,2.4,.7),1.4),
        (16.9,(4.2,6,.9),1.6),(18.5,(-3,9,1),1.9),(20.2,(1,12,1),2.6)])]
    G['haze']=[(Puff(1,(.16,.12,.09),300+i),Vector((random.uniform(-10,10),random.uniform(6,18),random.uniform(.6,3))),random.uniform(2,4)) for i in range(5)]
    G['flyers']=[flyer(math.radians(a)) for a in (58,30,-5,-38,-10,28)]
    G['key']=light((1.4,-1.5,1.6),(1,.62,.35),38,.6); G['rim']=light((-1.5,1.3,2.1),(.45,.6,1),55,.3)

CUTS=[0,1.7,3.1,4.8,6.4,7.7,9.3,10.9,12.6,14.0,15.6,16.4,17.6,19.0,20.2,22.0]
def bird(t):
    q=max(0,t-T0); m=max(0,q-.35)
    return Vector((.02+.45*m*ease(m), -.14+.38*m*ease(m), .9+1.55*ease(q/1.6)+.35*max(0,q-1.6)))

def camera(t):
    """-> position, target, lens, fstop   (no shake: smooth moves only)"""
    i=max(j for j in range(len(CUTS)-1) if CUTS[j]<=t); u=ease((t-CUTS[i])/(CUTS[i+1]-CUTS[i])); b=bird(t)
    V=Vector
    def mv(p0,p1,g0,g1,lens,fs): return lerp(p0,p1,u), lerp(g0,g1,u), lens, fs
    if i==0: return mv((.62,-.82,1.02),(.42,-.66,1.0),(.14,-.16,.93),(.15,-.17,.94),85,1.6)
    if i==1: return mv((-.25,-.55,2.55),(.25,-.6,2.15),(0,-.08,.75),(0,-.08,.8),50,2.8)
    if i==2: return mv((-.95,-1.6,.95),(-.6,-1.45,1.05),(0,.25,1.15),(0,.25,1.2),65,2.0)
    if i==3: return mv((.6,-2.0,1.35),(2.8,-4.6,3.1),(0,.1,.95),(0,.8,.9),35,4)
    if i==4: return mv((-5.0,-1.6,1.9),(-4.4,-2.8,2.0),(0,2.2,1.3),(.2,2.6,1.3),30,5)
    if i==5:
        x=lerp((4.2,3.4,0),(-1.8,3.9,0),u).x
        return V((x+1.0,-1.9,1.9)), V((x,3.7,1.35)), 45, 3.5
    if i==6: return mv((.2,-2.6,1.75),(-.8,-2.4,1.9),(-3.4,6,3.0),(-2.8,5,1.5),26,6)
    if i==7: return mv((.95,2.3,2.0),(.6,2.05,1.85),(-.3,-.5,1.0),(-1.2,-1.0,1.1),32,3.2) if False else mv((1.0,2.4,2.1),(.55,2.0,1.85),(-.5,-3,1.0),(-.9,-3,1.2),35,3.2)
    if i==8:
        an=-.9+1.1*u
        return V((math.sin(an)*6.4,-math.cos(an)*6.4,6.0-1.6*u)), V((0,1.0,.5)), 32, 8
    if i==9: return mv((1.0,-1.9,.95),(.45,-1.05,1.15),(0,.2,1.12),(0,.22,1.18),70,2.0)
    if i==10: return mv((3.4,-5.2,2.4),(3.0,-4.6,2.2),(-1.2,1.6,1.3),(-1.4,1.7,1.5),28,6)
    if i==11: return mv((1.9,-2.2,1.6),(1.7,-2.0,1.9),(0,0,1.0),b+V((0,0,.1)),45,3.2)
    if i==12: return b+lerp((1.5,-1.7,-.1),(.8,-2.1,.15),u), b+V((.05,0,.03)), 50, 3.0
    if i==13: return b+lerp((2.1,.9,-.25),(1.45,.75,-.1),u), b+V((0,0,.03)), 55, 2.8
    return b+lerp((-.7,-1.9,-1.1),(-1.6,-3.0,-1.5),u), b+V((.1,.1,.05)), 40, 4

def update(f):
    t=f/FPS; s=bpy.context.scene; cam=s.camera
    pos,tg,lens,fs=camera(t)
    cam.location=pos; cam.rotation_euler=(tg-pos).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens; cam.data.dof.focus_distance=(tg-pos).length; cam.data.dof.aperture_fstop=fs
    cp=pos
    for b in booms: b.update(t,cp)
    for i,(pf,p,sz) in enumerate(haze): pf.set(p+Vector((t*.2,0,t*.03)),sz,.5,cp)
    def key(ks):
        for (a0,v0),(a1,v1) in zip(ks,ks[1:]):
            if a0<=t<=a1: return v0+(v1-v0)*ease((t-a0)/(a1-a0))
        return ks[-1][1]
    neck.rotation_euler=(0,0,key([(0,0),(.55,0),(.8,.75),(1.9,.75),(2.15,-.5),(3.3,-.5),(3.55,.3),(22,.3)]))
    perch.scale=(.8,.8,.8*(1+.03*math.sin(t*10))); hide(perch.children_recursive, t>=T0)
    # man: looks down at the bird, up at the shells, raises the basket to release it
    fl=min(1,sum(math.exp(-(t-b.t0)*3)*min(1,(t-b.t0)*8) for b in booms if t>b.t0))
    lift=key([(0,0),(15.9,0),(T0,.22),(17.4,.3),(19,0),(22,0)])
    man.location=(0,.45,-.1*fl+lift*.5); man.rotation_euler=(.1*fl,0,math.pi-.12+.05*math.sin(t*1.9))
    head.rotation_euler=(key([(0,-.3),(3.2,-.3),(3.8,.25),(5.0,.25),(5.5,-.25),(10.9,-.1),(13.9,-.1),(14.8,.45),(T0,.2),(18,.5),(22,.5)]),0,
                         key([(0,0),(3.3,0),(3.9,.5),(4.6,-.45),(5.2,0),(10.9,0),(11.5,-.6),(12.4,.4),(13.2,0),(22,0)]))
    for o,base in prop: o.location=base+Vector((0,0,lift))
    for m,base,ph,yaw in ((m2,(-2.1,2.3,.2),1,math.pi*.8),(m3,(2.4,3.0,.45),3,math.pi*1.15)):
        m.location=(base[0],base[1],base[2]-.26*fl); m.rotation_euler=(.3*fl,0,yaw+.25*math.sin(t*1.3+ph))
    rp=None
    if 6.4<=t<10.9:
        k=(t-6.4)/4.5; rp=Vector((5.0-10*k,3.6+.5*k,.5+.1*k)); yaw=math.pi/2
    if 12.6<=t<15.6:
        k=(t-12.6)/3; rp=Vector((-5+9*k,1.8+1.6*k,.55)); yaw=-math.pi/2+.18
    idx=int(round(t*FPS))%len(run)
    for i,r in enumerate(run):
        on=rp is not None and i==idx; hide(r.children_recursive, not on)
        if on: r.location=rp+Vector((0,0,.07*abs(math.sin(2*math.pi*i/len(run))))); r.rotation_euler=(-.32,0,yaw)
    k=max(0,(t-9.2)/1.4); ftree.rotation_euler=(0,min(1.45,1.45*k*k),0)
    idx=int(round((t-T0)*FPS))%6
    for i,(root,objs) in enumerate(flyers):
        on=t>=T0 and i==idx; hide(objs,not on)
        if on:
            w=ease((t-T0)/1.2); root.location=bird(t)+Vector((0,0,.035*math.sin(2*math.pi*i/6+2)))
            root.scale=(.95,)*3; root.rotation_euler=(0,-.55+.35*w,.7*w-.45*(1-w))

def setup():
    build(); s=bpy.context.scene
    s.render.resolution_x,s.render.resolution_y=640,360
    s.render.use_motion_blur=False
    s.cycles.samples=8; s.cycles.max_bounces=2; s.cycles.transparent_max_bounces=12
    s.view_settings.exposure=.55; s.render.use_persistent_data=True; s.cycles.use_adaptive_sampling=False
    s.render.image_settings.file_format='PNG'

if __name__=='__main__':
    os.makedirs('/home/claude/doc/fr2',exist_ok=True); setup(); T=time.time()
    frames=[int(a) for a in sys.argv[1:]] or range(int(FPS*DUR))
    for f in frames:
        p='/home/claude/doc/fr2/%04d.png'%f
        if os.path.exists(p): continue
        if time.time()-T>255: break
        update(f); t0=time.time(); render(p); print('F',f,round(time.time()-t0,1),flush=True)
    print('HAVE',len(os.listdir('/home/claude/doc/fr2')))
