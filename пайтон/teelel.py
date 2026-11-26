import pygame
pygame.init()

screen_width = 900
screen_height = 600
screen = pygame.display.set_mode((screen_width, screen_height))

white = (255, 255, 255)
black = (0, 0, 0)

clock = pygame.time.Clock()
fps = 30

class Player:
    def __init__(self, x, y, width, height, color):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.speed = 5

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))

    def move(self, keys, is_player_one):
        if is_player_one: 
            if keys[pygame.K_w] and self.y > 0:
                self.y -= self.speed
            if keys[pygame.K_s] and self.y < screen_height - self.height:
                self.y += self.speed
        else: 
            if keys[pygame.K_UP] and self.y > 0:
                self.y -= self.speed
            if keys[pygame.K_DOWN] and self.y < screen_height - self.height:
                self.y += self.speed

class Ball:
    def __init__(self, x, y, radius, color, speed_x, speed_y):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.speed_x = speed_x
        self.speed_y = speed_y

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

    def move(self):
        self.x += self.speed_x
        self.y += self.speed_y

def check_border_collision(ball, screen_height):
    if ball.y - ball.radius <= 0 or ball.y + ball.radius >= screen_height:
        ball.speed_y *= -1

def check_paddle_collision(ball, player):
    if (player.x < ball.x + ball.radius and 
        player.x + player.width > ball.x - ball.radius and 
        player.y < ball.y + ball.radius and 
        player.y + player.height > ball.y - ball.radius):
        ball.speed_x *= -1

def draw_score(screen, score1, score2):
    font = pygame.font.Font(None, 36)
    score_text = font.render(f"Player 1: {score1}   Player 2: {score2}", True, white)
    screen.blit(score_text, (screen_width // 2 - 130, 10))

player1 = Player(50, screen_height // 2 - 50, 30, 100, white)
player2 = Player(screen_width - 70, screen_height // 2 - 50, 30, 100, white)

ball = Ball(screen_width // 2, screen_height // 2, 10, white, 5, 5)
score1 = 0
score2 = 0
running = True

while running:
    screen.fill(black)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    player1.move(keys, is_player_one=True)
    player2.move(keys, is_player_one=False)
    ball.move()

    check_border_collision(ball, screen_height)
    check_paddle_collision(ball, player1)
    check_paddle_collision(ball, player2)

    if ball.x < 0:
        score2 += 1
        ball.x, ball.y = screen_width // 2, screen_height // 2
        ball.speed_x *= -1
    elif ball.x > screen_width:
        score1 += 1
        ball.x, ball.y = screen_width // 2, screen_height // 2
        ball.speed_x *= -1

    ball.draw(screen)
    player1.draw(screen)
    player2.draw(screen)
    draw_score(screen, score1, score2)
    
    pygame.display.update()
    clock.tick(fps)

pygame.quit()