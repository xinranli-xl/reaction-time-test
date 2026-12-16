import pygame
import random

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Reach the Target")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 32)

player = pygame.Rect(375, 275, 50, 50)
speed = 5
target = None
state = "waiting"
wait_until = pygame.time.get_ticks() + random.randint(2000, 5000)
target_time = 0
total_ms = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and state in ("done", "timeout"):
            state = "waiting"
            wait_until = pygame.time.get_ticks() + random.randint(2000, 5000)
            player.center = (400, 300)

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

    if state == "active" and now - target_time > 10000:
        state = "timeout"

    screen.fill((255, 255, 255))
    if state == "active":
        pygame.draw.rect(screen, (0, 102, 204), target)
    pygame.draw.rect(screen, (17, 17, 17), player)

    if state == "waiting":
        text = font.render("Get ready...", True, (85, 85, 85))
        screen.blit(text, text.get_rect(center=(400, 80)))
    if state == "done":
        text = font.render(f"{total_ms} ms", True, (46, 125, 50))
        screen.blit(text, text.get_rect(center=(400, 80)))
        hint = small_font.render("Press SPACE to continue", True, (85, 85, 85))
        screen.blit(hint, hint.get_rect(center=(400, 130)))
    if state == "timeout":
        text = font.render("Time's up. Try again.", True, (180, 69, 9))
        screen.blit(text, text.get_rect(center=(400, 80)))
        hint = small_font.render("Press SPACE to continue", True, (85, 85, 85))
        screen.blit(hint, hint.get_rect(center=(400, 130)))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()