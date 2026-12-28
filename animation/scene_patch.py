"""Single-shot render on the original media clock, with packet-copied audio."""
from dataclasses import dataclass

@dataclass
class Patch:
    sync: dict
    index: int
    move: str
    power: float

    def timing(self, fps):
        if fps != self.sync['fps']:
            raise ValueError('frame rate')
        return ([f/fps for f in self.sync['frames']], [f/fps for f in self.sync['boundaries']])

    def frames(self, clock, camera):
        if clock.frames != self.sync['frames'] or clock.boundaries != self.sync['boundaries']:
            raise ValueError('changed speech clock')
        i = self.index
        self.a,self.b = clock.boundaries[i:i+2]
        if camera.shots:
            camera.shots[i].update(move=self.move,power=self.power)
        return range(self.a,self.b)

    def compose(self, cmd, folder, settings, clock):
        if clock.report.get('groups') != self.sync.get('groups'):
            raise ValueError('changed caption groups')
        # Both streams start at frame zero. Restore global PTS before ASS and
        # disable overlay repetition at EOF (including the final shot).
        start = cmd.index('-i')+2
        suffix = cmd[cmd.index('-c:v'):cmd.index('-c:a')]
        filters = [f'setpts=PTS+{self.a}']
        if '-vf' in cmd:
            filters.append(cmd[cmd.index('-vf')+1])
        graph = ('[0:v]'+','.join(filters)+'[insert];'
                 f"[1:v][insert]overlay=eof_action=pass:repeatlast=0:enable='between(n,{self.a},{self.b-1})'[v]")
        return cmd[:start]+['-i',str(folder/'source.mp4'),'-filter_complex_threads','2',
            '-filter_complex',graph,'-map','[v]','-map','1:a:0',*suffix,
            '-c:a','copy','-movflags','+faststart',cmd[-1]]
