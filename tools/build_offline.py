"""Build the small offline APK without an SDK. Standard source/Gradle build is preferred for release.
Requires Python 3 and cryptography. This uses a narrowly scoped DEX/AXML writer, not a general compiler.
"""
import struct as S, hashlib, zlib, zipfile, io, re, datetime, pathlib, sys
from collections import defaultdict
P=pathlib.Path(__file__).resolve().parents[1]
p16=lambda x:S.pack('<H',x&65535)
p32=lambda x:S.pack('<I',x&0xffffffff)
p64=lambda x:S.pack('<Q',x)
def ul(n):
 o=bytearray()
 while n>=128:o.append((n&127)|128);n>>=7
 o.append(n);return bytes(o)
A='Lcom/fastrac/mousepro/MainActivity;'; ACT='Landroid/app/Activity;'; CTX='Landroid/content/Context;'; STR='Ljava/lang/String;'; INT='Landroid/content/Intent;'; WEB='Landroid/webkit/WebView;'; WS='Landroid/webkit/WebSettings;'; WIN='Landroid/view/Window;'; MI='Landroid/app/ActivityManager$MemoryInfo;'; AM='Landroid/app/ActivityManager;'; ANN='Landroid/webkit/JavascriptInterface;'; WC='Landroid/webkit/WebChromeClient;'; FIL='Landroid/content/IntentFilter;'; PM='Landroid/content/pm/PackageManager;'; WM='Landroid/view/WindowManager;'; DISP='Landroid/view/Display;'; BUN='Landroid/os/Bundle;'; EX='Ljava/lang/RuntimeException;'; OBJ='Ljava/lang/Object;'; CHAR='Ljava/lang/CharSequence;'
strings=set();types=set();methods=set();fields=set();protos=set();defs=[]
def typ(t):types.add(t);strings.add(t);return t
def st(s):strings.add(s);return s
def proto(r,args):
 args=tuple(args);typ(r);[typ(a) for a in args];short=lambda t:'L' if t[0] in 'L[' else t;st(short(r)+''.join(map(short,args)));protos.add((r,args));return r,args
def meth(c,n,r='V',args=()):
 typ(c);st(n);r,args=proto(r,args);m=(c,n,r,args);methods.add(m);return m
def fld(c,n,t):typ(c);typ(t);st(n);f=(c,n,t);fields.add(f);return f
class Code:
 def __init__(self,name,r='V',args=(),regs=4,access=1,ann=False):
  self.m=meth(A,name,r,args);self.regs=regs;self.ins=1+sum(2 if x in ('J','D') else 1 for x in args);self.out=0;self.ops=[];self.access=access;self.ann=ann;self.catch=None;defs.append(self)
 def add(self,*o):self.ops.append(o);return self
 def inv(self,kind,c,n,r,args,regs):self.out=max(self.out,len(regs));return self.add('inv',kind,meth(c,n,r,args),tuple(regs))
 def v(self,c,n,r,args,regs):return self.inv(0x6e,c,n,r,args,regs)
 def d(self,c,n,r,args,regs):return self.inv(0x70,c,n,r,args,regs)
 def s(self,c,n,r,args,regs):return self.inv(0x71,c,n,r,args,regs)
 def sup(self,c,n,r,args,regs):return self.inv(0x6f,c,n,r,args,regs)
 def iface(self,c,n,r,args,regs):return self.inv(0x72,c,n,r,args,regs)
 def const(self,r,v):return self.add('const',r,v)
 def text(self,r,v):return self.add('str',r,st(v))
 def new(self,r,t):return self.add('type',0x22,r,typ(t))
 def cast(self,r,t):return self.add('type',0x1f,r,typ(t))
 def mr(self,r,kind=0x0a):return self.add('one',kind,r)
 def ret(self,r=None,kind=0x0f):return self.add('one',0x0e if r is None else kind,0 if r is None else r)
 def label(self,n):return self.add('label',n)
 def ifz(self,r,n,opcode=0x38):return self.add('if',opcode,r,n)
 def catch_runtime(self,start,end,handler):self.catch=(start,end,handler);typ(EX);return self
c=Code('<init>',regs=1,access=0x10001);c.d(ACT,'<init>','V',(),[0]).ret()
c=Code('onCreate',args=[BUN],regs=6,access=1);p0=4;p1=5;c.sup(ACT,'onCreate','V',[BUN],[p0,p1]).const(0,1).v(ACT,'requestWindowFeature','Z',['I'],[p0,0]).v(ACT,'getWindow',WIN,[],[p0]).mr(0,0x0c).const(1,0xff10141d).v(WIN,'setStatusBarColor','V',['I'],[0,1]).v(WIN,'setNavigationBarColor','V',['I'],[0,1]).new(0,WEB).d(WEB,'<init>','V',[CTX],[0,p0]).v(WEB,'setBackgroundColor','V',['I'],[0,1]).v(WEB,'getSettings',WS,[],[0]).mr(2,0x0c).const(1,1).v(WS,'setJavaScriptEnabled','V',['Z'],[2,1]).v(WS,'setDomStorageEnabled','V',['Z'],[2,1]).const(1,0).v(WS,'setAllowFileAccess','V',['Z'],[2,1]).v(WS,'setAllowContentAccess','V',['Z'],[2,1]).new(2,WC).d(WC,'<init>','V',[],[2]).v(WEB,'setWebChromeClient','V',[WC],[0,2]).text(1,'FastracAndroid').v(WEB,'addJavascriptInterface','V',[OBJ,STR],[0,p0,1]).v(ACT,'setContentView','V',['Landroid/view/View;'],[p0,0]).text(1,'file:///android_asset/index.html').v(WEB,'loadUrl','V',[STR],[0,1]).ret()
for name,cl,field in [('deviceModel','Landroid/os/Build;','MODEL'),('androidVersion','Landroid/os/Build$VERSION;','RELEASE')]:
 c=Code(name,STR,regs=2,ann=True);c.add('sf',0x62,0,fld(cl,field,STR)).ret(0,0x11)
c=Code('batteryPercent','I',regs=5,ann=True);c.new(0,FIL).text(1,'android.intent.action.BATTERY_CHANGED').d(FIL,'<init>','V',[STR],[0,1]).const(1,0).v(CTX,'registerReceiver',INT,['Landroid/content/BroadcastReceiver;',FIL],[4,1,0]).mr(0,0x0c).ifz(0,'bad').text(1,'level').const(2,-1).v(INT,'getIntExtra','I',[STR,'I'],[0,1,2]).mr(2).text(1,'scale').const(3,100).v(INT,'getIntExtra','I',[STR,'I'],[0,1,3]).mr(1).ifz(1,'bad',0x3d).add('bin',0x92,2,2,3).add('bin',0x93,2,2,1).ret(2).label('bad').const(0,-1).ret(0)
c=Code('refreshRate','F',regs=2,ann=True);c.v(ACT,'getWindowManager',WM,[],[1]).mr(0,0x0c).iface(WM,'getDefaultDisplay',DISP,[],[0]).mr(0,0x0c).v(DISP,'getRefreshRate','F',[],[0]).mr(0).ret(0)
c=Code('memory',MI,regs=4,access=2);c.text(0,'activity').v(CTX,'getSystemService',OBJ,[STR],[3,0]).mr(0,0x0c).cast(0,AM).new(1,MI).d(MI,'<init>','V',[],[1]).v(AM,'getMemoryInfo','V',[MI],[0,1]).ret(1,0x11)
for n,f in [('availableMemoryMb','availMem'),('totalMemoryMb','totalMem')]:
 c=Code(n,'I',regs=6,ann=True);c.d(A,'memory',MI,[],[5]).mr(4,0x0c).add('ifield',0x53,0,4,fld(MI,f,'J')).add('wide',2,1048576).add('bin',0x9e,0,0,2).add('two',0x84,0,0).ret(0)
c=Code('launch','Z',[STR],regs=4,ann=True);c.label('try').v(CTX,'getPackageManager',PM,[],[2]).mr(0,0x0c).v(PM,'getLaunchIntentForPackage',INT,[STR],[0,3]).mr(0,0x0c).ifz(0,'no').v(ACT,'startActivity','V',[INT],[2,0]).label('end').const(0,1).ret(0).label('handler').mr(1,0x0d).label('no').const(0,0).ret(0).catch_runtime('try','end','handler')
c=Code('openSettings','Z',[STR],regs=4,ann=True)
for action in ['android.settings.SETTINGS','android.settings.BLUETOOTH_SETTINGS','android.settings.DISPLAY_SETTINGS']:
 c.text(0,action).v(STR,'equals','Z',[OBJ],[0,3]).mr(0).ifz(0,'yes',0x39)
c.const(0,0).ret(0).label('yes').label('try').new(0,INT).d(INT,'<init>','V',[STR],[0,3]).v(ACT,'startActivity','V',[INT],[2,0]).label('end').const(0,1).ret(0).label('handler').mr(1,0x0d).const(0,0).ret(0).catch_runtime('try','end','handler')
c=Code('shareProfile','Z',[STR],regs=5,ann=True);c.label('try').new(0,INT).text(1,'android.intent.action.SEND').d(INT,'<init>','V',[STR],[0,1]).text(1,'text/plain').v(INT,'setType',INT,[STR],[0,1]).text(1,'android.intent.extra.TEXT').v(INT,'putExtra',INT,[STR,STR],[0,1,4]).text(1,'Ekspor profil Fastrac').s(INT,'createChooser',INT,[INT,CHAR],[0,1]).mr(0,0x0c).v(ACT,'startActivity','V',[INT],[3,0]).label('end').const(0,1).ret(0).label('handler').mr(1,0x0d).const(0,0).ret(0).catch_runtime('try','end','handler')
typ(ANN)
# DEX ID arrays and data section
ss=sorted(strings);si={s:i for i,s in enumerate(ss)};tt=sorted(types,key=si.get);ti={s:i for i,s in enumerate(tt)};pp=sorted(protos,key=lambda q:(ti[q[0]],tuple(ti[x] for x in q[1])));pi={q:i for i,q in enumerate(pp)};mm=sorted(methods,key=lambda m:(ti[m[0]],si[m[1]],pi[m[2:]]));mi={m:i for i,m in enumerate(mm)};ff=sorted(fields,key=lambda f:(ti[f[0]],si[f[1]],ti[f[2]]));fi={f:i for i,f in enumerate(ff)}
base=112;so=base;to=so+4*len(ss);po=to+4*len(tt);fo=po+12*len(pp);mo=fo+8*len(ff);co=mo+8*len(mm);dataoff=co+32;buf=bytearray(dataoff);maps=[]
def group(kind,count,off):
 if count:maps.append((off,kind,count))
def align(n=4):
 while len(buf)%n:buf.append(0)
def put(b):o=len(buf);buf.extend(b);return o
for k,n,o in [(0,1,0),(1,len(ss),so),(2,len(tt),to),(3,len(pp),po),(4,len(ff),fo),(5,len(mm),mo),(6,1,co)]:group(k,n,o)
stringoff=[]
for s in ss:stringoff.append(put(ul(len(s.encode('utf-16le'))//2)+s.encode('utf8')+b'\0'))
group(0x2002,len(ss),stringoff[0]);tl={};start=0
for r,args in pp:
 if args and args not in tl:
  align();tl[args]=put(p32(len(args))+b''.join(p16(ti[a]) for a in args));start=start or tl[args]
group(0x1001,len(tl),start)
# Encoded annotation + one shared annotation set
annoff=put(bytes([1])+ul(ti[ANN])+ul(0));group(0x2004,1,annoff);align();aset=put(p32(1)+p32(annoff));group(0x1003,1,aset)
def insns(c):
 words=[];labels={};patch=[]
 for o in c.ops:
  k,*a=o
  if k=='label':labels[a[0]]=len(words);continue
  if k=='inv':
   op,m,regs=a; rr=list(regs)+[0]*5;words.extend([op|(len(regs)<<12)|(rr[4]<<8),mi[m],rr[0]|rr[1]<<4|rr[2]<<8|rr[3]<<12])
  elif k=='const':
   r,v=a;words.extend([0x14|r<<8,v&65535,(v>>16)&65535])
  elif k=='wide':
   r,v=a;words.extend([0x17|r<<8,v&65535,(v>>16)&65535])
  elif k=='str':r,v=a;words.extend([0x1a|r<<8,si[v]])
  elif k=='type':op,r,t=a;words.extend([op|r<<8,ti[t]])
  elif k=='one':op,r=a;words.append(op|r<<8)
  elif k=='two':op,r,t=a;words.append(op|r<<8|t<<12)
  elif k=='if':op,r,n=a;patch.append((len(words),n));words.extend([op|r<<8,0])
  elif k=='sf':op,r,f=a;words.extend([op|r<<8,fi[f]])
  elif k=='ifield':op,r,t,f=a;words.extend([op|r<<8|t<<12,fi[f]])
  elif k=='bin':op,r,b,d=a;words.extend([op|r<<8,b|d<<8])
  else:raise ValueError(o)
 for pos,n in patch:words[pos+1]=(labels[n]-pos)&65535
 out=S.pack('<4H2I',c.regs,c.ins,c.out,int(bool(c.catch)),0,len(words))+b''.join(p16(w) for w in words)
 if c.catch:
  x,y,h=map(labels.get,c.catch)
  if len(words)%2:out+=b'\0\0'
  out+=S.pack('<IHH',x,y-x,1)+ul(1)+b'\x01'+ul(ti[EX])+ul(h)
 return out
codeoffs={};first=0
for c in sorted(defs,key=lambda c:mi[c.m]):
 align();codeoffs[c.m]=put(insns(c));first=first or codeoffs[c.m]
group(0x2001,len(defs),first)
# class data
D=sorted([c for c in defs if c.access&0x10000 or c.access&2],key=lambda c:mi[c.m]);V=sorted([c for c in defs if c not in D],key=lambda c:mi[c.m]);cd=ul(0)+ul(0)+ul(len(D))+ul(len(V))
for group_defs in [D,V]:
 prev=0
 for c in group_defs:
  idx=mi[c.m];cd+=ul(idx-prev)+ul(c.access)+ul(codeoffs[c.m]);prev=idx
cdo=put(cd);group(0x2000,1,cdo)
align();anns=sorted([mi[c.m] for c in defs if c.ann]);ado=put(S.pack('<4I',0,0,len(anns),0)+b''.join(S.pack('<2I',i,aset) for i in anns));group(0x2006,1,ado)
align();mapo=len(buf);group(0x1000,1,mapo);put(p32(len(maps))+b''.join(S.pack('<HHII',k,0,n,o) for o,k,n in sorted(maps)))
for i,o in enumerate(stringoff):S.pack_into('<I',buf,so+4*i,o)
for i,t in enumerate(tt):S.pack_into('<I',buf,to+4*i,si[t])
for i,(r,args) in enumerate(pp):
 short=lambda t:'L' if t[0] in 'L[' else t;S.pack_into('<3I',buf,po+12*i,si[short(r)+''.join(map(short,args))],ti[r],tl.get(args,0))
for i,(c,n,t) in enumerate(ff):S.pack_into('<HHI',buf,fo+8*i,ti[c],ti[t],si[n])
for i,(c,n,r,args) in enumerate(mm):S.pack_into('<HHI',buf,mo+8*i,ti[c],pi[(r,args)],si[n])
S.pack_into('<8I',buf,co,ti[A],1,ti[ACT],0,0xffffffff,ado,cdo,0)
buf[:8]=b'dex\n035\0';S.pack_into('<20I',buf,32,len(buf),112,0x12345678,0,0,mapo,len(ss),so,len(tt),to,len(pp),po,len(ff),fo,len(mm),mo,1,co,len(buf)-dataoff,dataoff);buf[12:32]=hashlib.sha1(buf[32:]).digest();S.pack_into('<I',buf,8,zlib.adler32(buf[12:])&0xffffffff);dex=bytes(buf)
# Binary Android XML manifest. Attribute names with framework resource IDs are first.
NS='http://schemas.android.com/apk/res/android';R={'label':0x01010001,'name':0x01010003,'exported':0x01010010,'configChanges':0x0101001f,'versionCode':0x0101021b,'versionName':0x0101021c,'minSdkVersion':0x0101020c,'targetSdkVersion':0x01010270,'allowBackup':0x01010280,'hardwareAccelerated':0x010102d3,'usesCleartextTraffic':0x010104ec}
# nodes are (tag, [(namespace, name, value, type)], children)
def a(n,v,t=3):return (NS,n,v,t)
def node(n,attrs=(),children=()):return (n,attrs,children)
def action(s):return node('action',[a('name',s)])
def cat(s):return node('category',[a('name',s)])
launch_children=[action('android.intent.action.MAIN'),cat('android.intent.category.LAUNCHER')]
root=node('manifest',[(None,'package','com.fastrac.mousepro',3),a('versionCode',1,0x10),a('versionName','1.0.0')],[node('uses-sdk',[a('minSdkVersion',24,0x10),a('targetSdkVersion',34,0x10)]),node('queries',[],[node('intent',[],launch_children),*[node('package',[a('name',g)]) for g in ['com.dts.freefireth','com.dts.freefiremax','com.mobile.legends']]]),node('application',[a('label','Fastrac Mouse Pro'),a('allowBackup',0,0x12),a('usesCleartextTraffic',0,0x12),a('hardwareAccelerated',1,0x12)],[node('activity',[a('name','com.fastrac.mousepro.MainActivity'),a('exported',1,0x12),a('configChanges',0x4a0,0x11)],[node('intent-filter',[],launch_children)])])])
xmlstrings=list(R);xs=set(xmlstrings)|{NS,'android'}
def gather(n):
 tag,attrs,children=n;xs.add(tag)
 for ns,k,v,t in attrs:
  xs.add(k)
  if t==3:xs.add(v)
 for ch in children:gather(ch)
gather(root);xmlstrings+=sorted(xs-set(xmlstrings));xi={s:i for i,s in enumerate(xmlstrings)};none=0xffffffff
pool=bytearray();offs=[]
for x in xmlstrings:
 offs.append(len(pool));b=x.encode();pool+=bytes([len(x),len(b)])+b+b'\0'
while len(pool)%4:pool.append(0)
def chunk(t,h,payload):return S.pack('<HHI',t,h,8+len(payload))+payload
sp=chunk(1,28,S.pack('<5I',len(xmlstrings),0,0x100,28+4*len(offs),0)+b''.join(p32(o) for o in offs)+pool)
rm=chunk(0x180,8,b''.join(p32(v) for v in R.values()))
def xn(t,body):return chunk(t,16,S.pack('<II',1,none)+body)
def enc(n):
 tag,attrs,children=n;attrs=sorted(attrs,key=lambda a:(R.get(a[1],0),a[1]));body=S.pack('<II6H',none,xi[tag],20,20,len(attrs),0,0,0)
 for ns,k,v,t in attrs:
  body+=S.pack('<IIIHBBI',xi[ns] if ns else none,xi[k],xi[v] if t==3 else none,8,0,t,xi[v] if t==3 else (0xffffffff if t==0x12 and v else v))
 return xn(0x102,body)+b''.join(enc(ch) for ch in children)+xn(0x103,S.pack('<II',none,xi[tag]))
axml=chunk(3,8,sp+rm+xn(0x100,S.pack('<II',xi['android'],xi[NS]))+enc(root)+xn(0x101,S.pack('<II',xi['android'],xi[NS])))
# APK Signature Scheme v2 using chunked SHA-256 + RSA PKCS#1 v1.5
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import hashes,serialization
from cryptography import x509
from cryptography.x509.oid import NameOID
keyfile=P/'tools'/'local-signing-key.pem'
if keyfile.exists():key=serialization.load_pem_private_key(keyfile.read_bytes(),password=None)
else:key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Fastrac Local Test')]);now=datetime.datetime.now(datetime.timezone.utc);cert=x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(1).not_valid_before(now-datetime.timedelta(days=1)).not_valid_after(now+datetime.timedelta(days=3650)).sign(key,hashes.SHA256()).public_bytes(serialization.Encoding.DER)
pub=key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
b=io.BytesIO()
with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('AndroidManifest.xml',axml);z.writestr('classes.dex',dex);z.writestr('assets/index.html',(P/'index.html').read_bytes())
raw=b.getvalue();e=raw.rfind(b'PK\x05\x06');cd_off=S.unpack_from('<I',raw,e+16)[0];sections=[raw[:cd_off],raw[cd_off:e],raw[e:]]
chunks=[]
for sec in sections:
 for i in range(0,len(sec),1048576):
  ch=sec[i:i+1048576];chunks.append(hashlib.sha256(b'\xa5'+p32(len(ch))+ch).digest())
digest=hashlib.sha256(b'\x5a'+p32(len(chunks))+b''.join(chunks)).digest();lp=lambda b:p32(len(b))+b;alg=p32(0x0103);signed=lp(lp(alg+lp(digest)))+lp(lp(cert))+lp(b'');sig=key.sign(signed,padding.PKCS1v15(),hashes.SHA256());key.public_key().verify(sig,signed,padding.PKCS1v15(),hashes.SHA256());signer=lp(signed)+lp(lp(alg+lp(sig)))+lp(pub);v2=lp(lp(signer));pair=p64(4+len(v2))+p32(0x7109871a)+v2;size=len(pair)+24;block=p64(size)+pair+p64(size)+b'APK Sig Block 42';eocd=bytearray(sections[2]);S.pack_into('<I',eocd,16,cd_off+len(block));apk=sections[0]+block+sections[1]+eocd
out=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else P/'Fastrac-Mouse-Pro.apk';out.write_bytes(apk)
with zipfile.ZipFile(out) as z:assert z.testzip() is None;assert z.read('classes.dex')==dex
print('APK:',out, len(apk),'bytes; DEX',len(dex),'bytes; manifest',len(axml),'bytes')
