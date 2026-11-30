from pathlib import Path
import subprocess

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
W, H = 1080, 1920
FPS = 24
START, STOP = 152, 318
cv2.setNumThreads(2)


def grayscale_small(img):
    return cv2.resize(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(W//2,H//2),interpolation=cv2.INTER_AREA)


src = cv2.VideoCapture(str(ROOT/"rua.mp4"))
src.set(cv2.CAP_PROP_POS_FRAMES,246)
ok, frame = src.read()
if not ok:
    raise RuntimeError("Não foi possível carregar o plano do asfalto")
template = grayscale_small(frame)
track_area = np.zeros_like(template)
track_area[758:928,8:W//2-8] = 255
points = cv2.goodFeaturesToTrack(template,mask=track_area,maxCorners=95,minDistance=13,
                                  qualityLevel=.014,blockSize=7)
paint = np.zeros((H,W),np.float32)
cv2.fillConvexPoly(paint,np.int32([[-60,1734],[1180,1616],[1180,1806],[-60,1978]]),1)
paint = cv2.GaussianBlur(paint,(0,0),4.8)
matte = np.float32([[1,0,0],[0,1,0]])
color = np.array((38,38,39),np.float32)
# Mild graduated exposure in the upper background keeps the close-up at night.
shadow = np.interp(np.arange(H),[0,280,710,1110,H],[.77,.81,.93,1,1]).astype(np.float32)
src.set(cv2.CAP_PROP_POS_FRAMES,START)
encoder = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24",
                            "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264",
                            "-threads","2","-preset","veryfast","-crf","17","-pix_fmt","yuv420p",
                            "-colorspace","bt709","-color_trc","bt709","-color_primaries","bt709",
                            str(ROOT/"oculos_na_faixa.mp4")],stdin=subprocess.PIPE)
for idx in range(START,STOP):
    ok, img = src.read()
    if not ok:
        raise RuntimeError(f"Quadro de asfalto indisponível: {idx}")
    t = idx / FPS
    a = np.clip((t-6.85)/.56,0,1)
    if a > 0:
        positions, good, _ = cv2.calcOpticalFlowPyrLK(template,grayscale_small(img),points,None,
                                                     winSize=(31,31),maxLevel=3)
        valid = good.ravel().astype(bool)
        if valid.sum() >= 12:
            trial, inlier = cv2.estimateAffinePartial2D(
                points[valid], positions[valid],method=cv2.RANSAC,ransacReprojThreshold=2.1)
            if (trial is not None and int(inlier.sum()) > 9 and .91 < np.linalg.norm(trial[0,:2]) < 1.12
                and np.linalg.norm(trial[:,2]) < 58):
                trial[:,2] *= 2
                matte = .84*matte+.16*trial
        marker = cv2.warpAffine(paint,matte,(W,H),borderMode=cv2.BORDER_REPLICATE)
        luma = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(np.float32)
        texture = (luma+11)/(cv2.GaussianBlur(luma,(0,0),4)+11)
        worn = np.clip((texture-.47)*1.5,0,1)
        wet = np.clip((luma-6)/33,.06,1)
        amount = a*marker*worn*wet
        out = img.astype(np.float32)*(1-a*(1-shadow[:,None,None]))
        img = np.uint8(np.clip(out+amount[:,:,None]*color[None,None,:],0,255))
    encoder.stdin.write(img.tobytes())
encoder.stdin.close()
if encoder.wait() != 0:
    raise RuntimeError("Falha ao codificar o acabamento do asfalto")
