import json
# (folder, script, number of frames) in playing order
SEGMENTS = [('law', 'anim30.py', 1531), ('law/p1', 'anim_p1.py', 1773), ('law/p2', 'anim_p2.py', 4750)]
STEP = 160
jobs = [{'id': '%d-%05d' % (n, a), 'dir': d, 'script': s, 'start': a, 'end': min(a+STEP, total)}
        for n, (d, s, total) in enumerate(SEGMENTS) for a in range(0, total, STEP)]
print(json.dumps({'include': jobs}))
