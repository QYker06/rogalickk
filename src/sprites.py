"""Пиксельная графика, заданная текстом: каждый символ равен пикселю."""

from functools import cache

import pygame

import settings

# Туловища героев. Точка - прозрачно, буква - цвет из PIXEL_PALETTE
BODIES = {
    "orion": (
        "......oooo......",
        "....ooWWWWoo....",
        "...oWWWWWWWWo...",
        "..oWWWoooooWWo..",
        "..oWWocccCCoWo..",
        "..oWWoccccCoWo..",
        "..oWWWoooooWWo..",
        "...oWWWWWWWWo...", 
        "..ooooaaaaooo...",
        ".owwoWWWWWWoo...",
        ".owwoWWaaWWoGGGG",
        ".owwoWWWWWWsgggo",
        ".owwowWWWWwoGo..",
        "..ooowwwwwwoo...",
        "....oaaaaaao....",
    ),
    "kaira": (
        "......oooo......",
        "....ooyyyyoo....",
        "..ooyyyyyyyyoo..",
        ".oYYYYYYYYYYYYo.",
        "..ooookkkkoooo..",
        "....okssssso....",
        "....okssrsro....",
        "....okssssso....",
        "...orrrrrrro....",
        "..rrrPPPPPPo....",
        ".rr.oPpPPpPPo...",
        "rr..oPPppPPPso..",
        "....oPPPPPPoYbo.",
        "....orrrrrro.obo",
        "....oPPPPPPo..ob",
    ),
    "bolt": (
        "................",
        ".....oooooo.....",
        "....oyyyyyyo....",
        "...oyyyWWyyyo...",
        "..oYYYYYYYYYYo..",
        "...osGGGGGGGo...",
        "...osGccGccGo...",
        "...ossssssso....",
        "...oaaaaaaaao...",
        "..mooaaaaaaoo...",
        ".mmoNnnnnnNNom..",
        ".mmoNnyyynNsGGGG",
        ".mmoNnnnnnNoGGo.",
        "..ooNNNNNNNNo...",
        "...oYYYYYYYYo...",
    ),
}
# Цвета ног и обуви: (штанина, ботинок)
LEG_COLORS = {"orion": ("W", "a"), "kaira": ("P", "k"), "bolt": ("N", "G")}
# Ноги в трёх позах. X и B заменяются на цвет штанин и ботинок
LEGS = {
    "stand": (
        "....oXXooXXo....",
        "....oXXo.oXXo...",
        "....oXXo.oXXo...",
        "...oBBBo.oBBBo..",
        "...ooooo.ooooo..",
    ),
    "stride": (
        "....oXXooXXo....",
        "...oXXo..oXXo...",
        "..oXXo....oXXo..",
        ".oBBBo....oBBBo.",
        ".ooooo....ooooo.",
    ),
    "close": (
        "....oXXXXXXo....",
        ".....oXXXXo.....",
        ".....oXXXXo.....",
        ".....oBBBBBo....",
        ".....ooooooo....",
    ),
}

CAPSULE = (
    "......oo......",
    ".....oaao.....",
    "....oaaaao....",
    "...oWWWWWWo...",
    "..oWWWWWWWWo..",
    ".oWWooooooWWo.",
    ".oWWoccCCoWWo.",
    ".oWWocccCoWWo.",
    ".oWWooooooWWo.",
    ".oWWWWWWWWWWo.",
    ".owwwwwwwwwwo.",
    ".oaaaaaaaaaao.",
    ".owwwwwwwwwwo.",
    "oGowwwwwwwwoGo",
    "oGGooooooooGGo",
    "oo..........oo",
)
CAPSULE_OPEN = (
    CAPSULE[:5]
    + (
        ".oWWooooooWWo.",
        ".oWWoGGGGoWWo.",
        ".oWWoGkkGoWWo.",
        ".oWWoGkkGoWWo.",
        ".oWWoGkkGoWWo.",
        ".owwoGkkGowwo.",
        ".oaaoGGGGoaao.",
    )
    + CAPSULE[12:]
)

SWORD = (
    "..ooo..",
    "..oyo..",
    "..oro..",
    "..oyo..",
    "..oro..",
    "..oyo..",
    "oYyyyYo",
    "..obo..",
    "..obCo.",
    "..obCo.",
    "..obCo.",
    "..obCo.",
    "..obCo.",
    "..obCo.",
    "..obCo.",
    "..obCo.",
    "..obCo.",
    "..obCo.",
    "...oCo.",
    "....o..",
)

DRONE = (
    "ggggggg......ggggggg",
    "...oo..........oo...",
    "...ommmmmmmmmmmmo...",
    "....oyyyyyyyyyyo....",
    "....oyyyorroyyyo....",
    "....oYYYoooooYYo....",
    ".....oooooooooo.....",
)

CRATE = (
    "oooooooooooooo",
    "oyyyyyyyyyyyyo",
    "oyYYyyyyyyYYyo",
    "oyyYYyyyyYYyyo",
    "oyyyYYyyYYyyyo",
    "oyyyyYYYYyyyyo",
    "oyyyyYYYYyyyyo",
    "oyyyYYyyYYyyyo",
    "oyyYYyyyyYYyyo",
    "oyYYyyyyyyYYyo",
    "oyyyyyyyyyyyyo",
    "oooooooooooooo",
)


REPTILE_BODY = (
    "..........ooooo.",
    ".........onnnnno",
    ".........onynnno",
    ".........onnnooo",
    "........onnnorro",
    ".......onnnnooo.",
    "o.....onnnnyo...",
    "no...onnnnyyooo.",
    "onoooonnnnyyonno",
    ".onnnnNNNNyyoo..",
    "..oooNNNNNNNo...",
)
# Два кадра шага: ноги врозь и ноги вместе
ENEMY_FRAMES = {
    "reptile": (
        REPTILE_BODY + ("....oNo...oNo...", "...ooo....ooo..."),
        REPTILE_BODY + (".....oNo.oNo....", ".....ooo.ooo...."),
    ),
    "stingray": (
        (
            "oo................oo",
            "opoo............oopo",
            ".opppoo......oopppo.",
            "..opppppooooppppppo.",
            "...oppppppppppppo...",
            "....oopppcppcppoo...",
            "......oPPPPPPoo.....",
            "..ooooooPPPPo.......",
            "oo......oooo........",
        ),
        (
            "....................",
            "....................",
            "........oooo........",
            ".....ooppppppoo.....",
            "...ooppppppppppoo...",
            "..oppppppcppcppppo..",
            ".oppooPPPPPPPPooppo.",
            "opoo..ooPPPPoo..oopo",
            "oo......oooo......oo",
        ),
    ),
}

TURRET = (
    "...oooooo...",
    "..oyyyyyyo..",
    "..oyccyyyGGG",
    "..oyyyyyyGGG",
    "..oYYYYYYo..",
    "...ooggoo...",
    "....oggo....",
    "...oggggo...",
    "..ogo..ogo..",
    ".ooo....ooo.",
)

COIN = (
    ".ooo.",
    "oyyyo",
    "oyYyo",
    "oyyyo",
    ".ooo.",
)

MEDKIT = (
    "ooooooo",
    "oWWrWWo",
    "oWrrrWo",
    "oWWrWWo",
    "oWWWWWo",
    "ooooooo",
)

# Сундук: B - корпус, T - окантовка; цвета задаёт вид сундука
CHEST = (
    "..oooooooooo..",
    ".oTTTTTTTTTTo.",
    "oBBBBBBBBBBBBo",
    "oBBBBBBBBBBBBo",
    "oTTTTTyyTTTTTo",
    "oBBBBByyBBBBBo",
    "oBBBBBBBBBBBBo",
    "oBBBBBBBBBBBBo",
    "oTTTTTTTTTTTTo",
    "oooooooooooooo",
)
CHEST_OPEN = (
    ".oTTTTTTTTTTo.",
    "oBBBBBBBBBBBBo",
    "oooooooooooooo",
    "..............",
    "oTTTTTTTTTTTTo",
    "okkkkkkkkkkkko",
    "oBBBBBBBBBBBBo",
    "oBBBBBBBBBBBBo",
    "oTTTTTTTTTTTTo",
    "oooooooooooooo",
)

# Обелиск разлома: R - руны, после активации они загораются
OBELISK = (
    "....oo....",
    "...oGGo...",
    "...oGgo...",
    "..oGGggo..",
    "..oGRRgo..",
    "..oGGRgo..",
    "..oGGggo..",
    "..oGRggo..",
    "..oGRRgo..",
    "..oGGggo..",
    "..oGGRgo..",
    "..oGRRgo..",
    "..oGGggo..",
    ".oGGGgggo.",
    ".oGGGgggo.",
    "oooooooooo",
    "oGGGGggggo",
    "oooooooooo",
)

# Босс Небоглот. x - ядро разлома, закрытое до последней фазы
BOSS_BODY = (
    "....................oooooo..",
    "...................onnnnnno.",
    "..................onnynnnnno",
    "..................onnnnnnooo",
    ".................onnnnnorrro",
    "................onnnnnnoooo.",
    "oo.........ooooonnnnnnno....",
    "noo.....oonnnnnnnnnnyyo.....",
    "onnoooonnnnnnnnnnnnyyyo.....",
    ".onnnnnnnnnNNNNnnnnyyyo.....",
    "..ooonnnnNNNNNNNNnnyyo......",
    ".....onnNNNNxxNNNNNyyo......",
    ".....onNNNNNxxNNNNNoo.......",
)
BOSS_LEGS = (
    (
        "......oNNoooooooNNo.........",
        "......oNNo.....oNNo.........",
        ".....oooo.....oooo..........",
    ),
    (
        ".......oNNooooooNNo.........",
        ".......oNNo....oNNo.........",
        ".......oooo....oooo.........",
    ),
)
# Крылья проглоченного ската появляются во второй фазе
BOSS_WINGS = (
    "..oo................oo......",
    "..oppoo..........oopPo......",
    "...opppoo......ooppPo.......",
    "....oppppoo..oopppPo........",
    ".....oppppppppppPPo.........",
    "......oooppppppoo...........",
)


def chest_images(data):
    """Закрытый и открытый сундук в цветах своего вида."""
    images = []
    for rows in (CHEST, CHEST_OPEN):
        colored = tuple(
            row.replace("B", data.body).replace("T", data.trim)
            for row in rows
        )
        images.append(build_surface(colored, settings.CHEST_SCALE))
    return images


def obelisk_image(active):
    """Обелиск: руны фиолетовые, после активации голубые."""
    rune = "c" if active else "p"
    return build_surface(tuple(row.replace("R", rune) for row in OBELISK))


@cache
def boss_frames(phase):
    """Два кадра босса для каждого направления в нужной фазе."""
    core = "C" if phase == "rift" else "N"
    body = tuple(row.replace("x", core) for row in BOSS_BODY)
    wings = BOSS_WINGS if phase == "sky" else ()
    right = [
        build_surface(wings + body + legs, settings.BOSS_SCALE)
        for legs in BOSS_LEGS
    ]
    left = [pygame.transform.flip(image, True, False) for image in right]
    return {1: right, -1: left}


@cache
def enemy_frames(key, elite):
    """Кадры врага для двух направлений: 1 вправо, -1 влево."""
    right = [build_surface(rows) for rows in ENEMY_FRAMES[key]]
    if elite:
        for image in right:
            # красим в красный, прозрачность при этом не меняется
            image.fill(
                settings.ELITE_TINT, special_flags=pygame.BLEND_RGB_MULT
            )
            image.fill(settings.ELITE_GLOW, special_flags=pygame.BLEND_RGB_ADD)
    left = [pygame.transform.flip(image, True, False) for image in right]
    return {1: right, -1: left}


def character_rows(key, pose):
    """Собирает строки спрайта из туловища и ног."""
    leg, boot = LEG_COLORS[key]
    legs = tuple(
        row.replace("X", leg).replace("B", boot) for row in LEGS[pose]
    )
    return BODIES[key] + legs


def iter_pixels(rows):
    """Перебирает непрозрачные пиксели: x, y, цвет."""
    # enumerate даёт номер и значение: номер строки = координата y
    for y, row in enumerate(rows):
        for x, symbol in enumerate(row):
            if symbol != ".":
                yield x, y, settings.PIXEL_PALETTE[symbol]


def build_surface(rows, scale=settings.PIXEL_SCALE):
    """Превращает текстовый спрайт в поверхность."""
    size = (len(rows[0]) * scale, len(rows) * scale)
    surface = pygame.Surface(size, pygame.SRCALPHA)
    for x, y, color in iter_pixels(rows):
        # Один символ превращается в квадрат scale на scale пикселей
        surface.fill(color, (x * scale, y * scale, scale, scale))
    return surface


def character_frames(key, scale=settings.PIXEL_SCALE):
    """Все позы персонажа."""
    return {
        pose: build_surface(character_rows(key, pose), scale) for pose in LEGS
    }
