import pygame
import random
import sys

# Инициализация Pygame
pygame.init()

# Константы
WIDTH, HEIGHT = 800, 600
FPS = 60

# Цвета
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (100, 100, 100)
BLUE = (0, 150, 255)
RED = (255, 50, 50)

# Настройка экрана
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Управляй двоими: Синхронизация")
clock = pygame.time.Clock()

# Класс игрока
class Player:
    def __init__(self, x, color):
        self.rect = pygame.Rect(x, HEIGHT // 2, 40, 40)
        self.color = color
        self.speed = 7

    def move(self, up_key, down_key, keys):
        if keys[up_key] and self.rect.top > 0:
            self.rect.y -= self.speed
        if keys[down_key] and self.rect.bottom < HEIGHT:
            self.rect.y += self.speed

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)

# Класс препятствия
class Obstacle:
    def __init__(self, side):
        self.side = side  # "left" или "right"
        if side == "left":
            self.rect = pygame.Rect(random.randint(0, WIDTH // 2 - 40), -40, 40, 40)
        else:
            self.rect = pygame.Rect(random.randint(WIDTH // 2 + 10, WIDTH - 40), -40, 40, 40)
        self.speed = random.randint(4, 8)

    def update(self):
        self.rect.y += self.speed

    def draw(self):
        pygame.draw.rect(screen, GRAY, self.rect)

def main():
    # Создаем игроков (один слева, другой справа)
    player_left = Player(WIDTH // 4, BLUE)
    player_right = Player(3 * WIDTH // 4, RED)

    obstacles = []
    score = 0
    font = pygame.font.SysFont("Arial", 30)
    game_over = False

    # Таймеры для спавна препятствий
    pygame.time.set_timer(pygame.USEREVENT, 600) # Спавн каждые 0.6 секунды

    while True:
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.USEREVENT and not game_over:
                # Спавним препятствие для левой и правой стороны
                obstacles.append(Obstacle("left"))
                obstacles.append(Obstacle("right"))
                score += 1

            if event.type == pygame.KEYDOWN and game_over:
                if event.key == pygame.K_SPACE:
                    main() # Рестарт игры

        if not game_over:
            # Движение игроков
            player_left.move(pygame.K_a, pygame.K_d, keys)        # Левый: W / S
            player_right.move(pygame.K_UP, pygame.K_DOWN, keys)    # Правый: Стрелки

            # Обновление препятствий
            for obs in obstacles[:]:
                obs.update()
                # Удаляем те, что улетели вниз
                if obs.rect.top > HEIGHT:
                    obstacles.remove(obs)
                
                # Проверка столкновений
                if obs.side == "left" and obs.rect.colliderect(player_left.rect):
                    game_over = True
                if obs.side == "right" and obs.rect.colliderect(player_right.rect):
                    game_over = True

        # Отрисовка
        screen.fill(BLACK)

        # Разделительная линия посередине
        pygame.draw.line(screen, WHITE, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 4)

        # Рисуем объекты
        player_left.draw()
        player_right.draw()
        for obs in obstacles:
            obs.draw()

        # Интерфейс текста
        if not game_over:
            score_text = font.render(f"Счет: {score}", True, WHITE)
            screen.blit(score_text, (20, 20))
        else:
            game_over_text = font.render("ИГРА ОКОНЧЕНА!", True, WHITE)
            restart_text = font.render("Нажмите ПРОБЕЛ для рестарта", True, GRAY)
            final_score = font.render(f"Ваш счет: {score}", True, WHITE)
            
            screen.blit(game_over_text, (WIDTH // 2 - 120, HEIGHT // 2 - 60))
            screen.blit(final_score, (WIDTH // 2 - 70, HEIGHT // 2))
            screen.blit(restart_text, (WIDTH // 2 - 180, HEIGHT // 2 + 60))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()