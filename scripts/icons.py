from pathlib import Path
import struct,zlib
def chunk(t,d):
 return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def icon(n):
 rows=[]
 for y in range(n):
  row=bytearray([0])
  for x in range(n):
   X,Y=x*512/n,y*512/n
   color=(16,26,32)
   if 90<=X<=422 and 90<=Y<=422: color=(214,249,140)
   for a,h in [(140,64),(191,128),(242,204),(293,128),(344,64)]:
    if a<=X<=a+28 and abs(Y-256)<=h/2: color=(24,34,25)
   row.extend(color)
  rows.append(row)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')
for n in (192,512): Path(f'icons/icon-{n}.png').write_bytes(icon(n))
