"""Local eSpeak NG narration, word timing and a synthesized score."""
import ctypes as c
from pathlib import Path
import re
import subprocess

import numpy as np
import espeakng_loader as loader


class Event(c.Structure):
    _fields_ = [(k, c.c_int) for k in ('kind','uid','pos','length','ms','sample')] + [
        ('data', c.c_void_p), ('id', c.c_uint64)]


class Narrator:
    def __init__(self, voice, rate):
        self.english = voice.startswith("en")
        self.lib = lib = loader.load_library()
        self.hz = lib.espeak_Initialize(2, 0, str(Path(loader.get_data_path()).parent).encode(), 0)
        if self.hz <= 0 or lib.espeak_SetVoiceByName(voice.encode()):
            raise ValueError('Voice unavailable: ' + voice)
        lib.espeak_SetParameter(1, rate, 0)
        callback = c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.POINTER(Event))
        self.callback = callback(self.collect)
        lib.espeak_SetSynthCallback(self.callback)

    def collect(self, ptr, count, events):
        if ptr and count:
            self.parts.append(c.string_at(ptr, count*2))
        i = 0
        while events[i].kind:
            e = events[i]
            if e.kind == 1:
                self.times.append((e.pos-1, e.ms/1000))
            i += 1
        return 0

    def speak(self, text, audio=None):
        words = list(re.finditer(r'\S+', text))
        if not words:
            raise ValueError('Empty narration')
        if audio:
            raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(audio),'-ac','1',
                                           '-ar',str(self.hz),'-f','s16le','-'])
            starts = [w.start()/len(text)*len(raw)/(2*self.hz) for w in words]
            if self.english:
                # Use the local synthesizer only as a duration guide. Keep the recorded voice.
                guide, offsets = self.speak(text)
                wave = np.abs(np.frombuffer(raw, dtype='<i2').astype(float))
                active = np.flatnonzero(wave > wave.max()*.035)
                if len(active):
                    left, right = active[0], active[-1]
                    starts = (left + offsets*self.hz/len(guide)*(right-left))/self.hz
                    # Move approximate word changes toward nearby pauses.
                    hop = self.hz//100
                    levels = wave[:len(wave)//hop*hop].reshape(-1,hop).mean(axis=1)
                    for i in range(1,len(starts)):
                        center = starts[i]*self.hz/hop
                        candidates = np.arange(max(0,int(center)-13),min(len(levels),int(center)+14))
                        if len(candidates):
                            cost = levels[candidates]/max(1,levels.mean()) + ((candidates-center)/13)**2
                            starts[i] = max(starts[i-1]+.04,candidates[cost.argmin()]*hop/self.hz)
        else:
            self.parts, self.times = [], []
            data = text.replace('‘',"'").encode()
            if self.lib.espeak_Synth(data, c.c_size_t(len(data)+1), 0, 1, 0, 1, None, None):
                raise RuntimeError('Speech synthesis failed')
            raw = b''.join(self.parts)
            starts = [next((t for pos,t in self.times if w.start()<=pos<w.end()),
                           w.start()/len(text)*len(raw)/(2*self.hz)) for w in words]
        track = np.frombuffer(raw, dtype='<i2').astype(float)
        track *= .81/max(1, abs(track).max())
        return track, np.maximum.accumulate(starts)


def mix(parts, hz, frames, fps):
    audio = np.zeros(round(frames*hz/fps))
    rng = np.random.default_rng(14)

    def tone(at, seconds, freq, vol, sweep=0, noise=False):
        start = round(at*hz)
        dst = audio[start:start+round(seconds*hz)]
        t = np.arange(len(dst))/hz
        wave = (rng.normal(0,.4,len(t)) if noise else
                np.sin(2*np.pi*(freq*t+sweep*t*t/2)))
        dst += vol*wave*np.exp(-4*t/seconds)*np.minimum(t*140,1)

    for i, at in enumerate(np.arange(0,frames/fps,.36)):
        tone(at,1.35,[196,293.66,392,440,174.61,261.63,349.23,392][i%8],.035)
        if i%4==0:
            tone(at,1.4,[98,87.3,65.4,73.4][i//4%4],.07)
    for at, kind, track in parts:
        start = round(at*hz)
        audio[start:start+len(track)] += track
        tone(at,.45,150,.11,-220)
        if kind == 'how_siren_0':
            # A quiet passing tone follows the ambulance as it crosses the listener.
            phase_time = np.arange(len(track))/hz
            crossing = len(track)/hz * .79
            elapsed = phase_time - crossing
            pitch = 520 - 55*np.tanh(elapsed/.1)
            envelope = .062*np.exp(-3*elapsed**2)
            audio[start:start+len(track)] += envelope*np.sin(2*np.pi*np.cumsum(pitch)/hz)
        if kind in ('tick_rain','tick_slip','tick_restart'):
            rain = rng.normal(0,.015,len(track))
            audio[start:start+len(track)] += rain
        if kind in ('tick_watch','tick_final','tick_help'):
            for sec in range(int(len(track)/hz)):
                tone(at+sec,.092,1200+200*(sec%2),.075,-3000)
        if kind in ('tick_pause','tick_restart','tick_party'):
            for i,note in enumerate((523,659,784,1046)):
                tone(at+i*.16,.83,note,.08)
        if kind in ('run','race','brake'):
            tone(at,.95,0,.09,noise=True)
        if kind in ('ball','freeze','stop'):
            tone(at+.25,.6,784,.075)
            tone(at+.4,.6,988,.06)
    audio[-hz//3:] *= np.linspace(1,0,hz//3)
    return (np.clip(audio,-1,1)*32767).astype('<i2').tobytes()
