#!/usr/bin/env python3
"""Futoshiki Blitz solver — fastest exact solver, Python 3.13 stdlib only.

Reads one batch from /input/<id>.in (the only file there) and writes the
solved grids to /output/<id>.out; with no /input it reads stdin and writes
stdout, so the brief's sample command works locally too.

Method, tuned for the hidden tests (N=4..8, up to 32 puzzles, minimal
clues, many inequalities, 1.9 s cap per file):
  * each cell's candidates are a bitmask;
  * queue-driven propagation: a singleton leaves its row and column, and
    every inequality pushes both bounds through empty cells
    (a < b trims a below max(b) and b above min(a)), iterated to a fixpoint;
  * hidden singles in every row/column a change touched (dirty units only),
    looped with propagation — this is the big win over plain queue search
    on minimal-clue Latin-style puzzles;
  * branch on the fewest-candidates cell (MRV), tie-broken by inequality
    degree, copying the mask list (cheaper than a trail at N<=8).
Rejected after benchmarking: Regin all-different GAC and singleton
consistency probing (both prune, both cost more in Python than they save),
naked pairs (mixed), hidden singles over all units every node (dirty-unit
tracking is strictly cheaper).
"""
import os,sys
CACHE={}
def tables(n):
    t=CACHE.get(n)
    if t: return t
    FULL=(1<<n)-1
    peers=[tuple([r*n+cc for cc in range(n) if cc!=c]+[rr*n+c for rr in range(n) if rr!=r]) for r in range(n) for c in range(n)]
    units=[tuple(r*n+c for c in range(n)) for r in range(n)]+[tuple(r*n+c for r in range(n)) for c in range(n)]
    cell_units=[(r,n+c) for r in range(n) for c in range(n)]
    below=[0]+[(1<<(v-1))-1 for v in range(1,n+2)]
    above=[FULL ^ ((1<<v)-1) for v in range(n+2)]
    t=(peers,units,cell_units,below,above,FULL)
    CACHE[n]=t; return t

def solve_one(n,givens,ineqs):
    M=n*n
    peers,units,cell_units,below,above,FULL=tables(n)
    less=[[] for _ in range(M)]; greater=[[] for _ in range(M)]
    for a,b in ineqs: less[a].append(b); greater[b].append(a)
    deg=[len(less[i])+len(greater[i]) for i in range(M)]

    def search(dom,pending):
        # propagate + hidden singles on dirty units, loop
        while True:
            dirty=set()
            stack=pending
            while stack:
                i=stack.pop(); d=dom[i]
                if d==0: return None
                dirty.update(cell_units[i])
                if d&(d-1)==0:
                    for p in peers[i]:
                        if dom[p]&d:
                            dom[p]&=~d
                            if dom[p]==0: return None
                            stack.append(p)
                di=dom[i]; mini=(di&-di).bit_length(); maxi=di.bit_length()
                for j in less[i]:
                    nj=dom[j]&above[mini]
                    if nj!=dom[j]:
                        if nj==0: return None
                        dom[j]=nj; stack.append(j)
                    ni=dom[i]&below[dom[j].bit_length()]
                    if ni!=dom[i]:
                        if ni==0: return None
                        dom[i]=ni; stack.append(i)
                for j in greater[i]:
                    nj=dom[j]&below[maxi]
                    if nj!=dom[j]:
                        if nj==0: return None
                        dom[j]=nj; stack.append(j)
                    ni=dom[i]&above[(dom[j]&-dom[j]).bit_length()]
                    if ni!=dom[i]:
                        if ni==0: return None
                        dom[i]=ni; stack.append(i)
            changed=[]
            for ui in dirty:
                unit=units[ui]; once=twice=0
                for i in unit:
                    d=dom[i]; twice|=once&d; once|=d
                if once!=FULL: return None
                singles=once&~twice
                if singles:
                    for i in unit:
                        d=dom[i]
                        if d&(d-1) and d&singles:
                            v=d&singles
                            if v&(v-1)==0: dom[i]=v; changed.append(i)
            if not changed: break
            pending=changed
        best=-1;bestc=99;bestd=0
        for i in range(M):
            d=dom[i]; c=d.bit_count()
            if 1<c<bestc or (c==bestc and deg[i]>deg[best]):
                best,bestc,bestd=i,c,d
        if best<0: return dom
        d=bestd
        while d:
            bit=d&-d; d&=d-1
            nd=dom[:]; nd[best]=bit
            r=search(nd,[best])
            if r is not None: return r
        return None

    dom=[FULL]*M; pending=[]
    for i,g in enumerate(givens):
        if g: dom[i]=1<<(g-1); pending.append(i)
    for a,b in ineqs:
        pending.append(a); pending.append(b)
    sol=search(dom,pending)
    return [d.bit_length() for d in sol]

def parse(data):
    nums=list(map(int,data.split())); idx=1; t=nums[0]; out=[]
    for _ in range(t):
        n=nums[idx]; k=nums[idx+1]; idx+=2
        givens=nums[idx:idx+n*n]; idx+=n*n
        ineqs=[]
        for _ in range(k):
            r1,c1,r2,c2=nums[idx:idx+4]; idx+=4; ineqs.append((r1*n+c1,r2*n+c2))
        out.append((n,givens,ineqs))
    return out

def main():
    inp=os.listdir('/input') if os.path.isdir('/input') else []
    if inp:
        name=inp[0]; data=open('/input/'+name,'rb').read()
    else:
        data=sys.stdin.buffer.read(); name='stdin.out'
    out=[]
    for n,g,k in parse(data):
        sol=solve_one(n,g,k)
        for r in range(n): out.append(' '.join(map(str,sol[r*n:(r+1)*n])))
    text='\n'.join(out)+'\n'
    if inp:
        os.makedirs('/output',exist_ok=True)
        open('/output/'+name.rsplit('.',1)[0]+'.out','w').write(text)
    else: sys.stdout.write(text)
if __name__=='__main__': main()
