import sys, os, math, time, random
sys.path.insert(0,'/home/claude/doc')
exec(open('/home/claude/doc/anim2.py').read().split("def setup():")[0])
V=Vector
def look(c,pos,tg,lens,fs):
    c.location=pos; c.rotation_euler=(V(tg)-V(pos)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
    c.data.dof.use_dof=True; c.data.dof.focus_distance=(V(tg)-V(pos)).length; c.data.dof.aperture_fstop=fs
def face(c):
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('puff'):
            o.rotation_euler=(c.location-o.location).to_track_quat('Z','Y').to_euler()
def settings():
    s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=640,360
    s.cycles.samples=8; s.cycles.max_bounces=2; s.cycles.transparent_max_bounces=12; s.view_settings.exposure=.5
    s.render.use_persistent_data=True; s.cycles.use_adaptive_sampling=False
def group(fn):
    b=set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in b]
def under(objs,e):
    for o in objs:
        if o.parent is None and o is not e: o.parent=e
def make_shell(e):
    od=mat('shellod',(.09,.1,.04),rough=.35,metal=.75,scale=30,var=.25); br=mat('shellbr',(.65,.4,.09),rough=.25,metal=1,var=.15); st=mat('shellst',(.12,.12,.13),rough=.3,metal=.9)
    def b():
        tube((-.34,0,0),(.2,0,0),.125,.125,od,n=28); tube((.2,0,0),(.36,0,0),.125,.09,od,n=28); tube((.36,0,0),(.47,0,0),.09,.04,st,n=28); ball((.47,0,0),.04,st,s=(1.5,1,1))
        for x in (-.27,-.2): tube((x,0,0),(x+.035,0,0),.135,.135,br,n=28)
        tube((-.38,0,0),(-.34,0,0),.11,.125,br,n=28)
        for a in (0,2.1,4.2): box((-.02,math.cos(a)*.126,math.sin(a)*.126),(.2,.012,.012),br,rot=(a,0,0),bev=0)
    under(group(b),e)

# ---------- A: field gun ----------
def build_gun():
    R.seed(11); reset({'col':(.3,.24,.19),'start':8,'end':55},(.1,.13,.19),(62,0,-35),(1,.72,.45),3.4,amb=1.0,lens=40,cam=(4.6,-4.2,1.9),look=(0,.9,1.05))
    g=lambda x,y:.25*mn.noise(V((x*.1,y*.1,0)))*min(1,math.hypot(x,y)/6)
    ground(g,100,150); scatter(g,900,(-9,9,-5,14)); forest(g,55,(-28,22,7,48),broken=.3)
    od=mat('od',(.07,.08,.035),rough=.5,metal=.3,scale=14); st=mat('stl',(.06,.06,.062),rough=.35,metal=.85); br=mat('brs',(.55,.33,.08),rough=.3,metal=1)
    car=link(None,'carriage'); bar=link(None,'barrel'); bar.parent=car
    def wheels():
        for sx in (-1,1):
            c=V((sx*.85,0,.68)); pts=[c+V((0,math.cos(i/24*6.2832)*.66,math.sin(i/24*6.2832)*.66)) for i in range(25)]
            for i in range(24): tube(pts[i],pts[i+1],.055,.055,od,n=8)
            for i in range(12):
                a=i/12*6.2832; tube(c,c+V((0,math.cos(a)*.64,math.sin(a)*.64)),.035,.03,od,n=7)
            tube(c-V((.1,0,0)),c+V((.1,0,0)),.12,.12,st)
        tube((-.9,0,.68),(.9,0,.68),.06,.06,st)
        for sx in (-.45,.45): box((sx,.28,1.0),(.72,.05,.95),od,bev=.03)
        box((0,.1,.82),(.26,1.4,.16),od,rot=(.1,0,0)); tube((0,-.1,.72),(0,-2.1,.12),.09,.07,od); box((0,-2.2,.1),(.6,.18,.22),st)
    under(group(wheels),car)
    def barrel():
        tube((0,-.6,.93),(0,1.9,1.18),.11,.075,od,n=20); tube((0,1.85,1.175),(0,2.0,1.19),.095,.095,st,n=20); tube((0,-.75,.915),(0,-.6,.93),.15,.15,st,n=20)
    under(group(barrel),bar)
    ld=soldier((0,0,0),0,'kneel',gun=False); ld.location=(-.62,-1.25,0); ld.rotation_euler.z=-.55
    cm=soldier((0,0,0),0,'stand',step=.4,gun='basket'); cm.location=(.75,-1.65,0); cm.rotation_euler.z=.35
    rnd=link(None,'round'); under(group(lambda:(tube((0,-.2,0),(0,.14,0),.062,.062,br),tube((0,.14,0),(0,.32,0),.062,.008,st))),rnd)
    case=link(None,'case'); under(group(lambda:tube((0,-.17,0),(0,.17,0),.068,.068,br)),case)
    for i in range(10):
        x=-2.3+(i%5)*.19; y=-1.5-(i//5)*.22; tube((x,y,0),(x,y,.42),.065,.065,br); tube((x,y,.42),(x,y,.6),.065,.01,st)
    M=V((0,2.25,1.22)); r=random.Random(3)
    fire=[(Puff(1,col,40+i,e),V((0,d,.04*d)),sz) for i,(d,sz,col,e) in enumerate([(0,.55,(1,.75,.3),14),(.5,.75,(1,.35,.05),7),(1.1,.6,(1,.22,.02),4),(.22,.36,(1,.9,.6),18)])]
    smoke=[(Puff(1,(.34,.31,.27),60+i),V((r.uniform(-.7,.7),r.uniform(.1,2.2),r.uniform(-.3,.9))),r.uniform(.5,1.1)) for i in range(11)]
    dust=[(Puff(1,(.26,.18,.1),120+i),V((r.uniform(-1.8,1.8),r.uniform(-.6,1.8),r.uniform(.05,.3))),r.uniform(.4,.9)) for i in range(8)]
    haze=[(Puff(1,(.2,.17,.14),90+i),V((r.uniform(-14,12),r.uniform(10,26),r.uniform(.4,3))),r.uniform(2,4.5)) for i in range(6)]
    fl=light(M+V((.3,.3,.2)),(1,.55,.18),0,.3)
    deb=[(ball((0,0,-30),r.uniform(.006,.02),mat('clod',(.05,.03,.015)),sub=1,rough=.5),V((r.uniform(-1,1),r.uniform(.5,2.2),.02)),V((r.uniform(-1,1),r.uniform(-.5,1),r.uniform(1,3.4)))) for i in range(70)]
    settings()
    def state(t):
        """t = seconds of real time, 0 = the shot"""
        cam=bpy.context.scene.camera; cp=cam.location
        rc=0 if t<0 else (.42*ease(t/.07) if t<.07 else .42*(1-ease((t-.07)/.55)))
        bar.location=(0,-rc,-rc*.1); car.location=(0,-rc*.12,0)
        k=ease((t+1.0)/.75)
        rnd.location=V((-.42,-1.15,.78)).lerp(V((0,-.78,.915)),k); rnd.rotation_euler=(.1,0,0); hide(rnd.children,not(-1.3<t<-.2))
        ld.location=(-.62+.22*k-.18*ease(t/.15),-1.25+.12*k-.15*ease(t/.15),0); ld.rotation_euler=(-.18*(1-k)+.22*ease(t/.1)*(1 if t>0 else 0),0,-.55)
        cm.rotation_euler=(.18*ease(t/.2) if t>0 else 0,0,.35)
        q=t-.12; vis=0<q<1.0
        case.location=(.25*q,-.85-1.7*q,.9+1.4*q-4.9*q*q); case.rotation_euler=(q*11,q*4,q*3); hide(case.children,not vis)
        for pf,off,sz in fire:
            if t<0 or t>.28: pf.o.hide_render=True; continue
            gg=1-math.exp(-t*40); pf.set(M+off*gg,sz*(.3+.8*gg),max(0,1-t/.28),cp)
        for pf,off,sz in smoke:
            if t<0: pf.o.hide_render=True; continue
            gg=1-math.exp(-t*9); pf.set(M+off*gg+V((0,t*.3,t*.25)),sz*(.25+.9*gg+.3*t),.7*math.exp(-t*.5),cp)
        for pf,off,sz in dust:
            if t<0: pf.o.hide_render=True; continue
            gg=1-math.exp(-t*7); pf.set(V((0,1.2,0))+off*gg*1.2+V((0,0,t*.15)),sz*(.3+gg),.5*math.exp(-t*.8),cp)
        for pf,p,sz in haze: pf.set(p+V((t*.2,0,0)),sz,.45,cp)
        fl.data.energy=900*math.exp(-t*14) if t>=0 else 0
        for o,p,v in deb:
            z=p.z+v.z*t-4.9*t*t; o.hide_render=not(t>0 and z>0)
            if t>0 and z>0: o.location=(p.x+v.x*t,p.y+v.y*t,z)
    return state

# ---------- B: shell in flight ----------
def build_shell():
    R.seed(5); reset({'col':(.36,.33,.3),'start':14,'end':75},(.13,.2,.34),(52,0,-40),(1,.78,.52),3.8,amb=1.05)
    g=lambda x,y:1.6*mn.noise(V((x*.05,y*.05,0)))-16
    land=link(None,'land')
    under(group(lambda:(ground(g,200,120,(.05,.045,.018)),forest(g,170,(-45,45,-30,30),clear=0,broken=.25))),land)
    sh=link(None,'sh'); make_shell(sh)
    s2=link(None,'sh2'); make_shell(s2)
    r=random.Random(9)
    trail=[(Puff(1,(.55,.52,.48),140+i),r.uniform(-1,1),r.uniform(-1,1)) for i in range(12)]
    cl=[(Puff(1,(.5,.45,.4),170+i),V((r.uniform(-22,22),r.uniform(-4,26),r.uniform(-8,6))),r.uniform(3,6)) for i in range(9)]
    light((.6,-1,.5),(1,.7,.4),18,.3); settings()
    def state(t):
        """t = slow-motion seconds"""
        cp=bpy.context.scene.camera.location
        land.location=(-t*7+10,0,0)
        sh.rotation_euler=(t*9,.02*math.sin(t*3),0); sh.location=(0,0,.02*math.sin(t*5))
        s2.location=(-3.2+t*.25,2.6,.8); s2.rotation_euler=(t*9+2,0,0)
        for i,(pf,a,b) in enumerate(trail):
            u=(i/12+t*1.3)%1; pf.set(V((-.55-u*4.2,a*.12*u,b*.12*u)),.1+.55*u,.32*(1-u),cp)
        for pf,p,sz in cl:
            x=((p.x-t*9+24)%48)-24; pf.set(V((x,p.y,p.z)),sz,.4,cp)
    return state

# ---------- C: the shell lands near the hole (bullet time) ----------
def build_impact(P):
    build(); settings(); P=V(P)
    for root,objs in flyers: hide(objs,True)
    for r in run: hide(r.children_recursive,True)
    booms[:] = []
    b=Boom(0,P,1.35,77); r=random.Random(21)
    m=mat('clod',(.03,.02,.01))
    ex=[(ball((0,0,-30),r.uniform(.012,.055),m,sub=1,rough=.7),V((r.gauss(0,1.8),r.gauss(0,1.5),r.uniform(1.5,7.5)))) for i in range(110)]
    sh=link(None,'inc'); make_shell(sh); d=V((.55,-.15,-.82)).normalized()
    def state(t):
        """t = real seconds, 0 = impact"""
        cp=bpy.context.scene.camera.location
        b.update(t,cp)
        for o,v in ex:
            z=v.z*t-4.9*t*t; o.hide_render=not(t>0 and z>-.2)
            if t>0 and z>-.2: o.location=P+V((v.x*t,v.y*t,z)); o.rotation_euler=(t*v.x*3,t*v.y*3,t*7)
        sh.location=P+d*(t*38)+V((0,0,.1)); sh.rotation_euler=d.to_track_quat('X','Z').to_euler(); hide(sh.children,t>=0)
        fl=min(1,max(0,t)*9) if t<.6 else 1
        man.location=(0,.45,-.14*fl); man.rotation_euler=(.16*fl,0,math.pi-.12)
        head.rotation_euler=(.35*(1-fl)-.35*fl,0,.5*(1-fl))
        for o,base in prop: o.location=base+V((0,0,-.05*fl))
        for mm,base,yaw in ((m2,(-2.1,2.3,.2),math.pi*.8),(m3,(2.4,3.0,.45),math.pi*1.15)):
            mm.location=(base[0],base[1],base[2]-.3*fl); mm.rotation_euler=(.4*fl,0,yaw)
        neck.rotation_euler=(0,0,.7*ease(t*8))
        for i,(pf,p,sz) in enumerate(haze): pf.set(p,sz,.45,cp)
    return state

# ---------- D: advance through the fog ----------
def build_walk():
    R.seed(21); reset({'col':(.36,.36,.33),'start':6,'end':48},(.2,.26,.34),(70,0,-38),(1,.8,.52),3.4,amb=.95)
    g=lambda x,y:.22*mn.noise(V((x*.12,y*.12,0)))
    ground(g,100,150); scatter(g,1100,(-7,7,-10,12)); forest(g,70,(-20,20,-6,40),clear=0,broken=.12,keep=lambda x,y:abs(x)>3.6 or y>22)
    cols=[]
    for i in range(8):
        ph=2*math.pi*i/8; lg=[]
        for sx,off in ((-1,0),(1,math.pi)):
            p=ph+off; th=.46*math.sin(p); be=.1+.85*max(0,math.cos(p))
            h=V((sx*.11,0,.95)); k=h+V((sx*.01,.44*math.sin(th),-.44*math.cos(th))); an=k+V((0,.43*math.sin(th-be),-.43*math.cos(th-be))); an.z=max(an.z,.09); lg.append([h,k,an])
        ob=group(lambda:soldier((0,0,0),0,'stand',legs_=lg))
        c=bpy.data.collections.new('walk%d'%i)
        for o in ob:
            bpy.context.collection.objects.unlink(o); c.objects.link(o)
        cols.append(c)
    men=[]
    for x,y,p in [(-.7,0,0),(1.2,1.4,3),(-2.2,2.6,5),(.3,4.0,1),(2.5,4.8,6),(-1.4,6.2,2),(.9,8.0,4),(-2.8,9,7)]:
        e=link(None,'w'); e.instance_type='COLLECTION'; e.instance_collection=cols[p]; men.append((e,x,y,p))
    r=random.Random(2)
    mist_=[(Puff(1,(.45,.45,.42),200+i),V((r.uniform(-12,12),r.uniform(6,26),r.uniform(.2,1.8))),r.uniform(2,4.2)) for i in range(11)]
    settings()
    def state(t):
        cp=bpy.context.scene.camera.location
        for e,x,y,p in men:
            yy=y-1.15*t; q=int(p+t*9.5)%8
            e.instance_collection=cols[q]; e.location=(x,yy,g(x,yy)+.03*abs(math.sin(math.pi*(p+t*9.5)/4)))
            e.rotation_euler=(-.1,0,math.pi+.05*math.sin(p+t))
        for pf,p,sz in mist_: pf.set(p+V((t*.25,-t*.1,0)),sz,.4,cp)
    return state

U=lambda a,b,u:V(a).lerp(V(b),u)
# name: first output frame (30 fps), length, scene, time(u), camera(u)
SHOTS=[
 ('imp1',417,47,'impactA',lambda u:-.05+.0 if False else (-.035+.05*u/.3 if u<.3 else .015+.34*(u-.3)/.7), lambda u:(U((2.6,-2.9,1.25),(1.3,-3.3,1.5),u),U((-1.1,1.0,1.0),(-1.3,1.2,1.25),u),32,3.5)),
 ('imp2',464,47,'impactA',lambda u:.36+.30*u, lambda u:(U((-3.4,-1.6,2.1),(-1.9,-3.0,2.5),u),U((-.8,1.0,1.1),(-.6,.8,1.0),u),35,4)),
 ('fly1',511,31,'shell',lambda u:.55*u, lambda u:(U((-.9,-1.5,.45),(.25,-1.45,.25),u),V((.02,0,0)),55,2.4)),
 ('fly2',542,30,'shell',lambda u:.55+.5*u, lambda u:(U((-1.7,-.55,.85),(-1.5,.35,.75),u),U((.5,0,-.05),(.7,0,-.1),u),35,4)),
 ('gun1',572,26,'gun',lambda u:-1.15+1.05*u, lambda u:(U((-1.9,-2.7,2.45),(-1.45,-2.4,2.2),u),V((-.1,-.85,.8)),45,3.2)),
 ('gun2',598,33,'gun',lambda u:-.006+.3*u, lambda u:(U((3.2,3.1,.75),(2.8,3.4,.85),u),U((0,1.9,1.1),(0,1.8,1.1),u),38,3.5)),
 ('gun3',820,50,'gun',lambda u:-.01+.62*u, lambda u:(U((4.9,-1.0,1.7),(4.4,-2.6,2.1),u),U((0,.8,1.05),(0,.4,1.0),u),38,4)),
 ('fly3',870,41,'shell',lambda u:1.2+.55*u, lambda u:(U((3.0,-.9,.35),(1.15,-.5,.18),u),V((0,0,0)),50,2.4)),
 ('imp3',911,43,'impactB',lambda u:-.03+.04*u/.3 if u<.3 else .01+.45*(u-.3)/.7, lambda u:(U((.3,-4.6,3.6),(1.6,-4.1,3.0),u),U((1.0,1.2,.8),(1.2,1.4,1.1),u),32,5)),
 ('walk1',1039,59,'walk',lambda u:1.97*u, lambda u:(U((1.1,-5.2,.85),(.8,-7.4,1.0),u),U((0,1.0,1.25),(0,-1.2,1.3),u),35,3.5)),
 ('walk2',1098,58,'walk',lambda u:1.97+1.93*u, lambda u:(U((-5.6,-2.0,1.7),(-4.9,-3.6,1.9),u),U((.2,0,1.0),(0,-1.4,1.0),u),38,4)),
]
def make(k):
    if k=='gun': return build_gun()
    if k=='shell': return build_shell()
    if k=='walk': return build_walk()
    return build_impact((-2.2,1.7,.7) if k=='impactA' else (2.3,1.5,.6))

if __name__=='__main__':
    os.makedirs('a3',exist_ok=True); T=time.time(); cur=None
    only=[a.split(':') for a in sys.argv[1:]]
    for name,f0,n,scene,tm,cm in SHOTS:
        m=(n+1)//2
        todo=[i for i in range(m) if not os.path.exists('a3/%s_%03d.png'%(name,i))]
        if only: todo=[int(i) for nm,i in only if nm==name]
        if not todo: continue
        if time.time()-T>215: break
        if cur!=scene: state=make(scene); cur=scene
        for i in todo:
            if time.time()-T>262: break
            u=i/max(1,m-1); c=bpy.context.scene.camera
            look(c,*cm(u)); state(tm(u)); face(c)
            t0=time.time(); render('/home/claude/doc/a3/%s_%03d.png'%(name,i)); print(name,i,round(time.time()-t0,1),flush=True)
    print('HAVE',len(os.listdir('a3')),'of',sum((s[2]+1)//2 for s in SHOTS))
