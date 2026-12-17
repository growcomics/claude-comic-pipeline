"""Split comic pages into panels by finding white gutters (recursive XY cut).
usage: python3 split_panels.py SRC_DIR OUT_DIR"""
import sys, os, glob, json
from PIL import Image
import numpy as np

def runs(mask, minlen):
    out=[];s=None
    for i,v in enumerate(list(mask)+[False]):
        if v and s is None: s=i
        if not v and s is not None:
            if i-s>=minlen: out.append((s,i))
            s=None
    return out

def cut(a, x0,y0,x1,y1, depth=0, horiz_first=True):
    sub=a[y0:y1,x0:x1]
    h,w=sub.shape
    res=[]
    for axis in ((0,1) if horiz_first else (1,0)):
        if axis==0:  # horizontal gutters -> rows that are all white
            prof=(sub>235).mean(1)>0.985
            g=runs(prof, max(6,int(a.shape[0]*0.004)))
            inner=[r for r in g if r[0]>0 and r[1]<h]
            if inner:
                edges=[0]+[ (r[0]+r[1])//2 for r in inner ]+[h]
                for s,e in zip(edges,edges[1:]):
                    if e-s>h*0.05 or e-s>60: res+=cut(a,x0,y0+s,x1,y0+e,depth+1,False)
                return res
        else:
            prof=(sub>235).mean(0)>0.985
            g=runs(prof, max(6,int(a.shape[1]*0.004)))
            inner=[r for r in g if r[0]>0 and r[1]<w]
            if inner:
                edges=[0]+[ (r[0]+r[1])//2 for r in inner ]+[w]
                for s,e in zip(edges,edges[1:]):
                    if e-s>60: res+=cut(a,x0+s,y0,x0+e,y1,depth+1,True)
                return res
    # trim white margin
    ys=np.where((sub<235).mean(1)>0.02)[0]; xs=np.where((sub<235).mean(0)>0.02)[0]
    if len(ys)==0 or len(xs)==0: return []
    bx=(x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1)
    if (bx[2]-bx[0])*(bx[3]-bx[1]) < a.size*0.01: return []
    return [bx]

src,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True)
index={}
for f in sorted(glob.glob(os.path.join(src,'*.png'))):
    im=Image.open(f).convert('RGB'); a=np.asarray(im.convert('L'))
    boxes=cut(a,0,0,a.shape[1],a.shape[0])
    pg=os.path.basename(f).split('_')[-1].split('.')[0]
    index[pg]=[]
    for i,b in enumerate(boxes,1):
        name=f'p{pg}-{i:02d}.png'; im.crop(b).save(os.path.join(out,name))
        index[pg].append({'file':name,'box':[int(v) for v in b]})
    print(pg, len(boxes))
json.dump(index,open(os.path.join(out,'index.json'),'w'),indent=1)
