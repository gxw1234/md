# uart.py
import time




def frame_construct(cmd, data, fid=0, reg=0):
    header = bytearray()
    header.append(0x58)
    header.append(0x46)
    size = 10 + len(data)
    header += size.to_bytes(2, byteorder='little')
    header.append(fid)
    lchk = 0
    for ele in header:
        lchk += ele
    header.append(256 - lchk % 256)
    frame = bytearray()
    frame.append(0xf0)
    frame.append(reg)
    frame.append(cmd)
    if data:
        for x in data:
            frame.append(x)
    rchk = 0
    for ele in frame:
        rchk += ele
    frame.append(256 - rchk % 256)
    return header + frame


AUTH_MSG = '18E58D1CCDEC8F0C44868F0DAEC28E0D'

frame = frame_construct(0x05, AUTH_MSG.encode('utf-8'))
print('Auth message:', frame.hex().upper())
