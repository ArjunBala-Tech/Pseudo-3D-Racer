import pygame
import sys
import os
import math
import random
import datetime
import asyncio

pygame.init()
try:
    pygame.mixer.init()
    _MIXER_OK = True
except Exception:
    _MIXER_OK = False

SW = 800
SH = 600
screen = pygame.display.set_mode((SW, SH))
pygame.display.set_caption("Arjun is Late to School")
clock = pygame.time.Clock()

def log_error(msg):
    try:
        with open("crash.txt", "a") as f:
            f.write(f"[{datetime.datetime.now()}] {msg}\n")
    except:
        pass

try:
    f_title = pygame.font.SysFont("Impact", 74)
    f_big   = pygame.font.SysFont("Impact", 60)
    f_med   = pygame.font.SysFont("Impact", 45)
    f_ui    = pygame.font.SysFont("Trebuchet MS", 28, bold=True)
    f_small = pygame.font.SysFont("Trebuchet MS", 20, bold=True)
except Exception as e:
    log_error(f"Font load failed: {e}")
    f_title = pygame.font.SysFont("Arial", 74, bold=True)
    f_big   = pygame.font.SysFont("Arial", 60, bold=True)
    f_med   = pygame.font.SysFont("Arial", 45, bold=True)
    f_ui    = pygame.font.SysFont("Arial", 28, bold=True)
    f_small = pygame.font.SysFont("Arial", 20, bold=True)

SKY      = (135, 206, 235)
SKY_RAIN = (100, 110, 120)
GRASS_D  = (34, 139, 34)
GRASS_L  = (50, 180, 50)
ROAD_A   = (50, 50, 50)
ROAD_B   = (60, 60, 60)
WHITE    = (255, 255, 255)
BLACK    = (0, 0, 0)
RED      = (255, 50, 50)
RED_LITE = (255, 100, 100)
YELLOW   = (255, 220, 0)
GREEN    = (50, 255, 50)
CYAN     = (0, 200, 255)
ORANGE   = (255, 140, 0)
RAINDROP = (175, 195, 215)

BRICK    = (180, 70, 60)
BRICK_D  = (140, 50, 40)
CONCRETE = (200, 200, 200)
GLASS    = (130, 200, 240)
SHINGLE  = (60, 60, 60)
WOOD     = (101, 67, 33)

LEVEL_LEN = 30000.0
LANES     = [-2, -1, 0, 1, 2]
DEF_HIT_W = 380

car_widths = {
    "bmw.png": 500, "civic.png": 350, "corolla.png": 300,
    "f150.png": 500, "golf.png": 300, "silver.png": 600,
    "mx-5.png": 300, "subaru.png": 300, "jetta.png": 300,
    "tesla.png": 300, "dom.png": 350
}

TIME_LIMIT = 60

speed      = 0.0
max_speed  = 15.0
accel      = 0.025
brake      = 0.2
drag       = 0.015

cam_x      = 0.0
yaw        = 0.0
lat_vel    = 0.0
steer_sens = 0.18
max_steer  = 25.0
grip       = 0.2
drift_mult = 6.5

started    = False
dist       = 0
horizon_y  = SH // 2
tardy      = False
crashed    = False
axle_gone  = False
zapped     = False
won        = False
t_start    = 0
t_elapsed  = 0.0
t_left     = TIME_LIMIT
win_time   = 0.0
near_miss_frames = 0

traffic  = []
scenery  = []
potholes = []

on_menu    = True
boot_anim  = False
boot_ticks = 0

fog_on     = False
fog_ticks  = 0
fog_layer  = pygame.Surface((SW, SH), pygame.SRCALPHA)
rain_on    = False
rain_ticks = 0
raindrops  = []
weather_locked = "none"

lightning_list  = []
strobe_ticks    = 0
got_zapped      = False

rival_active   = False
rival_ticks    = 0
rival_car      = None
rival_used     = False

ending_active = False
ending_ticks  = 0
school_pan    = 0
player_pan    = 0

class _DummyChannel:
    def play(self, *a, **k): pass
    def stop(self, *a, **k): pass
    def fadeout(self, *a, **k): pass
    def get_busy(self): return False

if _MIXER_OK:
    ch_engine  = pygame.mixer.Channel(0)
    ch_start   = pygame.mixer.Channel(1)
    ch_tires   = pygame.mixer.Channel(2)
    ch_crash   = pygame.mixer.Channel(3)
    ch_voice   = pygame.mixer.Channel(4)
else:
    ch_engine = ch_start = ch_tires = ch_crash = ch_voice = _DummyChannel()

# pre-bake vignette
vignette = pygame.Surface((SW, SH), pygame.SRCALPHA)
for vy in range(SH):
    for vx in range(SW):
        d = math.hypot(vx - SW/2, vy - SH/2)
        mx = math.hypot(SW/2, SH/2)
        a = min(200, int(255 * (d / mx) ** 2.5))
        vignette.set_at((vx, vy), (0, 0, 0, a))


class Scenery:
    def __init__(self, z, x):
        self.z = z
        self.x = x
        self.kind = random.choice(["tree", "tree", "pine", "house", "house", "shop", "building"])

        if self.kind == "building":
            self.w = random.randint(1000, 1600)
            self.h = random.randint(2000, 3500)
            self.color = random.choice([(130, 130, 130), (50, 60, 70), (160, 60, 50)])
        elif self.kind == "house":
            self.w = random.randint(600, 900)
            self.h = random.randint(500, 800)
            self.color = random.choice([(240, 230, 210), (200, 220, 230), (230, 210, 200), (250, 250, 240)])
            self.roof = random.choice([(80, 50, 40), (60, 60, 60), (100, 40, 30)])
        elif self.kind == "shop":
            self.w = random.randint(800, 1200)
            self.h = random.randint(600, 900)
            self.color = random.choice([(180, 170, 160), (150, 100, 80), (200, 190, 180)])
            self.awning = random.choice([RED, (50, 100, 200), (50, 200, 100)])
        elif self.kind in ["tree", "pine"]:
            self.w = random.randint(500, 800)
            self.h = random.randint(900, 1500)
            self.color = random.choice([(34, 139, 34), (40, 120, 40), (20, 100, 20)])


class Car:
    def __init__(self, lane, tex_list, custom=None):
        self.lane = lane
        self.x    = float(lane)
        self.z    = 120.0
        self.vel  = random.uniform(0.5, 5.5)
        self.near = False

        if custom:
            self.img   = custom["img"]
            self.hit_w = custom["carwidth"]
            self.vel   = custom.get("speed", self.vel)
        elif tex_list:
            pick       = random.choice(tex_list)
            self.img   = pick["img"]
            self.hit_w = pick["carwidth"]
        else:
            self.img   = None
            self.hit_w = DEF_HIT_W

        self.target_lane    = lane
        self.changing_lanes = False
        self.is_rival       = (custom is not None and custom.get("name") == "Dom")
        self.rival_state    = "talking"


class Pothole:
    def __init__(self, lane, z=120.0):
        self.x    = float(lane)
        self.z    = z
        # FIX 1: wider base size so pothole spans lane markers
        self.size = random.randint(420, 560)
        self.hit  = False


def draw_text(surf, text, font, color, outline, x, y, center=False):
    rendered = font.render(text, True, color)
    if center:
        x -= rendered.get_width() // 2
        y -= rendered.get_height() // 2
    for ox in [-2, -1, 0, 1, 2]:
        for oy in [-2, -1, 0, 1, 2]:
            if ox == 0 and oy == 0:
                continue
            shadow = font.render(text, True, outline)
            surf.blit(shadow, (x + ox, y + oy))
    surf.blit(rendered, (x, y))


def load_assets():
    here   = os.path.dirname(os.path.abspath(__file__))
    assets = os.path.join(here, "assets")

    player_img = None
    try:
        raw = pygame.image.load(os.path.join(assets, "bmw.png")).convert_alpha()
        r   = raw.get_width() / raw.get_height()
        w   = car_widths.get("bmw.png", DEF_HIT_W)
        player_img = pygame.transform.scale(raw, (w, int(w / r)))
    except Exception as e:
        log_error(f"Player sprite missing: {e}")

    traffic_imgs = []
    cars = ["civic.png", "corolla.png", "f150.png", "golf.png", "silver.png", "mx-5.png", "subaru.png", "jetta.png", "tesla.png"]
    for name in cars:
        try:
            raw = pygame.image.load(os.path.join(assets, name)).convert_alpha()
            w   = car_widths.get(name, DEF_HIT_W)
            traffic_imgs.append({"img": raw, "carwidth": w})
        except Exception as e:
            log_error(f"Traffic sprite {name} failed: {e}")

    dom_img = None
    try:
        raw    = pygame.image.load(os.path.join(assets, "dom.png")).convert_alpha()
        w      = car_widths.get("dom.png", 350)
        dom_img = {"img": raw, "carwidth": w, "name": "Dom"}
    except:
        pass

    def load_sfx(name):
        if not _MIXER_OK:
            return None
        for ext in ["wav", "mp3", "ogg"]:
            try:
                return pygame.mixer.Sound(os.path.join(assets, f"{name}.{ext}"))
            except:
                pass
        log_error(f"Sound {name} not found")
        return None

    return (player_img, traffic_imgs, dom_img,
            load_sfx("zoom"), load_sfx("start"), load_sfx("screech"),
            load_sfx("crash"), load_sfx("sonion"), load_sfx("pop"))


def draw_menu():
    for y in range(SH):
        v = int(10 + (y / SH) * 30)
        pygame.draw.line(screen, (10, v, v + 20), (0, y), (SW, y))

    draw_text(screen, "ARJUN IS LATE",    f_title, WHITE,    BLACK, SW//2, 100, center=True)
    draw_text(screen, "TO SCHOOL",        f_title, YELLOW,   BLACK, SW//2, 170, center=True)
    draw_text(screen, "One more tardy = no exemption.", f_ui, WHITE, BLACK, SW//2, 260, center=True)
    draw_text(screen, "Get there before the bell rings!", f_small, CONCRETE, BLACK, SW//2, 290, center=True)
    draw_text(screen, "CONTROLS",                       f_ui, YELLOW, BLACK, SW//2, 360, center=True)
    draw_text(screen, "W : Accelerate  |  S : Slow Down", f_small, WHITE, BLACK, SW//2, 395, center=True)
    draw_text(screen, "A : Turn Left  |  D : Turn Right",  f_small, WHITE, BLACK, SW//2, 425, center=True)
    draw_text(screen, "E : Start Engine  |  R : Quick Restart", f_small, WHITE, BLACK, SW//2, 455, center=True)

    if (pygame.time.get_ticks() // 300) % 2 == 0:
        draw_text(screen, "[ PRESS SPACE TO BEGIN ]", f_ui, GREEN, BLACK, SW//2, 530, center=True)


def draw_road(z_pos, cam_offset):
    screen.fill(SKY_RAIN if rain_on else SKY, (0, 0, SW, horizon_y))

    dist_left = LEVEL_LEN - z_pos
    hor_y = horizon_y
    if dist_left < 3000:
        r = (3000 - dist_left) / 3000
        hor_y = int(horizon_y + r * (SH - horizon_y) * 0.85)

    for sy in range(SH - 1, horizon_y, -1):
        if sy < hor_y:
            pygame.draw.line(screen, GRASS_L, (0, sy), (SW, sy))
            continue

        scale = (sy - horizon_y) / (SH - horizon_y)
        if scale <= 0:
            continue

        lane_px  = 950 * scale + 70
        fx       = (SW // 2) - (cam_offset * scale)
        checker  = (int(z_pos + (3.5 / scale)) % 2 == 0)

        pygame.draw.line(screen, GRASS_L if checker else GRASS_D, (0, sy), (SW, sy))
        pygame.draw.line(screen, ROAD_A if checker else ROAD_B, (int(fx - lane_px), sy), (int(fx + lane_px), sy))

        rumble = RED if checker else WHITE
        pygame.draw.line(screen, rumble, (int(fx - lane_px - 5*scale), sy), (int(fx - lane_px), sy))
        pygame.draw.line(screen, rumble, (int(fx + lane_px), sy), (int(fx + lane_px + 5*scale), sy))

        if checker:
            step = (lane_px * 2) / 5
            for i in range(1, 5):
                lx = (fx - lane_px) + (i * step)
                pygame.draw.line(screen, WHITE, (int(lx - 3*scale), sy), (int(lx + 3*scale), sy))


def draw_school(cam_offset):
    global dist, school_pan, ending_active

    d_left = LEVEL_LEN - dist
    threshold = 1500
    if d_left > threshold and not ending_active:
        return

    if ending_active:
        gs = 1.0 + (school_pan * 0.005)
        gy = horizon_y + int(school_pan * 0.4)
    else:
        r  = max(0, (threshold - d_left) / threshold)
        gs = r * 1.5
        gy = int(horizon_y + (r * 80))

    shift   = cam_offset * (0.08 * gs)
    bx      = (SW // 2) - shift

    if gy > horizon_y + 150:
        gy = horizon_y + 150

    ww, wh = int(250 * gs), int(120 * gs)
    mw, mh = int(180 * gs), int(200 * gs)

    pygame.draw.rect(screen, BRICK_D, (bx - ww - mw//2, gy - wh, ww, wh))
    pygame.draw.rect(screen, BRICK_D, (bx + mw//2, gy - wh, ww, wh))

    gw, gh = int(20 * gs), int(35 * gs)
    for i in range(5):
        lx = bx - ww - mw//2 + int(20*gs) + (i * int(45*gs))
        rx = bx + mw//2 + int(20*gs) + (i * int(45*gs))
        pygame.draw.rect(screen, GLASS, (lx, gy - wh + int(20*gs), gw, gh))
        pygame.draw.rect(screen, GLASS, (lx, gy - wh + int(65*gs), gw, gh))
        pygame.draw.rect(screen, GLASS, (rx, gy - wh + int(20*gs), gw, gh))
        pygame.draw.rect(screen, GLASS, (rx, gy - wh + int(65*gs), gw, gh))

    ax, ay = bx - mw//2, gy - mh
    pygame.draw.rect(screen, BRICK, (ax, ay, mw, mh))
    pygame.draw.polygon(screen, SHINGLE, [
        (ax - int(10*gs), ay),
        (ax + mw + int(10*gs), ay),
        (bx, ay - int(80*gs))
    ])

    cr = int(25 * gs)
    cx, cy = int(bx), ay + int(40*gs)
    pygame.draw.circle(screen, WHITE, (cx, cy), cr)
    pygame.draw.circle(screen, BLACK, (cx, cy), cr, max(1, int(2*gs)))
    pygame.draw.line(screen, BLACK, (cx, cy), (cx, ay + int(25*gs)), max(1, int(2*gs)))
    pygame.draw.line(screen, BLACK, (cx, cy), (cx + int(10*gs), cy), max(1, int(2*gs)))

    dw, dh = int(60 * gs), int(70 * gs)
    pygame.draw.rect(screen, (70, 40, 30), (bx - dw//2, gy - dh, dw, dh))

    pw = int(15 * gs)
    pygame.draw.rect(screen, CONCRETE, (bx - dw//2 - pw*2, gy - dh - int(20*gs), pw, dh + int(20*gs)))
    pygame.draw.rect(screen, CONCRETE, (bx + dw//2 + pw,   gy - dh - int(20*gs), pw, dh + int(20*gs)))
    pygame.draw.polygon(screen, CONCRETE, [
        (bx - dw//2 - pw*3, gy - dh - int(20*gs)),
        (bx + dw//2 + pw*2, gy - dh - int(20*gs)),
        (bx, gy - dh - int(50*gs))
    ])

    fsign = pygame.font.SysFont("Impact", max(10, int(22 * gs)))
    draw_text(screen, "HIGH SCHOOL", fsign, YELLOW, BLACK, bx, ay + int(80*gs), center=True)


def draw_entities(cam_offset):
    pool = traffic + scenery + potholes
    pool.sort(key=lambda e: e.z, reverse=True)

    for e in pool:
        if e.z < 1.0:
            continue
        sc    = 2.0 / e.z
        sy    = int(horizon_y + sc * (SH - horizon_y))

        if sy > SH + 250 or sc <= 0:
            continue

        lw  = 950 * sc + 70
        fcx = (SW // 2) - (cam_offset * sc)

        if isinstance(e, Car):
            stride = (lw * 2) / 5
            sx     = int(fcx + (e.x * stride))
            sw_    = int(e.hit_w * sc)

            pygame.draw.ellipse(screen, (20, 20, 20, 80), (int(sx - sw_/2), int(sy - 12*sc), sw_, int(25*sc)))

            if e.img:
                if e.is_rival and e.rival_state == "crashing":
                    rot = pygame.transform.rotate(e.img, (pygame.time.get_ticks() // 3) % 360)
                    ar  = rot.get_width() / rot.get_height()
                    spr = pygame.transform.scale(rot, (max(1, sw_), max(1, int(sw_ / ar))))
                else:
                    ar  = e.img.get_width() / e.img.get_height()
                    spr = pygame.transform.scale(e.img, (max(1, sw_), max(1, int(sw_ / ar))))
                screen.blit(spr, spr.get_rect(midbottom=(sx, sy)))

        elif isinstance(e, Scenery):
            sx  = int(fcx + (e.x * lw))
            sw_ = int(e.w * sc)
            sh_ = int(e.h * sc)

            if e.kind in ["building", "house", "shop"]:
                bx = sx - sw_ if e.x < 0 else sx
                by = sy - sh_

                sw_off = int(sw_ * 0.3)
                rw_off = int(sh_ * 0.08)
                shade  = (max(0, e.color[0]-30), max(0, e.color[1]-30), max(0, e.color[2]-30))

                if e.x < 0:
                    pygame.draw.polygon(screen, shade, [(bx+sw_, by), (bx+sw_+sw_off, by-rw_off), (bx+sw_+sw_off, sy-rw_off), (bx+sw_, sy)])
                else:
                    pygame.draw.polygon(screen, shade, [(bx, by), (bx-sw_off, by-rw_off), (bx-sw_off, sy-rw_off), (bx, sy)])

                pygame.draw.rect(screen, e.color, (bx, by, sw_, sh_))

                if e.kind == "building" and sw_ > 40 and sh_ > 60:
                    cols, rows = 5, 8
                    mx, my = int(sw_*0.1), int(sh_*0.08)
                    aw, ah = sw_ - mx*2, sh_ - my*2
                    pw, ph = max(1, aw//cols - int(3*sc)), max(1, ah//rows - int(6*sc))
                    for r in range(rows):
                        for c in range(cols):
                            if (r + c + int(e.z)) % 7 == 0:
                                continue
                            wx = bx + mx + (c * (aw // cols))
                            wy = by + my + (r * (ah // rows))
                            pygame.draw.rect(screen, GLASS, (wx, wy, pw, ph))

                elif e.kind == "house":
                    rh = int(sh_ * 0.4)
                    pygame.draw.polygon(screen, e.roof, [(bx - int(sw_*0.1), by), (bx + sw_ + int(sw_*0.1), by), (bx + sw_//2, by - rh)])
                    dw_, dh_ = int(sw_*0.2), int(sh_*0.4)
                    pygame.draw.rect(screen, (70, 40, 20), (bx + sw_//2 - dw_//2, sy - dh_, dw_, dh_))
                    winw, winh = int(sw_*0.2), int(sh_*0.3)
                    pygame.draw.rect(screen, GLASS, (bx + int(sw_*0.1), by + int(sh_*0.2), winw, winh))
                    pygame.draw.rect(screen, GLASS, (bx + sw_ - winw - int(sw_*0.1), by + int(sh_*0.2), winw, winh))

                elif e.kind == "shop":
                    gw_, gh_ = sw_ - int(sw_*0.2), int(sh_*0.5)
                    pygame.draw.rect(screen, GLASS, (bx + int(sw_*0.1), sy - gh_, gw_, gh_))
                    aw_h = int(sh_ * 0.2)
                    aw_y = sy - gh_ - aw_h
                    for si in range(5):
                        seg = sw_ / 5
                        pc  = e.awning if si % 2 == 0 else WHITE
                        pygame.draw.polygon(screen, pc, [
                            (bx + si*seg, aw_y),
                            (bx + (si+1)*seg, aw_y),
                            (bx - int(sw_*0.05) + (si+1)*seg, aw_y + aw_h),
                            (bx - int(sw_*0.05) + si*seg, aw_y + aw_h)
                        ])

            elif e.kind == "tree":
                if e.x < 0: sx -= int(sw_ * 0.2)
                else:        sx += int(sw_ * 0.2)

                tw, th = max(2, int(sw_*0.15)), int(sh_*0.4)
                pygame.draw.rect(screen, WOOD, (sx - tw//2, sy - th, tw, th))
                r1 = int(sw_ * 0.35)
                pygame.draw.circle(screen, e.color, (sx - int(sw_*0.2), sy - th - int(r1*0.5)), r1)
                pygame.draw.circle(screen, e.color, (sx + int(sw_*0.2), sy - th - int(r1*0.5)), r1)
                dark = (max(0, e.color[0]-15), max(0, e.color[1]-15), max(0, e.color[2]-15))
                pygame.draw.circle(screen, dark, (sx, sy - th - r1), int(r1*1.1))

            elif e.kind == "pine":
                if e.x < 0: sx -= int(sw_ * 0.2)
                else:        sx += int(sw_ * 0.2)

                tw, th = max(2, int(sw_*0.15)), int(sh_*0.2)
                pygame.draw.rect(screen, WOOD, (sx - tw//2, sy - th, tw, th))
                c = e.color
                for tier in range(3):
                    ty   = sy - th - (tier * int(sh_*0.25))
                    tw_  = sw_ * (1.0 - tier*0.2)
                    tier_h = int(sh_ * 0.4)
                    pygame.draw.polygon(screen, c, [(sx - tw_//2, ty), (sx + tw_//2, ty), (sx, ty - tier_h)])
                    c = (min(255, c[0]+10), min(255, c[1]+10), min(255, c[2]+10))

        elif isinstance(e, Pothole):
            stride = (lw * 2) / 5
            sx     = int(fcx + (e.x * stride))
            pw_    = max(6, int(e.size * sc))
            ph_    = max(3, int(pw_ * 0.13))

            for ring in range(6):
                t  = ring / 5
                rw = max(1, int(pw_ * (1.0 - t * 0.55)))
                rh = max(1, int(ph_ * (1.0 - t * 0.45)))
                luma = int(90 - t * 76)
                col  = (luma, max(9, luma-10), max(7, luma-12))
                pygame.draw.ellipse(screen, col, (sx - rw//2, sy - rh//2, rw, rh))


def draw_speedo(cur_v, max_v):
    gx, gy = SW - 110, SH - 30
    gr = 90

    pygame.draw.circle(screen, (15, 15, 20), (gx, gy), gr)
    pygame.draw.circle(screen, (40, 45, 55), (gx, gy), gr, 5)
    pygame.draw.circle(screen, (5, 5, 5),    (gx, gy), gr - 10)

    t0   = math.pi
    ratio = cur_v / max_v
    angle = t0 - ratio * math.pi

    for i in range(15):
        tr  = i / 14.0
        ta  = t0 - tr * math.pi
        ox  = gx + math.cos(ta) * (gr - 12)
        oy  = gy - math.sin(ta) * (gr - 12)
        redzone = i >= 11
        tl  = 15 if i % 2 == 0 else 8
        tt  = 3  if i % 2 == 0 else 1
        ix  = gx + math.cos(ta) * (gr - 12 - tl)
        iy  = gy - math.sin(ta) * (gr - 12 - tl)
        tc  = RED if redzone else (200, 220, 240)
        pygame.draw.line(screen, tc, (ix, iy), (ox, oy), tt)

    mph = int(ratio * 140)
    draw_text(screen, str(mph), f_big, WHITE, BLACK, gx, gy - 35, center=True)
    if mph > 139:
        draw_text(screen, str(mph), f_big, RED, BLACK, gx, gy - 35, center=True)
    draw_text(screen, "MPH",    f_small, CYAN, BLACK, gx, gy - 5, center=True)

    nl  = gr - 25
    nx  = gx + math.cos(angle) * nl
    ny  = gy - math.sin(angle) * nl
    pygame.draw.line(screen, RED, (gx, gy), (nx, ny), 5)
    pygame.draw.circle(screen, (100, 0, 0), (gx, gy), 12)
    pygame.draw.circle(screen, RED,         (gx, gy), 6)


def draw_hud(t_left_, pos):
    color = WHITE
    if t_left_ < 15.0 and (pygame.time.get_ticks() // 150) % 2 == 0:
        color = RED_LITE

    draw_text(screen, f"{t_left_:.1f}", f_big,   color, BLACK, 20, 10)
    draw_text(screen, "SECONDS LEFT",   f_small, CYAN,  BLACK, 25, 75)

    bw, bh = 400, 16
    bx_ = SW//2 - bw//2
    by_ = 30

    pygame.draw.rect(screen, (30, 30, 40, 200), (bx_, by_, bw, bh), border_radius=8)
    ratio_ = max(0.0, min(1.0, pos / LEVEL_LEN))
    fw = int(bw * ratio_)
    if fw > 0:
        pygame.draw.rect(screen, CYAN, (bx_, by_, fw, bh), border_radius=8)
    pygame.draw.rect(screen, (100, 150, 200), (bx_, by_, bw, bh), 2, border_radius=8)

    draw_text(screen, "START",  f_small, WHITE, BLACK, bx_ - 65, by_ - 3)
    draw_text(screen, "SCHOOL", f_small, WHITE, BLACK, bx_ + bw + 10, by_ - 3)

    m_left = max(0, int((LEVEL_LEN - pos) / 10))
    draw_text(screen, f"{m_left}m to go", f_small, (200, 200, 200), BLACK, SW//2, by_ + 20, center=True)


def draw_rain_streaks(surf, seed=0):
    """Draw static rain streaks over a game-over screen."""
    rng = random.Random(seed)
    for _ in range(80):
        x  = rng.randint(0, SW)
        y  = rng.randint(0, SH)
        ln = rng.randint(10, 22)
        a  = rng.randint(80, 160)
        rs = pygame.Surface((4, ln + 4), pygame.SRCALPHA)
        pygame.draw.line(rs, (175, 195, 215, a), (1, 0), (0, ln), 2)
        surf.blit(rs, (x, y))


def reset():
    global started, speed, cam_x, yaw, lat_vel, dist
    global tardy, crashed, axle_gone, zapped, won
    global t_start, t_elapsed, t_left
    global fog_on, fog_ticks, rain_on, rain_ticks, raindrops, weather_locked
    global rival_active, rival_ticks, rival_car, rival_used
    global ending_active, ending_ticks, school_pan, player_pan
    global traffic, scenery, potholes
    global lightning_list, strobe_ticks, got_zapped, horizon_y

    started = False
    speed = cam_x = yaw = lat_vel = dist = 0
    horizon_y = SH // 2
    traffic.clear()
    scenery.clear()
    potholes.clear()
    lightning_list.clear()
    strobe_ticks = 0

    crashed = axle_gone = zapped = tardy = won = False

    n_holes   = random.randint(3, 5)
    safe_zone = LEVEL_LEN - 2500
    chunk     = safe_zone / n_holes
    for i in range(n_holes):
        z = 120.0 + (500 + chunk * i + random.uniform(0, chunk * 0.7)) * 0.04
        potholes.append(Pothole(random.choice(LANES), z))

    for z in range(10, 160, 12):
        scenery.append(Scenery(z, -2.8))
        scenery.append(Scenery(z,  2.8))

    t_start   = pygame.time.get_ticks()
    t_elapsed = 0.0
    t_left    = TIME_LIMIT

    roll = random.random()
    if roll < 0.125:
        weather_locked = "rain"
        rain_on        = True
        rain_ticks     = 999999
        fog_on         = False
    elif roll < 0.25:
        weather_locked = "fog"
        fog_on         = True
        fog_ticks      = 999999
        rain_on        = False
    else:
        weather_locked = "none"
        rain_on = fog_on = False

    fog_ticks  = 0 if not fog_on else fog_ticks
    rain_ticks = 0 if not rain_on else rain_ticks
    raindrops.clear()

    rival_active = False
    rival_ticks  = 0
    rival_car    = None
    rival_used   = False

    ending_active = False
    ending_ticks  = 0
    school_pan    = 0
    player_pan    = 0


async def main():
    global started, horizon_y
    global dist, speed, cam_x, yaw, lat_vel
    global tardy, crashed, axle_gone, won, got_zapped
    global near_miss_frames, t_start, t_elapsed, t_left
    global win_time, on_menu
    global boot_anim, boot_ticks
    global fog_on, fog_ticks, rain_on, rain_ticks, raindrops, weather_locked
    global rival_active, rival_ticks, rival_car, rival_used
    global ending_active, ending_ticks, school_pan, player_pan
    global potholes, lightning_list, strobe_ticks, zapped

    img_player, imgs_traffic, img_dom, sfx_zoom, sfx_start, sfx_skid, sfx_crash, sfx_son, sfx_pop = load_assets()

    zoom_dur   = sfx_zoom.get_length() if sfx_zoom else 0
    zoom_timer = 0

    # Snapshot whether it was raining at the moment of crash for themed screens
    was_raining = False

    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r:
                    on_menu    = False
                    boot_anim  = False
                    if ch_start.get_busy():  ch_start.stop()
                    if ch_engine.get_busy(): ch_engine.stop()
                    reset()
                    was_raining = False
                    continue

                if on_menu and ev.key == pygame.K_SPACE:
                    on_menu   = False
                    boot_anim = True
                    boot_ticks = 0
                    reset()
                    was_raining = False
                    if ch_start.get_busy(): ch_start.stop()
                    if sfx_zoom: ch_start.play(sfx_zoom)

                if not on_menu and not boot_anim and not tardy and not crashed and not axle_gone and not zapped and not won:
                    if ev.key == pygame.K_e and not started:
                        started = True
                        if sfx_start: ch_start.play(sfx_start)

                if (tardy or crashed or axle_gone or zapped or won) and ev.key == pygame.K_SPACE:
                    reset()
                    was_raining = False

        if on_menu:
            draw_menu()
            pygame.display.flip()
            clock.tick(60)
            await asyncio.sleep(0)
            continue

        if boot_anim:
            boot_ticks += 1
            p  = min(1.0, boot_ticks / 100.0)
            ep = 1 - pow(1 - p, 3)
            horizon_y = int(550 - 250 * ep)

            draw_road(dist * 0.05, cam_x)
            draw_entities(cam_x)

            cx_ = SW // 2
            if p < 0.7:
                bf  = p / 0.7
                bi  = 1 - pow(1 - bf, 2)
                cy_ = int(SH + 200 - 280 * bi)
            else:
                bf   = (p - 0.7) / 0.3
                dip  = math.sin(bf * math.pi) * 15
                cy_  = int((SH - 80) + dip)
                if boot_ticks == int(100 * 0.7) and sfx_skid:
                    ch_tires.play(sfx_skid)

            if img_player:
                rb = img_player.get_rect(center=(cx_, cy_))
                screen.blit(img_player, rb.topleft)

            sh_ = int((SH / 2) * (1 - ep))
            if sh_ > 0:
                pygame.draw.rect(screen, BLACK, (0, 0, SW, sh_))
                pygame.draw.rect(screen, BLACK, (0, SH - sh_, SW, sh_))

            if boot_ticks >= 100:
                boot_anim = False
                horizon_y = SH // 2

            pygame.display.flip()
            clock.tick(60)
            await asyncio.sleep(0)
            continue

        # ── main game tick ────────────────────────────────────────────────────
        if not tardy and not crashed and not axle_gone and not zapped and not won and not ending_active:

            if not started:
                t_start = pygame.time.get_ticks()

            t_elapsed = (pygame.time.get_ticks() - t_start) / 1000.0
            t_left    = max(0, TIME_LIMIT - t_elapsed)

            if t_left <= 0:
                tardy = True
                ch_engine.stop()

            keys = pygame.key.get_pressed()

            if keys[pygame.K_w] and started:
                adj = accel * 0.4 if rain_on else accel
                speed += adj

                if sfx_zoom and not ch_engine.get_busy():
                    ch_engine.play(sfx_zoom, loops=-1)
                    zoom_timer = 0

                if ch_engine.get_busy() and zoom_dur > 0:
                    zoom_timer += clock.get_time() / 1000.0
                    if zoom_timer >= zoom_dur:
                        zoom_timer -= zoom_dur
                        if sfx_pop: sfx_pop.play()

            elif keys[pygame.K_s]:
                speed -= brake
                ch_engine.stop()
                if sfx_skid and not ch_tires.get_busy():
                    ch_tires.play(sfx_skid)
            else:
                speed -= drag
                if ch_engine.get_busy():
                    ch_engine.fadeout(300)

            speed = max(0, min(speed, max_speed))

            target_yaw = 0.0
            if speed > 0.5:
                if keys[pygame.K_a]: target_yaw =  max_steer
                elif keys[pygame.K_d]: target_yaw = -max_steer

            yaw += (target_yaw - yaw) * steer_sens
            rad  = math.radians(yaw)

            adj_grip  = grip * 0.15 if rain_on else grip
            adj_drift = drift_mult * 2.2 if rain_on else drift_mult
            lat_push  = math.sin(rad) * speed * -adj_drift
            lat_vel  += (lat_push - lat_vel) * adj_grip
            cam_x    += lat_vel
            cam_x     = max(-850, min(850, cam_x))

            if not rival_active and speed > 1.0:
                if not rival_used and 2000 < dist < LEVEL_LEN - 8000 and random.random() < 0.003:
                    rival_active = True
                    rival_used   = True
                    rival_ticks  = 0

            if fog_on and weather_locked != "fog":
                fog_ticks -= 1
                if fog_ticks <= 0: fog_on = False

            if rain_on:
                if weather_locked != "rain":
                    rain_ticks -= 1
                    if rain_ticks <= 0: rain_on = False
                if len(raindrops) < 120:
                    raindrops.append([random.randint(0, SW), random.randint(-20, 0), random.randint(8, 15)])

                # FIX 3: spawn lightning further away (z=50 instead of 34)
                if not ending_active and random.random() < 0.003 and dist < LEVEL_LEN - 1500:
                    lightning_list.append({
                        "lane": float(random.choice(LANES)),
                        "z": 50.0, "state": "warn",
                        "timer": 60, "seed": random.randint(0, 9999)
                    })

                for bolt in lightning_list[:]:
                    bolt["z"] -= speed * 0.05
                    if bolt["state"] == "warn":
                        bolt["timer"] -= 1
                        if bolt["timer"] <= 0:
                            bolt["state"] = "hit"
                            bolt["timer"] = 18
                            strobe_ticks  = 12

                    elif bolt["state"] == "hit":
                        # Collision only when bolt is in the same close-range z band as cars
                        if 2.0 < bolt["z"] < 3.4:
                            sc_hit  = 2.0 / bolt["z"]
                            lw_hit  = 950 * sc_hit + 70
                            fcx_hit = (SW // 2) - (cam_x * sc_hit)
                            stride  = (lw_hit * 2) / 5
                            bolt_sx = fcx_hit + bolt["lane"] * stride
                            # Hit radius = warning circle radius on screen (lw * 0.18)
                            if abs(bolt_sx - SW // 2) < max(4, int(lw_hit * 0.18)):
                                zapped = True
                                was_raining = True
                                speed  = 0
                                ch_engine.stop()
                                ch_tires.stop()
                                ch_voice.stop()
                                if sfx_crash: ch_crash.play(sfx_crash)
                        bolt["timer"] -= 1
                        if bolt["timer"] <= 0: bolt["state"] = "done"

                    if bolt["state"] == "done" or bolt["z"] < -5:
                        lightning_list.remove(bolt)

            if rival_active:
                rival_ticks += 1
                if rival_ticks == 1 and img_dom:
                    lane_guess = cam_x / 408.0
                    rival_car  = Car(lane_guess + 1.2, None, custom=img_dom)
                    rival_car.z    = 40.0
                    rival_car.vel  = speed * 0.5
                    rival_car.rival_state = "app"
                    traffic.append(rival_car)

                if rival_car:
                    if rival_car.rival_state == "app":
                        rival_car.z -= 0.20
                        rival_car.x  = (cam_x / 408.0) + 1.2
                        if rival_car.z <= 3.2:
                            rival_car.z = 3.2
                            rival_car.rival_state = "talk"
                            rival_ticks = 100
                            if sfx_son: ch_voice.play(sfx_son)

                    elif rival_car.rival_state == "talk":
                        rival_car.z = 3.2
                        rival_car.x = (cam_x / 408.0) + 1.2
                        if rival_ticks >= 350:
                            rival_car.rival_state = "race"
                            if sfx_skid: ch_tires.play(sfx_skid)

                    elif rival_car.rival_state == "race":
                        rival_car.z += 0.15
                        rival_car.x += 0.02
                        if rival_car.z >= 6.0: rival_car.rival_state = "crash"

                    elif rival_car.rival_state == "crash":
                        rival_car.z += 0.05
                        rival_car.x += 0.15
                        if rival_car.z >= 12.0 or rival_car.x > 3.5:
                            rival_car.rival_state = "dead"
                            ch_tires.stop()
                            if sfx_crash: ch_crash.play(sfx_crash)

                    elif rival_car.rival_state == "dead":
                        rival_car.z -= speed * 0.05

            if not rival_active and len(traffic) < 28 and random.random() < 0.25 and speed > 1.0 and dist < LEVEL_LEN - 1500:
                lane = random.choice(LANES)
                if all(abs(c.z - 120.0) > 20 for c in traffic if c.lane == lane):
                    traffic.append(Car(lane, imgs_traffic))

            for car in traffic[:]:
                if (LEVEL_LEN - dist) <= 1500 and not car.is_rival:
                    traffic.remove(car)
                    continue

                if not car.is_rival:
                    if rival_active:
                        car.target_lane     = -3.0 if car.x < 0 else 3.0
                        car.changing_lanes  = True

                    car.z -= (speed - car.vel) * 0.05

                    if not car.changing_lanes and not rival_active and random.random() < 0.015:
                        opts = []
                        if car.lane > -2: opts.append(car.lane - 1)
                        if car.lane <  2: opts.append(car.lane + 1)
                        if opts:
                            nl     = random.choice(opts)
                            clear  = all(c != car and (c.target_lane != nl or abs(c.z - car.z) >= 20) for c in traffic)
                            if clear:
                                car.target_lane    = nl
                                car.changing_lanes = True

                    if car.changing_lanes:
                        step = 0.03 if rival_active else 0.006
                        if car.x < car.target_lane:
                            car.x += step
                            if car.x >= car.target_lane:
                                car.x = car.lane = car.target_lane
                                car.changing_lanes = False
                        elif car.x > car.target_lane:
                            car.x -= step
                            if car.x <= car.target_lane:
                                car.x = car.lane = car.target_lane
                                car.changing_lanes = False

                if 2.0 < car.z < 3.4:
                    dx = abs(car.x * 408 - cam_x)
                    if dx < 155:
                        crashed = True
                        was_raining = rain_on
                        speed   = 0
                        ch_engine.stop(); ch_tires.stop(); ch_voice.stop()
                        if sfx_crash: ch_crash.play(sfx_crash)
                    elif dx < 240 and not car.near:
                        car.near = True
                        near_miss_frames = 40

                if car.z < -5 or car.z > 150:
                    traffic.remove(car)
                    if car.is_rival: rival_active = False

            for hole in potholes[:]:
                hole.z -= speed * 0.05
                if hole.z < -5:
                    potholes.remove(hole)
                    continue
                if 2.0 < hole.z < 3.4 and not hole.hit:
                    dx  = abs(hole.x * 408 - cam_x)
                    # Hitbox = one full lane-step width in world space at this z depth.
                    # lane_step world = (road_w * 2 / 5), road_w = 950*sc+70, sc = 2/hole.z
                    sc_hole   = 2.0 / hole.z
                    road_w_h  = 950 * sc_hole + 70
                    lane_step_world = (road_w_h * 2 / 5) / sc_hole  # convert back to world units
                    hit_threshold = lane_step_world * 0.6  # 60% of a lane width each side
                    if dx < hit_threshold:
                        hole.hit    = True
                        axle_gone   = True
                        was_raining = rain_on
                        speed       = 0
                        ch_engine.stop(); ch_tires.stop(); ch_voice.stop()
                        if sfx_crash: ch_crash.play(sfx_crash)

            if speed > 0:
                for tree in scenery[:]:
                    tree.z -= speed * 0.05
                    if tree.z < -2 or (LEVEL_LEN - dist) <= 1500:
                        scenery.remove(tree)
                        continue

                max_z = max([s.z for s in scenery] if scenery else [0])
                if max_z < 150.0 and dist < LEVEL_LEN - 1500:
                    scenery.append(Scenery(max_z + 12.0, -2.8))
                    scenery.append(Scenery(max_z + 12.0,  2.8))

            dist += speed

            if dist >= LEVEL_LEN:
                ending_active = True
                win_time      = t_left
                ch_engine.stop()
                ch_voice.stop()

        # ── ending cutscene ───────────────────────────────────────────────────
        if ending_active:
            ending_ticks += 1
            yaw   *= 0.85
            cam_x *= 0.90

            if ending_ticks < 120:
                school_pan += 1.8
                player_pan -= 1.2
            elif ending_ticks < 220:
                school_pan += 0.5
            else:
                won = True

        # ── draw world ───────────────────────────────────────────────────────
        draw_road(dist * 0.05, cam_x)
        draw_entities(cam_x)
        draw_school(cam_x)

        if fog_on:
            fog_layer.fill((240, 240, 240, 225))
            pygame.draw.rect(fog_layer, (0, 0, 0, 0), (0, SH - 180, SW, 180))
            for gy_ in range(SH - 280, SH - 180):
                a = int(225 * (1.0 - (gy_ - (SH - 280)) / 100))
                pygame.draw.line(fog_layer, (240, 240, 240, a), (0, gy_), (SW, gy_))
            screen.blit(fog_layer, (0, 0))

        if rain_on:
            for drop in raindrops[:]:
                pygame.draw.line(screen, RAINDROP, (drop[0], drop[1]), (drop[0]-2, drop[1]+drop[2]), 2)
                drop[1] += drop[2]
                drop[0] -= 1
                if drop[1] > SH: raindrops.remove(drop)

        for bolt in lightning_list:
            if bolt["z"] < 1.0: continue
            sc    = 2.0 / bolt["z"]
            sy    = int(horizon_y + sc * (SH - horizon_y))
            lw    = 950 * sc + 70
            fcx   = (SW // 2) - (cam_x * sc)
            step  = (lw * 2) / 5
            bx_   = int(fcx + bolt["lane"] * step)

            if bolt["state"] == "warn":
                interp  = 1.0 - (bolt["timer"] / 60.0)
                cr      = max(4, int(lw * 0.18))
                ch_     = max(2, int(cr * 0.22))
                alpha   = int(80 + interp * 175)
                ws      = pygame.Surface((cr*2, ch_*2), pygame.SRCALPHA)
                pygame.draw.ellipse(ws, (255, 230, 0, alpha), (0, 0, cr*2, ch_*2))
                ir, ih  = max(2, int(cr*0.55)), max(1, int(ch_*0.55))
                pygame.draw.ellipse(ws, (255, 255, 255, min(255, alpha+40)),
                                    (cr-ir, ch_-ih, ir*2, ih*2), max(1, int(2*sc)))
                screen.blit(ws, (bx_-cr, sy-ch_))

            elif bolt["state"] == "hit":
                rng  = random.Random(bolt["seed"])
                bsx  = bx_ + rng.randint(-15, 15)
                pts  = [(bsx, 0)]
                for i in range(1, 11):
                    fc = i / 10
                    pts.append((int(bsx + (bx_-bsx)*fc + rng.randint(-28, 28)), int(fc * sy)))
                pts.append((bx_, sy))
                if len(pts) > 1:
                    pygame.draw.lines(screen, (255, 255, 160), False, pts, 7)
                    pygame.draw.lines(screen, (255, 255, 255), False, pts, 3)
                ri, hi = max(6, int(lw*0.22)), max(3, int(lw*0.05))
                pygame.draw.ellipse(screen, (255, 255, 200), (bx_-ri, sy-hi, ri*2, hi*2))

        if strobe_ticks > 0:
            flash = pygame.Surface((SW, SH), pygame.SRCALPHA)
            flash.fill((255, 255, 255, int(200 * strobe_ticks / 12)))
            screen.blit(flash, (0, 0))
            strobe_ticks -= 1

        px = SW // 2
        py = SH - 80 + int(player_pan)
        if img_player:
            rot  = pygame.transform.rotate(img_player, yaw)
            rect = rot.get_rect(center=(px, py))
            screen.blit(rot, rect.topleft)

        if not boot_anim:
            screen.blit(vignette, (0, 0))

        if not ending_active and not won and not boot_anim:
            draw_hud(t_left, dist)
            draw_speedo(speed, max_speed)

            if not started:
                bob = math.sin(pygame.time.get_ticks() / 200.0) * 10
                draw_text(screen, "Press 'E' to Start Engine!", f_med, YELLOW, BLACK, SW//2, SH//2 + 50 + int(bob), center=True)

        if rival_active and rival_car and rival_car.rival_state == "talk":
            draw_text(screen, "Dominic: Arjun let's do a 50 roll!", f_ui, RED, BLACK, SW//2, 110, center=True)

        if near_miss_frames > 0 and not ending_active:
            draw_text(screen, "NEAR MISS!", f_ui, YELLOW, BLACK, SW//2, 180, center=True)
            near_miss_frames -= 1

        if ending_active and not won:
            msg = "Bro actually made it to school" if ending_ticks < 120 else "You got lucky this time lil bro"
            col = YELLOW if ending_ticks < 120 else GREEN
            draw_text(screen, msg, f_ui, col, BLACK, SW//2, 80, center=True)

        # ── game-over overlays ────────────────────────────────────────────────
        if tardy or crashed or axle_gone or zapped or won:
            overlay = pygame.Surface((SW, SH), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

        if tardy:
            pygame.draw.circle(screen, WHITE, (SW//2, 180), 50, 5)
            pygame.draw.line(screen,  RED,   (SW//2, 180), (SW//2, 140), 4)
            pygame.draw.line(screen,  RED,   (SW//2, 180), (SW//2+30, 180), 4)
            draw_text(screen, "TARDY!",                       f_title, RED,      BLACK, SW//2, 280, center=True)
            draw_text(screen, "The bell rang. No exemption for you.", f_ui, CONCRETE, BLACK, SW//2, 340, center=True)
            draw_text(screen, "Press SPACE to Restart",               f_ui, WHITE,    BLACK, SW//2, 380, center=True)

        if crashed:
            # Rain variant: add streaks behind the icon
            if was_raining:
                draw_rain_streaks(screen, seed=7)
            pygame.draw.polygon(screen, YELLOW, [(SW//2, 110), (SW//2-50, 210), (SW//2+50, 210)])
            pygame.draw.polygon(screen, BLACK,  [(SW//2, 120), (SW//2-42, 204), (SW//2+42, 204)], 4)
            pygame.draw.line(screen, BLACK, (SW//2, 140), (SW//2, 180), 8)
            pygame.draw.circle(screen, BLACK, (SW//2, 195), 5)
            draw_text(screen, "CRASHED!",             f_title, ORANGE,   BLACK, SW//2, 280, center=True)
            draw_text(screen, "Watch the traffic!",   f_ui,   CONCRETE, BLACK, SW//2, 340, center=True)
            draw_text(screen, "Press SPACE to Restart", f_ui,  WHITE,    BLACK, SW//2, 380, center=True)

        if axle_gone:
            # Rain variant: add streaks behind the icon
            if was_raining:
                draw_rain_streaks(screen, seed=13)
            pygame.draw.ellipse(screen, (30, 30, 30), (SW//2-60, 160, 120, 40))
            pygame.draw.circle(screen, (50, 50, 50), (SW//2, 160), 30)
            pygame.draw.line(screen, WHITE, (SW//2-20, 160), (SW//2+20, 160), 4)
            draw_text(screen, "AXLE SNAPPED!",                  f_title, RED,      BLACK, SW//2, 280, center=True)
            draw_text(screen, "You hit a massive Texas pothole.", f_ui,  CONCRETE, BLACK, SW//2, 340, center=True)
            draw_text(screen, "Press SPACE to Restart",          f_ui,  WHITE,    BLACK, SW//2, 380, center=True)

        if zapped:
            # Always raining when struck, so always show streaks
            draw_rain_streaks(screen, seed=21)
            pts = [(SW//2+10, 100), (SW//2-20, 160), (SW//2+10, 160), (SW//2-30, 240)]
            pygame.draw.lines(screen, YELLOW, False, pts, 8)
            draw_text(screen, "STRUCK!",                          f_title, YELLOW,   BLACK, SW//2, 280, center=True)
            draw_text(screen, "Mother nature said absolutely not.", f_ui,  CONCRETE, BLACK, SW//2, 340, center=True)
            draw_text(screen, "Press SPACE to Restart",            f_ui,  WHITE,    BLACK, SW//2, 380, center=True)

        if won:
            draw_text(screen, "A+",  pygame.font.SysFont("Impact", 80), GREEN, BLACK, SW//2, 160, center=True)
            draw_text(screen, "ON TIME!", f_title, GREEN, BLACK, SW//2, 280, center=True)
            draw_text(screen, f"You arrived with {win_time:.1f}s to spare.", f_ui, CONCRETE, BLACK, SW//2, 340, center=True)
            draw_text(screen, "Press SPACE to Play Again", f_ui, WHITE, BLACK, SW//2, 380, center=True)

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


if __name__ == "__main__":
    asyncio.run(main())