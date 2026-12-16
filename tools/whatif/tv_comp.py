# Key the landscape game feed (GTS) onto the green TV screen of GTR, frame by frame, and split the result into
# the plan shots GT_06 / GT_07 / GT_08.  usage: python3 tv_comp.py <workdir>
# Screen corners come from the same camera maths as gta_shots.GTR (exact even when the screen overfills the frame);
# the green mask decides where the screen is actually visible (so the kid's head in front of it stays).
import os, sys, json, glob
import numpy as np, cv2

FPS = 24; W, H = 540, 960; LENS = 30.0
DUR = 8.15; TP = 1.55

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def cam(t):
    k = ease(t / TP); k2 = ease((t - TP) / max(0.1, DUR - TP))
    C = np.array([0.0, 1.95 + (-7.6 - 1.95) * k + 0.9 * k2, 3.4 + 0.5 * k]); T = np.array([0.0, 4.5, 3.4 - 0.55 * k])
    f = T - C; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    return C, f, r, u

def corners(t):
    C, f, r, u = cam(t); fpx = LENS / 36.0 * H; y = 4.45
    out = []
    for X, Z in ((-3.0, 3.4 + 1.6875), (3.0, 3.4 + 1.6875), (3.0, 3.4 - 1.6875), (-3.0, 3.4 - 1.6875)):   # tl tr br bl
        d = np.array([X, y, Z]) - C; xc, yc, zc = d @ r, d @ u, d @ f
        out.append((W / 2 + fpx * xc / zc, H / 2 - fpx * yc / zc))
    return np.float32(out)

def hud(im):
    """a generic open-world game HUD (our own): minimap + bars bottom-left, money + clock top-right."""
    o = im.copy(); h, w = o.shape[:2]; cx, cy, R = 92, h - 108, 66
    cv2.circle(o, (cx, cy), R, (45, 45, 48), -1, cv2.LINE_AA)
    for a, b in (((cx - R, cy + 10), (cx + R, cy - 5)), ((cx - 15, cy - R), (cx + 8, cy + R)), ((cx - R, cy - 35), (cx + 30, cy + R))):
        cv2.line(o, a, b, (150, 150, 155), 6, cv2.LINE_AA)
    o = cv2.addWeighted(o, 0.85, im, 0.15, 0)
    cv2.circle(o, (cx, cy), R, (255, 255, 255), 3, cv2.LINE_AA)
    cv2.fillPoly(o, [np.array([[cx, cy - 13], [cx + 10, cy + 11], [cx, cy + 5], [cx - 10, cy + 11]], np.int32)], (255, 255, 255), cv2.LINE_AA)
    cv2.rectangle(o, (cx - R, cy + R + 12), (cx + R, cy + R + 22), (40, 40, 40), -1); cv2.rectangle(o, (cx - R, cy + R + 12), (cx + R - 18, cy + R + 22), (70, 200, 90), -1)
    for txt, y, sc in (("$1,250,000", 52, 1.15), ("12:00", 92, 0.8)):
        (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_DUPLEX, sc, 2)
        cv2.putText(o, txt, (w - tw - 28, y), cv2.FONT_HERSHEY_DUPLEX, sc, (0, 0, 0), 7, cv2.LINE_AA)
        cv2.putText(o, txt, (w - tw - 28, y), cv2.FONT_HERSHEY_DUPLEX, sc, (120, 230, 140) if "$" in txt else (255, 255, 255), 2, cv2.LINE_AA)
    return o

def key_alpha(im):
    b, g, r = [c.astype(np.int16) for c in cv2.split(im)]
    a = np.clip((g - np.maximum(r, b) - 40) * 4, 0, 255).astype(np.uint8)
    return cv2.GaussianBlur(a, (3, 3), 0)

def comp(im, s, t):
    s = cv2.convertScaleAbs(hud(s), alpha=1.05, beta=6)                              # screens look a touch brighter
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [s.shape[1], 0], [s.shape[1], s.shape[0]], [0, s.shape[0]]]), corners(t))
    warped = cv2.warpPerspective(s, M, (W, H), flags=cv2.INTER_LINEAR)
    a = key_alpha(im); a3 = cv2.merge([a, a, a])
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); im2 = im.copy(); edge = (a > 0) & (a < 250)
    im2[edge] = cv2.merge([g, g, g])[edge]                                            # kill green fringe on edges
    return cv2.add(cv2.multiply(warped, a3, scale=1 / 255), cv2.multiply(im2, cv2.bitwise_not(a3), scale=1 / 255))

if __name__ == '__main__':
  WD = sys.argv[1]
  src = sorted(glob.glob(f'{WD}/fr/GTS/f_*.jpg')); room = sorted(glob.glob(f'{WD}/fr/GTR/f_*.jpg'))
  plan = {p['shot']: p['dur'] for p in json.load(open(f'{WD}/plan.json'))}
  n = len(room); cut1 = int(round(plan['GT_06'] * FPS)); cut2 = cut1 + int(round(plan['GT_07'] * FPS))
  for d in ('GT_06', 'GT_07', 'GT_08'): os.makedirs(f'{WD}/fr/{d}', exist_ok=True)
  for i in range(n):
      t = i / FPS; out = comp(cv2.imread(room[i]), cv2.imread(src[min(i, len(src) - 1)]), t)
      shot, j = ('GT_06', i + 1) if i < cut1 else (('GT_07', i - cut1 + 1) if i < cut2 else ('GT_08', i - cut2 + 1))
      cv2.imwrite(f'{WD}/fr/{shot}/f_{j:04d}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 95])
  print('frames', n, 'cuts', cut1, cut2)
