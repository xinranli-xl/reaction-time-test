import pygame
import random

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Reach the Target")
clock = pygame.time.Clock()

player = pygame.Rect(375, 275, 50, 50)
speed = 5
target = None
state = "waiting"
wait_until = pygame.time.get_ticks() + random.randint(2000, 5000)
target_time = 0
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
    now = pygame.time.get_ticks()
    if state == "waiting" and now >= wait_until:
         target = pygame.Rect(random.randint(0, 750), random.randint(0, 550), 50, 50)
         while target.colliderect(player):
            target.x = random.randint(0, 750)
            target.y = random.randint(0, 550)
         target_time = now
         state = "active"
    if state == "active" and player.colliderect(target):
        total_ms = now - target_time
        print(f"Reached the target in {total_ms} ms")
        state = "done"
    screen.fill((255, 255, 255))
    pygame.draw.rect(screen, (17, 17, 17), player)
    if state == "active":
         pygame.draw.rect(screen, (0, 102, 204), target)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()