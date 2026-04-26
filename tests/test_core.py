from mahjong_core.generator import generate_problem
from mahjong_core.shanten import calculate_outs, shanten_standard
from mahjong_core.tiles import parse_tile_string, tiles_to_counts
from mahjong_core.trainer import evaluate_discard, find_optimal_discards


def counts(text: str) -> list[int]:
    return tiles_to_counts(parse_tile_string(text))


def contains_motif(hand: list[int], motif: list[int]) -> bool:
    hand_counts = tiles_to_counts(hand)
    motif_counts = tiles_to_counts(motif)
    return all(hand_counts[tile] >= motif_counts[tile] for tile in range(34))


def test_completed_taiwanese_standard_shape_is_minus_one() -> None:
    assert shanten_standard(counts("11122233345678999m")) == -1


def test_tenpai_taiwanese_standard_shape_is_zero() -> None:
    assert shanten_standard(counts("1112223334567899m")) == 0


def test_outs_respect_external_visible_counts() -> None:
    hand = counts("1112223334567899m")
    visible = counts("111222333456789999m")
    outs = calculate_outs(hand, visible_counts=visible)
    assert outs.base_shanten == 0
    assert all(out.tile != 8 for out in outs.tiles)


def test_generators_return_valid_17_tile_hands() -> None:
    for difficulty in (1, 2, 3):
        hand = generate_problem(difficulty, seed=7)
        hand_counts = tiles_to_counts(hand)
        assert len(hand) == 17
        assert max(hand_counts) <= 4


def test_d1_d2_best_discards_are_not_honors() -> None:
    for difficulty in (1, 2):
        for seed in range(10):
            hand = generate_problem(difficulty, seed=seed)
            best = find_optimal_discards(hand)
            assert best
            assert all(evaluation.discard_tile < 27 for evaluation in best)


def test_d2_contains_compound_taatsu_motif() -> None:
    hand = generate_problem(2, seed=2)
    motifs = [
        [1, 2, 3, 3, 4],
        [2, 3, 4, 4, 5],
        [3, 4, 5, 5, 6],
        [10, 11, 12, 12, 13],
        [11, 12, 13, 13, 14],
        [12, 13, 14, 14, 15],
        [19, 20, 21, 21, 22],
        [20, 21, 22, 22, 23],
        [21, 22, 23, 23, 24],
    ]
    assert any(contains_motif(hand, motif) for motif in motifs)


def test_d3_contains_highly_coupled_long_run() -> None:
    hand = generate_problem(3, seed=3)
    motifs = []
    for base in (0, 9, 18):
        motifs.append([base + rank - 1 for rank in [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 5, 6, 7, 8, 9, 9]])
    assert any(contains_motif(hand, motif) for motif in motifs)


def test_trainer_scores_worse_shanten_as_zero() -> None:
    hand = parse_tile_string("11122233345678999m")
    best = find_optimal_discards(hand)
    evaluation = evaluate_discard(hand, 0)

    assert best
    assert evaluation.shanten >= best[0].shanten
    if evaluation.shanten > best[0].shanten:
        assert evaluation.score == 0


def test_trainer_best_discards_are_lowest_shanten_then_max_outs() -> None:
    hand = parse_tile_string("11122233345678999m")
    best = find_optimal_discards(hand)
    all_unique_tiles = set(hand)
    all_evaluations = [evaluate_discard(hand, tile) for tile in all_unique_tiles]

    best_shanten = min(item.shanten for item in all_evaluations)
    best_outs = max(item.total_outs for item in all_evaluations if item.shanten == best_shanten)

    assert all(item.shanten == best_shanten for item in best)
    assert all(item.total_outs == best_outs for item in best)
