import cv2,numpy as np,pickle
from scipy.ndimage import gaussian_filter1d
PXIN=90.6
E=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
P=pickle.load(open('work/masks.pkl','rb'))
# re-assign seam: plaid sits on top of cuff
R=np.zeros(P['plaid'].shape,np.uint8)
poly=np.array([(700,300),(830,300),(822,572),(820,578),(795,605),(740,645),(685,690),(625,705),(620,730),(617,780),(607,835),(607,900),(300,900),(300,300)],np.int32)
cv2.fillPoly(R,[poly],1); R=R>0
cuff=P['cuff']&~R
plaid=P['plaid']|(P['cuff']&R)
plaid=cv2.morphologyEx(plaid.astype(np.uint8)*255,cv2.MORPH_CLOSE,E(11))>0
pom=P['pom']; must=P['mustache']; beard=P['beard']
def smooth(m,kc,ko):
    u=m.astype(np.uint8)*255
    u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,E(kc));u=cv2.morphologyEx(u,cv2.MORPH_OPEN,E(ko))
    n,lab,st,_=cv2.connectedComponentsWithStats(u);j=1+np.argmax(st[1:,4]);return lab==j
plaid=smooth(plaid&~pom,31,19)|(plaid&pom)
cuff_pre=cuff|((cv2.dilate(cuff.astype(np.uint8),E(51))>0)&plaid)
cuff_full=smooth(cuff_pre,41,33)
cuff=cuff_full&~plaid
# keep plaid under pom shape too (plaid on bottom of pom)
fin={'cuff':cuff,'beard':beard,'plaid':plaid&~pom,'pom':pom,'mustache':must}
# extensions (under-layers) 1/4 in
d=int(0.25*PXIN)
dil=lambda m:cv2.dilate(m.astype(np.uint8),E(2*d+1))>0
cut=dict(fin)
cut['cuff']=cuff_full|(dil(fin['cuff'])&fin['plaid'])
cut['beard']=fin['beard']|(dil(fin['beard'])&fin['mustache'])
cut['plaid']=fin['plaid']|(dil(fin['plaid'])&fin['pom'])
def contour(m,step=3.0,sig=2.2):
    pass
def contour(m,step=3.0,sig=2.2):
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cs,key=cv2.contourArea)[:,0,:].astype(float)
    seg=np.hypot(*np.diff(np.vstack([c,c[:1]]),axis=0).T);s=np.concatenate([[0],np.cumsum(seg)]);L=s[-1]
    t=np.arange(0,L,step);cc=np.vstack([c,c[:1]])
    x=np.interp(t,s,cc[:,0]);y=np.interp(t,s,cc[:,1])
    x=gaussian_filter1d(x,sig,mode='wrap');y=gaussian_filter1d(y,sig,mode='wrap')
    return np.stack([x,y],1)
allm=np.zeros_like(beard)
for m in fin.values(): allm|=m
ys,xs=np.nonzero(allm);x0,y0,x1,y1=xs.min(),ys.min(),xs.max(),ys.max()
W=(x1-x0)/PXIN;H=(y1-y0)/PXIN
def inch(c): return np.stack([(c[:,0]-x0)/PXIN,(c[:,1]-y0)/PXIN],1)
SIG={'cuff':5.0,'plaid':5.0}
G={k:{'fin':inch(contour(fin[k],sig=SIG.get(k,2.2))),'cut':inch(contour(cut[k],sig=SIG.get(k,2.2)))} for k in fin}
for k,v in G.items():
    c=v['cut'];print(k,'cut bbox in',np.round(c.min(0),2),np.round(c.max(0),2),'centroid',np.round(c.mean(0),2))
print('overall W,H in',round(W,2),round(H,2))
pickle.dump({'G':G,'W':W,'H':H},open('work/geom.pkl','wb'))
