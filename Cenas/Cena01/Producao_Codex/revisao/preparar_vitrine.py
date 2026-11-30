from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 24
SCENE = ROOT / "reflexo.mp4"
REFLECTION = range(87, 222)
CLEAR = range(195, 326)
cv2.setNumThreads(2)


def frame_at(video, t):
    video.set(cv2.CAP_PROP_POS_FRAMES, round(t * FPS))
    ok, frame = video.read()
    if not ok:
        raise RuntimeError(f"Quadro indisponível em {t:.3f} s")
    return frame


def half_gray(frame):
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.resize(image, (W//2,H//2), interpolation=cv2.INTER_AREA)


class GlassPane:
    def __init__(self, frame, dst_name, mask_start, mask_end):
        self.frame = frame
        self.source = half_gray(frame)
        self.last = np.float32([[1,0,0],[0,1,0]])
        self.folder = ROOT / "vfx" / dst_name
        self.folder.mkdir(parents=True, exist_ok=True)
        # Ignore the human figures. Track the shop frame and the reflected fixed streetlights.
        mask = np.zeros_like(self.source)
        mask[28:206,252:535] = 255
        mask[208:430,254:311] = 255
        mask[745:925,250:318] = 255
        self.points = cv2.goodFeaturesToTrack(self.source, maxCorners=175, qualityLevel=.012,
                                              minDistance=10, mask=mask, blockSize=7)
        ramp = np.clip((np.arange(W) - mask_start) / (mask_end - mask_start), 0, 1)
        ramp = ramp * ramp * (3-2*ramp)
        self.rgba = np.dstack((frame, np.tile(np.uint8(255*ramp), (H,1))))
        self.rgba[:, :mask_start, :3] = 0
        self.measures = []

    def emit(self, current, number):
        nxt, ok, _ = cv2.calcOpticalFlowPyrLK(self.source, current, self.points, None,
                                              winSize=(35,35), maxLevel=4)
        mask = ok.ravel().astype(bool)
        if mask.sum() >= 7:
            a, b = self.points[mask].reshape(-1, 2), nxt[mask].reshape(-1, 2)
            matrix, inliers = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC,
                                                         ransacReprojThreshold=2.3)
            if matrix is not None and int(inliers.sum()) >= 8:
                scale = np.linalg.norm(matrix[0,:2])
                if .94 <= scale <= 1.06 and np.linalg.norm(matrix[:,2]) < 42:
                    matrix[:,2] *= 2
                    self.last = matrix
                    self.measures.append((number,*matrix[:,2],scale,int(inliers.sum())))
        warped = cv2.warpAffine(self.rgba, self.last, (W,H), flags=cv2.INTER_LINEAR,
                                borderMode=cv2.BORDER_REPLICATE)
        if not cv2.imwrite(str(self.folder / f"{number:04d}.png"), warped,
                           [cv2.IMWRITE_PNG_COMPRESSION, 1]):
            raise RuntimeError(f"Falha ao salvar matte {number}")

    def report(self):
        a = np.array(self.measures)
        print(self.folder.name, "frames tracked", len(a), "shift x/y, scale, inliers",
              np.rint(a[:,1:].min(axis=0)*100)/100 if len(a) else [],
              np.rint(a[:,1:].max(axis=0)*100)/100 if len(a) else [], flush=True)


video = cv2.VideoCapture(str(SCENE))
wearing = GlassPane(frame_at(video, 3.5), "reflexo_com_oculos", 499, 570)
clear = GlassPane(frame_at(video, 10.65), "vidro_vazio", 490, 568)
video.set(cv2.CAP_PROP_POS_FRAMES, REFLECTION.start-1)
for frame in range(REFLECTION.start, CLEAR.stop):
    ok, im = video.read()
    if not ok:
        raise RuntimeError(f"Falha no quadro {frame}")
    gray = half_gray(im)
    if frame in REFLECTION:
        wearing.emit(gray, frame)
    if frame in CLEAR:
        clear.emit(gray, frame)
wearing.report()
clear.report()
