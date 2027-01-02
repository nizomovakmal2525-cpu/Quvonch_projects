# Appended to the fixed expedition scene by make_exp. No external scene inputs.
import os, tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from max_frames import image_bytes, inventory, gaps, choose, summary, save, jpeg
eevee='--eevee' in sys.argv
engine_test='--engine-test' in sys.argv
control=base.parent.parent if engine_test else base
if eevee:
    s.render.engine='BLENDER_EEVEE_NEXT' if b.app.version<(5,0,0) else 'BLENDER_EEVEE'
    e=s.eevee
    e.taa_render_samples=4 if clip else 64
    e.use_shadows=True
    e.shadow_ray_count=2
    e.shadow_step_count=8
    e.use_raytracing=True
    e.ray_tracing_method='SCREEN'
    e.ray_tracing_options.resolution_scale='1'
    e.ray_tracing_options.screen_trace_quality=1
    for light in b.data.lights:
        light.use_shadow=True
        if hasattr(light,'use_shadow_jitter'):light.use_shadow_jitter=True
    print('EEVEE',s.render.engine,e.taa_render_samples,flush=True)
frames=base/'frames'
limit=globals().get('stage_count',7200)
if clip:limit=36
ready=inventory(frames,limit)
todo=list(gaps(ready,limit))
s.render.use_overwrite=False
s.render.use_placeholder=False
s.render.frame_map_old=s.render.frame_map_new=100
for k in range(len(order)):pose(int((T[k]+T[k+1])*12))
initial_bvh=getattr(s.cycles,'debug_bvh_type',None)
metrics=[]
status={}
profile=base/'max-profile.jsonl'
def temperature():
    if clip:return dict(state='normal')
    while True:
        try:info=json.loads((base/'temperature.json').read_text())
        except (OSError,ValueError):info={}
        if time.time()-info.get('time',0)>15:raise RuntimeError('Temperature monitor stopped')
        if info['state']!='cool':break
        time.sleep(.5)
    if info['state']!='normal':time.sleep(.45)
    return info

def guarded(fn):
    # Blender handlers normally swallow exceptions and continue with a stale pose.
    def handle(scene,*args):
        try:fn(scene)
        except BaseException:
            import traceback
            traceback.print_exc()
            sys.stderr.flush()
            os._exit(3)
    return handle

@guarded
def update(scene):
    global skipped
    while (control/'web.pause').exists():time.sleep(.5)
    info=temperature()
    t0=time.perf_counter()
    skipped=0
    pose(scene.frame_current+360 if status['mode']=='web' else scene.frame_current)
    status.update(info,frame=scene.frame_current,start=t0,poseMs=round((time.perf_counter()-t0)*1000,3),
                  cachedTransforms=skipped)

@guarded
def written(scene):
    row=dict(status,seconds=round(time.perf_counter()-status['start'],6))
    row.pop('start')
    metrics.append(row)
    if engine_test:
        save(control/'web-live.json',dict(total=60,frames=len(metrics)+(30 if eevee else 0)))
    if '--compare' in sys.argv:
        save(base/'web-live.json',dict(total=60,frames=len(metrics)+(0 if row['mode']=='web' else 30)))
    with profile.open('a') as fp:fp.write(json.dumps(row)+'\n')

b.app.handlers.frame_change_pre.append(update)
b.app.handlers.render_write.append(written)

def batch(folder,first,last,mode,phase):
    global fast
    fast=mode not in ('original','web')
    transforms.clear()
    if initial_bvh:
        s.cycles.debug_bvh_type='STATIC_BVH' if mode=='static' else initial_bvh
    s.render.use_compositing=not fast
    s.render.use_sequencer=not fast
    s.frame_start=first
    s.frame_end=last
    s.render.filepath=str(folder/'####')
    metrics.clear()
    status.clear()
    status.update(mode=mode,phase=phase)
    if 'FINISHED' not in b.ops.render.render(animation=True):raise RuntimeError('Blender stopped')
    if len(metrics)!=last-first+1 or not all(jpeg(folder/f'{i:04}.jpg') for i in range(first,last+1)):
        raise RuntimeError('Incomplete frame batch')
    return list(metrics)

if engine_test:
    import statistics
    started=time.perf_counter()
    rows=batch(frames,361,390,'cache','engines')
    save(base/'timing.json',dict(engine=s.render.engine,seconds=round(time.perf_counter()-started,3),
        warm=round(statistics.median(r['seconds'] for r in rows[5:]),4),
        normal=all(r['state']=='normal' for r in rows),version=b.app.version_string))
    todo=[]
if '--compare' in sys.argv:
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        old=Path(tmp)/'web'
        new=Path(tmp)/'max'
        old.mkdir()
        new.mkdir()
        web=batch(old,1,30,'web','compare')
        enhanced=batch(new,361,390,'cache','compare')
        same=sum(image_bytes(old/f'{k:04}.jpg')==image_bytes(new/f'{k+360:04}.jpg') for k in range(1,31))
        totals=[round(sum(r['seconds'] for r in run),3) for run in (web,enhanced)]
        save(base/'comparison.json',dict(web=totals[0],max=totals[1],same=same,
            normal=all(r['state']=='normal' for r in web+enhanced)))
    todo=[]
selected='cache' if eevee else 'original'
# Generate the control as real production frames. Challengers never touch them.
trial=next(((a,a+9) for a,z in todo if z-a>=9),None)
if not eevee and trial and (limit-len(ready)>=720 or clip):
    first,last=trial
    results=[]
    modes=['original','cache']
    if initial_bvh=='DYNAMIC_BVH':modes.append('static')
    for mode in modes:
        print('Max benchmark',mode,flush=True)
        with tempfile.TemporaryDirectory(dir=base) as tmp:
            dest=frames if mode=='original' else Path(tmp)
            rows=batch(dest,first,last,mode,'trial')
            same=all(image_bytes(dest/f'{i:04}.jpg')==image_bytes(frames/f'{i:04}.jpg')
                     for i in range(first,last+1))
            results.append(summary(mode,rows,same))
    selected=choose(results)
    ready.update(range(first,last+1))
    todo=list(gaps(ready,limit))
    report=dict(selected=selected,trials=results,first=first,last=last,
                samples=s.cycles.samples,persistent=s.render.use_persistent_data,
                gpuDenoiseRequested=getattr(s.cycles,'denoising_use_gpu',False))
    save(base/'max-benchmark.json',report)
    print('Max result',report,flush=True)
(base/'max-encode.ready').write_text(selected)
for first,last in todo:batch(frames,first,last,selected,'render')
