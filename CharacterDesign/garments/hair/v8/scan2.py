import re,struct
import sys; f=sys.argv[1]
b=open(f,'rb').read()
for m in re.finditer(b'\xb7\x75\x63\x62',b):
    p=m.start(); magic,crc,method,level,exp,n,raw,comp=struct.unpack('>IIBBBxIQQ'[:0]+'>II',b[p:p+8])+struct.unpack('>BBBB',b[p+8:p+12])[:3]+struct.unpack('>I',b[p+12:p+16])+struct.unpack('>QQ',b[p+16:p+32]); print(p,'method',method,'level',level,'blockexp',exp,'blocks',n,'raw',raw,'comp',comp)
