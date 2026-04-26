"""Problem generation for the Taiwanese 16-tile trainer."""

from __future__ import annotations

import random
from collections import Counter

from .tiles import TILE_COUNT, sort_tiles

Deck = list[int]
MAX_GENERATION_ATTEMPTS = 3_000


def _full_deck() -> Deck:
    return [tile for tile in range(TILE_COUNT) for _ in range(4)]


def _draw_with_fixed_tiles(
    rng: random.Random,
    fixed_tiles: list[int],
    total: int = 17,
    max_honors: int | None = None,
) -> list[int]:
    counts = Counter(fixed_tiles)
    if any(count > 4 for count in counts.values()):
        raise ValueError("Fixed motif uses more than four copies of a tile")
    deck = _full_deck()
    for tile in fixed_tiles:
        deck.remove(tile)

    if max_honors is not None:
        honor_slots = max_honors - _honor_count(fixed_tiles)
        if honor_slots < 0:
            raise ValueError("Fixed motif already exceeds the honor tile limit")
        suited_deck = [tile for tile in deck if tile < 27]
        honor_deck = [tile for tile in deck if tile >= 27]
        honor_draws = rng.randint(0, min(honor_slots, total - len(fixed_tiles), len(honor_deck)))
        hand = list(fixed_tiles)
        hand.extend(rng.sample(honor_deck, honor_draws))
        hand.extend(rng.sample(suited_deck, total - len(hand)))
        return sort_tiles(hand)

    hand = list(fixed_tiles)
    hand.extend(rng.sample(deck, total - len(hand)))
    return sort_tiles(hand)


def _honor_count(hand: list[int]) -> int:
    return sum(1 for tile in hand if tile >= 27)


def _best_discards_are_suited(hand: list[int]) -> bool:
    from .trainer import find_optimal_discards

    best = find_optimal_discards(hand)
    return bool(best) and all(evaluation.discard_tile < 27 for evaluation in best)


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
    for _ in range(MAX_GENERATION_ATTEMPTS):
        hand = _draw_with_fixed_tiles(rng, [], max_honors=2)
        counts = Counter(hand)
        if max(counts.values()) > 3:
            continue
        if _honor_count(hand) > 2:
            continue
        if _max_suit_load(hand) > 8:
            continue
        if _longest_suited_run(hand) > 5:
            continue
        if not _best_discards_are_suited(hand):
            continue
        return hand
    return fallback


def _generate_compound_taatsu_hand(rng: random.Random) -> list[int]:
    fallback: list[int] | None = None
    for _ in range(MAX_GENERATION_ATTEMPTS):
        base = rng.choice([0, 9, 18])
        motif_ranks = rng.choice([[2, 3, 4, 4, 5], [3, 4, 5, 5, 6], [4, 5, 6, 6, 7]])
        hand = _draw_with_fixed_tiles(rng, _motif_from_ranks(base, motif_ranks), max_honors=2)
        fallback = fallback or hand
        if _honor_count(hand) > 2:
            continue
        if not _best_discards_are_suited(hand):
            continue
        return hand
    return fallback if fallback is not None else _random_distributed_hand(rng)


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
        return _generate_compound_taatsu_hand(rng)

    if difficulty == 3:
        base = rng.choice([0, 9, 18])
        motif_ranks = [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 5, 6, 7, 8, 9, 9]
        return _draw_with_fixed_tiles(rng, _motif_from_ranks(base, motif_ranks))

    raise ValueError("difficulty must be 1, 2, or 3")
