"""Count incoming Bluetooth keypad tones before Asterisk; never save audio."""
import argparse
from collections import Counter
import json
import math
import os
import selectors
import struct
import subprocess
import time


class ToneCounter:
    def __init__(self):
        self.cos = [[math.cos(2*math.pi*f*n/8000) for n in range(320)] for f in (697,770,852,941,1209,1336,1477,1633)]
        self.sin = [[math.sin(2*math.pi*f*n/8000) for n in range(320)] for f in (697,770,852,941,1209,1336,1477,1633)]
        self.pending = bytearray()
        self.windows, self.candidates, self.packet_count = 0, Counter(), 0

    def classify(self, pcm):
        samples = [n/32768 for n in struct.unpack('<320h',pcm)]
        mean = sum(samples)/320
        samples = [n-mean for n in samples]
        energy = sum(n*n for n in samples)
        if energy/320 < .000064:
            return None
        powers = [(sum(a*b for a,b in zip(c,samples))**2+sum(a*b for a,b in zip(s,samples))**2)/(320*energy)
                  for c,s in zip(self.cos,self.sin)]
        row=max(range(4),key=lambda n:powers[n])
        col=max(range(4),key=lambda n:powers[n+4])
        low,high=powers[row],powers[col+4]
        if (min(low,high)<.12 or low+high<.38 or not .25<=low/high<=4
                or sorted(powers[:4])[-2]>.25*low or sorted(powers[4:])[-2]>.25*high):
            return None
        return ('123A','456B','789C','*0#D')[row][col]

    def feed(self, pcm):
        self.packet_count += 1
        self.pending.extend(pcm)
        while len(self.pending)>=640:
            self.windows+=1
            key=self.classify(bytes(self.pending[:640]))
            if key:
                self.candidates[key]+=1
            del self.pending[:320]


def main(seconds):
    counter=ToneCounter()
    sample=struct.pack('<320h',*[int(7000*(math.sin(2*math.pi*697*n/8000)+math.sin(2*math.pi*1336*n/8000))) for n in range(320)])
    if counter.classify(sample)!='2':
        raise RuntimeError('Tone counter self-check failed')
    reader,writer=os.pipe()
    process=subprocess.Popen(['btmon','-i','0','-S','-w',f'/proc/self/fd/{writer}'],
        pass_fds=(writer,),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    os.close(writer)
    selector=selectors.DefaultSelector()
    selector.register(reader,selectors.EVENT_READ)
    pending=bytearray()
    header_read=False
    print('Bluetooth tone-only counters started; no recordings are written.',flush=True)
    try:
        deadline=time.monotonic()+seconds
        while time.monotonic()<deadline:
            if not selector.select(.5):
                continue
            block=os.read(reader,65536)
            if not block:
                break
            pending.extend(block)
            if not header_read:
                if len(pending)<16:
                    continue
                if struct.unpack('>8sII',pending[:16])!=(b'btsnoop\0',1,2001):
                    raise RuntimeError('Unexpected monitor format')
                del pending[:16]
                header_read=True
            while len(pending)>=24:
                _,length,flags,_,_=struct.unpack('>IIIIQ',pending[:24])
                if length>65535:
                    raise RuntimeError('Invalid monitor frame length')
                if len(pending)<24+length:
                    break
                packet=bytes(pending[24:24+length])
                del pending[:24+length]
                if flags>>16 or flags&65535!=7 or len(packet)<3:
                    continue
                handle,size=struct.unpack('<HB',packet[:3])
                if (handle>>12)&3 or len(packet)!=size+3 or size%2:
                    continue
                counter.feed(packet[3:])
    finally:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        os.close(reader)
        selector.close()
    print(json.dumps({'incoming_sco_packets':counter.packet_count,'tone_windows':counter.windows,
                      'candidate_windows':dict(counter.candidates),'audio_saved':False}),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds',type=int,default=50)
    args=parser.parse_args()
    if not 10<=args.seconds<=60:
        parser.error('Use a bounded 10 to 60 second counter window')
    main(args.seconds)
