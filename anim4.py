import sys, os, math, time, random
sys.path.insert(0,'/home/claude/doc')
exec(open('/home/claude/doc/anim3.py').read().split("# ---------- A: field gun")[0])

def scene():
    R.seed(21); reset({'col':(.36,.36,.33),'start':7,'end':48},(.2,.26,.34),(70,0,-38),(1,.8,.52),3.5,amb=.95)
    g=lambda x,y:.18*mn.noise(V((x*.12,y*.12,0)))*min(1,math.hypot(x,y)/2)
    ground(g,100,150); scatter(g,1100,(-7,7,-9,12)); forest(g,70,(-20,20,-8,40),clear=0,broken=.12,keep=lambda x,y:abs(x)>3.6 or y>20)
    forest(g,22,(-20,20,-28,-10),clear=0,broken=.15,keep=lambda x,y:abs(x)>1.5 or y<-14)
    def coll(name,fn):
        ob=group(fn); c=bpy.data.collections.new(name)
        for o in ob:
            bpy.context.collection.objects.unlink(o); c.objects.link(o)
        return c
    walk=[]
    for i in range(8):
        lg=[]
        for sx,off in ((-1,0),(1,math.pi)):
            p=2*math.pi*i/8+off; th=.46*math.sin(p); be=.1+.85*max(0,math.cos(p))
            h=V((sx*.11,0,.95)); k=h+V((sx*.01,.44*math.sin(th),-.44*math.cos(th))); an=k+V((0,.43*math.sin(th-be),-.43*math.cos(th-be))); an.z=max(an.z,.09); lg.append([h,k,an])
        walk.append(coll('w%d'%i,lambda:soldier((0,0,0),0,'stand',legs_=lg)))
    idle=[coll('st',lambda:soldier((0,0,0),0,'stand',step=.15)),coll('kn',lambda:soldier((0,0,0),0,'kneel'))]
    men=[]
    for i,(x,y,p) in enumerate([(-1.5,1.6,0),(1.4,1.2,3),(-.5,3.1,5),(2.6,3.4,1),(-2.8,3.8,6),(.8,5.0,2),(-1.6,5.8,4),(2.0,7.0,7)]):
        e=link(None,'m'); e.instance_type='COLLECTION'; men.append((e,x,y,p,i))
    # the major: body, a separate head, and a right arm that really moves
    mj=soldier((0,0,0),math.pi,'stand',gun=False,noarm=True)
    bpy.context.view_layer.update()
    hd=link(None,'hd'); hd.parent=mj; hd.location=(0,.15,1.6)
    for o in list(mj.children):
        if o is not hd and o.type=='MESH' and o.location.z>1.6 and abs(o.location.x)<.21 and o.location.y>.04: o.parent=hd; o.location=o.location-hd.location
    wire=mat('spec',(.14,.12,.09),rough=.25,metal=1,var=0); tash=mat('tash',(.05,.025,.012),rough=.9)
    def face_():
        H=V((0,.17,1.68))-V((0,.15,1.6))
        for sx in (-1,1):
            c=H+V((sx*.041,.122,.018))
            pts=[c+V((math.cos(i/18*6.283)*.031,0,math.sin(i/18*6.283)*.031)) for i in range(19)]
            for a,b in zip(pts,pts[1:]): tube(a,b,.0024,.0024,wire,n=5)
            tube(c+V((sx*.031,0,0)),H+V((sx*.105,0,.02)),.002,.002,wire,n=5)
        tube(H+V((-.01,.122,.02)),H+V((.01,.122,.02)),.002,.002,wire,n=5)
        tube(H+V((-.04,.108,-.033)),H+V((.04,.108,-.033)),.008,.008,tash,n=8)
    for o in group(face_): o.parent=hd
    uni=mat('uni',(.085,.072,.035)); skin=mat('skin',(.36,.19,.11)); brass=mat('wh',(.65,.45,.12),rough=.2,metal=1,var=.1)
    L1,L2=.33,.31
    up=tube((0,0,-L1/2),(0,0,L1/2),.078,.058,uni,cap=False); fo=tube((0,0,-L2/2),(0,0,L2/2),.058,.038,uni,cap=False)
    j=[ball((0,0,0),r,uni,sub=2) for r in (.08,.06,.04)]
    hand=ball((0,0,0),.046,skin,s=(1,1.15,.8))
    wh=link(None,'whistle')
    for o in group(lambda:(tube((0,0,0),(0,.075,0),.017,.017,brass),ball((0,.08,0),.024,brass))): o.parent=wh
    for o in [up,fo,hand,wh]+j: o.parent=mj
    def arm(target,whistle):
        S=V((.22,.1,1.46)); T=V(target); d=T-S; n=min(d.length,L1+L2-.005); u=d.normalized()
        a=(L1*L1-L2*L2+n*n)/(2*n); h=math.sqrt(max(0,L1*L1-a*a))
        pole=V((1,-.2,-.7)); pole=(pole-u*pole.dot(u)).normalized()
        E=S+u*a+pole*h; W=S+u*n
        for o,a_,b_ in ((up,S,E),(fo,E,W)):
            o.location=(a_+b_)/2; o.rotation_euler=(b_-a_).to_track_quat('Z','Y').to_euler()
        for o,p in zip(j,(S,E,W)): o.location=p
        hand.location=W; wh.location=W+V((-.02,.01,.02)); wh.rotation_euler=(0,0,.9); hide(wh.children,not whistle)
    mjw=link(None,'mjw'); mjw.instance_type='COLLECTION'
    r=random.Random(2)
    mist_=[(Puff(1,(.45,.45,.42),200+i),V((r.uniform(-12,12),r.uniform(6,26),r.uniform(.2,1.8))),r.uniform(2,4.2)) for i in range(11)]
    leaf=mat('fall',(.3,.12,.02),var=.4)
    leaves=[(box((0,0,-30),(.07,.045,.004),leaf,bev=0),V((r.uniform(-4,4),r.uniform(-2,8),r.uniform(0,4))),r.random()*6) for i in range(45)]
    settings(); bpy.context.scene.cycles.samples=6; bpy.context.scene.cycles.transparent_max_bounces=8
    REST=(.3,.14,.93); MOUTH=(.07,.33,1.6); UP=(.3,.5,1.92)
    def key(t,ks):
        for (a,va),(b,vb) in zip(ks,ks[1:]):
            if a<=t<=b:
                u=ease((t-a)/(b-a))
                return V(va).lerp(V(vb),u) if isinstance(va,tuple) else va+(vb-va)*u
        v=ks[0][1] if t<ks[0][0] else ks[-1][1]
        return V(v) if isinstance(v,tuple) else v
    def state(t):
        """t = seconds inside part 2"""
        cp=bpy.context.scene.camera.location
        march=t>=64.2; q=max(0,t-64.2)
        for e,x,y,p,i in men:
            if march:
                yy=y-1.2*q; e.instance_collection=walk[int(p+t*9.5)%8]; e.location=(x,yy,g(x,yy)+.03*abs(math.sin(math.pi*(p+t*9.5)/4)))
                e.rotation_euler=(-.1,0,math.pi+.05*math.sin(p+t))
            else:
                e.instance_collection=idle[1 if i in (1,4,7) else 0]; e.location=(x,y,g(x,y)+(.008 if i%2 else -.008)*math.sin(t*2+p))
                e.rotation_euler=(0,0,math.pi+.35*math.sin(t*.55+p*1.7))
        mj.hide_render=False; hide(mj.children_recursive,march)
        mj.location=(0,0,.006*math.sin(t*2.1)); mj.rotation_euler=(0,0,math.pi+key(t,[(56.3,0),(57.4,.18),(58.6,-.18),(59.5,0),(63.3,0),(63.8,.0),(64.2,0)]))
        hd.rotation_euler=(key(t,[(47,.0),(49.6,-.05),(51,.1),(53.7,0),(54.5,-.3),(55.8,-.2),(56.4,.02),(63,.05),(63.9,.12),(66,.1)]),0,
                           key(t,[(47,-.5),(49.4,-.5),(50.6,.1),(52.0,.45),(53.2,0),(54.4,.1),(55.6,-.25),(56.4,.75),(57.4,.75),(58.3,-.75),(59.2,-.6),(60.4,0),(62,0),(66,0)]))
        arm(key(t,[(47,REST),(61.4,REST),(62.6,MOUTH),(63.55,MOUTH),(64.05,UP),(66,UP)]), t>61.5 and t<63.7)
        if march:
            yy=-1.2*q; mjw.instance_collection=walk[int(t*9.5)%8]; mjw.location=(0,yy,g(0,yy)); mjw.rotation_euler=(-.1,0,math.pi); mjw.hide_render=False
        else: mjw.instance_collection=None
        for pf,p,sz in mist_: pf.set(p+V(((t-47)*.18,0,0)),sz,.4,cp)
        for o,p,ph in leaves:
            z=(p.z-(t-47)*.42)%4.2; o.location=(p.x+.3*math.sin(t*1.7+ph),p.y,z); o.rotation_euler=(t*2+ph,t*1.3,ph)
    return state

U=lambda a,b,u:V(a).lerp(V(b),u)
# name, start s, end s, camera(u) -> pos, target, lens, fstop
SHOTS=[
 ('a',47.4,49.5,lambda u:(U((-2.6,2.9,3.6),(-1.5,2.0,2.1),u),U((0,-.6,1.3),(0,-.4,1.55),u),32,4)),
 ('b',49.5,51.6,lambda u:(U((.55,-2.0,1.62),(.2,-1.15,1.69),u),V((0,-.15,1.66)),75,1.8)),
 ('c',51.6,53.7,lambda u:(U((-1.9,-.9,1.35),(-1.5,.55,1.5),u),V((0,-.1,1.55)),55,2.4)),
 ('d',53.7,56.3,lambda u:(U((-.28,-.92,1.73),(-.16,-.72,1.7),u),V((0,-.15,1.66)),55,2.2)),
 ('e',56.3,59.0,lambda u:(U((.75,.95,1.95),(-.75,1.0,1.9),u),U((-1.2,-4,1.4),(1.2,-4,1.4),u),35,4)),
 ('f',59.0,61.4,lambda u:(U((-4.2,-3.4,.7),(-1.6,-4.6,.85),u),U((0,1.2,1.2),(0,1.0,1.25),u),35,3.5)),
 ('g',61.4,63.2,lambda u:(U((-.95,-1.35,1.55),(-.62,-1.1,1.62),u),V((-.08,-.2,1.58)),60,2.2)),
 ('h',63.2,64.2,lambda u:(U((1.5,-2.7,.75),(1.25,-2.4,.7),u),U((-.1,-.2,1.5),(-.1,-.3,1.62),u),38,3)),
 ('i',64.2,66.45,lambda u:(U((.9,-5.2,.55),(.6,-6.6,1.9),u),U((0,-.6,1.1),(0,-1.4,1.0),u),30,3.5)),
]
def frames(a,b): return int(round(b*30))-int(round(a*30))
if __name__=='__main__':
    os.makedirs('a4',exist_ok=True); T=time.time(); state=None
    only=[a.split(':') for a in sys.argv[1:]]
    for name,a,b,cm in SHOTS:
        m=(frames(a,b)+1)//2
        todo=[int(i) for nm,i in only if nm==name] if only else [i for i in range(m) if not os.path.exists('a4/%s_%03d.png'%(name,i))]
        if not todo: continue
        if time.time()-T>255: break
        if state is None: state=scene()
        for i in todo:
            if time.time()-T>262: break
            u=i/max(1,m-1); c=bpy.context.scene.camera
            look(c,*cm(u)); state(a+i/15); face(c)
            t0=time.time(); render('/home/claude/doc/a4/%s_%03d.png'%(name,i)); print(name,i,round(time.time()-t0,1),flush=True)
    print('HAVE',len(os.listdir('a4')),'of',sum((frames(a,b)+1)//2 for _,a,b,_ in SHOTS))
