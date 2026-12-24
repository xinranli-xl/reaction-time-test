import csv
import math
import os
import random
import statistics
import time
import pygame
from fonts import get_font
from strings import tr, next_lang

WIDTH, HEIGHT = 800, 600
FPS = 60
PLAYER_SIZE = 50
TARGET_SIZE = 50
SPEED = 5                        
WAIT_MIN_MS = 2000               
WAIT_MAX_MS = 5000               
TIMEOUT_MS = 10000               
WARMUP_ROUNDS = 3               
GAME_ROUNDS = 5                  
SAME_AS_BASELINE_MS = 50         
MIN_TARGET_DISTANCE = 150        

WHITE = (255, 255, 255)
DARK = (17, 17, 17)
GRAY = (85, 85, 85)
GREEN = (46, 125, 50)
ORANGE = (180, 69, 9)
BLUE = (0, 102, 204)
COLORS = {"dark": DARK, "gray": GRAY, "green": GREEN, "orange": ORANGE}

CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game_results_v4.csv")
CSV_HEADER = ["session_id", "timestamp", "phase", "trial", "outcome",
              "reaction_ms", "movement_ms", "total_ms", "distance_px",
              "target_dx", "target_dy", "two_key_frames", "pause_frames"]

START = "start"            
WAITING = "waiting"        
ACTIVE = "active"          
DONE = "done"              
TIMEOUT = "timeout"       
TOO_EARLY = "too_early"    
BASELINE = "baseline"      
CONFIRM = "confirm"        
SUMMARY = "summary"       
CONTINUE_STATES = (START, DONE, TIMEOUT, TOO_EARLY, BASELINE, CONFIRM, SUMMARY)
HIDE_PLAYER_STATES = (START, BASELINE, SUMMARY, CONFIRM)

def read_direction(keys):
    dx = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
    dy = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])
    return dx, dy

def is_continue(event):
    return event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE

def move_player(player, dx, dy):
    player.x += dx * SPEED
    player.y += dy * SPEED
    player.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))   

def place_target(player):
    while True:
        target = pygame.Rect(random.randint(0, WIDTH - TARGET_SIZE),
                             random.randint(0, HEIGHT - TARGET_SIZE),
                             TARGET_SIZE, TARGET_SIZE)
        if distance_px(player, target) >= MIN_TARGET_DISTANCE:  
            return target

def distance_px(a, b):
    return round(math.hypot(a.centerx - b.centerx, a.centery - b.centery))

def new_session():
    return {
        "id": time.strftime("%Y%m%d_%H%M%S"),   
        "warmup_times": [],    
        "baseline": None,       
        "round_results": [],    
        "reactions": [],        
        "movements": [],        
        "last_total": 0,        
    }

def phase_of(s):
    return "warmup" if s["baseline"] is None else "game"

def trial_number(s):
    if s["baseline"] is None:
        return len(s["warmup_times"]) + 1
    return len(s["round_results"]) + 1

def save_attempt(session_id, phase, trial, outcome,
                 reaction_ms=None, movement_ms=None, total_ms=None, distance=None,
                 target_dx=None, target_dy=None, two_key_frames=None, pause_frames=None):
    is_new_file = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new_file:
            writer.writerow(CSV_HEADER)
        row = [session_id, time.strftime("%Y-%m-%d %H:%M:%S"), phase, trial, outcome,
               reaction_ms, movement_ms, total_ms, distance, target_dx, target_dy,
               two_key_frames, pause_frames]
        writer.writerow(["" if v is None else v for v in row])

def seconds_text(lang, ms):
    return tr(lang, "g_seconds", s=round(ms / 1000, 1))

def describe_screen(state, s, lang):
    if state == START:
        return [
            (tr(lang, "g_title"), "big", "dark", 150),
            (tr(lang, "g_start_1"), "small", "gray", 250),
            (tr(lang, "g_start_2"), "small", "gray", 290),
            (tr(lang, "g_start_3", sec=TIMEOUT_MS // 1000), "small", "gray", 330),
            (tr(lang, "g_start_4", n=WARMUP_ROUNDS), "small", "gray", 370),
            (tr(lang, "g_start_hint"), "small", "dark", 450),
            (tr(lang, "g_start_note"), "small", "gray", 520),
            (tr(lang, "lang_hint"), "small", "gray", 565),
        ]
    if state == WAITING:
        return [
            (tr(lang, "g_wait_title"), "big", "gray", 75),
            (tr(lang, "g_wait_hint"), "small", "gray", 140),
        ]
    if state == DONE:
        total = s["last_total"]
        headline = tr(lang, "g_nice", t=seconds_text(lang, total))
        headline_color = "green"
        msg, msg_color = "", "gray"
        if s["baseline"] is not None:          
            diff = total - s["baseline"]
            if abs(diff) < SAME_AS_BASELINE_MS:
                msg, msg_color = tr(lang, "g_same"), "green"
            elif diff < 0:
                msg = tr(lang, "g_faster", t=seconds_text(lang, abs(diff)))
                msg_color = "green"
            else:
                headline = tr(lang, "g_done", t=seconds_text(lang, total))
                headline_color = "dark"
                msg = tr(lang, "g_slower", t=seconds_text(lang, diff))
        return [
            (headline, "big", headline_color, 75),
            (msg, "small", msg_color, 140),
            (tr(lang, "g_continue"), "small", "gray", 190),
        ]
    if state == TIMEOUT:
        return [
            (tr(lang, "g_timeout"), "big", "orange", 75),
            (tr(lang, "g_continue"), "small", "gray", 140),
        ]
    if state == TOO_EARLY:
        return [
            (tr(lang, "g_early_title"), "big", "orange", 75),
            (tr(lang, "g_early_hint"), "small", "gray", 140),
        ]
    if state == BASELINE:
        return [
            (tr(lang, "g_baseline_title", t=seconds_text(lang, s["baseline"])), "big", "dark", 75),
            (tr(lang, "g_baseline_1", n=WARMUP_ROUNDS), "small", "gray", 155),
            (tr(lang, "g_baseline_2"), "small", "gray", 200),
            (tr(lang, "g_baseline_hint"), "small", "dark", 450),
        ]
    if state == CONFIRM:
        return [
            (tr(lang, "g_confirm_title"), "big", "dark", 200),
            (tr(lang, "g_confirm_note"), "small", "gray", 250),
            (tr(lang, "g_confirm_hint"), "small", "dark", 320),
        ]
    if state == SUMMARY:
        successes = [r for r in s["round_results"] if r is not None]   
        if successes:
            median_text = seconds_text(lang, statistics.median(successes))
        else:
            median_text = "--"
        items = [
            (tr(lang, "g_summary_title", t=median_text), "big", "dark", 75),
            (tr(lang, "g_summary_rate", k=len(successes), n=GAME_ROUNDS), "small", "dark", 145),
            (tr(lang, "g_summary_baseline", t=seconds_text(lang, s["baseline"])), "small", "gray", 190),
        ]
        if successes:
            items.append((tr(lang, "g_summary_split",
                             r=round(statistics.median(s["reactions"])),
                             m=round(statistics.median(s["movements"]))), "small", "gray", 235))
        items.append((tr(lang, "g_summary_next"), "small", "dark", 450))
        items.append((tr(lang, "lang_hint"), "small", "gray", 565))
        return items
    return []

def draw_items(screen, items, fonts):
    for text, size, color_name, y in items:
        if text == "":
            continue                                   
        surf = fonts[size].render(text, True, COLORS[color_name])
        screen.blit(surf, surf.get_rect(center=(WIDTH // 2, y)))

def draw_hud(screen, state, s, lang, fonts):
    if state not in (WAITING, ACTIVE):
        return
    if s["baseline"] is None:
        label = tr(lang, "g_hud_warmup", i=trial_number(s), n=WARMUP_ROUNDS)
    else:
        label = tr(lang, "g_hud_round", i=trial_number(s), n=GAME_ROUNDS)
    label_surf = fonts["small"].render(label, True, GRAY)
    screen.blit(label_surf, (20, 20))
    esc_surf = fonts["small"].render(tr(lang, "g_hud_esc"), True, GRAY)
    screen.blit(esc_surf, esc_surf.get_rect(topright=(WIDTH - 20, 20)))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Reach the Target 抓住目标")
    clock = pygame.time.Clock()
    fonts = {"big": get_font(46), "small": get_font(28)}

    lang = "en"
    s = new_session()                  
    state = START
    player = pygame.Rect(0, 0, PLAYER_SIZE, PLAYER_SIZE)
    player.center = (WIDTH // 2, HEIGHT // 2)
    target = None
    wait_until = 0                     
    target_time = None                
    first_move_time = None             
    spawn_distance = 0                 
    spawn_dx = 0     
    spawn_dy = 0                  
    two_key_frames = 0                
    pause_frames = 0                   
                
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                lang = next_lang(lang)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE \
                    and state in (WAITING, ACTIVE):
                state = CONFIRM
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_q \
                    and state == CONFIRM:
                running = False
            elif is_continue(event) and state in CONTINUE_STATES:
                if state == SUMMARY:
                    s = new_session()                     
                state = WAITING
                wait_until = pygame.time.get_ticks() + random.randint(WAIT_MIN_MS, WAIT_MAX_MS)
                player.center = (WIDTH // 2, HEIGHT // 2)  

        dx, dy = read_direction(pygame.key.get_pressed())
        move_player(player, dx, dy)
        moving = (dx != 0 or dy != 0)

        now = pygame.time.get_ticks()

        if state == WAITING and moving:                   
            save_attempt(s["id"], phase_of(s), trial_number(s), "too_early")
            state = TOO_EARLY

        if state == WAITING and now >= wait_until:        
            target = place_target(player)
            spawn_distance = distance_px(player, target)
            spawn_dx = target.centerx - player.centerx
            spawn_dy = target.centery - player.centery
            two_key_frames = 0
            pause_frames = 0
            target_time = None            
            first_move_time = None
            state = ACTIVE

        if state == ACTIVE and target_time is not None:
            if moving and first_move_time is None:
                first_move_time = now                      
            if first_move_time is not None:                
                if dx != 0 and dy != 0:
                    two_key_frames += 1                    
                elif not moving:
                    pause_frames += 1                      

            if player.colliderect(target):                 
                if first_move_time is None:
                    first_move_time = now
                total_ms = now - target_time
                reaction_ms = first_move_time - target_time   
                movement_ms = now - first_move_time           
                print(f"Reached the target in {total_ms} ms "
                      f"(reaction {reaction_ms}, movement {movement_ms})")
                phase, trial = phase_of(s), trial_number(s)  
                save_attempt(s["id"], phase, trial, "success",
                             reaction_ms, movement_ms, total_ms, spawn_distance,
                             spawn_dx, spawn_dy, two_key_frames, pause_frames)
                s["last_total"] = total_ms
                state = DONE
                if s["baseline"] is None:                  
                    s["warmup_times"].append(total_ms)
                    if len(s["warmup_times"]) == WARMUP_ROUNDS:
                        s["baseline"] = statistics.median(s["warmup_times"])
                        state = BASELINE
                else:                                      
                    s["round_results"].append(total_ms)
                    s["reactions"].append(reaction_ms)
                    s["movements"].append(movement_ms)
                    if len(s["round_results"]) == GAME_ROUNDS:
                        state = SUMMARY

            elif now - target_time > TIMEOUT_MS:           
                phase, trial = phase_of(s), trial_number(s)
                reaction_ms = None
                if first_move_time is not None:
                    reaction_ms = first_move_time - target_time
                moved = first_move_time is not None        
                save_attempt(s["id"], phase, trial, "timeout",
                             reaction_ms, None, now - target_time, spawn_distance,
                             spawn_dx, spawn_dy,
                             two_key_frames if moved else None,
                             pause_frames if moved else None)
                state = TIMEOUT
                if s["baseline"] is not None:             
                    s["round_results"].append(None)
                    if len(s["round_results"]) == GAME_ROUNDS:
                        state = SUMMARY

        screen.fill(WHITE)
        if state == ACTIVE:
            pygame.draw.rect(screen, BLUE, target)
        if state not in HIDE_PLAYER_STATES:
            pygame.draw.rect(screen, DARK, player)
        draw_items(screen, describe_screen(state, s, lang), fonts)
        draw_hud(screen, state, s, lang, fonts)
        pygame.display.flip()                              

        if state == ACTIVE and target_time is None:
            target_time = pygame.time.get_ticks()

        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()