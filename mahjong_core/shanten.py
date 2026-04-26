"""Standard Taiwanese 16-tile shanten and outs calculation."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Sequence

from .tiles import TILE_COUNT, validate_counts


@dataclass(frozen=True)
class OutTile:
    tile: int
    remaining: int
    next_shanten: int


@dataclass(frozen=True)
class OutsResult:
    base_shanten: int
    tiles: tuple[OutTile, ...]
    total_remaining: int


def _is_suited(tile: int) -> bool:
    return tile < 27


def _rank(tile: int) -> int:
    return tile % 9


def _prune_combinations(combinations: set[tuple[int, int, int]]) -> tuple[tuple[int, int, int], ...]:
    useful: list[tuple[int, int, int]] = []
    for combo in sorted(combinations, reverse=True):
        melds, taatsu, pair = combo
        dominated = False
        for kept_melds, kept_taatsu, kept_pair in useful:
            if kept_melds >= melds and kept_taatsu >= taatsu and kept_pair >= pair:
                dominated = True
                break
        if not dominated:
            useful.append(combo)
    return tuple(useful)


@lru_cache(maxsize=None)
def _analyze_groups(counts_tuple: tuple[int, ...]) -> tuple[tuple[int, int, int], ...]:
    counts = list(counts_tuple)
    try:
        tile = next(i for i, count in enumerate(counts) if count)
    except StopIteration:
        return ((0, 0, 0),)

    combinations: set[tuple[int, int, int]] = set()

    def add_from_child(child_counts: list[int], add_melds: int = 0, add_taatsu: int = 0, add_pair: int = 0) -> None:
        for melds, taatsu, pair in _analyze_groups(tuple(child_counts)):
            new_pair = pair + add_pair
            if new_pair <= 1:
                combinations.add((melds + add_melds, taatsu + add_taatsu, new_pair))

    # Leave this tile unused. This is necessary for isolated leftovers.
    counts[tile] -= 1
    add_from_child(counts)
    counts[tile] += 1

    # Complete melds.
    if counts[tile] >= 3:
        counts[tile] -= 3
        add_from_child(counts, add_melds=1)
        counts[tile] += 3

    if _is_suited(tile) and _rank(tile) <= 6 and counts[tile + 1] and counts[tile + 2]:
        counts[tile] -= 1
        counts[tile + 1] -= 1
        counts[tile + 2] -= 1
        add_from_child(counts, add_melds=1)
        counts[tile] += 1
        counts[tile + 1] += 1
        counts[tile + 2] += 1

    # Pair candidates can either become the head or a triplet wait.
    if counts[tile] >= 2:
        counts[tile] -= 2
        add_from_child(counts, add_pair=1)
        add_from_child(counts, add_taatsu=1)
        counts[tile] += 2

    # Open waits and closed waits for suited tiles.
    if _is_suited(tile) and _rank(tile) <= 7 and counts[tile + 1]:
        counts[tile] -= 1
        counts[tile + 1] -= 1
        add_from_child(counts, add_taatsu=1)
        counts[tile] += 1
        counts[tile + 1] += 1

    if _is_suited(tile) and _rank(tile) <= 6 and counts[tile + 2]:
        counts[tile] -= 1
        counts[tile + 2] -= 1
        add_from_child(counts, add_taatsu=1)
        counts[tile] += 1
        counts[tile + 2] += 1

    return _prune_combinations(combinations)


def shanten_standard(counts: Sequence[int], target_melds: int = 5) -> int:
    """Return standard-form shanten for ``target_melds`` melds plus one pair.

    For Taiwanese 16-tile mahjong, use ``target_melds=5``. A completed
    17-tile hand returns -1, and a tenpai 16-tile hand returns 0.
    """

    if target_melds < 1:
        raise ValueError("target_melds must be positive")
    validate_counts(counts)

    best = 2 * target_melds
    for melds, taatsu, pair in _analyze_groups(tuple(counts)):
        useful_melds = min(melds, target_melds)
        useful_taatsu = min(taatsu, target_melds - useful_melds)
        useful_pair = min(pair, 1)
        shanten = 2 * target_melds - (2 * useful_melds) - useful_taatsu - useful_pair
        best = min(best, shanten)
    return best


def _effective_visible_counts(hand_counts: Sequence[int], visible_counts: Sequence[int] | None) -> list[int]:
    validate_counts(hand_counts)
    if visible_counts is None:
        return list(hand_counts)
    validate_counts(visible_counts, allow_over_four=True)
    return list(visible_counts)


def calculate_outs(hand_counts: Sequence[int], visible_counts: Sequence[int] | None = None) -> OutsResult:
    """Find tiles that reduce the current standard-form shanten.

    ``visible_counts`` should include the hand itself plus any externally
    visible tiles. If omitted, only the hand is treated as visible.
    """

    validate_counts(hand_counts)
    effective_visible = _effective_visible_counts(hand_counts, visible_counts)
    base_shanten = shanten_standard(hand_counts)
    outs: list[OutTile] = []

    for tile in range(TILE_COUNT):
        remaining = max(0, 4 - effective_visible[tile])
        if remaining == 0 or hand_counts[tile] >= 4:
            continue
        next_counts = list(hand_counts)
        next_counts[tile] += 1
        next_shanten = shanten_standard(next_counts)
        if next_shanten < base_shanten:
            outs.append(OutTile(tile=tile, remaining=remaining, next_shanten=next_shanten))

    return OutsResult(
        base_shanten=base_shanten,
        tiles=tuple(outs),
        total_remaining=sum(out.remaining for out in outs),
    )
