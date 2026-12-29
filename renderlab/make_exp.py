"""Build with private numbered .cue and .wav pairs. Python make_exp.py SOURCE OUTPUT"""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,sys,wave
import package_saturn
def scene():
    prefix,rest=Path('saturn_scene.py').read_text().split('def group(')
    suffix='\nif proof:\n'+rest.split('\nif proof:\n')[-1]
    suffix=suffix.replace('range(36)','range(len(order))').replace('pose(scene.frame_current+1)','pose(scene.frame_current)')
    suffix=suffix.replace('    b.app.handlers.frame_change_pre.append(update)','    for k in range(len(order)):pose(int((T[k]+T[k+1])*12))\n    b.app.handlers.frame_change_pre.append(update)')
    return prefix+Path('expedition_scene.py').read_text()+suffix
labels=[
'FLOATING CITY|ONE HOUR|ARRIVAL|SURFACE|CLOUD DECK|PRESSURE|50 KM|DOCKING|LIFT|CARBON DIOXIDE|DENSITY|BREATHABLE AIR|PAYLOAD|WINDOWS|ACID CLOUDS|THE TILT|LEAK DETECTED|OUTSIDE AIR|ISOLATION|BALLAST|REPAIR DRONE|LIFT RESTORED|WINDS|NEW ADDRESS|DROP TEST|GRAVITY|PENDULUM|OFF CENTER',
'IN PURSUIT|SHADOW|GROUND TRACK|APPARENT SIZE|PERSPECTIVE|DISTANCE|ANNULAR|FLIGHT PATH|UMBRA|PENUMBRA|EARTH ROTATION|PROJECTION|SUNRISE|2,000 KM/H|1,800 KM/H|RELATIVE SPEED|PINHOLES|BAILY S BEADS|TOTALITY|CONCORDE   1973|74 MIN|CORONA|FIRST LIGHT|DAYLIGHT|OFFSET|CHORD LENGTH|ON COURSE',
'THE TWINS|0.99 c|PROXIMA CENTAURI|IDEAL SHIP|8.56 YEARS|1.21 YEARS|THE BET|TRANSMISSION|LIGHT CLOCK|CABIN FRAME|EARTH FRAME|LIGHT SPEED|7.09 x|LOCAL TIME|0.60 LY|NO SIGNAL|FIRST PICTURE|THE CHASE|RETURN FLIGHT|ONE CANDLE|SYMMETRY|TURNAROUND|DOCKING|28 AND 21|WORLD LINES|REUNION',
'02:17|POWER LOSS|BEACON|HYDROPHONE|LISTEN|DIRECTION|INTENSITY|SYNC|STOPWATCH|1,500 M/S|3,000 M|RANGE|SPHERE|1,800 M|2,400 M|SECOND BOAT|TWO POSITIONS|NORTH|EMPTY SEABED|TWO PEAKS|ECHO|150 M|TARGET|REPLY|CLOCK ERROR|TEST PULSE',
'THE DROP|INVERTED|SPIN CITY|THE LIFT|1 KM|0.95 RPM|INERTIA|INWARD FORCE|EXPERIMENT|RIM|TANGENT|ASCENT|0.50 g|JUMP|DRIFT|CORIOLIS|NEAR ZERO|AXIS|DOCKING|CARGO|EMERGENCY STOP|99 M/S|HOME|PERSPECTIVE|SIDE FORCE|RELEASE']
def build(src,out):
    cmd=Path('Start.cmd').read_text().replace('agent.py pro.py','agent.py saturn.py saturn_scene.py resources.py expeditions.py pro.py')
    cmd=cmd.replace('-u agent.py','-u expeditions.py').replace('exit /b 0','pause\nexit /b 0').replace('Agent ishga tushmoqda. Ulangach bu oynani ochiq qoldiring.','5 x 7200 kadr. Ultra RTX. Oynani ochiq qoldiring.')
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        z.writestr('Start.cmd',cmd.replace('\n','\r\n'))
        z.writestr('D-drive.txt','D:/QuvonchRender/Renders')
        z.writestr('saturn_scene.py',scene())
        for file in ['resources.py','render.py','pro.py','media.pem','agent.py','gravity.py','shots.json','saturn.py','expeditions.py']:
            z.write(file)
        for j in range(1,6):
            T,C,order=json.loads((src/f'{j}.cue').read_text())
            names=labels[j-1].split('|')
            assert len(T)==len(names)+1 and sorted(order)==list(range(len(names)))
            with wave.open(str(src/f'{j}.wav')) as f:assert f.getnframes()==300*f.getframerate()
            z.write(src/f'{j}.wav',f'{j}-voice.wav')
            z.write(src/f'{j}.cue',f'{j}-times')
            z.writestr(f'{j}-words.ass',package_saturn.captions((T,C),[names[k] for k in order]))
if __name__=='__main__':build(Path(sys.argv[1]),sys.argv[2])

def windows_launcher(package,exe):
    """Reuse Saturn's hash-checked single-instance Windows launcher for five WAVs."""
    import hashlib,os,subprocess,tempfile
    from shutil import copyfile
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        copyfile(package,d/'saturn.zip')
        for f in Path('launcher').glob('*.go'):
            code=f.read_text().replace('32 << 20','96 << 20').replace('Studio / Saturn','Studio / Five Expeditions').replace('Saturn oynasi','Render oynasi')
            if f.name=='main_test.go':
                code=code.replace('"voice.wav"','"1-voice.wav"').replace('"times"','"5-times"').replace('"words.ass"','"4-words.ass"')
            (d/f.name).write_text(code)
        digest=hashlib.sha256(package.read_bytes()).hexdigest()
        env=dict(os.environ,GO111MODULE='off')
        subprocess.run(['go','test'],cwd=d,env=env,check=True)
        subprocess.run(['go','build','-trimpath','-ldflags=-s -w -X main.digest='+digest,'-o',str(exe.resolve()),'.'],cwd=d,env=dict(env,GOOS='windows',GOARCH='amd64'),check=True)

if __name__=='__main__' and len(sys.argv)>3:windows_launcher(Path(sys.argv[2]),Path(sys.argv[3]))
