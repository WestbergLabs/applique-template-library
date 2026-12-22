"""Trace the reindeer applique photo into source/pattern.json.
Usage: python trace_reindeer.py <photo.png> <out pattern.json>
Head and nose are found by color. The pale antlers are found by closing the dark
blanket stitching, then refined with GrabCut. No scale reference was in the photo,
so the finished height is assumed to be 12 in."""
import sys,json,cv2,numpy as np
from scipy.ndimage import binary_fill_holes,gaussian_filter1d
E=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
src,out=sys.argv[1],sys.argv[2]
im=cv2.imread(src);h,w=im.shape[:2]
def keep(m):
    k,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8));return l==1+np.argmax(st[1:,4])
def smooth(m,kc,ko):
    u=m.astype(np.uint8)*255
    u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,E(kc));u=cv2.morphologyEx(u,cv2.MORPH_OPEN,E(ko));return keep(u>0)
# nose (red) and head (tan, including the area under the nose)
lab=cv2.cvtColor(cv2.GaussianBlur(im,(7,7),0),cv2.COLOR_BGR2LAB).astype(float)
A,B=lab[...,1],lab[...,2]
nose=(A>150)&(B>135)
nose=keep(cv2.morphologyEx(nose.astype(np.uint8),cv2.MORPH_OPEN,E(9)))
nose=binary_fill_holes(cv2.morphologyEx(nose.astype(np.uint8),cv2.MORPH_CLOSE,E(15))>0)
head=((B>146)&~nose)|nose
head=cv2.morphologyEx(head.astype(np.uint8),cv2.MORPH_CLOSE,E(21))
head=binary_fill_holes(keep(cv2.morphologyEx(head,cv2.MORPH_OPEN,E(15))))
# antlers: dark stitching -> filled blob -> GrabCut
gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
dark=(gray<125).astype(np.uint8);dark[500:,:]=0
fill=binary_fill_holes(cv2.morphologyEx(dark,cv2.MORPH_CLOSE,E(25))>0).astype(np.uint8);fill[500:]=0
core=cv2.erode(fill,E(31))
mask=np.full((h,w),cv2.GC_BGD,np.uint8)
mask[cv2.dilate(fill,E(41))>0]=cv2.GC_PR_BGD;mask[fill>0]=cv2.GC_PR_FGD;mask[core>0]=cv2.GC_FGD
cv2.grabCut(im,mask,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
ant=((mask==1)|(mask==3)).astype(np.uint8);ant[500:]=0
ant=binary_fill_holes(cv2.morphologyEx(cv2.morphologyEx(ant,cv2.MORPH_CLOSE,E(21)),cv2.MORPH_OPEN,E(11))).astype(bool)
antv=ant&~head   # visible antler only; the rest sits under the head
xs_=np.arange(w)[None,:];split=398
fin={'antl':smooth(antv&(xs_<split),9,7),'antr':smooth(antv&(xs_>=split),9,7),'head':smooth(head,15,11),'nose':smooth(nose,9,7)}
allm=fin['antl']|fin['antr']|fin['head']|fin['nose']
ys,xs=np.nonzero(allm);x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max()
PXIN=(y1-y0)/12.0
d=int(0.25*PXIN);dil=lambda m:cv2.dilate(m.astype(np.uint8),E(2*d+1))>0
cut={k:fin[k].copy() for k in fin}
for k in('antl','antr'): cut[k]=fin[k]|(dil(fin[k])&fin['head'])
def contour(m,step=3.0,sig=2.5):
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cs,key=cv2.contourArea)[:,0,:].astype(float)
    seg=np.hypot(*np.diff(np.vstack([c,c[:1]]),axis=0).T);s=np.concatenate([[0],np.cumsum(seg)])
    t=np.arange(0,s[-1],step);cc=np.vstack([c,c[:1]])
    return np.stack([gaussian_filter1d(np.interp(t,s,cc[:,0]),sig,mode='wrap'),gaussian_filter1d(np.interp(t,s,cc[:,1]),sig,mode='wrap')],1)
inch=lambda c:np.stack([(c[:,0]-x0)/PXIN,(c[:,1]-y0)/PXIN],1)
G={k:{'fin':inch(contour(fin[k])),'cut':inch(contour(cut[k]))} for k in fin}
W=(x1-x0)/PXIN;H=(y1-y0)/PXIN
eye=(gray<70).astype(np.uint8);eye[:600]=0;eye[760:]=0;eye[:,:300]=0;eye[:,470:]=0
n2,l2,st2,cen=cv2.connectedComponentsWithStats(eye)
eyes=sorted([((cen[i][0]-x0)/PXIN,(cen[i][1]-y0)/PXIN,st2[i,2]/PXIN) for i in range(1,n2) if st2[i,4]>300])
print('W,H',round(W,2),round(H,2),'eyes',[tuple(round(float(v),2) for v in e) for e in eyes])
# label spot = point deepest inside each piece, kept clear of the nose and eye buttons
from scipy.ndimage import distance_transform_edt
avoid=cv2.dilate(fin['nose'].astype(np.uint8),E(121))>0
avoid[:775,:]=True
def pole(m,skip=None):
    mm=m&~skip if skip is not None else m
    dt=distance_transform_edt(mm);y,x=np.unravel_index(np.argmax(dt),dt.shape);return np.array([(x-x0)/PXIN,(y-y0)/PXIN])
POLE={'antl':pole(cut['antl']),'antr':pole(cut['antr']),'head':pole(cut['head'],avoid),'nose':pole(cut['nose'])}
cen={k:G[k]['cut'].mean(0) for k in G}
OFF={k:(POLE[k]-cen[k]) for k in G}
meta=[('antl',1,'Left antler','Light scribble print','Sits under the head; tucks under head','#E4DFEA',False),
('antr',2,'Right antler','Light scribble print','Sits under the head; tucks under head','#E4DFEA',False),
('head',3,'Head','Tan with cream dots','Sits over both antlers; nose sits on top','#B98A4E',False),
('nose',4,'Nose','Red textured','Sits over the head','#A01E2A',True)]
labs={k:POLE[k] for k in POLE}
best=None
for OX in np.arange(0.5,5.5,0.1):
    if not(7.5<W+OX<=15): continue
    for OY in np.arange(0.5,7.0,0.1):
        if not(10<H+OY<=20): continue
        jx,jy=7.5-OX,10-OY
        if all(not(cy-0.35<jy<cy+0.6) and not(abs(jx-cx)<1.0 and cy-0.6<jy<cy+0.6) for cx,cy in labs.values()):
            sc=abs(OX-1.0)+abs(OY-1.5)
            if best is None or sc<best[0]: best=(sc,OX,OY)
print('tile origin',best)
r=lambda a:[[round(float(x),3),round(float(y),3)] for x,y in a]
ey=np.mean([e[1] for e in eyes]);gap=abs(eyes[1][0]-eyes[0][0]);ed=np.mean([e[2] for e in eyes])
pj={"title":"Reindeer Face Applique Template","slug":"reindeer-face",
"subtitle":"Four-piece raw-edge fusible applique for sweatshirts and tees.",
"width_in":round(W,2),"height_in":round(H,2),"tile_origin_in":[round(float(best[1]),1),round(float(best[2]),1)],"small_scale":0.75,
"placement_note":"Center on center front. Eyes: two black buttons, %.1f in, set %.1f in below the top."%(ed,ey),
"footer_note":"Pieces were traced from a photograph with no scale reference. Full size is set to 12 in tall. Test with the first tile before cutting fabric.",
"pieces":[{"key":k,"number":n,"name":nm,"fabric":fab,"note":note,"fill":fill,"light_text":lt,"label_dx_in":round(float(OFF[k][0]),3),"label_dy_in":round(float(OFF[k][1]),3),"qty":1} for k,n,nm,fab,note,fill,lt in meta],
"outlines":{k:{"fin":r(G[k]['fin']),"cut":r(G[k]['cut'])} for k,*_ in meta}}
json.dump(pj,open(out,'w'),separators=(',',':'));print('saved',out)
