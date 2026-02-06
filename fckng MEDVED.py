import pygame, random, math, sys, time
import numpy as np

# --- Настройки ---
WIDTH, HEIGHT = 1450, 900
FPS = 60
BASE_RECT = pygame.Rect(450, 650, 220, 220)
COLORS = [(57, 255, 20), (255, 0, 255), (0, 255, 255), (255, 255, 0)]

GUN_TYPES = [
    ("Винтовка", (0, 150, 200), 1.2), ("Снайперка", (200, 50, 50), 3.5), 
    ("ПП", (50, 200, 100), 0.6), ("Плазма", (150, 50, 200), 2.5),
    ("Дробовик", (255, 128, 0), 1.8), ("Рельса", (200, 200, 255), 4.0)
]

RES_TYPES = [
    ("Биомасса", (100, 255, 100), 25), ("Детали", (180, 180, 180), 12),
    ("Энергокуб", (0, 200, 255), 18), ("Ядро", (255, 215, 0), 40),
    ("Наниты", (150, 50, 255), 15)
]

THOUGHTS = ["Нужно больше ресурсов...", "Вижу цель!", "Где пушка?", "Медведь слишком силен", "Сканирую периметр", "Оптимизация маршрута..."]

class Brain:
    def __init__(self, weights=None, gen=1):
        self.w = weights if weights is not None else np.random.randn(2, 7) * 0.8
        self.gen = gen
        self.last_out = np.zeros(2)
    def predict(self, inputs):
        self.last_out = np.tanh(np.dot(self.w, inputs))
        return self.last_out
    def mutate(self):
        return Brain(self.w + np.random.randn(2, 7) * 0.15, self.gen + 1)

class Figure:
    def __init__(self, x, y, id_num, brain=None):
        self.id, self.name = id_num, random.choice(['Зеро', 'Титан', 'Призрак', 'Вектор', 'Омега'])
        self.kind = random.choice(['Круг', 'Квадрат', 'Ромб'])
        self.x, self.y = float(x), float(y)
        self.angle = random.uniform(0, 6.28)
        self.color = random.choice(COLORS)
        self.hp, self.brain = 100.0, brain if brain else Brain()
        self.collected, self.weapon, self.dmg_mod = 0, None, 0.0
        self.speed, self.target_line_pos = 2.8, (float(x), float(y))
        self.birth_time = time.time()
        self.lifespan = random.randint(420, 900)
        self.thought = "Инициализация..."
        self.thought_timer = 0

    def update(self, res_list, gun_list, bear, enemies):
        now = time.time()
        if now - self.birth_time > self.lifespan: self.hp = -1; return
        
        if now > self.thought_timer:
            self.thought = random.choice(THOUGHTS)
            self.thought_timer = now + random.randint(3, 7)

        nr = min(res_list, key=lambda r: math.dist((self.x, self.y), r["pos"])) if res_list else None
        ng = min(gun_list, key=lambda g: math.dist((self.x, self.y), g["pos"])) if gun_list else None
        ne = min(enemies, key=lambda e: math.dist((self.x, self.y), e["pos"])) if enemies else None

        if self.hp < 45 and nr: self.target_line_pos = nr["pos"]; self.thought = "Мне нужно лечиться!"
        elif not self.weapon and ng: self.target_line_pos = ng["pos"]
        elif ne and math.dist((self.x, self.y), ne["pos"]) < 400: self.target_line_pos = ne["pos"]
        elif bear["alive"]: self.target_line_pos = (bear["x"], bear["y"])
        elif nr: self.target_line_pos = nr["pos"]

        d_targ = math.dist((self.x, self.y), self.target_line_pos)
        inputs = np.array([self.hp/100, 1.0 if self.weapon else 0, d_targ/1000, 0.5, 0.5, self.x/WIDTH, self.y/HEIGHT])
        out = self.brain.predict(inputs)
        
        self.angle += float(out[0]) * 0.2
        spd = (float(out[1]) + 1.5) * self.speed
        self.x = np.clip(self.x + math.cos(self.angle) * spd, 450, WIDTH-30)
        self.y = np.clip(self.y + math.sin(self.angle) * spd, 30, HEIGHT-30)

        if nr and math.dist((self.x, self.y), nr["pos"]) < 25:
            self.collected += 1; self.hp = min(100, self.hp + nr["heal"])
            res_list.remove(nr); r_new = random.choice(RES_TYPES)
            res_list.append({"pos": (random.randint(500, 1350), random.randint(100, 800)), "name": r_new[0], "color": r_new[1], "heal": r_new[2]})
        
        if ng and math.dist((self.x, self.y), ng["pos"]) < 25 and not self.weapon:
            self.weapon, self.dmg_mod = ng["name"], ng["dmg"]
            gun_list.remove(ng); g_new = random.choice(GUN_TYPES)
            gun_list.append({"pos": (random.randint(500, 1300), random.randint(200, 800)), "name": g_new[0], "color": g_new[1], "dmg": g_new[2]})

        if self.weapon:
            if ne and math.dist((self.x, self.y), ne["pos"]) < 120:
                ne["hp"] -= self.dmg_mod; pygame.draw.line(pygame.display.get_surface(), self.color, (self.x, self.y), ne["pos"], 1)
                if ne["hp"] <= 0: enemies.remove(ne); self.collected += 3
            elif bear["alive"] and math.dist((self.x, self.y), (bear["x"], bear["y"])) < 180:
                bear["hp"] -= 0.4 * self.dmg_mod; self.hp -= 0.1

    def draw(self, screen):
        px, py = int(self.x), int(self.y)
        pygame.draw.line(screen, (30, 35, 50), (px, py), (int(self.target_line_pos[0]), int(self.target_line_pos[1])), 1)
        if self.kind == 'Круг': pygame.draw.circle(screen, self.color, (px, py), 14, 2)
        elif self.kind == 'Квадрат': pygame.draw.rect(screen, self.color, (px-12, py-12, 24, 24), 2)
        else: pygame.draw.polygon(screen, self.color, [(px, py-18), (px-14, py), (px, py+18), (px+14, py)], 2)
        
        if self.weapon:
            gx = px + math.cos(self.angle) * 16
            gy = py + math.sin(self.angle) * 16
            pygame.draw.rect(screen, (200, 200, 200), (gx-4, gy-2, 12, 5)) 
            pygame.draw.rect(screen, (100, 100, 100), (gx-2, gy, 4, 6))

        pygame.draw.rect(screen, (0, 200, 0), (px-15, py-28, int(30*(max(0, self.hp/100))), 4))

def draw_bear(screen, b):
    bx, by = int(b['x']), int(b['y'])
    for off in [-45, 45]:
        pygame.draw.circle(screen, (50, 30, 15), (bx+off, by-55), 22)
        pygame.draw.circle(screen, (80, 50, 30), (bx+off, by-55), 14)
    pygame.draw.circle(screen, (90, 60, 40), (bx, by+20), 75)
    pygame.draw.circle(screen, (110, 80, 55), (bx, by-30), 60)
    pygame.draw.ellipse(screen, (140, 110, 85), (bx-25, by-25, 50, 40))
    pygame.draw.circle(screen, (20, 20, 20), (bx, by-15), 8)
    for ex in [-18, 18]:
        pygame.draw.circle(screen, (0, 0, 0), (bx+ex, by-45), 7)
        pygame.draw.circle(screen, (255, 255, 255), (bx+ex-2, by-47), 2)
    for lx in [-60, 60]:
        pygame.draw.circle(screen, (90, 60, 40), (bx+lx, by+60), 25)
        for i in range(3): pygame.draw.line(screen, (20, 20, 20), (bx+lx-10+i*10, by+75), (bx+lx-10+i*10, by+85), 3)
    pygame.draw.rect(screen, (100, 0, 0), (bx-50, by-115, 100, 10))
    pygame.draw.rect(screen, (0, 255, 100), (bx-50, by-115, int(100*(max(0, b['hp'])/b['max'])), 10))

def draw_neuro(screen, x, y, figure, font):
    in_names = ["ХП", "ОРЖ", "ЦЕЛЬ", "X-p", "Y-p", "X-f", "Y-f"]
    for i, name in enumerate(in_names):
        txt = font.render(name, True, (120, 120, 150))
        screen.blit(txt, (x-45, y + i*16))
        for j in range(2):
            w = figure.brain.w[j][i]
            col = (0, 255, 100) if w > 0 else (255, 50, 50)
            thickness = int(abs(w)*3) + 1
            pygame.draw.line(screen, col, (x+5, y+i*16+7), (x+70, y+j*60+20), thickness)
    for i, out in enumerate(["ПОВ", "СКОР"]):
        screen.blit(font.render(out, True, (120, 120, 150)), (x+80, y+i*60+15))

def run():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    f_ui = pygame.font.SysFont("Courier New", 18, bold=True)
    f_sm = pygame.font.SysFont("Courier New", 12, bold=True)
    f_map = pygame.font.SysFont("Courier New", 10, bold=True)
    
    start_sim_time = time.time()
    total_mutations = 0
    osc_data = []

    entities = [Figure(BASE_RECT.centerx, BASE_RECT.centery, random.randint(100, 999))]
    res_objs = [{"pos": (random.randint(500, 1350), random.randint(100, 800)), "name": r[0], "color": r[1], "heal": r[2]} for _ in range(35) for r in [random.choice(RES_TYPES)]]
    guns = [{"pos": (random.randint(500, 1300), random.randint(200, 800)), "name": g[0], "color": g[1], "dmg": g[2]} for _ in range(6) for g in [random.choice(GUN_TYPES)]]
    enemies = []
    bear = {"x": 1150, "y": 450, "hp": 5000, "max": 5000, "alive": True, "respawn_time": 0}
    last_enemy, last_evo = time.time(), time.time()

    while True:
        now = time.time()
        screen.fill((5, 8, 15))
        for x in range(440, WIDTH, 50): pygame.draw.line(screen, (15, 20, 35), (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, 50): pygame.draw.line(screen, (15, 20, 35), (440, y), (WIDTH, y), 1)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()

        if now - last_enemy > 15 and len(enemies) < 5:
            enemies.append({"pos": (random.randint(500, 1300), random.randint(100, 800)), "hp": 60})
            last_enemy = now

        if now - last_evo > 300: 
            best = max(entities, key=lambda e: e.collected).brain if entities else None
            entities.append(Figure(BASE_RECT.centerx, BASE_RECT.centery, random.randint(100, 999), brain=best.mutate() if best else None))
            total_mutations += 1
            last_evo = now

        if bear["alive"]:
            draw_bear(screen, bear)
            if bear["hp"] <= 0: bear["alive"], bear["respawn_time"] = False, now + 180
        elif now > bear["respawn_time"]: bear["hp"], bear["alive"] = 5000, True

        for r in res_objs: 
            pygame.draw.circle(screen, r["color"], (int(r["pos"][0]), int(r["pos"][1])), 5, 1)
            lbl = f_map.render(f"{r['name']}(+{r['heal']})", True, r["color"])
            screen.blit(lbl, (int(r["pos"][0])-20, int(r["pos"][1])+8))
            
        for g in guns: 
            pygame.draw.rect(screen, g["color"], (int(g["pos"][0]), int(g["pos"][1]), 16, 8), 1)
            lbl = f_map.render(f"{g['name']}(x{g['dmg']})", True, g["color"])
            screen.blit(lbl, (int(g["pos"][0])-20, int(g["pos"][1])+10))

        for e in enemies:
            ex, ey = e["pos"]
            pts = [(ex + 10 * math.cos(i * math.pi/2.5), ey + 10 * math.sin(i * math.pi/2.5)) for i in range(5)]
            pygame.draw.polygon(screen, (255, 50, 50), pts, 1)

        for f in entities[:]:
            f.update(res_objs, guns, bear, enemies)
            if f.hp <= 0:
                entities.remove(f)
                best = max(entities, key=lambda e: e.collected).brain if entities else None
                entities.append(Figure(BASE_RECT.centerx, BASE_RECT.centery, random.randint(100, 999), brain=best.mutate() if best else None))
                total_mutations += 1
            else: f.draw(screen)

        pygame.draw.rect(screen, (15, 15, 25), (0, 0, 440, HEIGHT))
        pygame.draw.line(screen, (50, 50, 80), (440, 0), (440, HEIGHT), 2)
        
        sim_elapsed = int(now - start_sim_time)
        stats = [
            f"GLOBAL TIME: {sim_elapsed//60:02d}:{sim_elapsed%60:02d}",
            f"TOTAL MUTATIONS: {total_mutations}",
            f"ACTIVE AGENTS: {len(entities)}"
        ]
        for i, txt in enumerate(stats):
            screen.blit(f_sm.render(txt, True, (0, 255, 150)), (20, 10 + i*15))

        for i, f in enumerate(entities[:6]):
            y = 70 + i * 125
            age = int(now - f.birth_time)
            screen.blit(f_ui.render(f"{f.name} #{f.id} [ПОК: {f.brain.gen}]", True, f.color), (20, y))
            screen.blit(f_sm.render(f"ПРОЖИЛ: {age//60}м {age%60}с | СБОР: {f.collected}", True, (180, 180, 180)), (20, y+22))
            screen.blit(f_sm.render(f"МЫСЛИ: {f.thought}", True, (150, 150, 150)), (20, y+40))
            screen.blit(f_sm.render(f"ОРУЖИЕ: {f.weapon or 'НЕТ'}", True, (0, 200, 220)), (20, y+58))
            draw_neuro(screen, 300, y+10, f, f_sm)

        pygame.draw.rect(screen, (10, 10, 20), (20, 815, 400, 70))
        if entities:
            osc_data.append(entities[0].brain.last_out[0] * 30)
            if len(osc_data) > 400: osc_data.pop(0)
            for i in range(1, len(osc_data)):
                pygame.draw.line(screen, (0, 255, 255), (20+i-1, 850-int(osc_data[i-1])), (20+i, 850-int(osc_data[i])), 1)
        screen.blit(f_sm.render("АКТИВНОСТЬ НЕЙРОНОВ (TOP-1)", True, (0, 255, 255)), (20, 795))

        pygame.display.flip(); clock.tick(FPS)

if __name__ == "__main__": run()
