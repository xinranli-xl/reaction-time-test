import pygame

from fonts import CN_FONT_CANDIDATES, font_has_chinese

SAMPLE = "反应时间测试 Reaction Time 0123"

pygame.init()
screen = pygame.display.set_mode((960, 560))
pygame.display.set_caption("Font test")

label_font = pygame.font.Font(None, 22)

entries = []   
for name in CN_FONT_CANDIDATES:
    path = pygame.font.match_font(name)
    print(name, "->", path)
    if path is None:
        entries.append((name, "not found", None))
        continue
    font = pygame.font.Font(path, 34)
    if font_has_chinese(font):
        entries.append((name, "OK", font))
    else:
        entries.append((name, "no Chinese glyph", None))

clock = pygame.time.Clock()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    screen.fill((30, 33, 40))
    y = 20
    for name, status, font in entries:
        label = label_font.render(f"{name}   [{status}]", True, (150, 160, 175))
        screen.blit(label, (30, y))
        if font is not None:
            sample = font.render(SAMPLE, True, (245, 245, 245))
            screen.blit(sample, (30, y + 24))
        y += 80

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
