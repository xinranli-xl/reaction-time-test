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
