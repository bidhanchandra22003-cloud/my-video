import sys; sys.path.insert(0,'/home/claude/doc')
from lib import *

def pigeon(pos, s=1.0, fly=True, rot=(0,0,0)):
    before=set(bpy.data.objects)
    body=mat('pg',(.09,.11,.15),rough=.55,var=.35,scale=45,bump=.4); dark=mat('pgd',(.022,.026,.035),rough=.5,scale=45)
    neck=mat('pgn',(.03,.1,.085),rough=.3,metal=.6,scale=60); beak=mat('beak',(.05,.04,.04),rough=.4)
    ball((0,0,0),.11,body,s=(1.75,1,1))
    ball((.13,0,.045),.075,neck,s=(1.2,.9,1.1)); ball((.215,0,.11),.052,body)
    tube((.255,0,.108),(.305,0,.095),.016,.003,beak); ball((.262,0,.118),.012,mat('cere',(.5,.45,.4)))
    for y in (-1,1):
        ball((.232,y*.044,.122),.011,mat('peye',(.8,.18,.01),rough=.15,var=0,emit=.3)); ball((.235,y*.053,.123),.005,beak)
    for i in range(9):
        a=(i-4)*.09
        ball((-.27-.02*(4-abs(i-4)),math.sin(a)*.13,-.01),.1,dark,s=(1.3,.2,.07),rot=(0,0,-a))
    def feather(a,b,w,m):
        a,b=Vector(a),Vector(b); d=b-a
        o=ball((a+b)/2,1,m,s=(d.length/2,w,.006),sub=2); o.rotation_euler=d.to_track_quat('X','Z').to_euler()
    for y in (-1,1):
        if fly:
            sh=Vector((.05,y*.09,.05)); wr=sh+Vector((.03,y*.26,.19)); tip=wr+Vector((-.1,y*.27,.15))
            tube(sh,wr,.028,.016,body); tube(wr,tip,.016,.006,body)
            for i in range(10):
                u=i/9; p=sh.lerp(wr,u); feather(p,p+Vector((-.2,y*.04*u,-.04)),.033,body)
                p=wr.lerp(tip,u); feather(p,p+Vector((-.25+.07*u,y*(.07+.17*u),-.04+.08*u)),.026,dark)
        else:
            for i in range(9):
                feather((.08-i*.012,y*.105,.04-i*.008),(-.27-i*.008,y*.075,.0-i*.009),.03,body if i<4 else dark)
        leg=mat('pleg',(.45,.09,.07),rough=.5)
        a=(-.02,y*.05,-.09); b=(-.05,y*.055,-.19) if not fly else (-.13,y*.05,-.14)
        tube(a,b,.011,.009,leg)
        for dx,dy in ((.06,0),(.045,.035),(.045,-.035),(-.04,0)): tube(b,(b[0]+dx,b[1]+dy,b[2]-.008),.007,.002,leg)
        if y>0:
            c=Vector(a).lerp(Vector(b),.6); tube(c+Vector((-.03,.012,.004)),c+Vector((.03,.012,-.004)),.018,.018,mat('brass',(.6,.36,.08),rough=.3,metal=1,var=.1))
    new=[o for o in bpy.data.objects if o not in before]; e=link(None,'pig')
    for o in new: o.parent=e
    e.location=pos; e.scale=(s,s,s); e.rotation_euler=rot; return e

def basket(c, w=.34, d=.26, h=.26):
    wk=mat('wicker',(.22,.11,.032),rough=.6,scale=60,bump=.6); c=Vector(c)
    def ring(z,r,k=1.0):
        pts=[c+Vector((math.cos(a)*w*k,math.sin(a)*d*k,z)) for a in [i/36*6.2832 for i in range(37)]]
        for i in range(36): tube(pts[i],pts[i+1],r,r,wk,n=6,cap=False)
    for i in range(7): ring(-h/2+i*h/11,.011,.92+i*.01)
    ring(h/2,.026,1.02); ring(-h/2,.022,.92)
    for i in range(24):
        a=i/24*6.2832; p=c+Vector((math.cos(a)*w*.93,math.sin(a)*d*.93,-h/2)); tube(p,p+Vector((math.cos(a)*.02,math.sin(a)*.014,h)),.009,.009,wk,n=6)
    for i in range(9):
        x=-w*.85+i*w*1.7/8; tube(c+Vector((x,-d*.5,-h/2)),c+Vector((x,d*.5,-h/2)),.012,.012,wk,n=6)

def shot_basket():
    reset({'col':(.2,.15,.11),'start':6,'end':40},(.06,.07,.1),(52,0,-50),(1,.75,.5),2.6,amb=1.1,lens=50,cam=(1.25,-2.3,1.25),look=(0,.1,.9),dof=2.5,fstop=1.6)
    hole=lambda x,y: .85*min(1,max(0,(math.hypot(x,y-.3)-1.5)/1.2))
    ground(hole,60,260); scatter(hole,2600,(-7,7,-3,9))
    forest(hole,70,(-18,14,3,34),clear=4,broken=.5)
    soldier((0,.45,0),math.pi-.12,'kneel',gun='basket',look=.15)
    basket((.04,-.13,.72)); pigeon((.02,-.14,.85),.8,False,(0,-.12,-.45))
    explosion((-3.2,6,.6),1.5,1); explosion((5,13,.8),1.8,50)
    soldier((-2.0,2.4,.15),math.pi*.8,'kneel')
    for i in range(7): puff((R.uniform(-9,9),R.uniform(7,18),R.uniform(.5,3)),R.uniform(2,4),(.16,.12,.09),.55,100+i)
    light((1.4,-1.5,1.5),(1,.62,.35),35,.6); light((-1.5,1.2,2),(.45,.6,1),45,.3)

def shot_advance():
    reset({'col':(.34,.35,.33),'start':5,'end':48},(.2,.25,.32),(70,0,-38),(1,.82,.55),3.2,amb=.9,lens=30,cam=(.5,-5.2,1.05),look=(0,4,1.45),dof=6,fstop=2.2)
    g=lambda x,y: .35*mn.noise(Vector((x*.12,y*.12,0)))+max(0,y-6)*.05
    ground(g,110,240); scatter(g,4200,(-10,10,-5,18))
    forest(g,150,(-24,24,0,55),broken=.12,keep=lambda x,y: abs(x-.5)>2.2 or y>16)
    for i,(x,y,st) in enumerate([(-.9,.2,1),(1.5,1.8,-.7),(-2.4,3.3,.5),(.5,4.6,-1),(2.9,6,.8),(-1.3,7.5,-.5),(1,10,.9),(-3.5,11,.6),(3.5,12.5,-.8),(-.5,14,.4)]):
        soldier((x,y,g(x,y)-.02),math.pi+R.uniform(-.2,.2),'stand',step=st,look=R.uniform(-.4,.4),gun=True)
    for i in range(16): puff((R.uniform(-13,13),R.uniform(7,28),R.uniform(.2,1.8)),R.uniform(2,4.5),(.42,.42,.39),.4,i)

def shot_cherami():
    reset({'col':(.24,.17,.12),'start':12,'end':85},(.07,.1,.17),(65,0,55),(1,.7,.45),4,amb=1.0,lens=60,cam=(1.0,-2.35,13.0),look=(.02,0,11.97),dof=2.6,fstop=7)
    bpy.context.scene.cycles.samples=24
    g=lambda x,y: max(0,y-10)*.14+.8*mn.noise(Vector((x*.08,y*.08,0)))
    ground(g,200,200); forest(g,170,(-30,30,4,70),broken=.3)
    pigeon((0,0,12),1.25,True,(.12,-.22,-.3))
    explosion((-5,17,4),2.6,3); explosion((8,30,5),3,40)
    for i in range(10): puff((R.uniform(-22,22),R.uniform(18,45),R.uniform(3,13)),R.uniform(4,8),(.13,.1,.085),.6,i)
    tr=mat('tracer',(1,.55,.15),emit=30)
    for a,b in [((-2.6,4,9.9),(-1.9,4,10.6)),((2.4,6,12.4),(2.9,6,13.3)),((1.2,3,9.8),(1.45,3,10.5)),((-4,9,11),(-3,9,12.2))]:
        tube(a,b,.002,.012,tr,n=5)
    for i in range(9):
        p=Vector((R.uniform(-.9,-.25),R.uniform(-.2,.5),11.95+R.uniform(-.25,.35)))
        o=ball(p,.035,mat('fth',(.3,.32,.36)),s=(1,.28,.05),sub=2,rot=(R.random()*3,R.random()*3,R.random()*3))
    light((.8,-1.2,12.6),(1,.75,.5),45,.4); light((-1,.8,12.5),(.45,.6,1),60,.3)

def plane(pos, rot):
    before=set(bpy.data.objects)
    od=mat('olive',(.09,.085,.028),rough=.55,scale=6,var=.2,bump=.15); tan=mat('linen',(.3,.22,.1),rough=.6,scale=6,var=.15)
    wood=mat('wood2',(.1,.045,.015),rough=.4); metal=mat('cowl',(.12,.12,.12),rough=.35,metal=.8); wire=mat('wire',(.03,.03,.03),metal=.8)
    def wing(z,dy,span):
        box((0,dy,z),(span,1.45,.09),od,bev=.04)
        for i in range(-12,13): box((i*span/25,dy,z+.048),(.025,1.4,.012),tan,bev=0)
    wing(1.0,.25,10.6); wing(-.65,-.2,10.0)
    for x in (-4.1,-2.2,2.2,4.1):
        for y in (-.5,.4):
            tube((x,y,-.62),(x,y+.4,.97),.04,.04,wood)
        tube((x,-.5,-.62),(x,.8,.97),.008,.008,wire); tube((x,.4,-.62),(x,-.1,.97),.008,.008,wire)
    for x in (-.45,.45): tube((x,.3,.35),(x,.5,.98),.035,.035,wood)
    tube((0,2.2,0),(0,.9,.02),.46,.55,metal,n=20); tube((0,.9,.02),(0,-1.4,.05),.55,.48,od,n=20); tube((0,-1.4,.05),(0,-4.4,.12),.48,.1,od,n=20)
    ball((0,2.25,0),.2,metal,s=(1,1.4,1))
    box((0,2.42,0),(.14,.05,2.7),wood,rot=(0,.6,0),bev=.02)
    disc=mat('disc',(.25,.2,.14)); d=puff((0,2.45,0),1.45,(.2,.17,.12),.18,9); d.rotation_euler=(math.pi/2,0,0)
    for i in range(6): box((0,1.35+i*.14,.56),(.34,.09,.14),metal)
    box((0,-3.9,.14),(3.5,.9,.07),od,bev=.03); box((0,-4.25,.75),(.07,.85,1.2),od,bev=.2)
    for i,c in enumerate([(.45,.02,.015),(.6,.6,.55),(.02,.05,.22)]): box((0,-4.55+i*.17,.75),(.09,.16,1.1),mat('rud%d'%i,c))
    for x in (-4.0,4.0):
        for r,c,dz in ((.55,(.45,.02,.015),0),(.37,(.02,.05,.22),.004),(.18,(.65,.65,.6),.008)):
            tube((x,.25,1.048+dz),(x,.25,1.056+dz),r,r,mat('r%d'%int(r*100),c),n=28)
    for y in (-.1,-1.25):
        ball((0,y,.62),.17,mat('lthr',(.07,.03,.012),rough=.45)); ball((0,y+.13,.64),.11,mat('skin3',(.35,.19,.11)))
        for x in (-.07,.07): ball((x,y+.23,.67),.045,metal)
        tube((0,y,.3),(0,y,.52),.26,.2,mat('lthr',(.07,.03,.012)))
    for x in (-1.0,1.0):
        tube((x*.4,.5,-.4),(x,.9,-1.55),.045,.045,wood); tube((x*.4,-.4,-.4),(x,.9,-1.55),.045,.045,wood)
        tube((x-.09,.9,-1.55),(x+.09,.9,-1.55),.38,.38,mat('tyre',(.012,.012,.012)),n=24)
    tube((-1,.9,-1.55),(1,.9,-1.55),.04,.04,metal)
    new=[o for o in bpy.data.objects if o not in before]; e=link(None,'plane')
    for o in new: o.parent=e
    e.location=pos; e.rotation_euler=rot

def shot_plane():
    reset({'col':(.4,.34,.27),'start':30,'end':190},(.16,.25,.4),(48,0,42),(1,.83,.6),4.2,amb=1.0,lens=42,cam=(7.5,9.5,17.5),look=(-.4,-.6,13.9),dof=13,fstop=4)
    g=lambda x,y: abs(x)**1.25*.12+1.6*mn.noise(Vector((x*.05,y*.05,0)))-1
    ground(g,260,220,(.05,.045,.018)); forest(g,260,(-40,20,-55,4),broken=.2); bpy.context.scene.cycles.samples=20
    plane((0,0,14),(.04,.2,-.12))
    par=mat('parcel',(.3,.21,.1),scale=20); rope=mat('rope',(.05,.035,.02))
    for p in [(1.6,-2.8,12.1),(2.3,-5.5,9.8),(3,-8,7.6)]:
        o=box(p,(.7,.55,.5),par,rot=(R.random(),R.random(),R.random()),bev=.08)
        box((0,0,0),(.73,.06,.53),rope).parent=o; box((0,0,0),(.06,.58,.53),rope).parent=o
    tr=mat('tracer',(1,.5,.12),emit=30)
    for i in range(9):
        a=Vector((R.uniform(-9,-2),R.uniform(-9,2),R.uniform(7,11))); tube(a,a+Vector((.35,.25,.9)),.004,.03,tr,n=5)
    for i in range(12): puff((R.uniform(-30,12),R.uniform(-60,-8),R.uniform(1,7)),R.uniform(4,9),(.2,.17,.14),.55,i)
    for p in [(-7,-6,16),(5.5,-9,13)]:
        for i in range(4): puff(Vector(p)+Vector((R.uniform(-.7,.7),R.uniform(-.5,.5),R.uniform(-.5,.5))),R.uniform(.7,1.3),(.028,.024,.022),.9,200+i)

for n in sys.argv[1:]:
    globals()['shot_'+n](); render('/home/claude/doc/%s.png'%n); print('OK',n,flush=True)
