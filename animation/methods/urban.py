"""Pen and wash city journal. Subjects are composed from local geometry."""
from pathlib import Path
from . import impasto

ENGINE=Path(__file__).with_suffix('.js').read_text()
RULE="""An original urban sketch journal. Thin broken sepia ink followed by transparent offset wash,
loose tree canopies, frayed cream paper margins and handwritten scene notes. Figures have blank faces.
Adapt the setting, action, format and language to the current narrative. The example plot is optional."""
fields=dict(impasto.fields,
    subject=impasto.choice(('car crossing cyclist tram walker crowd bench cafe market tree bird flower bus clock '
                            'letter postbox courier window violin bakery couple bridge river map grate rain '
                            'tunnel fountain boat station gate lamp skyline bicycle custom').split()),
    habitat=impasto.choice('park canal avenue square oldtown depot'.split()),
    tone=impasto.choice('morning noon rain sunset evening'.split()),
    camera=impasto.choice('pan follow crane push pull'.split()))
SCHEMA=dict(type='OBJECT',properties=dict(scenes=dict(type='ARRAY',items=dict(type='OBJECT',
            properties=fields,required=list(fields)))),required=['scenes'])

def plate(r,shot,subtitles):
    for k in ('subject','habitat','tone','camera'):
        if r[k] not in fields[k]['enum']:
            raise ValueError(k)
    return impasto.validated_plate(r,shot,subtitles)

def program(shots,s,feedback,ask):
    return impasto.plan(shots,s,feedback,ask,'op12',ENGINE,RULE,SCHEMA,plate)
