"""Send/receive synthetic 1/2/3 tones over the gateway's local RTP link; never dial."""
import argparse
import asyncio
import json
import math
from pathlib import Path
import socket
import struct
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


async def receive(port):
    from app.rtp_audio import InboundRtp
    digits = []
    receiver = InboundRtp(on_digit=digits.append)
    loop = asyncio.get_running_loop()
    transport, _ = await loop.create_datagram_endpoint(lambda: receiver, local_addr=('0.0.0.0', port))
    print('Ready for local synthetic RTP tones', flush=True)
    try:
        for _ in range(200):
            if digits == ['1', '2', '3']:
                break
            await asyncio.sleep(.1)
        result = {'packets': receiver.packets, 'digits': digits, 'passed': digits == ['1', '2', '3']}
        print(json.dumps(result), flush=True)
        return result['passed']
    finally:
        transport.close()


def send(host, port):
    # This side runs in the gateway's Python 3.12, where stdlib audioop is present.
    import audioop
    sequence, timestamp = 0, 0
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
        for frequencies in ((697,1209), None, (697,1336), None, (697,1477), None):
            for frame in range(12):
                samples = [int(7000 * sum(math.sin(2*math.pi*f*(frame*160+i)/8000) for f in frequencies))
                           if frequencies else 0 for i in range(160)]
                payload = audioop.lin2ulaw(struct.pack('<160h', *samples), 2)
                udp.sendto(struct.pack('!BBHII', 0x80, 0, sequence, timestamp, 12345678)+payload, (host,port))
                sequence += 1
                timestamp += 160
                time.sleep(.02)
    print('Synthetic tones sent locally. No phone call made.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('send','receive'))
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=20100)
    args = parser.parse_args()
    if args.mode == 'send':
        send(args.host, args.port)
    else:
        raise SystemExit(not asyncio.run(receive(args.port)))
