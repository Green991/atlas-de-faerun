import cv2, numpy as np, os, render, time
D = render.setup()
S, T = 2.0, 1000
os.makedirs('t', exist_ok=True)
nx, ny = 16, 12
lv1 = np.zeros((12*500, 16*500, 3), np.uint8)
t = time.time()
for j in range(ny):
    for i in range(nx):
        h = min(T, int(render.H*S) - j*T)
        im = render.tile(D, i*T/S, j*T/S, T, h, S)[..., ::-1]
        cv2.imwrite(f't/3_{i}_{j}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 80])
        hh = h//2
        lv1[j*500:j*500+hh, i*500:i*500+500] = cv2.resize(im, (500, hh), interpolation=cv2.INTER_AREA)
    print(j, time.time()-t, flush=True)
full = lv1[:render.H]
for z in (2, 1, 0):
    H, W = full.shape[:2]
    if z == 0:
        cv2.imwrite('t/0.webp', full, [cv2.IMWRITE_WEBP_QUALITY, 84]); break
    for j in range(-(-H//T)):
        for i in range(-(-W//T)):
            cv2.imwrite(f't/{z}_{i}_{j}.webp', full[j*T:j*T+T, i*T:i*T+T], [cv2.IMWRITE_WEBP_QUALITY, 82])
    full = cv2.resize(full, (W//2, H//2), interpolation=cv2.INTER_AREA)
print('fin', full.shape)
