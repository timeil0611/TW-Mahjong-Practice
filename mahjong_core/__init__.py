"""Core logic for a Taiwanese 16-tile mahjong endgame trainer."""

from .generator import generate_problem
from .shanten import OutTile, OutsResult, calculate_outs, shanten_standard
from .tiles import (
    counts_to_tiles,
    parse_tile_string,
    tile_label,
    tile_sort_key,
    tile_unicode,
    tiles_to_counts,
)
from .trainer import DiscardEvaluation, evaluate_discard, find_optimal_discards

__all__ = [
    "DiscardEvaluation",
    "OutTile",
    "OutsResult",
    "calculate_outs",
    "counts_to_tiles",
    "evaluate_discard",
    "find_optimal_discards",
    "generate_problem",
    "parse_tile_string",
    "shanten_standard",
    "tile_label",
    "tile_sort_key",
    "tile_unicode",
    "tiles_to_counts",
]
