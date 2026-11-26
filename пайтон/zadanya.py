import random
import pygame

pygame.init()

width, height = 900, 450
win = pygame.display.set_mode((width, height))
pygame.display.set_caption("DinoREEEX Game")

dino_img = pygame.image.load("пайтон/dino.png")     
base_obstacle_img = pygame.image.load("пайтон/cactus.png")
ground_img = pygame.image.load("пайтон/ground (2).png")

dino_img = pygame.transform.scale(dino_img, (60, 60))
ground_img = pygame.transform.scale(ground_img, (width, 90))

OBSTACLE_TYPES = [(40, 60, 10), (30, 80, 12), (60, 40, 9)]

jump_count = 0


class Dino:

    def __init__(self):
        self.image = dino_img
        self.x = 50
        self.y = height - self.image.get_height() - 50
        self.vel_y = 0
        self.gravity = 1
        self.jump_height = -18
        self.is_jumping = False
        self.rect = pygame.Rect(
            self.x, self.y, self.image.get_width(), self.image.get_height()
        )

    def update(self):
        if self.is_jumping:
            self.vel_y += self.gravity
            self.y += self.vel_y
            if self.y >= height - self.image.get_height() - 50:
                self.y = height - self.image.get_height() - 50
                self.is_jumping = False
        self.rect.topleft = (self.x, self.y)

    def jump(self):
        global jump_count
        if not self.is_jumping:
            self.is_jumping = True
            self.vel_y = self.jump_height
            jump_count += 1
            print(f"JUMP COUNT YEAH: {jump_count}")

    def draw(self, surface):
        surface.blit(self.image, (self.x, self.y))


class Ground:

    def __init__(self):
        self.image = ground_img
        self.x = 0
        self.vel = 6
        self.rect = pygame.Rect(self.x, height - 90, width, 50)

    def update(self):
        self.x -= self.vel
        if self.x <= -width:
            self.x = 0
        self.rect.topleft = (self.x, height - 90)

    def draw(self, surface):
        surface.blit(self.image, (self.x, height - 90))
        surface.blit(self.image, (self.x + width, height - 90))


class Obstacle:

    def __init__(self):
        w, h, speed = random.choice(OBSTACLE_TYPES)
        self.image = pygame.transform.scale(base_obstacle_img, (w, h))
        self.x = width
        self.y = height - h - 50
        self.vel = 12
        self.rect = pygame.Rect(
            self.x, self.y, self.image.get_width(), self.image.get_height()
        )

    def update(self):
        self.x -= self.vel
        self.rect.topleft = (self.x, self.y)
        if self.x < -self.image.get_width():
            return True
        return False

    def draw(self, surface):
        surface.blit(self.image, (self.x, self.y))


dino = Dino()
obstacle = Obstacle()
ground = Ground()

score = 0
record = 0
font = pygame.font.SysFont("Arial", 30)
clock = pygame.time.Clock()
run = True

WHITE = (255, 255, 255)
GREEN = (50, 205, 50)
BLACK = (0, 0, 0)

while run:
    clock.tick(30)

    bg_color = GREEN if score >= 100 else WHITE
    win.fill(bg_color)


    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                dino.jump()


    ground.update()
    dino.update()

    if obstacle.update():
        score += 1
        if score > record:
            record = score
        obstacle = Obstacle()

    # Столкновение
    if dino.rect.colliderect(obstacle.rect):
        print(f"GAME OVER!!! YOUR SCORE: {score}")
        run = False

    # Отрисовка
    ground.draw(win)
    dino.draw(win)
    obstacle.draw(win)

    # Текст счета и рекорда
    score_text = font.render(f"SCORE: {score}", True, BLACK)
    record_text = font.render(f"RECORD: {record}", True, BLACK)
    win.blit(score_text, (10, 10))
    win.blit(record_text, (10, 45))

    pygame.display.update()

pygame.quit()