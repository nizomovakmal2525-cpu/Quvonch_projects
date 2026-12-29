"""Build an owner-only package from a private 300 second WAV and cue sheet."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,sys,wave

ROOT=Path(__file__).resolve().parent
LABELS=['LAST CAMERA','CAM 02    /    LIVE','80 MIN    /    ONE WAY','DIVE OR TURN?','RING STRUCTURE','WATER ICE',
        '280,000 KM ACROSS','EDGE ON','~10 METERS THICK','0.01 SEC','TARGET LOCK','A RING    /    17 KM/S',
        'MATCHED SPEED','OPPOSITE DIRECTIONS','34 KM/S    /    RELATIVE','MATCH THE ORBIT','CLOSE ENCOUNTER','ORBITAL DRIFT',
        'ENCKE GAP    /    325 KM','PAN','EQUATORIAL RIDGE','MOON WAKE','DEBRIS DETECTED','ECLIPSE',
        'RADAR MAP','GRAVITY','ORBITAL SHEAR','SELF-GRAVITY WAKES','LINE OF SIGHT','SAME PARTICLES',
        'BACKLIGHT','LIGHT SCATTERING','CASSINI    /    22 DIVES','ANTENNA SHIELD','EARTH','ONE LAST PHOTO']

def stamp(t):
    n=round(t*100)
    return f'0:{n//6000:02}:{n//100%60:02}.{n%100:02}'

def captions(cues,labels=LABELS):
    T,C=cues
    assert len(T)==len(labels)+1 and T[-1]==300
    ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Speech,Arial,62,&H00FFFFFF,&H00FFFFFF,&H300A0810,&H90000000,-1,0,0,0,100,100,0,0,1,3,2,2,80,80,80,1
Style: Lab,Arial,36,&H00DBFF77,&H00FFFFFF,&H460A0810,&H90000000,-1,0,0,0,100,100,2,0,1,2,1,7,70,70,58,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    for a,b,line in C:
        ass+=f'Dialogue: 0,{stamp(a)},{stamp(b)},Speech,,0,0,0,,{line}\n'
    for i,label in enumerate(labels):
        ass+=f'Dialogue: 1,{stamp(T[i])},{stamp(T[i+1])},Lab,,0,0,0,,{{\\fad(160,200)}}{i+1:02}     /     {label}\n'
    return ass

def package(src,out):
    cues=json.loads((src/'times').read_text())
    with wave.open(str(src/'voice.wav')) as f:
        assert f.getnframes()==300*f.getframerate()
    cmd=(ROOT/'Start.cmd').read_text().replace('agent.py pro.py','saturn.py resources.py saturn_scene.py words.ass times voice.wav agent.py pro.py')
    cmd=cmd.replace('Agent ishga tushmoqda. Ulangach bu oynani ochiq qoldiring.','Saturn 3D - 7200 kadr. Oynani ochiq qoldiring.')
    cmd=cmd.replace('4.9.9.5 Ultra RTX','Balanced + Ultra RTX').replace('-u agent.py','-u saturn.py').replace('exit /b 0','pause\nexit /b 0')
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        z.writestr('Start.cmd',cmd.replace('\n','\r\n'))
        z.writestr('D-drive.txt','D:/QuvonchRender/Saturn')
        z.writestr('words.ass',captions(cues))
        z.writestr('README.txt','D diskka chiqaring. Blender 4.3+ va RTX 3050 talab qilinadi. Start.cmd ni oching. Toxtasa yana oching. D:/QuvonchRender/Renders/Saturn-RTX-v1 katalogiga saqlaydi. Shifrlangan nusxa Long bolimiga yuboriladi. YouTube ga yuborilmaydi.')
        for file in ['resources.py','render.py','pro.py','media.pem','agent.py','gravity.py','shots.json','saturn.py','saturn_scene.py']:
            z.write(ROOT/file,file)
        for file in ['times','voice.wav']:z.write(src/file,file)

if __name__=='__main__':package(Path(sys.argv[1]),sys.argv[2])
