LANGS = ["zh", "en"]

TEXTS = {
    "zh": {
        "idle_title": "反应时间测试",
        "idle_hint": "屏幕变绿的瞬间，尽快按空格键（或点击鼠标）",
        "idle_info": "每轮 {n} 次 · 按空格键开始 · ESC 退出",
        "lang_hint": "按 Tab 切换语言 (English)",

        "wait_title": "等待…",
        "wait_hint": "变绿之前不要按！",
        "wait_trial": "第 {trial} / {total} 次",

        "go_title": "现在按！",

        "result_title": "{ms} 毫秒",
        "result_trial": "第 {trial} / {total} 次完成",
        "result_hint": "按空格键继续",

        "early_title": "太早了！",
        "early_hint": "要等屏幕变绿再按，这次不计入成绩",
        "early_next": "按空格键重来这一次",

        "summary_title": "本轮结果",
        "summary_stats": "平均 {avg:.0f} ms  最快 {best} ms  最慢 {worst} ms",
        "summary_saved": "已保存到 {file}",
        "summary_next": "按空格键再来一轮",

        "g_title": "抓住目标",
        "g_start_1": "用方向键移动方块。",
        "g_start_2": "稍等片刻，目标会出现。",
        "g_start_3": "请在 {sec} 秒内碰到它。",
        "g_start_4": "前 {n} 轮是热身。",
        "g_start_hint": "按空格键开始",
        "g_start_note": "这是练习工具，不是医学测试。",
        "g_wait_title": "准备…",
        "g_wait_hint": "等目标出现，先不要动。",
        "g_nice": "不错！{t}",
        "g_done": "完成！{t}",
        "g_same": "和你的基准差不多",
        "g_faster": "比你的基准快 {t}",
        "g_slower": "比你的基准慢 {t}，继续加油！",
        "g_continue": "按空格键继续",
        "g_timeout": "时间到，再试一次。",
        "g_early_title": "太早了！",
        "g_early_hint": "要等目标出现再动。按空格键重试。",
        "g_baseline_title": "基准：{t}",
        "g_baseline_1": "这是你 {n} 次热身用时的中间值。",
        "g_baseline_2": "之后每一轮，都和你自己的基准比较。",
        "g_baseline_hint": "按空格键开始",
        "g_confirm_title": "要退出游戏吗？",
        "g_confirm_note": "这一轮的进度会丢失。",
        "g_confirm_hint": "按空格键继续，按 Q 退出。",
        "g_summary_title": "中位用时：{t}",
        "g_summary_rate": "成功率：{n} 轮中成功 {k} 轮",
        "g_summary_baseline": "你的基准是 {t}。",
        "g_summary_split": "反应中位数 {r} 毫秒 · 移动中位数 {m} 毫秒",
        "g_summary_next": "按空格键再玩一整局",
        "g_hud_warmup": "热身 {i}/{n}",
        "g_hud_round": "第 {i}/{n} 轮",
        "g_hud_esc": "Esc：退出",
        "g_seconds": "{s} 秒",
    },
    "en": {
        "idle_title": "Reaction Time Test",
        "idle_hint": "When it turns green, press SPACE or click!",
        "idle_info": "{n} trials per round · SPACE to start · ESC to quit",
        "lang_hint": "Press Tab to switch language (中文)",

        "wait_title": "Wait…",
        "wait_hint": "Don't press until it turns green!",
        "wait_trial": "Trial {trial} / {total}",

        "go_title": "Press now!",

        "result_title": "{ms} ms",
        "result_trial": "Trial {trial} / {total} done",
        "result_hint": "Press SPACE to continue",

        "early_title": "Too early!",
        "early_hint": "Wait for green. This trial doesn't count",
        "early_next": "Press SPACE to retry this trial",

        "summary_title": "Round results",
        "summary_stats": "Mean {avg:.0f} ms  Best {best} ms  Worst {worst} ms",
        "summary_saved": "Saved to {file}",
        "summary_next": "Press SPACE for another round",

        "g_title": "Reach the Target",
        "g_start_1": "Use the arrow keys to move the square.",
        "g_start_2": "The target appears after a short wait.",
        "g_start_3": "Reach it within {sec} seconds.",
        "g_start_4": "The first {n} rounds are warm-ups.",
        "g_start_hint": "Press SPACE to start",
        "g_start_note": "This is a practice tool, not a medical test.",
        "g_wait_title": "Get ready…",
        "g_wait_hint": "Wait for the target to appear. Don't move yet.",
        "g_nice": "Nice! {t}",
        "g_done": "Done! {t}",
        "g_same": "About the same as your baseline",
        "g_faster": "{t} faster than your baseline",
        "g_slower": "{t} slower than your baseline. Keep going!",
        "g_continue": "Press SPACE to continue",
        "g_timeout": "Time's up. Try again.",
        "g_early_title": "Too early!",
        "g_early_hint": "Wait for the target. Press SPACE to retry.",
        "g_baseline_title": "Baseline: {t}",
        "g_baseline_1": "This is the middle value of your {n} warm-up times.",
        "g_baseline_2": "Each round, we compare you with your own baseline.",
        "g_baseline_hint": "Press SPACE to begin",
        "g_confirm_title": "Quit the game?",
        "g_confirm_note": "Your progress in this round will be lost.",
        "g_confirm_hint": "Press SPACE to keep playing, or Q to quit.",
        "g_summary_title": "Median time: {t}",
        "g_summary_rate": "Success rate: {k} of {n} rounds",
        "g_summary_baseline": "Your baseline was {t}.",
        "g_summary_split": "Median reaction {r} ms · median movement {m} ms",
        "g_summary_next": "Press SPACE to play again",
        "g_hud_warmup": "Warm-up {i}/{n}",
        "g_hud_round": "Round {i}/{n}",
        "g_hud_esc": "Esc: Quit",
        "g_seconds": "{s} seconds",
    },
}

def tr(lang, key, **values):
    return TEXTS[lang][key].format(**values)

def next_lang(lang):
    i = LANGS.index(lang)
    return LANGS[(i + 1) % len(LANGS)]


if __name__ == "__main__":
    base_keys = set(TEXTS[LANGS[0]])
    for lang in LANGS[1:]:
        keys = set(TEXTS[lang])
        print(f"[{lang}] 缺少的:", sorted(base_keys - keys) or "无",
              " 多出的:", sorted(keys - base_keys) or "无")
