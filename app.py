from __future__ import annotations

from pathlib import Path
import random

import streamlit as st

from mahjong_core.generator import generate_problem
from mahjong_core.shanten import shanten_standard
from mahjong_core.tiles import (
    parse_tile_string,
    sort_tiles,
    tile_code,
    tile_label,
    tile_unicode,
    tiles_to_counts,
)
from mahjong_core.trainer import evaluate_discard, find_optimal_discards

TILE_IMAGE_DIR = Path(__file__).resolve().parent / "assets" / "tiles"
TILE_COLUMNS = 12
TILE_IMAGE_WIDTH = 80
OUT_GROUPS = [
    ("萬", range(0, 9)),
    ("筒", range(9, 18)),
    ("條", range(18, 27)),
    ("字", range(27, 34)),
]


def _format_shanten(value: int) -> str:
    if value == -1:
        return "胡牌 (-1)"
    if value == 0:
        return "聽牌 (0)"
    return f"{value} 向聽"


def _format_outs(evaluation) -> str:
    if not evaluation.outs.tiles:
        return "沒有能降低向聽數的有效進張。"
    parts = [
        f"{tile_unicode(out.tile)} {tile_label(out.tile)} x{out.remaining} -> {_format_shanten(out.next_shanten)}"
        for out in evaluation.outs.tiles
    ]
    return "\n".join(f"- {part}" for part in parts)


def _group_outs(evaluation) -> list[tuple[str, list[str]]]:
    outs_by_tile = {out.tile: out for out in evaluation.outs.tiles}
    groups: list[tuple[str, list[str]]] = []
    for group_name, tile_range in OUT_GROUPS:
        items: list[str] = []
        for tile in tile_range:
            out = outs_by_tile.get(tile)
            if out is None:
                continue
            items.append(f"{tile_unicode(out.tile)} {tile_label(out.tile)} x{out.remaining} → {_format_shanten(out.next_shanten)}")
        groups.append((group_name, items))
    return groups


def _render_grouped_outs(evaluation) -> None:
    if not evaluation.outs.tiles:
        st.caption("沒有能降低向聽數的有效進張。")
        return

    columns = st.columns(4, gap="medium")
    for column, (group_name, items) in zip(columns, _group_outs(evaluation)):
        with column:
            st.markdown(f"**{group_name}**")
            if items:
                st.markdown("<br>".join(items), unsafe_allow_html=True)
            else:
                st.caption("無")


def _format_tile_list(tiles: list[int]) -> str:
    if not tiles:
        return "無"
    return "、".join(f"{tile_unicode(tile)} {tile_label(tile)}" for tile in tiles)


def _tile_image_path(tile: int) -> Path:
    code = tile_code(tile)
    for suffix in (".png", ".jpg", ".jpeg", ".webp", ".svg"):
        path = TILE_IMAGE_DIR / f"{code}{suffix}"
        if path.exists():
            return path
    return TILE_IMAGE_DIR / f"{code}.svg"


def _generate_and_store(difficulty: int, seed_value: int | None) -> None:
    st.session_state.hand17 = generate_problem(difficulty, seed=seed_value)
    st.session_state.selected_discard = None
    st.session_state.selected_discard_index = None
    st.session_state.revealed = False


def _current_seed(seed_text: str) -> int | None:
    cleaned = seed_text.strip()
    if not cleaned:
        return None
    try:
        return int(cleaned)
    except ValueError:
        st.sidebar.warning("Seed 需為整數；本次改用隨機。")
        return None


def main() -> None:
    st.set_page_config(page_title="麻將殘局練習器", layout="wide")
    st.markdown(
        """
        <style>
        div.stButton > button {
            min-height: 3rem;
            width: 100%;
            font-size: 1rem;
            line-height: 1.25;
            border-radius: 8px;
        }
        div[data-testid="stImage"] img {
            border-radius: 10px;
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.12);
        }
        .tile-caption {
            margin-top: 0.35rem;
            text-align: center;
            font-weight: 700;
            font-size: 1rem;
            color: #334155;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.title("設定")
    difficulty = st.sidebar.selectbox(
        "難度",
        options=[1, 2, 3],
        format_func=lambda value: {1: "D=1 常見", 2: "D=2 進階", 3: "D=3 少見/極限"}[value],
    )
    seed_text = st.sidebar.text_input("隨機種子", value="")
    seed_value = _current_seed(seed_text)
    external_visible_text = st.sidebar.text_input(
        "外部可見牌",
        placeholder="例如：123m 456p 789s 1234567z",
        help="用來扣除進張剩餘張數；手牌本身會自動扣除。",
    )

    config = (difficulty, seed_text.strip())
    if "hand17" not in st.session_state:
        _generate_and_store(difficulty, seed_value)
        st.session_state.config = config
    elif st.session_state.get("config") != config:
        _generate_and_store(difficulty, seed_value)
        st.session_state.config = config

    if st.sidebar.button("重新生成", use_container_width=True):
        next_seed = seed_value if seed_value is not None else random.randrange(1_000_000_000)
        _generate_and_store(difficulty, next_seed)
        st.session_state.config = config

    external_visible: list[int] = []
    if external_visible_text.strip():
        try:
            external_visible = parse_tile_string(external_visible_text)
        except ValueError as exc:
            st.sidebar.error(f"外部可見牌格式錯誤：{exc}")
            external_visible = []

    hand17 = sort_tiles(st.session_state.hand17)
    before_shanten = shanten_standard(tiles_to_counts(hand17))

    st.title("台灣 16 張麻將殘局練習器")
    st.caption("每張牌以圖片顯示；按下牌面下方的按鈕作為捨牌。")

    st.subheader("目前 17 張手牌")
    for row_start in range(0, len(hand17), TILE_COLUMNS):
        columns = st.columns(TILE_COLUMNS, gap="medium")
        for column, tile_index in zip(columns, range(row_start, min(row_start + TILE_COLUMNS, len(hand17)))):
            tile = hand17[tile_index]
            with column:
                st.image(str(_tile_image_path(tile)), width=TILE_IMAGE_WIDTH)
                label = tile_label(tile)
                button_type = "primary" if st.session_state.get("selected_discard_index") == tile_index else "secondary"
                if st.button(f"捨 {label}", key=f"tile_{tile_index}_{tile}", type=button_type):
                    st.session_state.selected_discard = tile
                    st.session_state.selected_discard_index = tile_index
                    st.session_state.revealed = False

    selected = st.session_state.get("selected_discard")
    if selected is None:
        st.info("請點擊一張牌作為捨牌。")
        return

    evaluation = evaluate_discard(hand17, selected, external_visible=external_visible)

    st.subheader("我的選擇")
    st.write(f"捨牌：{tile_unicode(selected)} {tile_label(selected)}")
    col1, col2, col3 = st.columns(3)
    col1.metric("摸牌後向聽", _format_shanten(before_shanten))
    col2.metric("捨牌後向聽", _format_shanten(evaluation.shanten))
    col3.metric("總進張數", evaluation.total_outs)

    st.markdown("**有效進張牌清單**")
    _render_grouped_outs(evaluation)

    if st.button("答案揭曉", type="primary"):
        st.session_state.revealed = True

    if st.session_state.get("revealed"):
        best = find_optimal_discards(hand17, external_visible=external_visible)
        best_tiles = [item.discard_tile for item in best]
        best_shanten = best[0].shanten if best else evaluation.shanten
        best_outs = best[0].total_outs if best else 0

        st.subheader("答案對比")
        col1, col2 = st.columns(2)
        col2.metric("最佳向聽 / 進張", f"{_format_shanten(best_shanten)} / {best_outs}")
        col1.metric("決策誤差評分", f"{(evaluation.score or 0):.2%}")
        st.markdown("**理論最佳捨牌**")
        st.info(_format_tile_list(best_tiles))

        if evaluation.shanten > best_shanten:
            st.error(f"這手牌的最佳路線可到 {_format_shanten(best_shanten)}，目前選擇落後。")
        elif evaluation.total_outs < best_outs:
            st.warning(f"向聽數正確，但進張數少 {best_outs - evaluation.total_outs} 張。")
        else:
            st.success("這是理論最優解之一。")


if __name__ == "__main__":
    main()
