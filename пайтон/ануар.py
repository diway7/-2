import pygame

pygame.init()

# Настройки экрана
screen_width = 800
screen_height = 400
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Dino Game")

# Цвета
white = (255, 255, 255)
black = (0, 0, 0)

# Часы и FPS
clock = pygame.time.Clock()
fps = 30

# Шрифт для счета
font = pygame.font.SysFont("Arial", 24)

class Dino:
    def __init__(self):
        self.x = 50
        self.y = 300
        self.width = 40
        self.height = 80
        self.is_jumping = False
        self.jump_count = 10

    def draw(self, screen):
        pygame.draw.rect(screen, black, (self.x, self.y, self.width, self.height))

    def jump(self):
        if self.is_jumping:
            if self.jump_count >= -10:
                neg = 1
                if self.jump_count < 0:
                    neg = -1
                self.y -= (self.jump_count ** 2) * 0.5 * neg
                self.jump_count -= 1
            else:
                self.is_jumping = False
                self.jump_count = 10

class Obstacle:
    def __init__(self, x, y, width, height, speed):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = speed

    def draw(self, screen):
        pygame.draw.rect(screen, black, (self.x, self.y, self.width, self.height))

    def move(self):
        self.x -= self.speed
        if self.x < -self.width:
            self.x = screen_width

def display_score(score, screen):
    text = font.render(f"Score: {score}", True, black)
    screen.blit(text, (10, 10))

# Создание объектов
dino = Dino()
obstacle = Obstacle(800, 320, 40, 60, 5)

score = 0
running = True

# Игровой цикл
while running:
    screen.fill(white)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Управление прыжком
    keys = pygame.key.get_pressed()
    if not dino.is_jumping:
        if keys[pygame.K_SPACE]:
            dino.is_jumping = True

    # Обновление состояния
    dino.jump()
    obstacle.move()

    # Проверка столкновения (AABB Collision)
    if obstacle.x < dino.x + dino.width and obstacle.x + obstacle.width > dino.x:
        if dino.y + dino.height > obstacle.y:
            print("Столкновение!")
            running = False

    # Отрисовка
    dino.draw(screen)
    obstacle.draw(screen)
    display_score(score, screen)

    pygame.display.update()
    clock.tick(fps)

pygame.quit()