import pygame

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Reach the Target")
clock = pygame.time.Clock()

player = pygame.Rect(375, 275, 50, 50)
speed = 5
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
         player.x -= speed
    if keys[pygame.K_RIGHT]:
         player.x += speed
    if keys[pygame.K_UP]:
         player.y -= speed
    if keys[pygame.K_DOWN]:
         player.y += speed
    if player.left < 0:
         player.left = 0
    if player.right > 800:
         player.right = 800
    if player.top < 0:
         player.top = 0
    if player.bottom > 600:
         player.bottom = 600
    screen.fill((255, 255, 255))
    pygame.draw.rect(screen, (17, 17, 17), player)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()