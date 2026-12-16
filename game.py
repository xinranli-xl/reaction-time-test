import pygame
import random
import statistics
import os
from datetime import datetime


def save_attempt(phase, outcome, total_ms):
    filename = "game_results.csv"
    file_exists = os.path.exists(filename)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filename, "a") as f:
        if not file_exists:
            f.write("timestamp,phase,outcome,total_ms\n")
        f.write(f"{timestamp},{phase},{outcome},{total_ms}\n")


def seconds_text(ms):
    return f"{round(ms / 1000, 1)} seconds"


pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Reach the Target")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 32)

player = pygame.Rect(375, 275, 50, 50)
speed = 5
target = None
state = "start"
wait_until = pygame.time.get_ticks() + random.randint(2000, 5000)
target_time = 0
total_ms = 0
warmup_times = []
baseline = None
round_results = []

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and state in ("done", "timeout", "too_early", "baseline", "start", "confirm"):
            state = "waiting"
            wait_until = pygame.time.get_ticks() + random.randint(2000, 5000)
            player.center = (400, 300)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and state in ("waiting", "active"):
            state = "confirm"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_q and state == "confirm":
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

    if state == "waiting" and (keys[pygame.K_LEFT] or keys[pygame.K_RIGHT] or keys[pygame.K_UP] or keys[pygame.K_DOWN]):
        state = "too_early"

    now = pygame.time.get_ticks()
    phase = "warmup" if baseline is None else "game"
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
        save_attempt(phase, "success", total_ms)
        state = "done"
        if baseline is None:
            warmup_times.append(total_ms)
            if len(warmup_times) == 3:
                baseline = statistics.median(warmup_times)
                state = "baseline"
        else:
            round_results.append(total_ms)
            if len(round_results) == 5:
                state = "summary"

    if state == "active" and now - target_time > 10000:
        state = "timeout"
        save_attempt(phase, "timeout", now - target_time)
        if baseline is not None:
            round_results.append(None)
            if len(round_results) == 5:
                state = "summary"

    screen.fill((255, 255, 255))
    if state == "active":
        pygame.draw.rect(screen, (0, 102, 204), target)
    if state not in ("start", "baseline", "summary", "confirm"):
        pygame.draw.rect(screen, (17, 17, 17), player)

    if state == "start":
        title = font.render("Reach the Target", True, (17, 17, 17))
        screen.blit(title, title.get_rect(center=(400, 150)))
        lines = [
            "Use the arrow keys to move the square.",
            "The target appears after a short wait.",
            "Reach it within 10 seconds.",
            "The first 3 rounds are warm-ups.",
        ]
        y = 250
        for line in lines:
            line_img = small_font.render(line, True, (85, 85, 85))
            screen.blit(line_img, line_img.get_rect(center=(400, y)))
            y += 40
        hint = small_font.render("Press SPACE to start", True, (17, 17, 17))
        screen.blit(hint, hint.get_rect(center=(400, 450)))
        note = small_font.render("This is a practice tool, not a medical test.", True, (85, 85, 85))
        screen.blit(note, note.get_rect(center=(400, 540)))
    if state == "waiting":
        text = font.render("Get ready...", True, (85, 85, 85))
        screen.blit(text, text.get_rect(center=(400, 80)))
        hint = small_font.render("Wait for the target to appear. Don't move yet.", True, (85, 85, 85))
        screen.blit(hint, hint.get_rect(center=(400, 130)))
    if state == "done":
        headline = "Nice! " + seconds_text(total_ms)
        headline_color = (46, 125, 50)
        msg = ""
        msg_color = (85, 85, 85)
        if baseline is not None:
            diff = total_ms - baseline
            if abs(diff) < 50:
                msg = "About the same as your baseline"
                msg_color = (46, 125, 50)
            elif diff < 0:
                msg = f"{seconds_text(abs(diff))} faster than your baseline"
                msg_color = (46, 125, 50)
            else:
                headline = "Done! " + seconds_text(total_ms)
                headline_color = (17, 17, 17)
                msg = f"{seconds_text(diff)} slower than your baseline. Keep going!"
        text = font.render(headline, True, headline_color)
        screen.blit(text, text.get_rect(center=(400, 80)))
        compare = small_font.render(msg, True, msg_color)
        screen.blit(compare, compare.get_rect(center=(400, 130)))
        hint = small_font.render("Press SPACE to continue", True, (85, 85, 85))
        screen.blit(hint, hint.get_rect(center=(400, 170)))
    if state == "timeout":
        text = font.render("Time's up. Try again.", True, (180, 69, 9))
        screen.blit(text, text.get_rect(center=(400, 80)))
        hint = small_font.render("Press SPACE to continue", True, (85, 85, 85))
        screen.blit(hint, hint.get_rect(center=(400, 130)))
    if state == "too_early":
        text = font.render("Too early!", True, (180, 69, 9))
        screen.blit(text, text.get_rect(center=(400, 80)))
        hint = small_font.render("Wait for the target. Press SPACE to retry.", True, (85, 85, 85))
        screen.blit(hint, hint.get_rect(center=(400, 130)))
    if state == "baseline":
        text = font.render(f"Baseline: {seconds_text(baseline)}", True, (17, 17, 17))
        screen.blit(text, text.get_rect(center=(400, 80)))
        explain = [
            "This is the middle value of your 3 warm-up times.",
            "Each round, we compare you with your own baseline.",
        ]
        y = 150
        for line in explain:
            line_img = small_font.render(line, True, (85, 85, 85))
            screen.blit(line_img, line_img.get_rect(center=(400, y)))
            y += 40
        hint = small_font.render("Press SPACE to begin", True, (17, 17, 17))
        screen.blit(hint, hint.get_rect(center=(400, 450)))
        
    if state == "confirm":
        text = font.render("Quit the game?", True, (17, 17, 17))
        screen.blit(text, text.get_rect(center=(400, 200)))
        note = small_font.render("Your progress in this round will be lost.", True, (85, 85, 85))
        screen.blit(note, note.get_rect(center=(400, 250)))
        hint = small_font.render("Press SPACE to keep playing, or Q to quit.", True, (17, 17, 17))
        screen.blit(hint, hint.get_rect(center=(400, 320)))
    if state == "summary":
        successes = []
        for result in round_results:
            if result is not None:
                successes.append(result)
        if len(successes) > 0:
            median_text = seconds_text(statistics.median(successes))
        else:
            median_text = "--"
        text = font.render(f"Median time: {median_text}", True, (17, 17, 17))
        screen.blit(text, text.get_rect(center=(400, 80)))
        rate_text = small_font.render(f"Success rate: {len(successes)} of 5 rounds", True, (17, 17, 17))
        screen.blit(rate_text, rate_text.get_rect(center=(400, 130)))
        hint = small_font.render(f"Your baseline was {seconds_text(baseline)}.", True, (85, 85, 85))
        screen.blit(hint, hint.get_rect(center=(400, 170)))

    if state in ("waiting", "active"):
        if baseline is None:
            label_text = f"Warm-up {len(warmup_times) + 1}/3"
        else:
            label_text = f"Round {len(round_results) + 1}/5"
        label = small_font.render(label_text, True, (85, 85, 85))
        screen.blit(label, (20, 20))
        esc_hint = small_font.render("Esc: Quit", True, (85, 85, 85))
        screen.blit(esc_hint, esc_hint.get_rect(topright=(780, 20)))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()