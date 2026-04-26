"""Problem generation for the Taiwanese 16-tile trainer."""

from __future__ import annotations

import random
from collections import Counter

from .tiles import TILE_COUNT, sort_tiles

Deck = list[int]


def _full_deck() -> Deck:
    return [tile for tile in range(TILE_COUNT) for _ in range(4)]


def _draw_with_fixed_tiles(rng: random.Random, fixed_tiles: list[int], total: int = 17) -> list[int]:
    counts = Counter(fixed_tiles)
    if any(count > 4 for count in counts.values()):
        raise ValueError("Fixed motif uses more than four copies of a tile")
    deck = _full_deck()
    for tile in fixed_tiles:
        deck.remove(tile)
    hand = list(fixed_tiles)
    hand.extend(rng.sample(deck, total - len(hand)))
    return sort_tiles(hand)


def _longest_suited_run(hand: list[int]) -> int:
    longest = 0
    present = set(hand)
    for base in (0, 9, 18):
        current = 0
        for offset in range(9):
            if base + offset in present:
                current += 1
                longest = max(longest, current)
            else:
                current = 0
    return longest


def _max_suit_load(hand: list[int]) -> int:
    suit_counts = [
        sum(1 for tile in hand if 0 <= tile < 9),
        sum(1 for tile in hand if 9 <= tile < 18),
        sum(1 for tile in hand if 18 <= tile < 27),
        sum(1 for tile in hand if tile >= 27),
    ]
    return max(suit_counts)


def _random_distributed_hand(rng: random.Random) -> list[int]:
    deck = _full_deck()
    fallback = sort_tiles(rng.sample(deck, 17))
    for _ in range(500):
        hand = sort_tiles(rng.sample(deck, 17))
        counts = Counter(hand)
        if max(counts.values()) > 3:
            continue
        if _max_suit_load(hand) > 8:
            continue
        if _longest_suited_run(hand) > 5:
            continue
        return hand
    return fallback


def _motif_from_ranks(base: int, ranks: list[int]) -> list[int]:
    return [base + rank - 1 for rank in ranks]


def generate_problem(difficulty: int, seed: int | None = None) -> list[int]:
    """Generate a 17-tile discard decision hand.

    Difficulty 1 is loosely distributed, difficulty 2 includes a compound
    taatsu motif, and difficulty 3 is the high-coupling long-run pattern from
    the specification.
    """

    rng = random.Random(seed)

    if difficulty == 1:
        return _random_distributed_hand(rng)

    if difficulty == 2:
        base = rng.choice([0, 9, 18])
        motif_ranks = rng.choice([[2, 3, 4, 4, 5], [3, 4, 5, 5, 6], [4, 5, 6, 6, 7]])
        return _draw_with_fixed_tiles(rng, _motif_from_ranks(base, motif_ranks))

    if difficulty == 3:
        base = rng.choice([0, 9, 18])
        motif_ranks = [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 5, 6, 7, 8, 9, 9]
        return _draw_with_fixed_tiles(rng, _motif_from_ranks(base, motif_ranks))

    raise ValueError("difficulty must be 1, 2, or 3")
