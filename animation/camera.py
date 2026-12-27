"""Plan one continuous camera path per shot on the final narration clock."""
from bisect import bisect_right

MODES=('auto','gentle','cinema','native')
LAYERS=('op10','op11','op12')
ALIASES={'follow':'track','crane':'tilt','drift':'pan','zoom':'push'}
MOVING={'boat','tram','car','bus','walker','bird','cyclist','courier','crossing'}


class Camera:
    def __init__(self, clock, settings, rows, styles):
        self.cuts=clock.boundaries
        self.mode=settings.get('cameraMode','auto')
        self.shots=[]
        if self.mode=='native':
            return
        for i,(a,b) in enumerate(zip(self.cuts,self.cuts[1:])):
            row=rows[i]
            subject=row.get('subject','')
            style=styles[i]
            layered=style in LAYERS
            # Preserve native layouts with dense text or a fixed grid.
            locked=style in ('op08','op09') or bool(row.get('gridSide'))
            hint=row.get('camera')
            move=ALIASES.get(hint,hint)
            if locked or b-a<clock.fps*.6:
                move='steady'
            elif subject in MOVING and layered:
                move='track'
            elif move not in ('push','pull','pan','tilt','track'):
                move='pull' if i==len(styles)-1 else ('push','pan','tilt','pull')[i%4]
            if self.shots and move==self.shots[-1]['move'] and move in ('push','pull','pan','tilt'):
                move={'push':'pull','pull':'push','pan':'tilt','tilt':'pan'}[move]
            cue=clock.frames[clock.focus[i]]
            power={'gentle':.4,'cinema':1.,'auto':.9 if i in (0,len(styles)-1) else .72}[self.mode]
            power*=min(1,(b-a)/(2.4*clock.fps))
            self.shots.append(dict(start=a,end=b,cue=cue,move=move,depth=layered,
                                   power=round(power,4),direction=1 if i%2==0 else -1))
        clock.report.update(camera=self.shots,cameraMode=self.mode)

    def at(self, frame):
        if not self.shots:
            return None
        i=bisect_right(self.cuts,frame)-1
        shot=self.shots[i]
        move=shot['move']
        if move=='steady':
            return None
        a=shot['start']
        length=max(1,shot['end']-1-a)
        t=(frame-a)/length
        # Shift peak velocity toward the cue without ever reversing or snapping.
        pivot=max(.28,min(.72,(shot['cue']-a)/length))
        u=t*(1-pivot)/(pivot+t*(1-2*pivot))
        p=u*u*(3-2*u)
        power=shot['power']
        amt=power*(.16 if shot['depth'] else .036)
        sweep=amt*(p-.5)*shot['direction']
        x=-amt*(p-.5) if move=='track' else sweep if move=='pan' else 0
        y=sweep if move=='tilt' else 0
        z=1+amt*({'push':p,'pull':1-p}.get(move,1+.12*p))
        return dict(z=z,x=x,y=y,depth=shot['depth'])
