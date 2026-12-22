import cv2,numpy as np
im=cv2.imread('/mnt/user-data/uploads/c7bb0ac8-image.png')
sil=cv2.imread('sil.png',0)
mk=np.zeros(sil.shape,np.int32);mk[sil==0]=1
def seg(pts,l,r=6):
    cv2.polylines(mk,[np.array(pts,np.int32)],False,l,r)
seg([(380,200),(400,215)],2)                       # star
seg([(375,330),(440,330),(410,305)],3)             # tier1
seg([(320,440),(500,440)],4)                       # tier2
seg([(300,540),(530,545)],5)                       # tier3
seg([(260,640),(560,640)],6)                       # tier4
seg([(220,745),(640,745),(420,780)],7)             # tier5
seg([(385,850),(440,870)],8)                       # trunk
inner=cv2.erode(sil,np.ones((15,15),np.uint8))
mk[(sil>0)&(inner==0)&(mk==0)]=0
g=cv2.GaussianBlur(im,(3,3),0)
ws=cv2.watershed(g,mk.copy())
np.save('ws.npy',ws)
cols={2:(0,255,255),3:(0,0,255),4:(0,255,0),5:(255,0,0),6:(255,0,255),7:(255,255,0),8:(0,128,255)}
ov=im.copy()
for l,c in cols.items():
    cs,_=cv2.findContours((ws==l).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov,cs,-1,c,2)
cv2.imwrite('ws_ov.png',ov)
