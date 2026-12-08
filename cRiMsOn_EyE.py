from __future__ import annotations
import math
import os
import time
from typing import Tuple
import numpy as np

COLS = 168
ROWS = 58
SS = 2
IMG_W, IMG_H = 1080.0, 619.0
RAMP_INK = np.array(list(" .,:;!/|\\~+-=?*#%@MW&8$"))

SKIN = (0.72, 0.57, 0.60)
HAIR = (0.62, 0.34, 0.32)
HAIR_L = (0.58, 0.31, 0.30)
HAIR_LN = (0.36, 0.18, 0.18)
INK = (0.02, 0.01, 0.01)
SCLERA = (0.78, 0.83, 0.87)
CREASE = (0.36, 0.24, 0.28)
BROW = (0.50, 0.28, 0.30)
BAND = (0.78, 0.64, 0.68)
PALE = (0.90, 0.80, 0.84)

U_X = [258, 330, 430, 520, 600, 680, 740, 800, 822]
U_Y = [250, 237, 228, 226, 232, 250, 282, 322, 340]
U_T = [6, 12, 18, 20, 18, 14, 10, 6, 4]
L_X = [258, 285, 320, 370, 430, 500, 560, 630, 700, 760, 810, 822]
L_Y = [252, 300, 345, 380, 402, 412, 414, 408, 394, 372, 345, 340]
B_X = [262, 300, 340, 400, 470, 540, 620, 700, 760, 820]
B_Y = [320, 385, 425, 450, 462, 466, 460, 442, 420, 392]

CREASE_PTS = [(262, 215), (330, 186), (420, 168), (520, 160), (620, 160), (710, 180), (790, 225), (835, 268)]
BROW_PTS = [(500, 8), (640, 20), (790, 45)]
LASH_X = [285, 305, 332, 362, 392, 425, 468, 508, 545, 590, 632, 682, 742]
LASH_LEN = [16, 20, 24, 22, 18, 24, 20, 16, 22, 18, 20, 16, 18]
LASH_UP = [((748, 290), (790, 330)), ((765, 300), (812, 345)), ((782, 305), (826, 338)),
           ((268, 262), (292, 272)), ((300, 258), (325, 268))]
STRANDS = [
    ((262, -5), (345, -5), (322, 262)),
    ((345, -5), (525, -5), (408, 318)),
    ((555, -5), (690, -5), (578, 278)),
    ((690, -5), (775, -5), (700, 288)),
    ((775, -5), (885, -5), (738, 338)),
    ((885, -5), (990, -5), (848, 332)),
    ((990, -5), (1090, -5), (1045, 358)),
]


def _smoothstep(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / (e1 - e0 + 1e-8), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t) 


def _hash_noise(x: np.ndarray, y: np.ndarray, seed: float = 0.0) -> np.ndarray:
    n = (
        np.sin(x * 2.3 + y * 3.1 + seed) * 0.45
        + np.cos(x * 5.7 - y * 4.9 + seed * 1.6) * 0.30
        + np.sin(x * 13.1 + y * 11.7 - seed * 2.1) * 0.15
        + np.cos(x * 27.3 - y * 23.9 + seed * 0.7) * 0.10
    )
    return 0.5 + 0.5 * n


def _seg_dist(X: np.ndarray, Y: np.ndarray, a, b) -> np.ndarray:
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / (dx * dx + dy * dy + 1e-6), 0.0, 1.0)
    return np.hypot(X - (a[0] + t * dx), Y - (a[1] + t * dy))


def _poly_dist(X: np.ndarray, Y: np.ndarray, pts) -> np.ndarray:
    d = _seg_dist(X, Y, pts[0], pts[1])
    for i in range(1, len(pts) - 1):
        d = np.minimum(d, _seg_dist(X, Y, pts[i], pts[i + 1]))
    return d


def _in_tri(X: np.ndarray, Y: np.ndarray, a, b, c) -> np.ndarray:
    def s(p, q):
        return (X - q[0]) * (p[1] - q[1]) - (p[0] - q[0]) * (Y - q[1])
    d1, d2, d3 = s(a, b), s(b, c), s(c, a)
    return ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))


def _paint(img: np.ndarray, mask: np.ndarray, col) -> np.ndarray:
    return np.where(mask[..., None], np.asarray(col, np.float32), img)


class CrimsonEyeEngine:
    def __init__(self, cols: int = COLS, rows: int = ROWS):
        self.cols = cols
        self.rows = rows
        self.W = cols * SS
        self.H = rows * SS
        px = ((np.arange(self.W, dtype=np.float32) + 0.5) / self.W * IMG_W).astype(np.float32)
        py = ((np.arange(self.H, dtype=np.float32) + 0.5) / self.H * IMG_H).astype(np.float32)
        self.X, self.Y = np.meshgrid(px, py)
        self.px = px[None, :]
        self.Uc = np.interp(px, U_X, U_Y).astype(np.float32)[None, :]
        self.Tc = np.interp(px, U_X, U_T).astype(np.float32)[None, :]
        self.Lc = np.interp(px, L_X, L_Y).astype(np.float32)[None, :]
        self.in_x = (self.px >= 258.0) & (self.px <= 822.0)
        rng = np.random.default_rng(666)
        self.grain = rng.uniform(-0.06, 0.06, (rows, cols)).astype(np.float32)
        self._build_static()
        self.yaw = 0.0
        self.pitch = 0.0
        self.vyaw = 0.0
        self.vpitch = 0.0
        self.pupil_scale = 1.0
        self.openness = 0.72
        self.blink_timer = 0.0

    def _build_static(self) -> None:
        X, Y, px, Lc = self.X, self.Y, self.px, self.Lc
        base = np.empty((self.H, self.W, 3), np.float32)
        base[:] = SKIN
        base += (0.05 * np.clip(1.0 - Y / 300.0, 0.0, 1.0))[..., None]
        in_b = (px >= 262.0) & (px <= 820.0)
        Bc = np.interp(px[0], B_X, B_Y).astype(np.float32)[None, :]
        base = _paint(base, in_b & (Y > Lc) & (Y < Bc), BAND)
        base = _paint(base, in_b & (np.abs(Y - Bc) < 2.4), PALE)
        base = _paint(base, _poly_dist(X, Y, CREASE_PTS) < 3.0, CREASE)
        base = _paint(base, _poly_dist(X, Y, BROW_PTS) < 5.0, BROW)
        ink = np.zeros(X.shape, bool)
        for x, ln in zip(LASH_X, LASH_LEN):
            y0 = float(np.interp(x, L_X, L_Y)) + 6.0
            ink |= _seg_dist(X, Y, (x, y0), (x - 7.0, y0 + ln)) < 2.2
        for a, b in LASH_UP:
            ink |= _seg_dist(X, Y, a, b) < 3.0
        self.base = _paint(base, ink, INK)
        self.lower_line = self.in_x & (np.abs(Y - Lc) < 2.8)

        alpha = X < 255.0
        rgb = np.empty((self.H, self.W, 3), np.float32)
        rgb[:] = HAIR_L
        for x0, y0 in ((22.0, 230.0), (148.0, 0.0), (182.0, 0.0)):
            rgb = _paint(rgb, (np.abs(X - x0) < 2.5) & (Y > y0), HAIR_LN)
        outline = np.abs(X - 252.0) < 3.5
        for tl, tr, tip in STRANDS:
            tri = _in_tri(X, Y, tl, tr, tip)
            rgb = _paint(rgb, tri, HAIR)
            for f in (0.33, 0.66):
                p = (tl[0] + f * (tr[0] - tl[0]), tl[1] + f * (tr[1] - tl[1]))
                rgb = _paint(rgb, tri & (_seg_dist(X, Y, tip, p) < 2.2), HAIR_LN)
            alpha |= tri
            outline |= (_seg_dist(X, Y, tip, tl) < 3.5) | (_seg_dist(X, Y, tip, tr) < 3.5)
        alpha |= outline
        self.h_rgb = _paint(rgb, outline, INK)
        self.h_alpha = alpha[..., None]

    def step_physics(self, dt: float, target_mx: float, target_my: float, t: float,
                     click_intensity: float = 0.0, manual_blink: float = 0.0) -> Tuple[float, float, float, float, float]:
        sacc_x = 0.014 * math.sin(t * 7.3) + 0.008 * math.cos(t * 17.1)
        sacc_y = 0.010 * math.cos(t * 6.1) + 0.006 * math.sin(t * 14.9)
        des_yaw = float(np.clip(target_mx * 0.56 + sacc_x, -0.62, 0.62))
        des_pitch = float(np.clip(target_my * 0.44 + sacc_y, -0.46, 0.46))
        stiffness = 78.0
        damping = 14.5
        self.vyaw += ((des_yaw - self.yaw) * stiffness - self.vyaw * damping) * dt
        self.vpitch += ((des_pitch - self.pitch) * stiffness - self.vpitch * damping) * dt
        self.yaw += self.vyaw * dt
        self.pitch += self.vpitch * dt
        dist_center = math.hypot(target_mx, target_my)
        proximity = float(np.clip(1.0 - dist_center / 0.85, 0.0, 1.0))
        threat = float(np.clip(proximity * 0.85 + click_intensity * 0.9, 0.0, 1.2))
        des_pupil = 1.12 - 0.46 * proximity - 0.25 * click_intensity
        self.pupil_scale += (des_pupil - self.pupil_scale) * min(1.0, dt * 11.0)
        base_open = 0.72 - 0.14 * click_intensity - 0.06 * proximity
        lid_open = float(np.clip(base_open * (1.0 - manual_blink), 0.02, 0.88))
        return self.yaw, self.pitch, self.pupil_scale, lid_open, threat

    def render_frame(self, t: float, yaw: float, pitch: float, pupil_scale: float,
                     lid_open: float, threat: float, glitch: float = 0.0) -> Tuple[np.ndarray, np.ndarray]:
        X, Y, Lc = self.X, self.Y, self.Lc
        o = float(np.clip(lid_open / 0.72, 0.02, 1.2))
        Ue = Lc - (Lc - self.Uc) * o + pitch * 22.0
        Te = self.Tc * (0.5 + 0.5 * min(o, 1.0))
        opening = self.in_x & (Y > Ue + Te * 0.5) & (Y < Lc)
        lid = self.in_x & (np.abs(Y - Ue) <= Te * 0.5) & (Y <= Lc + 3.0)

        cx = 556.0 + yaw * 150.0
        cy = 284.0 + pitch * 100.0
        dx, dy = X - cx, Y - cy
        d = np.hypot(dx, dy)
        ang = np.arctan2(dy, dx)
        k = 1.0 + 0.5 * (pupil_scale - 1.12)
        wob = (2.6 * np.sin(3.0 * ang + 1.1) + 1.8 * np.sin(5.0 * ang + 0.4) + 1.1 * np.sin(9.0 * ang + 2.0)
               + 2.0 * (_hash_noise(ang * 2.0, d * 0.04, 2.2) - 0.5))
        dd = d + wob
        mark = (np.abs(dd - 22.0 * k) < 4.2) | (np.abs(dd - 50.0 * k) < 4.4) | (np.abs(dd - 86.0 * k) < 4.8) | (dd < 9.0 * k)
        in_iris = d < 124.0
        edge = d >= 111.0
        rim = _smoothstep(75.0, 118.0, d)
        ir_r = 0.98 - 0.10 * rim
        ir_g = 0.80 - 0.20 * threat - 0.22 * rim
        ir_b = 0.27 - 0.10 * rim
        e_r = np.where(in_iris, np.where(edge, 0.03, np.where(mark, 0.90, ir_r)), SCLERA[0])
        e_g = np.where(in_iris, np.where(edge, 0.02, np.where(mark, 0.25, ir_g)), SCLERA[1])
        e_b = np.where(in_iris, np.where(edge, 0.02, np.where(mark, 0.09, ir_b)), SCLERA[2])
        eye = np.stack((e_r, e_g, e_b), axis=-1)

        scene = np.where(opening[..., None], eye, self.base)
        scene = np.where((lid | self.lower_line)[..., None], np.asarray(INK, np.float32), scene)
        scene = np.where(self.h_alpha, self.h_rgb, scene)
        down = scene.reshape(self.rows, SS, self.cols, SS, 3).mean(axis=(1, 3))
        out_r = np.ascontiguousarray(down[:, :, 0])
        out_g = np.ascontiguousarray(down[:, :, 1])
        out_b = np.ascontiguousarray(down[:, :, 2])

        if glitch > 0.05:
            rng = np.random.default_rng(int(t * 48))
            for _ in range(int(6 + glitch * 16)):
                rr = int(rng.integers(3, self.rows - 3))
                sh = int(rng.integers(-16, 17))
                out_r[rr] = np.roll(out_r[rr], sh)
                out_g[rr] = np.roll(out_g[rr], sh)
                out_b[rr] = np.roll(out_b[rr], sh)
                if rr % 3 == 0:
                    out_r[rr] = np.clip(out_r[rr] + 0.50 * glitch, 0.0, 1.0)
            out_r = np.roll(out_r, 3, axis=1)

        lum = 0.30 * out_r + 0.59 * out_g + 0.11 * out_b
        density = np.clip(lum + self.grain * 0.15, 0.0, 1.0)
        vis = density > 0.10
        idx = np.clip((density * (len(RAMP_INK) - 1)).astype(np.int32), 0, len(RAMP_INK) - 1)
        chars = np.where(vis, RAMP_INK[idx], " ")
        colors = np.zeros((self.rows, self.cols, 3), dtype=np.uint8)
        colors[:, :, 0] = np.where(vis, np.clip(out_r * 255.0, 0, 255).astype(np.uint8), 0)
        colors[:, :, 1] = np.where(vis, np.clip(out_g * 255.0, 0, 255).astype(np.uint8), 0)
        colors[:, :, 2] = np.where(vis, np.clip(out_b * 255.0, 0, 255).astype(np.uint8), 0)
        return chars, colors


def run_interactive() -> None:
    import pygame
    pygame.init()
    cell_w, cell_h = 6, 10
    win_w, win_h = COLS * cell_w, ROWS * cell_h
    screen = pygame.display.set_mode((win_w, win_h))
    pygame.display.set_caption("Eye - @YO4RU")
    font_path = r"C:\Windows\Fonts\consolab.ttf"
    if not os.path.exists(font_path):
        font_path = pygame.font.match_font("consolas") or pygame.font.get_default_font()
    font = pygame.font.Font(font_path, 10)
    glyph_cache: dict[tuple[str, tuple[int, int, int]], pygame.Surface] = {}
    engine = CrimsonEyeEngine(cols=COLS, rows=ROWS)
    clock = pygame.time.Clock()
    t0 = time.perf_counter()
    next_blink = 3.2
    blink_t = -1.0
    click_pulse = 0.0
    glitch_pulse = 0.0
    running = True
    while running:
        dt = min(0.05, clock.tick(60) / 1000.0)
        t = time.perf_counter() - t0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_SPACE:
                    blink_t = 0.0
                elif ev.key == pygame.K_g:
                    glitch_pulse = 1.0
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                blink_t = 0.0
                click_pulse = 1.0
                glitch_pulse = 0.85
        if t > next_blink and blink_t < 0:
            blink_t = 0.0
            next_blink = t + 3.4 + (math.sin(t * 2.1) + 1.0) * 1.3
        manual_blink = 0.0
        if blink_t >= 0:
            blink_t += dt
            if blink_t < 0.24:
                manual_blink = math.sin((blink_t / 0.24) * math.pi)
            else:
                blink_t = -1.0
        click_pulse = max(0.0, click_pulse - dt * 2.2)
        glitch_pulse = max(0.0, glitch_pulse - dt * 3.5)
        mx_px, my_px = pygame.mouse.get_pos()
        mx = (mx_px / win_w) * 2.0 - 1.0
        my = (my_px / win_h) * 2.0 - 1.0
        yaw, pitch, p_sc, lid, threat = engine.step_physics(dt, mx, my, t, click_pulse, manual_blink)
        chars, colors = engine.render_frame(t, yaw, pitch, p_sc, lid, threat, glitch=glitch_pulse)
        screen.fill((3, 3, 4))
        for r in range(ROWS):
            y = r * cell_h
            rc, rcol = chars[r], colors[r]
            for c in range(COLS):
                ch = str(rc[c])
                if ch == " ":
                    continue
                q = (int(rcol[c, 0]) & 0xF0, int(rcol[c, 1]) & 0xF0, int(rcol[c, 2]) & 0xF0)
                key = (ch, q)
                surf = glyph_cache.get(key)
                if surf is None:
                    surf = font.render(ch, True, q)
                    glyph_cache[key] = surf
                screen.blit(surf, (c * cell_w, y))
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    run_interactive()
