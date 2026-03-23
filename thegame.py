import pygame
import math
import random

pygame.init()
WIDTH, HEIGHT = 1024, 680
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ashen Crown")
clock = pygame.time.Clock()
FPS = 60

# ── Palette ───────────────────────────────────────────────────────────────────
BLACK      = (8,   8,  12)
DARK       = (18,  18,  26)
DARKER     = (12,  12,  18)
MID        = (45,  45,  62)
LIGHT      = (120, 120, 145)
WHITE      = (230, 230, 240)
RED        = (210,  40,  40)
DARK_RED   = (100,  10,  10)
CRIMSON    = (160,  20,  40)
GOLD       = (220, 175,  55)
GOLD_DIM   = (140, 110,  30)
AMBER      = (200, 110,  30)
ORANGE     = (210,  90,  20)
BLUE       = ( 50, 110, 210)
BLUE_DIM   = ( 30,  60, 130)
GREEN      = ( 40, 170,  80)
TEAL       = ( 40, 160, 150)
PURPLE     = (130,  50, 210)
BOSS_COL   = (170,  20,  20)

font_xs = pygame.font.SysFont("Courier New", 11, bold=True)
font_sm = pygame.font.SysFont("Courier New", 14, bold=True)
font_md = pygame.font.SysFont("Courier New", 20, bold=True)
font_lg = pygame.font.SysFont("Courier New", 34, bold=True)
font_xl = pygame.font.SysFont("Courier New", 52, bold=True)

# ── Camera ────────────────────────────────────────────────────────────────────
class Camera:
    def __init__(self):
        self.x = self.y = 0
        self.tx = self.ty = 0
        self.shake = 0

    def update(self, target):
        self.tx = target.rect.centerx - WIDTH  // 2
        self.ty = target.rect.centery - HEIGHT // 2
        self.x += (self.tx - self.x) * 0.12   # smooth follow
        self.y += (self.ty - self.y) * 0.12
        if self.shake > 0:
            self.shake -= 1
            self.x += random.randint(-3, 3)
            self.y += random.randint(-3, 3)

    def apply(self, rect):
        return pygame.Rect(int(rect.x - self.x), int(rect.y - self.y), rect.width, rect.height)

    def do_shake(self, amount=6):
        self.shake = amount

# ── Tile map ──────────────────────────────────────────────────────────────────
TILE   = 48
MAP_W  = 42
MAP_H  = 32
WORLD_W = MAP_W * TILE
WORLD_H = MAP_H * TILE

random.seed(42)
TILE_MAP = []
for row in range(MAP_H):
    r = []
    for col in range(MAP_W):
        if row == 0 or row == MAP_H-1 or col == 0 or col == MAP_W-1:
            r.append(1)
        elif 8 <= row <= 13 and 28 <= col <= 40:
            r.append(4)   # boss arena
        elif row in (4,5) and 3 <= col <= 9:
            r.append(2)   # water
        elif random.random() < 0.05:
            r.append(3)   # grass patch
        else:
            r.append(0)
    TILE_MAP.append(r)

# Inner walls
for col in range(10, 22):
    TILE_MAP[8][col] = 1
TILE_MAP[8][15] = 0
for row in range(15, 24):
    TILE_MAP[row][16] = 1
TILE_MAP[19][16] = 0

TCOLS = {
    0: (22, 22, 32),
    1: (50, 50, 68),
    2: (22, 48, 105),
    3: (28, 68, 35),
    4: (35, 14, 14),
}
TDETAIL = {
    0: (28, 28, 40),
    4: (52, 16, 16),
    1: (62, 62, 82),
}

def get_walls():
    walls = []
    for row in range(MAP_H):
        for col in range(MAP_W):
            if TILE_MAP[row][col] in (1, 2):
                walls.append(pygame.Rect(col*TILE, row*TILE, TILE, TILE))
    return walls

WALL_RECTS = get_walls()

def draw_map(surface, camera):
    cx0 = max(0, int(camera.x // TILE))
    cy0 = max(0, int(camera.y // TILE))
    cx1 = min(MAP_W, cx0 + WIDTH  // TILE + 3)
    cy1 = min(MAP_H, cy0 + HEIGHT // TILE + 3)
    for row in range(cy0, cy1):
        for col in range(cx0, cx1):
            t = TILE_MAP[row][col]
            r = pygame.Rect(col*TILE - int(camera.x), row*TILE - int(camera.y), TILE, TILE)
            pygame.draw.rect(surface, TCOLS[t], r)
            if t in TDETAIL:
                pygame.draw.rect(surface, TDETAIL[t], r.inflate(-6, -6))
            if t == 1:
                pygame.draw.rect(surface, (70, 70, 92), r, 1)
            if t == 3:
                # small grass tufts
                for i in range(3):
                    gx = r.x + 8 + i*14
                    gy = r.y + r.height//2
                    pygame.draw.line(surface, (50, 120, 55), (gx, gy), (gx-2, gy-8), 1)
                    pygame.draw.line(surface, (50, 120, 55), (gx, gy), (gx+2, gy-8), 1)

# ── Particles ─────────────────────────────────────────────────────────────────
particles = []

def spawn_particles(x, y, color, n=8, speed=3, gravity=0.1):
    for _ in range(n):
        a = random.uniform(0, math.pi*2)
        s = random.uniform(0.5, speed)
        particles.append({
            "x": x, "y": y,
            "vx": math.cos(a)*s, "vy": math.sin(a)*s,
            "life": random.randint(14, 32),
            "max_life": 30,
            "color": color,
            "size": random.randint(2, 5),
            "gravity": gravity,
        })

def update_draw_particles(surface, camera):
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += p["gravity"]
        p["vx"] *= 0.96
        p["life"] -= 1
        if p["life"] <= 0:
            particles.remove(p)
            continue
        ratio = p["life"] / p["max_life"]
        c = tuple(min(255, int(v * ratio)) for v in p["color"])
        sx = int(p["x"] - camera.x)
        sy = int(p["y"] - camera.y)
        size = max(1, int(p["size"] * ratio))
        pygame.draw.circle(surface, c, (sx, sy), size)

# ── Floating text ─────────────────────────────────────────────────────────────
floats = []

def spawn_float(x, y, text, color=WHITE, size="sm"):
    floats.append({"x": float(x), "y": float(y), "text": text,
                   "color": color, "life": 55, "size": size})

def update_draw_floats(surface, camera):
    for f in floats[:]:
        f["life"] -= 1
        f["y"]   -= 1.1
        if f["life"] <= 0:
            floats.remove(f)
            continue
        alpha = min(255, f["life"] * 5)
        fn = font_md if f["size"] == "lg" else font_sm
        surf = fn.render(f["text"], True, f["color"])
        surf.set_alpha(alpha)
        surface.blit(surf, (int(f["x"] - camera.x - surf.get_width()//2),
                            int(f["y"] - camera.y)))

# ── Attack system ─────────────────────────────────────────────────────────────
# Each attack type has: name, key, damage, range, stamina cost, cooldown, color, arc
ATTACK_DEFS = {
    "slash":  {"name": "Slash",    "key": pygame.K_j, "dmg": 20, "range": 70,  "st": 15, "cd": 18, "color": GOLD,   "arc": 90,  "kb": 4},
    "thrust": {"name": "Thrust",   "key": pygame.K_k, "dmg": 30, "range": 110, "st": 20, "cd": 25, "color": TEAL,   "arc": 35,  "kb": 6},
    "spin":   {"name": "Spin",     "key": pygame.K_l, "dmg": 15, "range": 80,  "st": 35, "cd": 40, "color": PURPLE, "arc": 360, "kb": 7},
    "heavy":  {"name": "Heavy",    "key": pygame.K_u, "dmg": 50, "range": 90,  "st": 45, "cd": 50, "color": AMBER,  "arc": 60,  "kb": 10},
}

class AttackArc:
    """Visible swing arc that checks hits."""
    def __init__(self, cx, cy, angle_deg, arc, rng, dmg, color, owner, kb):
        self.cx = cx
        self.cy = cy
        self.angle = angle_deg   # center angle
        self.arc   = arc
        self.range = rng
        self.dmg   = dmg
        self.color = color
        self.owner = owner
        self.kb    = kb          # knockback
        self.life  = 10
        self.hit   = set()
        # Build surface for arc once
        self._surf = None

    def get_surf(self):
        if self._surf: return self._surf
        size = self.range * 2 + 4
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx = cy = self.range + 2
        half = self.arc / 2
        start = math.radians(self.angle - half)
        stop  = math.radians(self.angle + half)
        alpha = int(180 * (self.life / 10))
        color = (*self.color, alpha)
        # filled wedge via polygon
        steps = max(8, int(self.arc / 5))
        pts = [(cx, cy)]
        for i in range(steps + 1):
            a = start + (stop - start) * i / steps
            pts.append((cx + math.cos(a) * self.range, cy + math.sin(a) * self.range))
        pygame.draw.polygon(surf, color, pts)
        # bright edge
        edge_col = (*WHITE, min(255, alpha + 60))
        for i in range(steps):
            a1 = start + (stop - start) * i / steps
            a2 = start + (stop - start) * (i+1) / steps
            p1 = (cx + math.cos(a1)*self.range, cy + math.sin(a1)*self.range)
            p2 = (cx + math.cos(a2)*self.range, cy + math.sin(a2)*self.range)
            pygame.draw.line(surf, edge_col, p1, p2, 2)
        self._surf = surf
        return surf

    def hits(self, rect):
        dx = rect.centerx - self.cx
        dy = rect.centery - self.cy
        dist = math.hypot(dx, dy)
        if dist > self.range + 16: return False
        angle = math.degrees(math.atan2(dy, dx))
        diff  = (angle - self.angle + 180) % 360 - 180
        return abs(diff) <= self.arc / 2

    def update(self):
        self.life -= 1
        self._surf = None   # redraw each frame for fade

    def draw(self, surface, camera):
        surf = self.get_surf()
        size = self.range + 2
        blit_x = int(self.cx - camera.x) - size
        blit_y = int(self.cy - camera.y) - size
        surface.blit(surf, (blit_x, blit_y))

# ── Player ────────────────────────────────────────────────────────────────────
class Player:
    def __init__(self):
        self.rect    = pygame.Rect(220, 220, 26, 26)
        self.vx = self.vy = 0.0
        self.hp      = 120
        self.max_hp  = 120
        self.stamina = 100.0
        self.max_st  = 100
        self.speed   = 4.2
        self.invuln  = 0
        self.rolling = False
        self.roll_vx = self.roll_vy = 0.0
        self.roll_frames = 0
        self.roll_cd = 0
        self.attack_cds = {k: 0 for k in ATTACK_DEFS}
        self.dead    = False
        self.souls   = 0
        self.flash   = 0
        self.aim_angle = 0.0   # mouse direction in degrees
        self.trail   = []      # position trail for roll effect
        self.combo   = 0
        self.combo_timer = 0

    def update(self, keys, walls, mouse_world):
        if self.dead: return

        # Update aim angle from mouse
        dx = mouse_world[0] - self.rect.centerx
        dy = mouse_world[1] - self.rect.centery
        if abs(dx) > 2 or abs(dy) > 2:
            self.aim_angle = math.degrees(math.atan2(dy, dx))

        # Roll movement
        if self.rolling:
            self.roll_frames -= 1
            self._move(self.roll_vx * 7, self.roll_vy * 7, walls)
            self.trail.append((self.rect.centerx, self.rect.centery))
            if len(self.trail) > 8: self.trail.pop(0)
            if self.roll_frames <= 0:
                self.rolling = False
                self.trail.clear()
        else:
            # Smooth WASD
            ax = ay = 0.0
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:  ax -= 1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: ax += 1
            if keys[pygame.K_w] or keys[pygame.K_UP]:    ay -= 1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:  ay += 1
            if ax or ay:
                l = math.hypot(ax, ay)
                ax /= l; ay /= l
            self.vx += ax * 1.4
            self.vy += ay * 1.4
            self.vx *= 0.75   # friction
            self.vy *= 0.75
            if abs(self.vx) < 0.05: self.vx = 0
            if abs(self.vy) < 0.05: self.vy = 0
            self._move(self.vx, self.vy, walls)

        # Regen
        self.stamina = min(self.max_st, self.stamina + 0.5)
        for k in self.attack_cds:
            if self.attack_cds[k] > 0: self.attack_cds[k] -= 1
        if self.roll_cd > 0: self.roll_cd -= 1
        if self.invuln > 0:  self.invuln  -= 1
        if self.flash > 0:   self.flash   -= 1
        if self.combo_timer > 0:
            self.combo_timer -= 1
            if self.combo_timer == 0:
                self.combo = 0

    def _move(self, dx, dy, walls):
        self.rect.x += int(dx)
        for w in walls:
            if self.rect.colliderect(w):
                if dx > 0: self.rect.right  = w.left
                else:       self.rect.left  = w.right
        self.rect.y += int(dy)
        for w in walls:
            if self.rect.colliderect(w):
                if dy > 0: self.rect.bottom = w.top
                else:       self.rect.top   = w.bottom
        self.rect.clamp_ip(pygame.Rect(0, 0, WORLD_W, WORLD_H))

    def roll(self):
        if self.rolling or self.roll_cd > 0 or self.stamina < 25: return
        rad = math.radians(self.aim_angle)
        self.roll_vx = math.cos(rad)
        self.roll_vy = math.sin(rad)
        # If no movement just roll forward
        keys = pygame.key.get_pressed()
        ax = ay = 0
        if keys[pygame.K_a]: ax -= 1
        if keys[pygame.K_d]: ax += 1
        if keys[pygame.K_w]: ay -= 1
        if keys[pygame.K_s]: ay += 1
        if ax or ay:
            l = math.hypot(ax, ay)
            self.roll_vx = ax/l
            self.roll_vy = ay/l
        self.rolling = True
        self.roll_frames = 14
        self.roll_cd = 38
        self.stamina -= 25
        self.invuln  = 18
        spawn_particles(self.rect.centerx, self.rect.centery, TEAL, 6, 2)

    def try_attack(self, atk_key, arcs):
        for name, adef in ATTACK_DEFS.items():
            if adef["key"] == atk_key:
                if self.attack_cds[name] > 0 or self.stamina < adef["st"]:
                    return
                self.attack_cds[name] = adef["cd"]
                self.stamina -= adef["st"]
                self.combo += 1
                self.combo_timer = 60
                # combo multiplier
                mult = 1.0 + (self.combo - 1) * 0.15
                dmg = int(adef["dmg"] * mult)
                arcs.append(AttackArc(
                    self.rect.centerx, self.rect.centery,
                    self.aim_angle, adef["arc"],
                    adef["range"], dmg, adef["color"],
                    "player", adef["kb"]
                ))
                spawn_particles(self.rect.centerx, self.rect.centery,
                                adef["color"], 5, 2)
                return

    def take_damage(self, dmg):
        if self.invuln > 0 or self.rolling: return
        self.hp    -= dmg
        self.invuln = 45
        self.flash  = 10
        spawn_particles(self.rect.centerx, self.rect.centery, RED, 14, 4)
        spawn_float(self.rect.centerx, self.rect.top - 10, f"-{dmg}", RED)
        if self.hp <= 0:
            self.hp = 0; self.dead = True

    def draw(self, surface, camera):
        # Roll trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = int(80 * i / len(self.trail))
            r = camera.apply(pygame.Rect(tx-10, ty-10, 20, 20))
            s = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.circle(s, (*TEAL, alpha), (10, 10), 8)
            surface.blit(s, (r.x, r.y))

        r = camera.apply(self.rect)

        # Glow ring
        glow_surf = pygame.Surface((50, 50), pygame.SRCALPHA)
        glow_col = RED if self.flash % 2 == 1 else GOLD
        pygame.draw.circle(glow_surf, (*glow_col, 40), (25, 25), 22)
        surface.blit(glow_surf, (r.centerx - 25, r.centery - 25))

        # Body
        body_col = RED if self.flash % 2 == 1 else (45, 45, 65)
        pygame.draw.rect(surface, body_col, r, border_radius=5)

        # Armor highlight
        pygame.draw.rect(surface, GOLD_DIM, r.inflate(-8, -8), 1, border_radius=3)

        # Eye — points toward mouse
        rad = math.radians(self.aim_angle)
        ex  = r.centerx + math.cos(rad) * 7
        ey  = r.centery + math.sin(rad) * 7
        pygame.draw.circle(surface, GOLD, (int(ex), int(ey)), 5)
        pygame.draw.circle(surface, BLACK, (int(ex + math.cos(rad)*2),
                                            int(ey + math.sin(rad)*2)), 2)

        # Weapon indicator line
        wx = r.centerx + math.cos(rad) * 18
        wy = r.centery + math.sin(rad) * 18
        pygame.draw.line(surface, GOLD_DIM, (r.centerx, r.centery), (int(wx), int(wy)), 2)

# ── Enemy ─────────────────────────────────────────────────────────────────────
class Enemy:
    def __init__(self, x, y, hp=70, speed=1.5, color=PURPLE, dmg=14, souls=12):
        self.rect    = pygame.Rect(x, y, 24, 24)
        self.vx = self.vy = 0.0
        self.hp = self.max_hp = hp
        self.speed  = speed
        self.color  = color
        self.dmg    = dmg
        self.souls  = souls
        self.atk_cd = 0
        self.flash  = 0
        self.dead   = False
        self.kbx    = self.kby = 0.0
        self.state  = "patrol"
        self.pt     = random.randint(40, 100)
        self.pdx    = random.choice([-1,0,1])
        self.pdy    = random.choice([-1,0,1])

    def update(self, player, walls, arcs):
        if self.dead: return
        if self.atk_cd > 0: self.atk_cd -= 1
        if self.flash  > 0: self.flash  -= 1

        # Knockback
        if abs(self.kbx) > 0.2 or abs(self.kby) > 0.2:
            self._move(self.kbx, self.kby, walls)
            self.kbx *= 0.78
            self.kby *= 0.78

        dist = math.hypot(player.rect.centerx - self.rect.centerx,
                          player.rect.centery - self.rect.centery)
        if dist < 200: self.state = "chase"
        elif dist > 300: self.state = "patrol"

        if self.state == "chase":
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            l  = math.hypot(dx, dy) or 1
            self.vx += dx/l * 0.5
            self.vy += dy/l * 0.5
            self.vx *= 0.80
            self.vy *= 0.80
            self._move(self.vx, self.vy, walls)
            if dist < 34 and self.atk_cd == 0:
                player.take_damage(self.dmg)
                self.atk_cd = 70
        else:
            self.pt -= 1
            if self.pt <= 0:
                self.pt  = random.randint(40, 100)
                self.pdx = random.choice([-1,0,1])
                self.pdy = random.choice([-1,0,1])
            self._move(self.pdx * 0.55, self.pdy * 0.55, walls)

        # Receive arc hits
        for arc in arcs:
            if arc.owner == "player" and id(self) not in arc.hit and arc.hits(self.rect):
                arc.hit.add(id(self))
                self.hp -= arc.dmg
                self.flash = 10
                # knockback away from arc source
                kdx = self.rect.centerx - arc.cx
                kdy = self.rect.centery - arc.cy
                kl  = math.hypot(kdx, kdy) or 1
                self.kbx = kdx/kl * arc.kb
                self.kby = kdy/kl * arc.kb
                spawn_float(self.rect.centerx, self.rect.top, f"-{arc.dmg}", GOLD)
                spawn_particles(self.rect.centerx, self.rect.centery, RED, 8, 3)
                if self.hp <= 0:
                    self.dead = True

    def _move(self, dx, dy, walls):
        self.rect.x += int(dx)
        for w in walls:
            if self.rect.colliderect(w):
                if dx > 0: self.rect.right  = w.left
                else:       self.rect.left  = w.right
        self.rect.y += int(dy)
        for w in walls:
            if self.rect.colliderect(w):
                if dy > 0: self.rect.bottom = w.top
                else:       self.rect.top   = w.bottom

    def draw(self, surface, camera):
        r = camera.apply(self.rect)
        c = WHITE if self.flash % 2 == 1 else self.color
        pygame.draw.rect(surface, c, r, border_radius=4)
        # Angry eyes
        pygame.draw.circle(surface, RED, (r.x + 7,  r.centery - 2), 3)
        pygame.draw.circle(surface, RED, (r.right - 7, r.centery - 2), 3)
        # HP bar
        bw = self.rect.width + 6
        pygame.draw.rect(surface, DARK_RED, (r.x - 3, r.y - 8, bw, 4), border_radius=2)
        filled = int(bw * self.hp / self.max_hp)
        pygame.draw.rect(surface, GREEN,    (r.x - 3, r.y - 8, filled, 4), border_radius=2)

# ── Boss ──────────────────────────────────────────────────────────────────────
class Boss:
    def __init__(self, x, y):
        self.rect    = pygame.Rect(x, y, 64, 64)
        self.hp      = 600
        self.max_hp  = 600
        self.vx = self.vy = 0.0
        self.speed   = 2.0
        self.atk_cd  = 0
        self.flash   = 0
        self.dead    = False
        self.souls   = 400
        self.enraged = False
        self.kbx = self.kby = 0.0
        self.phase_announced = False
        self.slam_cd   = 0
        self.orbit_angle = 0.0   # for circling orbs in phase 2
        self.breath_cd = 0

    def update(self, player, walls, arcs, all_arcs):
        if self.dead: return
        if self.atk_cd  > 0: self.atk_cd  -= 1
        if self.flash   > 0: self.flash   -= 1
        if self.slam_cd > 0: self.slam_cd -= 1
        if self.breath_cd > 0: self.breath_cd -= 1

        if self.hp < self.max_hp * 0.5 and not self.enraged:
            self.enraged = True
            self.speed   = 3.0
            spawn_particles(self.rect.centerx, self.rect.centery, BOSS_COL, 50, 10)
            spawn_float(self.rect.centerx, self.rect.top - 30, "ENRAGED!", (255, 50, 50), "lg")

        # Knockback decay
        if abs(self.kbx) > 0.3 or abs(self.kby) > 0.3:
            self._move(self.kbx, self.kby, walls)
            self.kbx *= 0.7
            self.kby *= 0.7

        dist = math.hypot(player.rect.centerx - self.rect.centerx,
                          player.rect.centery - self.rect.centery)

        # Chase
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        l  = math.hypot(dx, dy) or 1
        self.vx += dx/l * 0.6
        self.vy += dy/l * 0.6
        self.vx *= 0.82
        self.vy *= 0.82
        self._move(self.vx * self.speed * 0.5, self.vy * self.speed * 0.5, walls)

        # Melee
        if dist < 50 and self.atk_cd == 0:
            player.take_damage(28 if self.enraged else 18)
            self.atk_cd = 50

        # Phase 1: radial burst
        if not self.enraged and self.slam_cd == 0:
            for i in range(8):
                a = i * 45
                all_arcs.append(AttackArc(
                    self.rect.centerx, self.rect.centery,
                    a, 30, 130, 16, CRIMSON, "boss", 3))
            self.slam_cd = 130

        # Phase 2: tighter spiral + breath cone
        if self.enraged:
            self.orbit_angle += 3
            if self.slam_cd == 0:
                for i in range(12):
                    a = self.orbit_angle + i * 30
                    all_arcs.append(AttackArc(
                        self.rect.centerx, self.rect.centery,
                        a, 20, 150, 20, ORANGE, "boss", 4))
                self.slam_cd = 80
            if self.breath_cd == 0:
                # aimed breath
                aim = math.degrees(math.atan2(
                    player.rect.centery - self.rect.centery,
                    player.rect.centerx - self.rect.centerx))
                all_arcs.append(AttackArc(
                    self.rect.centerx, self.rect.centery,
                    aim, 55, 200, 25, AMBER, "boss", 5))
                self.breath_cd = 60

        # Receive hits
        for arc in arcs:
            if arc.owner == "player" and id(self) not in arc.hit and arc.hits(self.rect):
                arc.hit.add(id(self))
                self.hp -= arc.dmg
                self.flash = 8
                kdx = self.rect.centerx - arc.cx
                kdy = self.rect.centery - arc.cy
                kl  = math.hypot(kdx, kdy) or 1
                self.kbx = kdx/kl * arc.kb * 0.4
                self.kby = kdy/kl * arc.kb * 0.4
                spawn_float(self.rect.centerx, self.rect.top, f"-{arc.dmg}", GOLD)
                spawn_particles(self.rect.centerx, self.rect.centery, RED, 12, 4)
                if self.hp <= 0:
                    self.hp = 0; self.dead = True
                    spawn_particles(self.rect.centerx, self.rect.centery, BOSS_COL, 80, 12)
                    spawn_float(self.rect.centerx, self.rect.centery - 50, "SLAIN", GOLD, "lg")

    def _move(self, dx, dy, walls):
        self.rect.x += int(dx)
        for w in walls:
            if self.rect.colliderect(w):
                if dx > 0: self.rect.right  = w.left
                else:       self.rect.left  = w.right
        self.rect.y += int(dy)
        for w in walls:
            if self.rect.colliderect(w):
                if dy > 0: self.rect.bottom = w.top
                else:       self.rect.top   = w.bottom

    def draw(self, surface, camera):
        r = camera.apply(self.rect)
        bc = WHITE if self.flash % 2 == 1 else (BOSS_COL if self.enraged else ORANGE)

        # Outer glow
        glow = pygame.Surface((r.width+30, r.height+30), pygame.SRCALPHA)
        gc   = (*bc, 35)
        pygame.draw.ellipse(glow, gc, (0, 0, r.width+30, r.height+30))
        surface.blit(glow, (r.x - 15, r.y - 15))

        pygame.draw.rect(surface, bc, r, border_radius=10)
        pygame.draw.rect(surface, GOLD, r, 2, border_radius=10)

        # Crown
        for i in range(5):
            sx = r.x + 4 + i * (r.width - 8) // 4
            pygame.draw.polygon(surface, GOLD, [
                (sx, r.y + 2), (sx + 5, r.y - 14), (sx + 10, r.y + 2)])

        # Big eye
        cx, cy = r.centerx, r.centery + 4
        pygame.draw.circle(surface, WHITE, (cx, cy), 14)
        if self.enraged:
            pygame.draw.circle(surface, (255, 20, 20), (cx, cy), 10)
        pygame.draw.circle(surface, BLACK, (cx, cy), 6)
        pygame.draw.circle(surface, WHITE, (cx + 2, cy - 2), 2)

        # Boss HP bar (bottom center)
        bar = pygame.Rect(WIDTH//2 - 220, HEIGHT - 64, 440, 22)
        pygame.draw.rect(surface, DARK_RED, bar, border_radius=5)
        filled = int(440 * self.hp / self.max_hp)
        col    = BOSS_COL if self.enraged else ORANGE
        pygame.draw.rect(surface, col, (bar.x, bar.y, filled, 22), border_radius=5)
        pygame.draw.rect(surface, GOLD, bar, 2, border_radius=5)
        # Phase pip
        pip_x = bar.x + 220
        pygame.draw.line(surface, GOLD, (pip_x, bar.y), (pip_x, bar.y+22), 2)
        lbl = font_sm.render("THE ASHEN KING", True, GOLD)
        surface.blit(lbl, (WIDTH//2 - lbl.get_width()//2, HEIGHT - 90))

# ── HUD ───────────────────────────────────────────────────────────────────────
def draw_hud(surface, player):
    # HP
    pygame.draw.rect(surface, (40, 10, 10), (20, 20, 180, 18), border_radius=4)
    hw = int(180 * player.hp / player.max_hp)
    pygame.draw.rect(surface, RED,           (20, 20, hw,  18), border_radius=4)
    pygame.draw.rect(surface, WHITE,         (20, 20, 180, 18), 1, border_radius=4)
    surface.blit(font_sm.render(f"HP  {player.hp}/{player.max_hp}", True, WHITE), (24, 22))

    # Stamina
    pygame.draw.rect(surface, (10, 30, 10), (20, 44, 180, 10), border_radius=3)
    sw = int(180 * player.stamina / player.max_st)
    col = GREEN if player.stamina > 30 else AMBER
    pygame.draw.rect(surface, col,           (20, 44, sw,  10), border_radius=3)
    pygame.draw.rect(surface, WHITE,         (20, 44, 180, 10), 1, border_radius=3)

    # Souls
    surface.blit(font_sm.render(f"SOULS  {player.souls}", True, GOLD), (20, 62))

    # Combo
    if player.combo_timer > 0 and player.combo > 1:
        c = GOLD if player.combo < 4 else (255, 80, 80)
        txt = font_md.render(f"x{player.combo} COMBO", True, c)
        surface.blit(txt, (20, 85))

    # Attack key legend (bottom left)
    legend_y = HEIGHT - 20
    for i, (name, adef) in enumerate(ATTACK_DEFS.items()):
        cd  = player.attack_cds[name]
        rdy = cd == 0 and player.stamina >= adef["st"]
        col = adef["color"] if rdy else LIGHT
        key_name = pygame.key.name(adef["key"]).upper()
        txt = font_xs.render(f"[{key_name}] {adef['name']}", True, col)
        bx  = 20 + i * 140
        by  = legend_y - txt.get_height()
        # cooldown bar
        if cd > 0:
            bar_w = 130
            filled = int(bar_w * (1 - cd / adef["cd"]))
            pygame.draw.rect(surface, MID,   (bx, by + 16, bar_w, 3))
            pygame.draw.rect(surface, col,   (bx, by + 16, filled, 3))
        surface.blit(txt, (bx, by))

    # Roll hint
    surface.blit(font_xs.render("[SHIFT] Roll   [WASD] Move   [MOUSE] Aim", True, LIGHT),
                 (WIDTH - 340, HEIGHT - 24))

def draw_overlay(surface, title, sub, col):
    ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 170))
    surface.blit(ov, (0, 0))
    t1 = font_xl.render(title, True, col)
    t2 = font_md.render(sub,   True, WHITE)
    surface.blit(t1, (WIDTH//2 - t1.get_width()//2, HEIGHT//2 - 70))
    surface.blit(t2, (WIDTH//2 - t2.get_width()//2, HEIGHT//2 + 10))

# ── Init game state ───────────────────────────────────────────────────────────
def make_enemies():
    return [
        Enemy(420, 310, hp=70,  speed=1.5, color=PURPLE,           dmg=14, souls=12),
        Enemy(620, 200, hp=90,  speed=1.7, color=(170, 45, 170),   dmg=18, souls=16),
        Enemy(320, 520, hp=60,  speed=1.3, color=(110, 25, 190),   dmg=12, souls=10),
        Enemy(780, 420, hp=110, speed=1.9, color=(185, 25, 105),   dmg=22, souls=22),
        Enemy(510, 640, hp=80,  speed=1.6, color=PURPLE,           dmg=16, souls=14),
        Enemy(940, 260, hp=100, speed=1.8, color=(145, 40, 165),   dmg=20, souls=18),
        Enemy(700, 700, hp=75,  speed=1.5, color=(120, 30, 200),   dmg=15, souls=13),
    ]

player   = Player()
camera   = Camera()
enemies  = make_enemies()
boss     = Boss(1280, 390)
arcs     = []
boss_triggered = False
boss_defeated  = False
boss_name_timer = 0
pygame.mouse.set_visible(True)

# ── Main loop ─────────────────────────────────────────────────────────────────
running = True
while running:
    clock.tick(FPS)

    # Mouse world position
    mx, my = pygame.mouse.get_pos()
    mouse_world = (mx + camera.x, my + camera.y)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: running = False
            if event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT:
                player.roll()
            if not player.dead:
                player.try_attack(event.key, arcs)
            if event.key == pygame.K_r and player.dead:
                player   = Player()
                enemies  = make_enemies()
                boss     = Boss(1280, 390)
                arcs.clear(); particles.clear(); floats.clear()
                boss_triggered = boss_defeated = False
                boss_name_timer = 0

    keys = pygame.key.get_pressed()
    player.update(keys, WALL_RECTS, mouse_world)
    camera.update(player)

    # Boss trigger zone
    BOSS_ZONE = pygame.Rect(27*TILE, 7*TILE, 14*TILE, 8*TILE)
    if not boss_triggered and BOSS_ZONE.colliderect(player.rect):
        boss_triggered  = True
        boss_name_timer = 200
        spawn_particles(boss.rect.centerx, boss.rect.centery, BOSS_COL, 50, 9)

    # Update arcs
    for arc in arcs[:]:
        arc.update()
        if arc.life <= 0:
            arcs.remove(arc)
            continue
        # wall clip
        for w in WALL_RECTS:
            wx = int(arc.cx); wy = int(arc.cy)
            if w.collidepoint(wx, wy):
                arcs.remove(arc)
                break

    # Update enemies
    for e in enemies[:]:
        e.update(player, WALL_RECTS, arcs)
        if e.dead:
            player.souls += e.souls
            spawn_float(e.rect.centerx, e.rect.top - 12, f"+{e.souls}", GOLD)
            spawn_particles(e.rect.centerx, e.rect.centery, e.color, 20, 5)
            camera.do_shake(3)
            enemies.remove(e)

    # Update boss
    if boss_triggered and not boss.dead:
        boss.update(player, WALL_RECTS, arcs, arcs)
    if boss.dead and not boss_defeated:
        boss_defeated = True
        player.souls += boss.souls
        spawn_float(boss.rect.centerx, boss.rect.top - 30, f"+{boss.souls}", GOLD, "lg")
        camera.do_shake(12)

    # Boss arc hits player
    for arc in arcs:
        if arc.owner == "boss" and arc.hits(player.rect) and id(player) not in arc.hit:
            arc.hit.add(id(player))
            player.take_damage(arc.dmg)
            camera.do_shake(5)

    # ── Draw ──────────────────────────────────────────────────────────────────
    screen.fill(BLACK)
    draw_map(screen, camera)
    update_draw_particles(screen, camera)

    for e in enemies:
        e.draw(screen, camera)

    if boss_triggered and not boss.dead:
        boss.draw(screen, camera)

    # Draw arcs
    for arc in arcs:
        arc.draw(screen, camera)

    player.draw(screen, camera)
    update_draw_floats(screen, camera)
    draw_hud(screen, player)

    # Crosshair at mouse
    mx, my = pygame.mouse.get_pos()
    pygame.draw.line(screen, GOLD, (mx-10, my), (mx+10, my), 1)
    pygame.draw.line(screen, GOLD, (mx, my-10), (mx, my+10), 1)
    pygame.draw.circle(screen, GOLD, (mx, my), 6, 1)

    # Boss name intro
    if boss_name_timer > 0:
        boss_name_timer -= 1
        a = min(255, boss_name_timer * 3)
        t1 = font_lg.render("THE ASHEN KING", True, GOLD)
        t2 = font_sm.render("Lord of Cinders  —  Phase I", True, ORANGE)
        t1.set_alpha(a); t2.set_alpha(a)
        screen.blit(t1, (WIDTH//2 - t1.get_width()//2, HEIGHT//2 - 36))
        screen.blit(t2, (WIDTH//2 - t2.get_width()//2, HEIGHT//2 + 10))

    if player.dead:
        draw_overlay(screen, "YOU DIED", "Press R to try again", RED)
    elif boss_defeated:
        draw_overlay(screen, "VICTORY", f"Souls: {player.souls}  —  ESC to quit", GOLD)

    pygame.display.flip()

pygame.quit()
