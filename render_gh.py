import sys, os
shard, total = int(sys.argv[1]), int(sys.argv[2])
sys.path.insert(0,'/home/claude/doc')
exec(open('/home/claude/doc/anim4.py').read().split("if __name__=='__main__':")[0])
W=int(os.environ.get('W','1280')); SAMPLES=int(os.environ.get('SAMPLES','16'))
# every frame is rendered: true 30 fps
jobs=[(n,cm,a,int(round(b*30))-int(round(a*30))) for n,a,b,cm in SHOTS]
frames=[(int(round(a*30))+i, a+i/30, cm, i/max(1,m-1)) for n,cm,a,m in jobs for i in range(m)]
mine=frames[shard::total]
os.makedirs('/home/claude/doc/out',exist_ok=True)
state=scene(); s=bpy.context.scene
s.render.resolution_x,s.render.resolution_y=W,W*9//16; s.cycles.samples=SAMPLES
s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95
for f,t,cm,u in mine:
    c=s.camera; look(c,*cm(u)); state(t); face(c)
    render('/home/claude/doc/out/%05d.jpg'%f); print('FRAME',f,flush=True)
