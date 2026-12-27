import csv
import math
import os
import random
import statistics
import time
import pygame
import game_v2 as v2                      
from fonts import get_font
from strings import tr, next_lang
from game_v2 import (WIDTH, HEIGHT, FPS, PLAYER_SIZE, TARGET_SIZE,
                     WAIT_MIN_MS, WAIT_MAX_MS, TIMEOUT_MS,
                     read_direction, is_continue, move_player, distance_px)

WARMUP_TRIALS = 3                              
ADAPT_TRIALS = 12                              
BANDS = [(150, 250), (250, 350), (350, 450)]   
WARMUP_BAND = 0                                
START_BAND = 1                                 
WINDOW = 3                                     
GOOD_EFFICIENCY = 0.9                          
HINT_AFTER_MS = 5000                          
TARGET_TOP_MARGIN = 100                        

BG_NEUTRAL = (255, 255, 255)
BG_WAIT = (253, 234, 232)                      
BG_LEVELS = [(232, 242, 252), (208, 229, 247), (182, 213, 240)]  
BG_DONE = (226, 244, 228)                      
BG_NOTICE = (255, 242, 214)                    
BG_SUMMARY = (243, 246, 251)
TARGET_COLOR = (0, 84, 170)
PLAYER_COLOR = (17, 17, 17)
ARROW_COLOR = (140, 60, 0)
TEXT_COLORS = {"dark": (17, 17, 17), "gray": (70, 70, 70),
               "green": (27, 94, 32), "orange": (140, 60, 0)}

CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game_adapt_results.csv")
CSV_HEADER = ["session_id", "timestamp", "phase", "trial", "level", "outcome",
              "reaction_ms", "movement_ms", "total_ms", "distance_px",
              "target_dx", "target_dy", "two_key_frames", "pause_frames",
              "ideal_L_ms", "eff_L", "good", "next_level", "hint"]

START = "start"
WAITING = "waiting"
ACTIVE = "active"
DONE = "done"
TIMEOUT = "timeout"        
NO_START = "no_start"     
TOO_EARLY = "too_early"
READY = "ready"           
CONFIRM = "confirm"
SUMMARY = "summary"

CONTINUE_STATES = (START, DONE, TIMEOUT, NO_START, TOO_EARLY, READY, CONFIRM, SUMMARY)
HIDE_PLAYER_STATES = (START, READY, SUMMARY, CONFIRM, DONE, TIMEOUT)   

def frames_needed(delta):
    overlap = (PLAYER_SIZE + TARGET_SIZE) // 2          
    need_px = max(abs(delta) - (overlap - 1), 0)
    return math.ceil(need_px / v2.SPEED)

def ideal_L_ms(dx, dy):
    frames = frames_needed(dx) + frames_needed(dy)
    return max(frames - 1, 0) * 1000 / FPS

def efficiency(ideal_ms, movement_ms):
    if movement_ms <= 0:
        return 1.0
    return ideal_ms / movement_ms

def decide_next_band(band, recent):
    last = recent[-WINDOW:]
    if "timeout" in last:                                   
        return (band - 1, "down") if band > 0 else (band, "hold")
    if len(last) < WINDOW:                                  
        return band, "hold"
    not_good = len(last) - last.count("good")
    if not_good >= 2:                                       
        return (band - 1, "down") if band > 0 else (band, "hold")
    if not_good == 0:                                        
        return (band + 1, "up") if band < len(BANDS) - 1 else (band, "hold")
    return band, "hold"

def place_target_in_band(player, band):
    low, high = BANDS[band]
    while True:
        target = pygame.Rect(random.randint(0, WIDTH - TARGET_SIZE),
                             random.randint(TARGET_TOP_MARGIN, HEIGHT - TARGET_SIZE),
                             TARGET_SIZE, TARGET_SIZE)
        if low <= distance_px(player, target) < high:
            return target

def new_session():
    return {
        "id": time.strftime("%Y%m%d_%H%M%S"),
        "warmups_done": 0,
        "trials_done": 0,
        "band": START_BAND,        
        "recent": [],             
        "bands_used": [],         
        "effs": [],               
        "reactions": [],           
        "good": 0,                
        "last_eff": 1.0,
        "decision": "hold",        
    }

def phase_of(s):
    return "warmup" if s["warmups_done"] < WARMUP_TRIALS else "adapt"

def trial_number(s):
    return s["warmups_done"] + 1 if phase_of(s) == "warmup" else s["trials_done"] + 1

def band_now(s):
    return WARMUP_BAND if phase_of(s) == "warmup" else s["band"]

def prepare_csv():
    if not os.path.exists(CSV_PATH):
        return
    with open(CSV_PATH, encoding="utf-8") as f:
        first_line = f.readline().strip()
    if first_line != ",".join(CSV_HEADER):
        backup = CSV_PATH.replace(".csv", time.strftime("_old_%Y%m%d_%H%M%S.csv"))
        os.rename(CSV_PATH, backup)
        print(f"表头有变化，旧数据已另存为 {os.path.basename(backup)}")

def save_attempt(session_id, phase, trial, level, outcome,
                 reaction_ms=None, movement_ms=None, total_ms=None, distance=None,
                 dx=None, dy=None, two_key=None, pause=None,
                 ideal=None, eff=None, good=None, next_level=None, hint=0):
    is_new_file = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new_file:
            writer.writerow(CSV_HEADER)
        row = [session_id, time.strftime("%Y-%m-%d %H:%M:%S"), phase, trial, level, outcome,
               reaction_ms, movement_ms, total_ms, distance, dx, dy, two_key, pause,
               ideal, eff, good, next_level, hint]
        writer.writerow(["" if v is None else v for v in row])

def background_for(state, spawn_band):
    if state == WAITING:
        return BG_WAIT
    if state == ACTIVE:
        return BG_LEVELS[spawn_band]
    if state == DONE:
        return BG_DONE
    if state in (TIMEOUT, NO_START, TOO_EARLY):
        return BG_NOTICE
    if state == SUMMARY:
        return BG_SUMMARY
    return BG_NEUTRAL

def next_text(lang, decision):
    key = {"up": "a_next_up", "down": "a_next_down", "hold": "a_next_hold"}[decision]
    return tr(lang, key)

def describe_screen(state, s, lang):
    if state == START:
        return [
            (tr(lang, "a_title"), "big", "dark", 150),
            (tr(lang, "g_start_1"), "small", "gray", 250),
            (tr(lang, "a_start_method"), "small", "gray", 290),
            (tr(lang, "g_start_2"), "small", "gray", 330),
            (tr(lang, "g_start_3", sec=TIMEOUT_MS // 1000), "small", "gray", 370),
            (tr(lang, "a_start_4", n=WARMUP_TRIALS), "small", "gray", 410),
            (tr(lang, "g_start_hint"), "small", "dark", 465),
            (tr(lang, "g_start_note"), "small", "gray", 520),
            (tr(lang, "lang_hint"), "small", "gray", 565),
        ]
    if state == WAITING:
        return [
            (tr(lang, "g_wait_title"), "big", "gray", 105),
            (tr(lang, "g_wait_hint"), "small", "gray", 165),
        ]
    if state == DONE:
        if phase_of(s) == "warmup":
            return [
                (tr(lang, "a_warm_done", i=s["warmups_done"], n=WARMUP_TRIALS), "big", "green", 75),
                (tr(lang, "g_continue"), "small", "gray", 140),
            ]
        pct = round(min(s["last_eff"], 1.0) * 100)
        return [
            (tr(lang, "a_done_eff", pct=pct), "big", "green", 75),
            (next_text(lang, s["decision"]), "small", "gray", 140),
            (tr(lang, "g_continue"), "small", "gray", 185),
        ]
    if state == TIMEOUT:
        if phase_of(s) == "warmup":
            return [
                (tr(lang, "g_timeout"), "big", "orange", 75),
                (tr(lang, "g_continue"), "small", "gray", 140),
            ]
        return [
            (tr(lang, "g_timeout"), "big", "orange", 75),
            (next_text(lang, s["decision"]), "small", "gray", 140),
            (tr(lang, "g_continue"), "small", "gray", 185),
        ]
    if state == NO_START:
        return [
            (tr(lang, "a_nostart_title"), "big", "dark", 75),
            (tr(lang, "a_nostart_1"), "small", "gray", 150),
            (tr(lang, "a_nostart_2"), "small", "gray", 190),
            (tr(lang, "a_nostart_3"), "small", "gray", 235),
            (tr(lang, "g_continue"), "small", "dark", 300),
        ]
    if state == TOO_EARLY:
        return [
            (tr(lang, "g_early_title"), "big", "orange", 75),
            (tr(lang, "g_early_hint"), "small", "gray", 140),
        ]
    if state == READY:
        return [
            (tr(lang, "a_ready_title"), "big", "dark", 75),
            (tr(lang, "a_ready_1"), "small", "gray", 155),
            (tr(lang, "a_ready_2"), "small", "gray", 200),
            (tr(lang, "g_baseline_hint"), "small", "dark", 450),
        ]
    if state == CONFIRM:
        return [
            (tr(lang, "g_confirm_title"), "big", "dark", 200),
            (tr(lang, "g_confirm_note"), "small", "gray", 250),
            (tr(lang, "g_confirm_hint"), "small", "dark", 320),
        ]
    if state == SUMMARY:
        items = [
            (tr(lang, "a_sum_title"), "big", "dark", 75),
            (tr(lang, "a_sum_clean", k=s["good"], n=s["trials_done"]), "small", "dark", 145),
        ]
        if s["effs"]:
            pct = round(min(statistics.median(s["effs"]), 1.0) * 100)
            items.append((tr(lang, "a_sum_eff", pct=pct), "small", "gray", 190))
            items.append((tr(lang, "a_sum_react", r=round(statistics.median(s["reactions"]))),
                          "small", "gray", 235))
        items.append((tr(lang, "a_sum_bands_label"), "small", "gray", 300))
        items.append((" ".join(str(b + 1) for b in s["bands_used"]), "small", "dark", 340))
        items.append((tr(lang, "g_summary_next"), "small", "dark", 450))
        items.append((tr(lang, "lang_hint"), "small", "gray", 565))
        return items
    return []

def draw_items(screen, items, fonts):
    for text, size, color_name, y in items:
        if text == "":
            continue
        surf = fonts[size].render(text, True, TEXT_COLORS[color_name])
        screen.blit(surf, surf.get_rect(center=(WIDTH // 2, y)))

def draw_hud(screen, state, s, lang, fonts):
    if state not in (WAITING, ACTIVE):
        return
    if phase_of(s) == "warmup":
        label = tr(lang, "g_hud_warmup", i=trial_number(s), n=WARMUP_TRIALS)
    else:
        label = tr(lang, "a_hud_trial", i=trial_number(s), n=ADAPT_TRIALS,
                   band=tr(lang, f"a_band_{s['band']}"))
    screen.blit(fonts["small"].render(label, True, TEXT_COLORS["gray"]), (20, 20))
    esc = fonts["small"].render(tr(lang, "g_hud_esc"), True, TEXT_COLORS["gray"])
    screen.blit(esc, esc.get_rect(topright=(WIDTH - 20, 20)))
    level = band_now(s)                                   
    for i in range(len(BANDS)):
        center = (32 + i * 26, 74)
        if i <= level:
            pygame.draw.circle(screen, PLAYER_COLOR, center, 9)
        else:
            pygame.draw.circle(screen, PLAYER_COLOR, center, 9, 2)

def draw_hint_arrow(screen, player, target):
    px, py = player.center
    tx, ty = target.center
    dist = math.hypot(tx - px, ty - py)
    if dist == 0:
        return
    ux, uy = (tx - px) / dist, (ty - py) / dist
    start = (px + ux * 45, py + uy * 45)
    tip = (px + ux * 135, py + uy * 135)
    pygame.draw.line(screen, ARROW_COLOR, start, tip, 5)
    base = (tip[0] - ux * 20, tip[1] - uy * 20)
    left = (base[0] - uy * 11, base[1] + ux * 11)
    right = (base[0] + uy * 11, base[1] - ux * 11)
    pygame.draw.polygon(screen, ARROW_COLOR, [tip, left, right])

def main():
    pygame.init()
    prepare_csv()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Reach the Target (Adaptive) 抓住目标")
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
    spawn_band = 0
    spawn_distance = spawn_dx = spawn_dy = 0
    two_key_frames = pause_frames = 0
    hint_shown = False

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
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_q and state == CONFIRM:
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
            save_attempt(s["id"], phase_of(s), trial_number(s), band_now(s) + 1, "too_early")
            state = TOO_EARLY

        if state == WAITING and now >= wait_until:           
            spawn_band = band_now(s)
            target = place_target_in_band(player, spawn_band)
            spawn_distance = distance_px(player, target)
            spawn_dx = target.centerx - player.centerx
            spawn_dy = target.centery - player.centery
            two_key_frames = pause_frames = 0
            hint_shown = False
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
            elif now - target_time >= HINT_AFTER_MS:          
                hint_shown = True

            if player.colliderect(target):                  
                if first_move_time is None:
                    first_move_time = now
                total_ms = now - target_time
                reaction_ms = first_move_time - target_time
                movement_ms = now - first_move_time
                ideal = ideal_L_ms(spawn_dx, spawn_dy)
                eff = efficiency(ideal, movement_ms)
                good = eff >= GOOD_EFFICIENCY
                phase, trial = phase_of(s), trial_number(s)  
                print(f"[{phase} {trial}] level {spawn_band + 1}: movement {movement_ms} ms, "
                      f"ideal {ideal:.0f} ms, efficiency {eff:.2f}")

                s["last_eff"] = eff
                next_band, decision = s["band"], "hold"
                if phase == "warmup":
                    s["warmups_done"] += 1
                    state = READY if s["warmups_done"] == WARMUP_TRIALS else DONE
                    s["decision"] = "hold"
                    save_attempt(s["id"], phase, trial, spawn_band + 1, "success",
                                 reaction_ms, movement_ms, total_ms, spawn_distance,
                                 spawn_dx, spawn_dy, two_key_frames, pause_frames,
                                 round(ideal), round(eff, 3), hint=int(hint_shown))
                else:
                    s["trials_done"] += 1
                    s["bands_used"].append(spawn_band)
                    s["effs"].append(eff)
                    s["reactions"].append(reaction_ms)
                    s["good"] += int(good)
                    s["recent"].append("good" if good else "ok")
                    next_band, decision = decide_next_band(spawn_band, s["recent"])
                    if next_band != spawn_band:
                        s["recent"] = []                      
                    s["band"] = next_band
                    s["decision"] = decision
                    state = SUMMARY if s["trials_done"] == ADAPT_TRIALS else DONE
                    save_attempt(s["id"], phase, trial, spawn_band + 1, "success",
                                 reaction_ms, movement_ms, total_ms, spawn_distance,
                                 spawn_dx, spawn_dy, two_key_frames, pause_frames,
                                 round(ideal), round(eff, 3), int(good), next_band + 1,
                                 int(hint_shown))

            elif now - target_time > TIMEOUT_MS:              
                phase, trial = phase_of(s), trial_number(s)
                if first_move_time is None:
                    # 从头到尾没动过：可能走神了，或者没看懂怎么玩。
                    # 这不能说明"距离太远"，所以不计入成绩，也不换档。
                    save_attempt(s["id"], phase, trial, spawn_band + 1, "no_start",
                                 total_ms=now - target_time, distance=spawn_distance,
                                 dx=spawn_dx, dy=spawn_dy, hint=int(hint_shown))
                    state = NO_START
                else:
                    reaction_ms = first_move_time - target_time
                    state = TIMEOUT
                    next_band, decision = s["band"], "hold"
                    if phase == "adapt":
                        s["trials_done"] += 1
                        s["bands_used"].append(spawn_band)
                        s["recent"].append("timeout")
                        next_band, decision = decide_next_band(spawn_band, s["recent"])
                        if next_band != spawn_band:
                            s["recent"] = []
                        s["band"] = next_band
                        s["decision"] = decision
                        if s["trials_done"] == ADAPT_TRIALS:
                            state = SUMMARY
                    save_attempt(s["id"], phase, trial, spawn_band + 1, "timeout",
                                 reaction_ms, None, now - target_time, spawn_distance,
                                 spawn_dx, spawn_dy, two_key_frames, pause_frames,
                                 None, None,
                                 0 if phase == "adapt" else None,
                                 next_band + 1 if phase == "adapt" else None,
                                 int(hint_shown))

        screen.fill(background_for(state, spawn_band))
        if state == ACTIVE:
            pygame.draw.rect(screen, TARGET_COLOR, target)
        if state not in HIDE_PLAYER_STATES:
            pygame.draw.rect(screen, PLAYER_COLOR, player)
        if state == ACTIVE and hint_shown and first_move_time is None:
            draw_hint_arrow(screen, player, target)
            hint = fonts["small"].render(tr(lang, "a_hint"), True, TEXT_COLORS["orange"])
            hint_y = 540 if target.centery < HEIGHT // 2 else 120
            screen.blit(hint, hint.get_rect(center=(WIDTH // 2, hint_y)))
        draw_items(screen, describe_screen(state, s, lang), fonts)
        draw_hud(screen, state, s, lang, fonts)
        pygame.display.flip()

        if state == ACTIVE and target_time is None:          
            target_time = pygame.time.get_ticks()

        clock.tick(FPS)
    pygame.quit()

if __name__ == "__main__":
    main()