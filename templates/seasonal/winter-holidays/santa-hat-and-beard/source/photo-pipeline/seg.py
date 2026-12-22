import cv2,numpy as np
im=cv2.imread('/mnt/user-data/uploads/8b29b0fe-image.png')
sil=cv2.imread('work/mask_all.png',0)
sil=cv2.morphologyEx(sil,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
inner=cv2.erode(sil,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
mk=np.zeros(sil.shape,np.int32)
mk[sil==0]=1   # background
# also stricter bg: far outside
def dot(pts,lab,r=18):
    for (x,y) in pts: cv2.circle(mk,(x,y),r,lab,-1)
dot([(480,800),(520,900),(450,700),(560,760)],2)      # plaid
dot([(800,720),(900,700),(760,650),(1000,780)],3)       # cuff
dot([(320,1130),(280,1160),(360,1100)],4)               # pom
dot([(620,1090),(800,1060),(1000,1090),(1100,1130)],5) # mustache
dot([(800,1450),(700,1500),(900,1500),(800,1350)],6)   # beard
mk[(sil>0)&(inner==0)&(mk==0)]=0
blur=cv2.GaussianBlur(im,(5,5),0)
ws=cv2.watershed(blur,mk.copy())
np.save('work/ws.npy',ws)
cols={2:(0,0,255),3:(0,255,0),4:(255,0,0),5:(0,255,255),6:(255,0,255)}
ov=im.copy()
for l,c in cols.items():
    mm=(ws==l).astype(np.uint8)
    cs,_=cv2.findContours(mm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov,cs,-1,c,4)
cv2.imwrite('work/ws_overlay.png',cv2.resize(ov[500:1950,100:1350],(900,1043)))
