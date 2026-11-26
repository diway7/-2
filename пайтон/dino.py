import pygame

pygame.init()
width, height = 900, 450
win = pygame.display.set_mode((width, height))
pygame.display.set_caption("DinosaurFullGame")

dino_img = pygame.image.load("пайтон/dino.png")
obstacle_img = pygame.image.load("пайтон/cactus.png")
ground_img = pygame.image.load("пайтон/ground (2).png")

dino_img = pygame.transform.scale(dino_img, (60, 60))
obstacle_img = pygame.transform.scale(obstacle_img, (30, 60))
ground_img = pygame.transform.scale(ground_img, (width, 90))

class Dinosaur:
    def __init__(self):
        self.image = dino_img
        self.x = 50
        self.y = height - self.image.get_height() - 50
        self.vel_y = 0 
        self.gravity = 1.5
        self.jump_height = -20
        self.is_jumping = False
        self.rect = pygame.Rect(self.x, self.y, self.image.get_width(), self.image.get_height())

    def update(self):
        if self.is_jumping:
            self.vel_y += self.gravity 
            self.y += self.vel_y 

            if self.y >= height - self.image.get_height() - 50:
                self.y = height - self.image.get_height() - 50
                self.is_jumping = False
        self.rect.topleft = (self.x, self.y)

    def jump(self):
        if not self.is_jumping:
            self.is_jumping = True
            self.vel_y = self.jump_height

    def draw(self, win):
        win.blit(self.image, (self.x, self.y))


class Obstacle:
    def __init__(self):
        self.image = obstacle_img
        self.x = width
        self.y = height - self.image.get_height() - 50
        self.vel = 12
        self.rect = pygame.Rect(self.x, self.y, self.image.get_width(), self.image.get_height())

    def update(self):
        self.x -= self.vel
        if self.x < -self.image.get_width():
            self.x = width
        self.rect.topleft = (self.x, self.y)

    def draw(self, win):
        win.blit(self.image, (self.x, self.y))


class Ground:
    def __init__(self):
        self.image = ground_img
        self.x = 0
        self.vel = 6
        self.rect = pygame.Rect(self.x, height - 100, width, 50)

    def update(self):
        self.x -= self.vel
        if self.x <= -width:
            self.x = 0
        self.rect.topleft = (self.x, height - 100)

    def draw(self, win):
        win.blit(self.image, (self.x, height - 100))
        win.blit(self.image, (self.x + width, height - 100))


def main():
    clock = pygame.time.Clock()

    try:
        font = pygame.font.Font("ofont.ru_Press Start 2P.ttf", 30)
    except FileNotFoundError:
        font = pygame.font.SysFont("Arial", 30) 

    run = True
    game_active = False
    initial_start = True

    score = 0
    record = 0
    dino = Dinosaur()
    obstacle = Obstacle()
    ground = Ground()

    while run:
        clock.tick(30)
        win.fill((255, 255, 255))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not game_active:
                        dino = Dinosaur()
                        obstacle = Obstacle()
                        ground = Ground()
                        score = 0
                        game_active = True
                        initial_start = False
                    else:
                        dino.jump()

        if game_active:
            dino.update()
            obstacle.update()
            ground.update()

            if dino.rect.colliderect(obstacle.rect):
                game_active = False

            if obstacle.x < 0 and obstacle.x >= -obstacle.vel:  
                score += 1
                if score > record:
                    record = score

        ground.draw(win)
        dino.draw(win)
        obstacle.draw(win)
        score_text = font.render("Score: " + str(score), True, (0, 0, 0))
        record_text = font.render("Record: " + str(record), True, (0, 0, 0))

        win.blit(score_text, (10, 10))
        win.blit(record_text, (width - record_text.get_width() - 10, 10))

        if not game_active:
            if initial_start:
                start_text = font.render("To start Press Space", True, (0, 0, 0))
                win.blit(start_text,
                         (width // 2 - start_text.get_width() // 2, height // 2 - start_text.get_height() // 2))
            else:
                game_over_text = font.render("Wanna try again?", True, (0, 0, 0))
                game_over_text2 = font.render("Press Space to start", True, (0, 0, 0))

                win.blit(game_over_text, (width // 2 - game_over_text.get_width() // 2, height // 2 - 50))
                win.blit(game_over_text2,
                         (width // 2 - game_over_text2.get_width() // 2, height // 2 + 10))  # Fixed '.' typo

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__": 
    main()