# Split each still into foreground (subject) + inpainted background for 2.5D parallax. No downloaded models.
import cv2, numpy as np, glob, os
os.makedirs('layers', exist_ok=True)
# subject box per shot as fractions (x0, y0, x1, y1)
BOX = {
 'm01': (.08, .08, .95, .98), 'm02': (.0, .1, .7, .95), 'm03': (.1, .1, .62, .98), 'm04': (.15, .25, .85, .98),
 'm05': (.25, .3, .8, .9), 'm06': (.0, .25, .6, .98), 'm07': (.1, .2, .85, .98), 'm08': (.12, .2, .85, .98),
 'm09': (.15, .05, .85, .98), 'm10': (.3, .3, .7, .85), 'm11': (.2, .08, .8, .98), 'm12': (.22, .15, .78, .98),
 'm13': (.05, .2, .8, .98), 'm14': (.1, .2, .85, .98), 'm15': (.05, .15, .95, .98), 'm16': (.05, .15, .95, .98),
}
for f in sorted(glob.glob('sel/*.jpg')):
    k = os.path.basename(f)[:3]
    im = cv2.imread(f); H, W = im.shape[:2]
    s = 0.5; sm = cv2.resize(im, None, fx=s, fy=s)
    x0, y0, x1, y1 = BOX[k]
    rect = (int(x0 * W * s), int(y0 * H * s), int((x1 - x0) * W * s) - 1, int((y1 - y0) * H * s) - 1)
    mask = np.zeros(sm.shape[:2], np.uint8)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(sm, mask, rect, bgd, fgd, 4, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    # keep the largest component, smooth
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        big = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]); m = np.where(lab == big, 255, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = cv2.resize(m, (W, H))
    alpha = cv2.GaussianBlur(m, (0, 0), 3)
    hole = cv2.dilate(m, np.ones((31, 31), np.uint8))
    small = cv2.resize(im, None, fx=.5, fy=.5); hs = cv2.resize(hole, None, fx=.5, fy=.5)
    bg = cv2.inpaint(small, hs, 9, cv2.INPAINT_TELEA); bg = cv2.resize(bg, (W, H))
    bg = np.where(hole[..., None] > 0, cv2.GaussianBlur(bg, (0, 0), 4), im)
    cv2.imwrite(f'layers/{k}_bg.jpg', bg, [cv2.IMWRITE_JPEG_QUALITY, 92])
    fg = np.dstack([im, alpha]); cv2.imwrite(f'layers/{k}_fg.png', fg)
    print(k, round(float((m > 0).mean()), 2))
