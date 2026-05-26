# pajaki.py — Wyprawa kwadratowego węża

import pygame
import random
import time

pygame.init()

# =========================
# USTAWIENIA
# =========================

WIDTH = 1000
HEIGHT = 700
BLOCK = 25

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Wyprawa Węża")

clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 22)

# Kolory
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 100, 255)
GRAY = (120, 120, 120)
BROWN = (120, 70, 20)
PURPLE = (180, 0, 255)
YELLOW = (255, 255, 0)

# =========================
# MAPA
# =========================

platforms = []

# ziemia
for x in range(0, WIDTH, BLOCK):
    platforms.append((x, HEIGHT - BLOCK))

# poziom 1
for x in range(150, 350, BLOCK):
    platforms.append((x, 550))

for x in range(450, 650, BLOCK):
    platforms.append((x, 450))

# górki
for x in range(350, 450, BLOCK):
    platforms.append((x, 525))

for x in range(450, 550, BLOCK):
    platforms.append((x, 500))

for x in range(550, 650, BLOCK):
    platforms.append((x, 475))

# poziom 2
for x in range(250, 450, BLOCK):
    platforms.append((x, 350))

for x in range(600, 850, BLOCK):
    platforms.append((x, 250))


# =========================
# ZMIENNE ROZGRYWKI
# =========================

level = 1
snake = []
snake_speed = 1
snake_delay = 0.4  # Zmniejszono opóźnienie, aby wąż nie stał w miejscu
last_move = time.time()
hearts = 0

vegetable = [400, HEIGHT - BLOCK * 2]
portal = [850, HEIGHT - BLOCK * 2]

bullets = []
last_shot = 0

spiders = []
last_spider_move = time.time()

boss = {
    "x": 700,
    "y": HEIGHT - BLOCK * 3,
    "hp": 10
}

vegetables_eaten = 0
hearts_lost = 0
spiders_killed = 0
player_name = ""
restart_button = pygame.Rect(350, 520, 300, 60)
space_clicks = 0

# =========================
# FUNKCJE
# =========================

def init_game():
    global snake, hearts, snake_delay, level, spiders, bullets, boss, vegetables_eaten, hearts_lost, spiders_killed
    level = 1
    vegetables_eaten = 0
    hearts_lost = 0
    spiders_killed = 0
    snake_delay = 0.4
    bullets.clear()
    boss["hp"] = 10
    
    snake = [
        [100, HEIGHT - BLOCK * 2],
        [75, HEIGHT - BLOCK * 2],
        [50, HEIGHT - BLOCK * 2]
    ]
    hearts = len(snake)
    spawn_spiders()

def spawn_spiders():
    global spiders
    spiders.clear()
    for i in range(4 + level):
        while True:
            x = random.randint(5, 35) * BLOCK
            y = random.choice([HEIGHT - BLOCK * 2, 550 - BLOCK, 450 - BLOCK, 350 - BLOCK])
            
            too_close = False
            for segment in snake:
                if abs(segment[0] - x) < 150:
                    too_close = True
            
            if not too_close:
                spiders.append([x, y])
                break

# Inicjalizacja węża i pająków przed pętlą menu

init_game()

# =========================
# MENU STARTOWE
# =========================

menu = True

while menu:
    screen.fill((15, 15, 15))

    title = font.render("WYPRAWA KWADRATOWEGO WĘŻA", True, GREEN)
    screen.blit(title, (280, 40))

    instructions = [
        "WPISZ NICK I ENTER",
        "WASD - ruch (klikaj pojedynczo lub trzymaj)",
        "SPACJA - strzał",
        "Zielone = warzywa",
        "Czerwone = pająki",
    ]

    y = 150
    for line in instructions:
        txt = font.render(line, True, WHITE)
        screen.blit(txt, (280, y))
        y += 40

    input_box = pygame.Rect(330, 520, 340, 50)
    pygame.draw.rect(screen, WHITE, input_box, 2)

    nick_surface = font.render(player_name, True, WHITE)
    screen.blit(nick_surface, (350, 535))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                if player_name.strip() != "":
                    menu = False
            elif event.key == pygame.K_BACKSPACE:
                player_name = player_name[:-1]
            else:
                if len(player_name) < 15 and event.unicode.isprintable():
                    player_name += event.unicode

    pygame.display.update()
    clock.tick(60)

# Reset pająków pod poprawny poziom po menu

spawn_spiders()

# =========================
# GRA
# =========================

running = True
game_over = False
victory = False

while running:
    clock.tick(60)
    
    if game_over or victory:
        screen.fill(BLACK)
        
        if game_over:
            end_title = font.render("GRA UKOŃCZONA - PRZEGRAŁEŚ", True, RED)
        else:
            end_title = font.render("GRATULACJE - WYGRAŁEŚ!", True, YELLOW)
            
        screen.blit(end_title, (350, 150))
        
        stats = [
            f"Gracz: {player_name}",
            f"Poziom: {level}",
            f"Zjedzone warzywa: {vegetables_eaten}",
            f"Stracone życia: {hearts_lost}",
            f"Zabite pająki: {spiders_killed}"
        ]
        
        y = 220
        for stat in stats:
            stat_surface = font.render(stat, True, WHITE)
            screen.blit(stat_surface, (380, y))
            y += 40
            
        pygame.draw.rect(screen, GRAY, restart_button)
        btn_txt = font.render("ZAGRAJ PONOWNIE", True, BLACK)
        screen.blit(btn_txt, (restart_button.x + 40, restart_button.y + 15))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_button.collidepoint(event.pos):
                    init_game()
                    game_over = False
                    victory = False
                    
        pygame.display.update()
        continue

    screen.fill(BLACK)

    # =========================
    # EVENTY
    # =========================

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if time.time() - last_shot >= 1.0:
                    head = snake[0]
                    bullets.append([head[0], head[1]])
                    last_shot = time.time()
                    space_clicks += 1
    keys = pygame.key.get_pressed()

    # =========================
    # RUCH WĘŻA
    # =========================

    if time.time() - last_move >= snake_delay:
        dx = 0
        dy = 0

        if keys[pygame.K_a]:
            dx = -BLOCK
        elif keys[pygame.K_d]:
            dx = BLOCK
        elif keys[pygame.K_w]:
            dy = -BLOCK
        elif keys[pygame.K_s]:
            dy = BLOCK

        if dx != 0 or dy != 0:
            new_head = [snake[0][0] + dx, snake[0][1] + dy]
            
            # Zapobieganie wychodzeniu poza ekran
            
            if 0 <= new_head[0] < WIDTH and 0 <= new_head[1] < HEIGHT:
                snake.insert(0, new_head)
                snake.pop()
            
            last_move = time.time()

    # =========================
    # JEDZENIE
    # =========================

    if snake[0][0] == vegetable[0] and snake[0][1] == vegetable[1]:
        snake.append([snake[-1][0], snake[-1][1]])
        hearts += 1
        vegetables_eaten += 1
        snake_delay = max(0.1, snake_delay * 0.9)

        vegetable = [
            random.randint(2, 35) * BLOCK,
            random.choice([HEIGHT - BLOCK * 2, 550 - BLOCK, 450 - BLOCK, 350 - BLOCK])
        ]

    # =========================
    # PORTAL
    # =========================

    if level < 3:
        if snake[0][0] == portal[0] and snake[0][1] == portal[1]:
            level += 1
            snake = [
                [100, HEIGHT - BLOCK * 2],
                [75, HEIGHT - BLOCK * 2],
                [50, HEIGHT - BLOCK * 2]
            ]
            hearts = len(snake)
            snake_delay = max(0.1, snake_delay * 0.9)
            spawn_spiders()

            portal = [
                random.randint(20, 35) * BLOCK,
                random.choice([HEIGHT - BLOCK * 2, 550 - BLOCK, 450 - BLOCK])
            ]

    # =========================
    # RUCH PAJĄKÓW
    # =========================

    if time.time() - last_spider_move >= max(0.2, snake_delay * 2):
        for spider in spiders:
            same_platform = abs(spider[1] - snake[0][1]) <= BLOCK
            if same_platform:
                if spider[0] < snake[0][0]:
                    spider[0] += BLOCK
                elif spider[0] > snake[0][0]:
                    spider[0] -= BLOCK
        last_spider_move = time.time()

    # =========================
    # STRZAŁY
    # =========================

    for bullet in bullets[:]:
        bullet[0] += BLOCK
        if bullet[0] > WIDTH:
            bullets.remove(bullet)

    # trafienie pająka
    
    for bullet in bullets[:]:
        for spider in spiders[:]:
            if abs(bullet[0] - spider[0]) < BLOCK and abs(bullet[1] - spider[1]) < BLOCK:
                if spider in spiders:
                    spiders.remove(spider)
                    spiders_killed += 1
                if bullet in bullets:
                    bullets.remove(bullet)

    # boss
    
    if level == 3:
        for bullet in bullets[:]:
            if (boss["x"] <= bullet[0] < boss["x"] + BLOCK * 2 and
                boss["y"] <= bullet[1] < boss["y"] + BLOCK * 2):
                boss["hp"] -= 1
                if bullet in bullets:
                    bullets.remove(bullet)
                if boss["hp"] <= 0:
                    victory = True

    # =========================
    # DOTKNIĘCIE PAJĄKA
    # =========================

    for spider in spiders[:]:
        if snake[0][0] == spider[0] and snake[0][1] == spider[1]:
            if len(snake) > 1:
                snake.pop()
            hearts -= 1
            hearts_lost += 1
            snake_delay *= 1.1
            spiders.remove(spider)  # Usunięcie pająka po zadaniu obrażeń

    # boss kolizja
    
    if level == 3:

        if (
            snake[0][0] >= boss["x"] and
            snake[0][0] < boss["x"] + BLOCK * 2 and
            snake[0][1] >= boss["y"] and
            snake[0][1] < boss["y"] + BLOCK * 2
        ):

            if len(snake) > 1:
                snake.pop()

            hearts -= 1
            hearts_lost += 1
            snake_delay *= 1.1

    # =========================
    # RYSOWANIE MAPY
    # =========================

    for block in platforms:
        pygame.draw.rect(screen, BROWN, (block[0], block[1], BLOCK, BLOCK))

    # warzywo
    pygame.draw.rect(screen, GREEN, (vegetable[0], vegetable[1], BLOCK, BLOCK))

    # portal
    if level < 3:
        pygame.draw.rect(screen, (0, 255, 100), (portal[0], portal[1], BLOCK, BLOCK))

    # wąż
    for segment in snake:
        pygame.draw.rect(screen, BLUE, (segment[0], segment[1], BLOCK, BLOCK))

    # pająki
    for spider in spiders:

        pygame.draw.rect(screen, RED, (spider[0], spider[1], BLOCK, BLOCK))

        # nogi
        pygame.draw.line(screen, WHITE, (spider[0], spider[1]), (spider[0] - 10, spider[1] - 10), 2)
        pygame.draw.line(screen, WHITE, (spider[0], spider[1]), (spider[0] + 10, spider[1] - 10), 2)
        pygame.draw.line(screen, WHITE, (spider[0], spider[1]), (spider[0] - 10, spider[1] + 10), 2)
        pygame.draw.line(screen, WHITE, (spider[0], spider[1]), (spider[0] + 10, spider[1] + 10), 2)

        pygame.draw.line(screen, WHITE, (spider[0] + 20, spider[1]), (spider[0] + 30, spider[1] - 10), 2)
        pygame.draw.line(screen, WHITE, (spider[0] + 20, spider[1]), (spider[0] + 30, spider[1] + 10), 2)
        pygame.draw.line(screen, WHITE, (spider[0] - 5, spider[1] + 20), (spider[0] - 15, spider[1] + 30), 2)
        pygame.draw.line(screen, WHITE, (spider[0] + 20, spider[1] + 20), (spider[0] + 30, spider[1] + 30), 2)

    # boss
    if level == 3:

        pygame.draw.rect(screen, PURPLE, (boss["x"], boss["y"], BLOCK * 2, BLOCK * 2))

        boss_text = font.render(f"Pajęczyca HP: {boss['hp']}", True, WHITE)
        screen.blit(boss_text, (700, 40))

    # pociski
    for bullet in bullets:
        pygame.draw.circle(screen, YELLOW, (bullet[0] + 10, bullet[1] + 10), 6)

    # HUD
    text1 = font.render(f"Etap: {level}", True, WHITE)
    text2 = font.render(f"Długość węża: {len(snake)}", True, WHITE)
    text3 = font.render(f"{player_name} | Serca: {hearts}", True, WHITE)
    text4 = font.render(f"Szybkość: {round(1/snake_delay, 2)}", True, WHITE)

    screen.blit(text1, (20, 20))
    screen.blit(text2, (20, 50))
    screen.blit(text3, (20, 80))
    screen.blit(text4, (20, 110))

    # =========================
    # KONIEC GRY
    # =========================

    if hearts <= 0:

        lose = font.render("PRZEGRANA", True, RED)
        screen.blit(lose, (450, 300))
        pygame.display.update()
        time.sleep(3)
        running = False

    if level == 3 and boss["hp"] <= 0:

        line1 = font.render("WYGRANA! POKONANO PAJĘCZYCĘ", True, GREEN)
        line2 = font.render(f"Warzywa: {vegetables_eaten}", True, GREEN)
        line3 = font.render(f"Strzały: {space_clicks}", True, GREEN)
        line4 = font.render(f"Stracone serca: {hearts_lost}", True, GREEN)
        line5 = font.render(f"Zabite pająki: {spiders_killed}", True, GREEN)

        # Wyświetlamy je na ekranie (zmieniając pozycję Y o 40 pikseli dla każdej linii)
        
        screen.blit(line1, (300, 300))
        screen.blit(line2, (300, 340))
        screen.blit(line3, (300, 380))
        screen.blit(line4, (300, 420))
        screen.blit(line5, (300, 460))

        # Odświeżenie i czekanie
        
        pygame.display.update()
        time.sleep(5)
        running = False

    pygame.display.update()
    clock.tick(60)
    
    # BOSS (PAJĘCZYCA) - dodany kierunek i czas ruchu
    
boss = {
    "x": 700,
    "y": HEIGHT - BLOCK * 3,
    "hp": 10,
    "direction": 1,       # 1 = w prawo, -1 = w lewo
    "last_move": time.time(),
    "speed_delay": 0.3    # prędkość ruchu (co ile sekund się przesuwa)
}


    
        
pygame.quit()