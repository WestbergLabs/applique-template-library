import cv2,numpy as np,pickle
im=cv2.imread('/mnt/user-data/uploads/8b29b0fe-image.png')
sil=cv2.imread('work/mask_all.png',0)
sil=cv2.morphologyEx(sil,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
ws=np.load('work/ws.npy')
cuff=(ws==3);must=(ws==5);beard=(ws==6)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
H,S,V=[hsv[...,i] for i in range(3)]
green=((H>30)&(H<95)&(S>70)&(V>60)).astype(np.uint8)*255
green[:, 470:]=0; green[:900]=0; green[1330:]=0
E=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
g=cv2.morphologyEx(green,cv2.MORPH_CLOSE,E(21))
g=cv2.morphologyEx(g,cv2.MORPH_OPEN,E(25))
n,lab,st,_=cv2.connectedComponentsWithStats(g)
i=lab[1130,320]; pom=(lab==i)
pom=cv2.dilate(pom.astype(np.uint8),E(5))>0
pom&=(sil>0)
print('pom bbox',cv2.boundingRect(pom.astype(np.uint8)))
plaid=(sil>0)&~cuff&~must&~beard&~pom
plaid[1000:,:]&=False if False else plaid[1000:,:]
plaid=cv2.morphologyEx(plaid.astype(np.uint8)*255,cv2.MORPH_OPEN,E(15))
n,lab,st,_=cv2.connectedComponentsWithStats(plaid)
plaid=(lab==lab[800,480])
def clean(m):
    m=m.astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(9));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,E(9))
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    j=1+np.argmax(st[1:,4]);return (lab==j)
P={'plaid':clean(plaid),'cuff':clean(cuff),'pom':clean(pom),'mustache':clean(must),'beard':clean(beard)}
pickle.dump(P,open('work/masks.pkl','wb'))
ov=im.copy()
cols={'plaid':(0,0,255),'cuff':(0,255,0),'pom':(255,0,0),'mustache':(0,255,255),'beard':(255,0,255)}
for k,m in P.items():
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov,cs,-1,cols[k],4)
cv2.imwrite('work/ov2.png',cv2.resize(ov[500:1950,100:1350],(900,1043)))
