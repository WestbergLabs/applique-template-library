import cv2,numpy as np,json
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
E=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
sil=cv2.imread('sil.png',0)>0
ws=np.load('ws.npy')
lab=np.where((ws>=2)&(ws<=8)&sil,ws,0)
# fill unassigned silhouette pixels with the nearest label
idx=distance_transform_edt(lab==0,return_distances=False,return_indices=True)
filled=lab[idx[0],idx[1]];filled[~sil]=0
KEYS={2:'star',3:'t1',4:'t2',5:'t3',6:'t4',7:'t5',8:'trunk'}
def smooth(m,kc,ko):
    u=m.astype(np.uint8)*255
    u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,E(kc));u=cv2.morphologyEx(u,cv2.MORPH_OPEN,E(ko))
    n,l,st,_=cv2.connectedComponentsWithStats(u);j=1+np.argmax(st[1:,4]);return l==j
fin={}
for l,k in KEYS.items():
    m=filled==l
    fin[k]=smooth(m,11,9) if k not in('star',) else smooth(m,7,5)
# trunk: drop the small spike that pokes into the bottom tier
fin['trunk']=smooth(fin['trunk'],5,25)
# re-claim any pixel dropped by smoothing so seams stay closed
PXIN=781/12.0
d=int(0.25*PXIN);dil=lambda m:cv2.dilate(m.astype(np.uint8),E(2*d+1))>0
above={'trunk':'t5','t5':'t4','t4':'t3','t3':'t2','t2':'t1','t1':'star'}
cut={k:fin[k].copy() for k in fin}
for lo,up in above.items(): cut[lo]=fin[lo]|(dil(fin[lo])&fin[up])
def contour(m,step=3.0,sig=2.5):
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cs,key=cv2.contourArea)[:,0,:].astype(float)
    seg=np.hypot(*np.diff(np.vstack([c,c[:1]]),axis=0).T);s=np.concatenate([[0],np.cumsum(seg)])
    t=np.arange(0,s[-1],step);cc=np.vstack([c,c[:1]])
    x=gaussian_filter1d(np.interp(t,s,cc[:,0]),sig,mode='wrap');y=gaussian_filter1d(np.interp(t,s,cc[:,1]),sig,mode='wrap')
    return np.stack([x,y],1)
allm=np.zeros_like(sil)
for m in fin.values(): allm|=m
ys,xs=np.nonzero(allm);x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max()
W=(x1-x0)/PXIN;H=(y1-y0)/PXIN
SIG={'star':1.2}
inch=lambda c:np.stack([(c[:,0]-x0)/PXIN,(c[:,1]-y0)/PXIN],1)
G={k:{'fin':inch(contour(fin[k],sig=SIG.get(k,2.5))),'cut':inch(contour(cut[k],sig=SIG.get(k,2.5)))} for k in fin}
print('W,H',round(W,2),round(H,2))
for k,v in G.items(): print(k,np.round(v['cut'].mean(0),2))
meta=[('trunk',1,'Trunk','Brown','Tucks under bottom tier','#6B3A2A',True),
('t5',2,'Bottom tier','Camo green print','Sits over trunk; tucks under tier 4','#7C8456',False),
('t4',3,'Tier 4','Green swirl print','Sits over bottom tier; tucks under tier 3','#8A8E4A',False),
('t3',4,'Tier 3','Camo green print','Sits over tier 4; tucks under tier 2','#7C8456',False),
('t2',5,'Tier 2','Green swirl print','Sits over tier 3; tucks under top tier','#8A8E4A',False),
('t1',6,'Top tier','Camo green print','Sits over tier 2; tucks under star','#7C8456',False),
('star',7,'Star','Golden yellow','Sits over the top tier','#F0CE5A',False)]
# choose tile origin: keep the joins (x=7.5-OX, y=10-OY) clear of label text
labs={k:G[k]['cut'].mean(0) for k in G}
best=None
for OX in np.arange(0.5,5.5,0.1):
    if W+OX>15 or W+OX<=7.5: continue
    for OY in np.arange(0.5,7.0,0.1):
        if H+OY>20 or H+OY<=10: continue
        jx,jy=7.5-OX,10-OY
        ok=all(not(abs(jx-cx)<1.0 and cy-0.35<jy<cy+0.6) for cx,cy in labs.values()) and all(not(cy-0.35<jy<cy+0.6) for cx,cy in labs.values())
        if ok:
            score=abs(OX-1.0)+abs(OY-1.5); 
            if best is None or score<best[0]: best=(score,OX,OY)
print('tile origin',best)
OX,OY=best[1],best[2]
r=lambda a:[[round(float(x),3),round(float(y),3)] for x,y in a]
pj={"title":"Christmas Tree with Star Applique Template","slug":"christmas-tree-with-star",
"subtitle":"Seven-piece raw-edge fusible applique for shirts and sweatshirts.",
"width_in":round(W,2),"height_in":round(H,2),"tile_origin_in":[round(float(OX),1),round(float(OY),1)],"small_scale":0.75,
"placement_note":"Center the tree on center front.",
"footer_note":"Pieces were traced from a photograph with no scale reference. Full size is set to 12 in tall. Test with the first tile before cutting fabric.",
"pieces":[{"key":k,"number":n,"name":nm,"fabric":fab,"note":note,"fill":fill,"light_text":lt,"label_dy_in":0.0,"qty":1} for k,n,nm,fab,note,fill,lt in meta],
"outlines":{k:{"fin":r(G[k]['fin']),"cut":r(G[k]['cut'])} for k,*_ in meta}}
import os
D='/home/claude/applique-template-library/templates/seasonal/winter-holidays/christmas-tree-with-star'
os.makedirs(D+'/source/photo-pipeline',exist_ok=True)
json.dump(pj,open(D+'/source/pattern.json','w'),separators=(',',':'))
print('saved')
