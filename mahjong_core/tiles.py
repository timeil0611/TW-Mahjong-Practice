"""Tile representation helpers.

Tiles are encoded as integers:

- 0..8:   1m..9m (萬子)
- 9..17:  1p..9p (筒子)
- 18..26: 1s..9s (條子)
- 27..33: 1z..7z (東南西北中發白)
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

TILE_COUNT = 34
SUIT_BASES = {"m": 0, "p": 9, "s": 18, "z": 27}
SUIT_NAMES = ("萬", "筒", "條")
HONOR_NAMES = ("東", "南", "西", "北", "中", "發", "白")

_MAHJONG_UNICODE = (
    [chr(0x1F007 + i) for i in range(9)]
    + [chr(0x1F019 + i) for i in range(9)]
    + [chr(0x1F010 + i) for i in range(9)]
    + [chr(0x1F000 + i) for i in range(4)]
    + [chr(0x1F004 + i) for i in range(3)]
)


def validate_tile(tile: int) -> None:
    if not isinstance(tile, int) or tile < 0 or tile >= TILE_COUNT:
        raise ValueError(f"Invalid tile id: {tile!r}")


def validate_counts(counts: Sequence[int], *, allow_over_four: bool = False) -> None:
    if len(counts) != TILE_COUNT:
        raise ValueError(f"Expected {TILE_COUNT} tile counts, got {len(counts)}")
    for tile, count in enumerate(counts):
        if not isinstance(count, int) or count < 0:
            raise ValueError(f"Invalid count for {tile_label(tile)}: {count!r}")
        if not allow_over_four and count > 4:
            raise ValueError(f"Too many copies of {tile_label(tile)}: {count}")


def tile_sort_key(tile: int) -> tuple[int, int]:
    validate_tile(tile)
    return divmod(tile, 9) if tile < 27 else (3, tile - 27)


def tile_label(tile: int) -> str:
    validate_tile(tile)
    if tile < 27:
        suit, rank = divmod(tile, 9)
        return f"{rank + 1}{SUIT_NAMES[suit]}"
    return HONOR_NAMES[tile - 27]


def tile_code(tile: int) -> str:
    validate_tile(tile)
    if tile < 27:
        suit, rank = divmod(tile, 9)
        suffix = ("m", "p", "s")[suit]
        return f"{rank + 1}{suffix}"
    return f"{tile - 26}z"


def tile_unicode(tile: int) -> str:
    validate_tile(tile)
    return _MAHJONG_UNICODE[tile]


def tile_button_label(tile: int) -> str:
    return f"{tile_unicode(tile)}\n{tile_label(tile)}"


def tiles_to_counts(tiles: Iterable[int]) -> list[int]:
    counts = [0] * TILE_COUNT
    for tile in tiles:
        validate_tile(tile)
        counts[tile] += 1
        if counts[tile] > 4:
            raise ValueError(f"Too many copies of {tile_label(tile)}")
    return counts


def counts_to_tiles(counts: Sequence[int]) -> list[int]:
    validate_counts(counts)
    tiles: list[int] = []
    for tile, count in enumerate(counts):
        tiles.extend([tile] * count)
    return tiles


def sort_tiles(tiles: Iterable[int]) -> list[int]:
    return sorted(tiles, key=tile_sort_key)


def parse_tile_string(text: str) -> list[int]:
    """Parse compact notation such as ``123m 456p 789s 1234567z``.

    Honors use z-ranks: 1=東, 2=南, 3=西, 4=北, 5=中, 6=發, 7=白.
    Separators including spaces, commas, and semicolons are ignored.
    """

    tiles: list[int] = []
    pending_digits: list[str] = []
    separators = set(" \t\r\n,;|/")

    for raw_char in text.strip():
        char = raw_char.lower()
        if char.isdigit():
            pending_digits.append(char)
            continue
        if char in separators:
            continue
        if char not in SUIT_BASES:
            raise ValueError(f"Unknown tile suit: {raw_char!r}")
        if not pending_digits:
            raise ValueError(f"Suit {raw_char!r} has no preceding ranks")

        base = SUIT_BASES[char]
        max_rank = 7 if char == "z" else 9
        for digit in pending_digits:
            rank = int(digit)
            if rank < 1 or rank > max_rank:
                raise ValueError(f"Invalid rank {rank}{char}")
            tiles.append(base + rank - 1)
        pending_digits.clear()

    if pending_digits:
        raise ValueError("Dangling tile ranks without a suit suffix")

    tiles_to_counts(tiles)
    return tiles


def counts_from_text(text: str) -> list[int]:
    return tiles_to_counts(parse_tile_string(text))
