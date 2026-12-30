import cv2, numpy as np, os
os.makedirs('../docs/m', exist_ok=True)
import shutil; shutil.copy('t/0.webp','../docs/m/0.webp')
for z,nx,ny in ((1,4,3),(2,8,6),(3,16,12)):
    for J in range((ny+1)//2):
        for I in range((nx+1)//2):
            rows=[]
            for j in (2*J,2*J+1):
                if j>=ny: continue
                rows.append(np.hstack([cv2.imread(f't/{z}_{i}_{j}.webp') for i in (2*I,2*I+1)]))
            cv2.imwrite(f'../docs/m/{z}_{I}_{J}.webp',np.vstack(rows),[cv2.IMWRITE_WEBP_QUALITY,84])
