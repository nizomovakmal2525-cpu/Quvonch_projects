"""Matched, isolated Blender trials. No uploads of preview frames."""
import json,re,shutil,subprocess,time,uuid
from xml.etree import ElementTree
from render import BASE,blender,blender_env,ffmpeg
from resources import Monitor
from max_frames import save

def device(pid):
    try:
        xml=subprocess.check_output(['nvidia-smi','-q','-x'],timeout=3,stderr=subprocess.DEVNULL)
        for gpu in ElementTree.fromstring(xml).findall('gpu'):
            name=gpu.findtext('product_name','')
            if 'RTX 3050' in name and any(p.text==str(pid) for p in gpu.findall('.//process_info/pid')):
                return name
    except (OSError,subprocess.SubprocessError,ElementTree.ParseError):
        pass
    return None

def compare(root):
    args=[ffmpeg(),'-nostdin','-v','error']
    for engine in ('cycles','eevee'):
        args+=['-start_number','361','-i',str(root/engine/'frames'/'%04d.jpg')]
    stats=subprocess.check_output(args+['-lavfi','ssim=stats_file=-','-f','null','-'])
    scores=[float(x) for x in re.findall(rb'All:([0-9.]+)',stats)]
    if len(scores)!=30:raise RuntimeError('SSIM incomplete')
    worst=361+scores.index(min(scores))
    subprocess.run(args+['-filter_complex','hstack,scale=1920:-2','-c:v','libx264','-threads','3','-crf','15',
                         '-pix_fmt','yuv420p',str(root/'Cycles-EEVEE.mp4')],check=True)
    return dict(mean=round(sum(scores)/30,6),minimum=min(scores),worst=worst)

def run(d,mode):
    # Each retry gets fresh frame paths. Control files remain at job level.
    trial=uuid.uuid4().hex
    root=d/trial
    root.mkdir()
    result=dict(trial=trial,first=361,last=390)
    print('Sinov papkasi',root,flush=True)
    for engine in ('cycles','eevee'):
        folder=root/engine
        (folder/'frames').mkdir(parents=True)
        shutil.copyfile(BASE/'1-times',folder/'times')
        (folder/'episode').write_text('1')
        cmd=[blender(),'-b','-t',str(mode.threads()),'--factory-startup','--python-exit-code','1','-P',
             str(BASE/'saturn_scene.py'),'--',str(folder),'0','--engine-test']
        if engine=='eevee':cmd.append('--eevee')
        gpu=None
        normal=True
        with Monitor(folder,mode) as monitor,(folder/'render.log').open('wb') as log:
            with subprocess.Popen(cmd,env=blender_env(),stdout=log,stderr=log) as proc:
                try:
                    while proc.poll() is None:
                        if monitor.error:raise monitor.error
                        if monitor.state!='normal' or (d/'web.pause').exists():normal=False
                        if not gpu:gpu=device(proc.pid)
                        time.sleep(.6)
                finally:
                    if proc.poll() is None:proc.terminate()
                if proc.returncode:raise RuntimeError(str(folder/'render.log'))
        data=json.loads((folder/'timing.json').read_text())
        if not data['engine'].startswith('BLENDER_EEVEE' if engine=='eevee' else 'CYCLES'):
            raise RuntimeError('Unexpected engine')
        data.update(gpu=gpu,peak=monitor.peak,normal=normal and data['normal'] and not monitor.pauses)
        result[engine]=data
        print(engine,data,flush=True)
    result.update(compare(root))
    save(root/'comparison.json',result)
    save(d/'comparison.json',result)
