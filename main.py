import json,os,urllib.request as Q
U=os.getenv("MAKEFUN_ENV_URL","")
def PO(p,b):
 r=Q.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 with Q.urlopen(r)as f:return json.load(f)
DR=[(1,-1),(1,1),(-1,-1),(-1,1)]
NB=[];JP=[]
for i in range(64):
 r,c=divmod(i,8);nb=[];jp=[]
 for dr,dc in DR:
  nr,nc=r+dr,c+dc
  if 0<=nr<8 and 0<=nc<8:nb.append((nr*8+nc,dr))
  lr,lc=r+2*dr,c+2*dc
  if 0<=lr<8 and 0<=lc<8:jp.append((nr*8+nc,lr*8+lc,dr))
 NB.append(nb);JP.append(jp)
def G(bd,s):
 b=not s;fwd=1-2*s;crown=7-7*s
 jumps=[];steps=[]
 for i in range(64):
  p=bd[i]
  if not p or(p<3)!=b:continue
  king=p%2==0
  stack=[(bd,i,(i,),())]
  while stack:
   b2,pos,path,caps=stack.pop();ext=0
   for mid,land,dr in JP[pos]:
    if not king and dr!=fwd:continue
    t=b2[mid]
    if t and(t<3)!=b and b2[land]==0:
     ext=1;nb=b2[:];nb[pos]=0;nb[mid]=0;nb[land]=p
     if not king and land//8==crown:jumps.append((path+(land,),caps+(mid,)))
     else:stack.append((nb,land,path+(land,),caps+(mid,)))
   if not ext and caps:jumps.append((path,caps))
  for j,dr in NB[i]:
   if(king or dr==fwd)and bd[j]==0:steps.append(((i,j),()))
 return jumps or steps
def AP(bd,m):
 path,caps=m;nb=bd[:];p=nb[path[0]];nb[path[0]]=0
 for x in caps:nb[x]=0
 if p==1 and path[-1]>55:p=2
 if p==3 and path[-1]<8:p=4
 nb[path[-1]]=p
 return nb
V=(0,100,300,100,300)
def E(bd):
 s=0;tot=0
 for i,p in enumerate(bd):
  if not p:continue
  tot+=1;r,c=divmod(i,8);king=p%2==0;fwd=1 if p==1 else-1
  if king:v=300+5*(2<=c<=5 and 2<=r<=5)
  elif p==1:v=100+6*r+5*(2<=c<=5)+3*(r==0)
  else:v=100+6*(7-r)+5*(2<=c<=5)+3*(r==7)
  for j,dr in NB[i]:
   if not king and dr!=fwd:continue
   v+=2*(bd[j]==0)
  s+=v if p<3 else-v
 return s+s*(24-tot)//32
M=100000
N=0;C=12500;MV=0
TT={}
class X(Exception):pass
def OD(bd,moves,pv=0):
 def sc(m):
  path,caps=m;v=0
  if m==pv:v+=10**6
  for x in caps:v+=1000+V[bd[x]]
  p=bd[path[0]]
  v+=600*((p==1 and path[-1]>55)or(p==3 and path[-1]<8))
  return-v
 return sorted(moves,key=sc)
def S(bd,s,depth,alpha,beta,ply,nocap,plies):
 global N;N+=1
 if N>C:raise X
 if nocap>=40:return 0
 key=(bytes(bd),s);ent=TT.get(key)
 if ent and ent[0]>=depth:
  sc,fl=ent[1],ent[2]
  if fl==0:return sc
  if fl==1:alpha=max(alpha,sc)
  else:beta=min(beta,sc)
  if alpha>=beta:return sc
 moves=G(bd,s)
 if not moves:return-M+ply
 if plies>=400:return 0
 if depth<=0 and not moves[0][1]:return E(bd)*(1-2*s)
 best=-10**9;bm=0;a0=alpha
 for i,m in enumerate(OD(bd,moves,ent and ent[3])):
  nb=AP(bd,m);nn=0 if m[1]else nocap+1
  if i==0:v=-S(nb,1-s,depth-1,-beta,-alpha,ply+1,nn,plies+1)
  else:
   v=-S(nb,1-s,depth-1,-alpha-1,-alpha,ply+1,nn,plies+1)
   if alpha<v<beta:v=-S(nb,1-s,depth-1,-beta,-alpha,ply+1,nn,plies+1)
  if v>best:best=v;bm=m
  if v>alpha:alpha=v
  if alpha>=beta:break
 if abs(best)<M-1000:
  TT[key]=(depth,best,(best>=beta)+2*(best<=a0),bm)
 return best
def CM(bd,s,nocap,plies):
 global N,C
 C=12500 if MV<650 else 5000
 if len(TT)>2e5:TT.clear()
 moves=G(bd,s)
 if len(moves)==1:return moves[0]
 best=moves[0];pv=0
 for depth in range(1,40):
  N=0
  try:
   alpha=-10**9;cur=None
   for m in OD(bd,moves,pv):
    v=-S(AP(bd,m),1-s,depth-1,-10**9,10**9,1,0 if m[1]else nocap+1,plies+1)
    if v>alpha:alpha=v;cur=m
   best=cur;pv=cur
   if alpha>M-1000:break
  except X:break
 return best
def PA(pos):
 f=pos.split();bd=[0]*64
 for i,ch in enumerate(f[0]):
  r=i//4;c=(i%4)*2+r%2
  bd[r*8+c]="bBwW".find(ch)+1
 return bd,f[1]!="b",int(f[2])
def MS(m):
 return"".join(chr(97+i%8)+str(i//8+1)for i in m[0])
while 1:
 try:
  g=PO("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   bd,s,nc=PA(g["position"]);L=g["legal_moves"]
   mv=MS(CM(bd,s,nc,g["plies"]))
   if mv not in L:mv=L[0]
   MV+=1
   g=PO("/move",{"game":g["game"],"move":mv})
 except Exception:
  try:
   g=PO("/game",{})
   if g.get("status")=="your_move":PO("/move",{"game":g["game"],"move":g["legal_moves"][0]})
  except Exception:break
