from functools import lru_cache

import pygame

CN_FONT_CANDIDATES = [
    "pingfang",
    "hiraginosansgb",
    "stheitimedium",
    "stheitilight",
    "songti",
    "arialunicode",
]

TEST_CHAR = "测"

def font_has_chinese(font):
    return font.metrics(TEST_CHAR)[0] is not None


@lru_cache(maxsize=None)
def find_chinese_font_path():
    if not pygame.font.get_init():
        pygame.font.init()

    for name in CN_FONT_CANDIDATES:
        path = pygame.font.match_font(name)   
        if path is None:
            continue
        try:
            test_font = pygame.font.Font(path, 24)
        except (pygame.error, OSError):        
            continue                           
        if font_has_chinese(test_font):
            return name, path
    return None, None


@lru_cache(maxsize=None)
def get_font(size):
    if not pygame.font.get_init():
        pygame.font.init()

    name, path = find_chinese_font_path()
    if path is None:
        print("警告：没有找到能显示中文的字体，中文会显示成方框。")
        return pygame.font.Font(None, size)    
    return pygame.font.Font(path, size)


if __name__ == "__main__":
    pygame.init()
    print("选中的字体:", find_chinese_font_path())
