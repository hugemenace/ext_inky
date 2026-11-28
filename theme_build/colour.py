#
#     ▗ ▐▖  ▂▏  ▃▅ ▄▇▛▀▔
#    ▕█▁█▏▟▘▓▌▗▓▀▁ █▙▅▏
#    ▟█▜▓▕█▕█▘▓▘▝▒▏█▒▃▄▖ ▂           ▁  ▂▂▃▅▆▇▛
#    ▟▌▟▌▕█▓▀ ▜▅▆▛ ▀▀▔▔ ▟▓▏  ▅▅   ▄▇█▓▀▐██▛▀▀▔
#    ▔▏▓▘▕▃   ▁▂▂▄▄ ▃  ▗█▛  ▟█▓ ▕██▀▔  ▓█▂▃▖
#   ▗▆▖  ▓█▏▗▇█▒▛▀▔▐█▙ ▟▓▏ ▟█▜█▂▟█▏    ██▀▀▔
#   ███▏▟██▏▟█▒▂▂  ▓██▌█▛▗▆███▒▛▜█▄▂▂▃▃█▙▄▄▄▄▏
#  ▗██▒▓███▏██▓▛▘ ▕█████▌▐█▀▔▐█▙ ▀▜▓▛▀▔▀▀▀▀▔▔
#  ▟█▘██▛▓█▏█▙▂▂▃▃▕██░██▏▝▘  ▕██
#  █▌ ▝▘ ██▏▜▛▛▀▀▔ ▔▔ ▐█▏
#  ▝▏    ▜█▖
#        ▝█▏
#
# Inky: Dark UI theme with muted gray tones and balanced colors
# Copyright (C) 2026 Tristan S. & Ian J. (Huge Menace)
# ~~~


import re
import math


OKLCH = re.compile(r"oklch\((?P<lightness>\d+(?:\.\d+)?) (?P<chroma>\d+(?:\.\d+)?) (?P<hue>\d+(?:\.\d+)?)\)")

# From Björn Ottosson's definition of OKLab, which takes the cube roots of LMS cone responses.
LAB_TO_LMS = (
    (1.0, 0.3963377774, 0.2158037573),
    (1.0, -0.1055613458, -0.0638541728),
    (1.0, -0.0894841775, -1.2914855480),
)
LMS_TO_LINEAR_RGB = (
    (4.0767416621, -3.3077115913, 0.2309699292),
    (-1.2684380046, 2.6097574011, -0.3413193965),
    (-0.0041960863, -0.7034186147, 1.7076147010),
)

# Enough halvings of the chroma to come within one step of an 8-bit channel.
GAMUT_STEPS = 24
# Allows for the rounding in the matrices, so a grey or a colour on the gamut's edge is not reduced.
GAMUT_TOLERANCE = 1e-6
CHANNEL_MAX = 255

# The sRGB transfer function is linear up to this limit, and a power curve offset to meet the line above it.
SRGB_LINEAR_LIMIT = 0.0031308
SRGB_LINEAR_SLOPE = 12.92
SRGB_GAMMA = 2.4
SRGB_OFFSET = 0.055


class ColourError(ValueError):
    pass


def oklch_to_hex(text: str) -> str:
    match = OKLCH.fullmatch(text)

    if match is None:
        raise ColourError("is not an oklch(L C H) colour")

    lightness, chroma, hue = float(match["lightness"]), float(match["chroma"]), float(match["hue"])

    if lightness > 1:
        raise ColourError("has a lightness above 1")

    rgb = _linear_rgb(lightness, chroma, hue)

    if not _in_gamut(rgb):
        low, high = 0.0, chroma

        for _ in range(GAMUT_STEPS):
            middle = (low + high) / 2

            if _in_gamut(_linear_rgb(lightness, middle, hue)):
                low = middle
            else:
                high = middle

        rgb = _linear_rgb(lightness, low, hue)

    return "#" + "".join(f"{round(_encode(channel) * CHANNEL_MAX):02x}" for channel in rgb)


def _linear_rgb(lightness: float, chroma: float, hue: float) -> tuple[float, float, float]:
    lab = (lightness, chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue)))
    lms = [sum(factor * value for factor, value in zip(row, lab, strict=True)) ** 3 for row in LAB_TO_LMS]
    red, green, blue = (
        sum(factor * value for factor, value in zip(row, lms, strict=True)) for row in LMS_TO_LINEAR_RGB
    )

    return red, green, blue


def _in_gamut(rgb: tuple[float, float, float]) -> bool:
    return all(-GAMUT_TOLERANCE <= channel <= 1 + GAMUT_TOLERANCE for channel in rgb)


def _encode(channel: float) -> float:
    channel = min(max(channel, 0.0), 1.0)

    if channel <= SRGB_LINEAR_LIMIT:
        return channel * SRGB_LINEAR_SLOPE

    return (1 + SRGB_OFFSET) * channel ** (1 / SRGB_GAMMA) - SRGB_OFFSET
