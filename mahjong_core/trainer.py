"""Discard evaluation and optimal-answer logic."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Sequence

from .shanten import OutsResult, calculate_outs
from .tiles import TILE_COUNT, tile_label, tiles_to_counts, validate_tile


@dataclass(frozen=True)
class DiscardEvaluation:
    discard_tile: int
    shanten: int
    outs: OutsResult
    total_outs: int
    score: float | None = None


def _counts_from_external_visible(external_visible: Sequence[int] | None) -> list[int]:
    counts = [0] * TILE_COUNT
    if external_visible is None:
        return counts

    if len(external_visible) == TILE_COUNT and all(isinstance(value, int) and value >= 0 for value in external_visible):
        return list(external_visible)

    return tiles_to_counts(external_visible)


def _remove_one_tile(tiles: list[int], discard_tile: int) -> list[int]:
    validate_tile(discard_tile)
    remaining = list(tiles)
    try:
        remaining.remove(discard_tile)
    except ValueError as exc:
        raise ValueError(f"Cannot discard {tile_label(discard_tile)} because it is not in the hand") from exc
    return remaining


def _basic_evaluate_discard(
    hand17: list[int],
    discard_tile: int,
    external_visible: Sequence[int] | None = None,
) -> DiscardEvaluation:
    if len(hand17) != 17:
        raise ValueError(f"Expected a 17-tile hand, got {len(hand17)} tiles")

    hand17_counts = tiles_to_counts(hand17)
    after_discard = _remove_one_tile(hand17, discard_tile)
    after_counts = tiles_to_counts(after_discard)
    external_counts = _counts_from_external_visible(external_visible)
    visible_counts = [hand17_counts[tile] + external_counts[tile] for tile in range(TILE_COUNT)]
    outs = calculate_outs(after_counts, visible_counts=visible_counts)
    return DiscardEvaluation(
        discard_tile=discard_tile,
        shanten=outs.base_shanten,
        outs=outs,
        total_outs=outs.total_remaining,
    )


def _score_against_best(evaluation: DiscardEvaluation, best: list[DiscardEvaluation]) -> float:
    if not best:
        return 0.0
    best_shanten = best[0].shanten
    best_outs = best[0].total_outs
    if evaluation.shanten != best_shanten:
        return 0.0
    if best_outs == 0:
        return 1.0
    return evaluation.total_outs / best_outs


def find_optimal_discards(
    hand17: list[int],
    external_visible: Sequence[int] | None = None,
) -> list[DiscardEvaluation]:
    evaluations = [
        _basic_evaluate_discard(hand17, tile, external_visible=external_visible)
        for tile in sorted(set(hand17))
    ]
    if not evaluations:
        return []

    best_shanten = min(evaluation.shanten for evaluation in evaluations)
    shanten_best = [evaluation for evaluation in evaluations if evaluation.shanten == best_shanten]
    best_outs = max(evaluation.total_outs for evaluation in shanten_best)
    return [
        replace(evaluation, score=1.0)
        for evaluation in shanten_best
        if evaluation.total_outs == best_outs
    ]


def evaluate_discard(
    hand17: list[int],
    discard_tile: int,
    external_visible: Sequence[int] | None = None,
) -> DiscardEvaluation:
    evaluation = _basic_evaluate_discard(hand17, discard_tile, external_visible=external_visible)
    best = find_optimal_discards(hand17, external_visible=external_visible)
    return replace(evaluation, score=_score_against_best(evaluation, best))
