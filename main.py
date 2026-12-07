import os,json,urllib.request as U
X=[(i%4)*2+(i//4&1) for i in range(32)]
Y=[i//4 for i in range(32)]
SQ={(X[i],Y[i]):i for i in range(32)}
NB=[]
for i in range(32):
 t=[]
 for d,(dx,dy) in enumerate(((-1,1),(1,1),(-1,-1),(1,-1))):
  t.append((d,SQ.get((X[i]+dx,Y[i]+dy),-1),SQ.get((X[i]+2*dx,Y[i]+2*dy),-1)))
 NB.append(t)
A=(0,3,7,12,20,32,55,0);C=(0,2,5,7,7,5,2,0)
BV=[100+A[Y[i]]+C[X[i]]+(6 if Y[i]==0 else 0) for i in range(32)]
WV=[100+A[7-Y[i]]+C[X[i]]+(6 if Y[i]==7 else 0) for i in range(32)]
KV=[168+C[X[i]]*2 for i in range(32)]
TT={};HIST={};NODES=0;BUDGET=22000
class Abort(Exception):pass
def gen(b,s):
 caps=[];far=7 if s>0 else 0
 def dfs(b,pos,path,val):
  p=b[pos];found=False
  for d,m,l in NB[pos]:
   if l<0 or b[m]*s>=0 or b[l]:continue
   if abs(p)==1 and (d<2)!=(s>0):continue
   nb=list(b);nb[pos]=0;nb[m]=0
   crown=abs(p)==1 and Y[l]==far
   nb[l]=2*s if crown else p
   found=True;v=val+(300 if abs(b[m])==2 else 100)
   if crown or not dfs(tuple(nb),l,path+(l,),v):
    caps.append((path+(l,),tuple(nb),v))
  return found
 for i,p in enumerate(b):
  if p*s>0:dfs(b,i,(i,),0)
 if caps:return caps
 steps=[]
 for i,p in enumerate(b):
  if p*s<=0:continue
  for d,m,l in NB[i]:
   if m<0 or b[m]:continue
   if abs(p)==1 and (d<2)!=(s>0):continue
   nb=list(b);nb[i]=0
   nb[m]=2*s if abs(p)==1 and Y[m]==far else p
   steps.append(((i,m),tuple(nb),0))
 return steps
def ev(b):
 sc=0;tot=0
 for i,p in enumerate(b):
  if not p:continue
  tot+=1
  if p==1:sc+=BV[i]
  elif p==-1:sc-=WV[i]
  elif p==2:sc+=KV[i]
  else:sc-=KV[i]
  for d,m,l in NB[i]:
   if m>=0 and not b[m] and (abs(p)==2 or (d<2)==(p>0)):
    sc+=2 if p>0 else -2
 if tot<=10:
  sc+=sc//100*(11-tot)
  for i,p in enumerate(b):
   if abs(p)!=2:continue
   d=min((abs(X[i]-X[j])+abs(Y[i]-Y[j]) for j in range(32) if b[j]*p<0),default=9)
   sc+=(max(0,7-d) if p>0 else -max(0,7-d))
 return sc
def search(b,s,d,a,be,nc,ply):
 global NODES
 NODES+=1
 if NODES>BUDGET:raise Abort
 if nc>=40:return 0
 ms=gen(b,s)
 if not ms:return -100000+ply
 if d<=0 and not ms[0][2]:return s*ev(b)
 key=(b,s,nc if nc>27 else 0);hit=TT.get(key);ttm=None
 if hit:
  ttm=hit[3]
  if hit[0]>=d:
   v,f=hit[1],hit[2]
   if f==0:return v
   if f==1:a=max(a,v)
   else:be=min(be,v)
   if a>=be:return v
 ms=[((path==ttm)*100000+v*8+HIST.get((path[0],path[-1]),0),path,nb,v) for path,nb,v in ms]
 ms.sort(reverse=True)
 a0=a;best=-10**9;bm=ms[0][1]
 for _,path,nb,v in ms:
  nnc=0 if v else nc+1
  if path==ms[0][1]:r=-search(nb,-s,d-1,-be,-a,nnc,ply+1)
  else:
   r=-search(nb,-s,d-1,-a-1,-a,nnc,ply+1)
   if a<r<be:r=-search(nb,-s,d-1,-be,-a,nnc,ply+1)
  if r>best:best,bm=r,path
  if r>a:a=r
  if a>=be:
   HIST[(path[0],path[-1])]=HIST.get((path[0],path[-1]),0)+d*d
   break
 if len(TT)>400000:TT.clear()
 TT[key]=(d,best,2 if best<=a0 else 1 if best>=be else 0,bm)
 return best
def choose(b,s,nc):
 global NODES
 ms=gen(b,s)
 if len(ms)==1:return ms[0][0]
 NODES=0;best=ms[0][0]
 for d in range(2,25):
  try:
   a=-10**9;cur=best
   ms.sort(key=lambda m:(m[0]==best,m[2]),reverse=True)
   for path,nb,v in ms:
    r=-search(nb,-s,d-1,-10**9,-a,0 if v else nc+1,1)
    if r>a:a,cur=r,path
   best=cur
   if a>90000:break
  except Abort:break
 return best
def name(path):return''.join('abcdefgh'[X[i]]+str(Y[i]+1) for i in path)
def post(url,obj):
 q=U.Request(url,data=json.dumps(obj).encode(),headers={'Content-Type':'application/json'})
 with U.urlopen(q) as r:return json.load(r)
def main():
 base=os.environ['MAKEFUN_ENV_URL'].rstrip('/')
 st=post(base+'/game',{})
 while st.get('status')!='done':
  if st.get('status')=='your_move':
   pos=st['position'].split();board=tuple({'.':0,'b':1,'B':2,'w':-1,'W':-2}[c] for c in pos[0])
   s=1 if pos[1]=='b' else -1;nc=int(pos[2]) if len(pos)>2 else 0
   legal=st.get('legal_moves') or []
   try:mv=name(choose(board,s,nc))
   except Exception:mv=legal[0] if legal else ''
   if legal and mv not in legal:mv=legal[0]
   st=post(base+'/move',{'game':st['game'],'move':mv})
  else:st=post(base+'/game',{})
if __name__=='__main__':main()
