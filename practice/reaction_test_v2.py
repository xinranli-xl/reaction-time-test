import csv
import os
import random
import statistics
import time

import pygame

from fonts import get_font
from strings import tr, next_lang

WIDTH, HEIGHT = 900, 600
FPS = 60
TRIALS_PER_ROUND = 5        
MIN_DELAY_MS = 1000         
MAX_DELAY_MS = 3000         

BG_IDLE = (40, 44, 52)
BG_WAIT = (170, 60, 60)
BG_GO = (50, 160, 90)
BG_INFO = (45, 55, 90)
TEXT_COLOR = (245, 245, 245)

CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_v2.csv")

IDLE = "idle"              
WAITING = "waiting"        
GO = "go"                  
RESULT = "result"          
TOO_EARLY = "too_early"    
SUMMARY = "summary"        

def is_response(event):
    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
        return True
    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        return True
    return False


def new_deadline(now_ms):
    return now_ms + random.randint(MIN_DELAY_MS, MAX_DELAY_MS)


def save_row(round_id, trial, status, reaction_ms):
    is_new_file = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new_file:
            writer.writerow(["round_id", "trial", "status", "reaction_ms", "timestamp"])
        writer.writerow([
            round_id, trial, status, reaction_ms,
            time.strftime("%Y-%m-%d %H:%M:%S"),
        ])


def describe_screen(state, trial, last_ms, times, lang):
    if state == IDLE:
        return BG_IDLE, [
            (tr(lang, "idle_title"), "big"),
            (tr(lang, "idle_hint"), "mid"),
            (tr(lang, "idle_info", n=TRIALS_PER_ROUND), "small"),
            (tr(lang, "lang_hint"), "small"),
        ]
    if state == WAITING:
        return BG_WAIT, [
            (tr(lang, "wait_title"), "big"),
            (tr(lang, "wait_hint"), "mid"),
            (tr(lang, "wait_trial", trial=trial + 1, total=TRIALS_PER_ROUND), "small"),
        ]
    if state == GO:
        return BG_GO, [(tr(lang, "go_title"), "big")]
    if state == RESULT:
        return BG_INFO, [
            (tr(lang, "result_title", ms=last_ms), "big"),
            (tr(lang, "result_trial", trial=trial, total=TRIALS_PER_ROUND), "mid"),
            (tr(lang, "result_hint"), "small"),
        ]
    if state == TOO_EARLY:
        return BG_INFO, [
            (tr(lang, "early_title"), "big"),
            (tr(lang, "early_hint"), "mid"),
            (tr(lang, "early_next"), "small"),
        ]
    
    return BG_INFO, [
        (tr(lang, "summary_title"), "big"),
        (tr(lang, "summary_stats", avg=statistics.mean(times),
            best=min(times), worst=max(times)), "mid"),
        (tr(lang, "summary_saved", file=os.path.basename(CSV_PATH)), "small"),
        (tr(lang, "summary_next"), "small"),
        (tr(lang, "lang_hint"), "small"),
    ]

def draw_lines(screen, lines, fonts):
    surfaces = [fonts[size].render(text, True, TEXT_COLOR) for text, size in lines]
    gap = 24
    total_height = sum(s.get_height() for s in surfaces) + gap * (len(surfaces) - 1)
    y = (HEIGHT - total_height) // 2
    for surf in surfaces:
        rect = surf.get_rect(centerx=WIDTH // 2, top=y)
        screen.blit(surf, rect)
        y += surf.get_height() + gap

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("反应时间测试 Reaction Time Test")
    clock = pygame.time.Clock()
    fonts = {"big": get_font(64), "mid": get_font(30), "small": get_font(22)}

    lang = "zh"         
    state = IDLE
    round_id = ""        
    trial = 0            
    times = []           
    last_ms = 0          
    wait_until = 0       
    go_time = None       

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                lang = next_lang(lang)      
            elif is_response(event):
                if state == IDLE or state == SUMMARY:
                    round_id = time.strftime("%Y%m%d_%H%M%S")
                    trial = 0
                    times = []
                    state = WAITING
                    wait_until = new_deadline(pygame.time.get_ticks())

                elif state == WAITING:                      
                    save_row(round_id, trial + 1, "too_early", "")
                    state = TOO_EARLY

                elif state == GO:                           
                    last_ms = pygame.time.get_ticks() - go_time
                    times.append(last_ms)
                    trial += 1
                    save_row(round_id, trial, "ok", last_ms)
                    state = RESULT

                elif state == TOO_EARLY:                    
                    state = WAITING
                    wait_until = new_deadline(pygame.time.get_ticks())

                elif state == RESULT:
                    if trial >= TRIALS_PER_ROUND:
                        state = SUMMARY
                    else:
                        state = WAITING
                        wait_until = new_deadline(pygame.time.get_ticks())

        if state == WAITING and pygame.time.get_ticks() >= wait_until:
            state = GO
            go_time = None          

        bg, lines = describe_screen(state, trial, last_ms, times, lang)
        screen.fill(bg)
        draw_lines(screen, lines, fonts)
        pygame.display.flip()       

        if state == GO and go_time is None:
            go_time = pygame.time.get_ticks()

        clock.tick(FPS)             

    pygame.quit()


if __name__ == "__main__":
    main()
