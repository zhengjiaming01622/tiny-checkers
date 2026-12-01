import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL","")
F="abcdefgh"
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
S=[];J=[]
for i in range(32):
 r=i//4;c=(i%4)*2+r%2;s=[];j=[]
 for a,b in D:
  x=r+a;y=c+b
  s.append(x*4+(y-x%2)//2 if 0<=x<8 and 0<=y<8 else -1)
  x=r+2*a;y=c+2*b
  j.append(x*4+(y-x%2)//2 if 0<=x<8 and 0<=y<8 else -1)
 S.append(s);J.append(j)
P={'.':0,'b':1,'B':2,'w':3,'W':4}
MB=[];KB=[]
for i in range(32):
 r=i//4;c=(i%4)*2+r%2
 MB.append(100+6*r+(4 if 2<=c<=5 else 0)+(8 if r==0 else 0))
 KB.append(175+(4 if 2<=c<=5 else 0))
def mi(i):
 r=i//4;c=(i%4)*2+r%2
 return (7-r)*4+((7-c)-(7-r)%2)//2
MW=[MB[mi(i)] for i in range(32)]
KW=[KB[mi(i)] for i in range(32)]
M=9999
TT={};N=[0];B=[18000]
class X(Exception):pass
def jmp(b,i,p,pa,ca,o):
 w=p>2;k=p in(2,4);f=0 if p==3 else 7;g=0
 for d in range(4) if k else ((0,1) if w else (2,3)):
  m=S[i][d];l=J[i][d]
  if m<0 or l<0 or b[l]:continue
  q=b[m]
  if not q or (q>2)==w:continue
  n=bytearray(b);n[i]=0;n[m]=0;n[l]=p
  if not k and l//4==f:
   n[l]=p+1;o.append((tuple(pa+[l]),tuple(ca+[m])));g=1
  else:
   jmp(bytes(n),l,p,pa+[l],ca+[m],o);g=1
 if not g and ca:o.append((tuple(pa),tuple(ca)))
def gen(b,w):
 C=[];Q=[]
 for i,p in enumerate(b):
  if not p or (p>2)!=w:continue
  jmp(b,i,p,[i],[],C)
  k=p in(2,4)
  for d in range(4) if k else ((0,1) if w else (2,3)):
   m=S[i][d]
   if m>=0 and not b[m]:Q.append(((i,m),()))
 return C or Q
def ap(b,m):
 pa,ca=m;n=bytearray(b);p=n[pa[0]];n[pa[0]]=0
 for c in ca:n[c]=0
 e=pa[-1]
 if p==1 and e//4==7:p=2
 elif p==3 and not e//4:p=4
 n[e]=p;return bytes(n)
def ev(b,w):
 t=0
 for i,p in enumerate(b):
  if p==1:t+=MB[i]
  elif p==2:t+=KB[i]
  elif p==3:t-=MW[i]
  elif p==4:t-=KW[i]
 return t if not w else -t
def qs(b,w,a,be):
 N[0]+=1
 if N[0]>B[0]:raise X
 mv=gen(b,w)
 if not mv:return -M
 s=ev(b,w)
 if s>=be:return be
 if s>a:a=s
 for m in sorted([m for m in mv if m[1]],key=lambda m:-len(m[1])):
  v=-qs(ap(b,m),not w,-be,-a)
  if v>=be:return be
  if v>a:a=v
 return a
def sr(b,w,d,a,be):
 N[0]+=1
 if N[0]>B[0]:raise X
 mv=gen(b,w)
 if not mv:return -M
 if d<=0:return qs(b,w,a,be)
 k=(b,w);e=TT.get(k);ao=a;bm=None
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
  bm=e[3]
 mv.sort(key=lambda m:(m!=bm,-len(m[1])))
 for m in mv:
  v=-sr(ap(b,m),not w,d-1,-be,-a)
  if v>=be:
   TT[k]=(d,v,1,m);return be
  if v>a:a=v;bm=m
 TT[k]=(d,a,0 if a>ao else 2,bm)
 return a
def rt(b,w):
 mv=gen(b,w)
 if len(mv)<2:return mv[0]
 N[0]=0;best=mv[0]
 for d in range(1,50):
  try:
   a=-M;cur=best
   mv.sort(key=lambda m:m!=best)
   for m in mv:
    v=-sr(ap(b,m),not w,d-1,-M,-a)
    if v>a:a=v;cur=m
   best=cur
   if abs(a)>M-500 or N[0]>B[0]:break
  except X:break
 return best
def post(p,y):
 q=urllib.request.Request(U+p,data=json.dumps(y).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q) as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code}")
def sq(i):return F[(i%4)*2+(i//4)%2]+str(i//4+1)
def bd(s):
 t=s.split();return bytes(P[c] for c in t[0]),t[1]=='w'
if __name__=="__main__":
 if not U:sys.exit("MAKEFUN_ENV_URL is not set")
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   lg=g["legal_moves"]
   if len(lg)==1:mv=lg[0]
   else:
    b,w=bd(g["position"])
    mv=''.join(sq(i) for i in rt(b,w)[0])
    if mv not in lg:mv=lg[0]
   g=post("/move",{"game":g["game"],"move":mv})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
