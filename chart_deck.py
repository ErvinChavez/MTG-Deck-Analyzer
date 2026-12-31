import sys
from pathlib import Path

import matplotlib.pyplot as plt

from analyze_deck import add_main_type, color_counts, load_csv, mana_curve, type_counts

BAR_COLOR = "#257de0"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID_COLOR = "#e5e5e5"
BAR_WIDTH = 0.4


def style_axes(ax, title, value_axis):
    """Apply the shared look: a title, light gridlines, and only a baseline under the bars."""
    ax.set_title(title, loc="left", fontsize=13, color=TEXT_PRIMARY, pad=12)
    for side in ["top", "right", "bottom", "left"]:
        ax.spines[side].set_visible(False)

    baseline = "bottom" if value_axis == "y" else "left"
    ax.spines[baseline].set_visible(True)
    ax.spines[baseline].set_color(GRID_COLOR)

    ax.grid(axis=value_axis, color=GRID_COLOR, linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(colors=TEXT_SECONDARY, length=0)


def column_chart(series, title, x_label, y_label, output_path):
    """Draw a vertical bar chart with a value on top of each bar."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(series.index, series.values, width=BAR_WIDTH, color=BAR_COLOR)
    ax.bar_label(bars, padding=3, color=TEXT_PRIMARY)

    style_axes(ax, title, value_axis="y")
    ax.set_xlabel(x_label, color=TEXT_SECONDARY)
    ax.set_ylabel(y_label, color=TEXT_SECONDARY)
    ax.margins(y=0.15)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def bar_chart(series, title, x_label, output_path):
    """Draw a horizontal bar chart, largest at the top, with a value at each bar's end."""
    series = series.sort_values()
    fig, ax = plt.subplots(figsize=(8, 0.6 * len(series) + 1.5))
    bars = ax.barh(series.index, series.values, height=BAR_WIDTH, color=BAR_COLOR)
    ax.bar_label(bars, padding=4, color=TEXT_PRIMARY)

    style_axes(ax, title, value_axis="x")
    ax.set_xlabel(x_label, color=TEXT_SECONDARY)
    ax.tick_params(axis="y", colors=TEXT_PRIMARY)
    ax.margins(x=0.1)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def main():
    if len(sys.argv) != 2:
        print("Usage: python chart_deck.py deck.csv")
        sys.exit(1)

    csv_path = Path(sys.argv[1])

    try:
        df = load_csv(csv_path)
    except FileNotFoundError:
        print(f"File not found: {csv_path}")
        sys.exit(1)

    df = add_main_type(df)
    deck_name = csv_path.stem
    output_dir = Path("charts")
    output_dir.mkdir(exist_ok=True)

    curve_path = output_dir / f"{deck_name}_mana_curve.png"
    types_path = output_dir / f"{deck_name}_card_types.png"
    colors_path = output_dir / f"{deck_name}_colors.png"

    column_chart(
        mana_curve(df),
        f"Mana curve: {deck_name} (nonland cards)",
        "Mana value",
        "Cards",
        curve_path,
    )
    bar_chart(type_counts(df), f"Card types: {deck_name}", "Cards", types_path)
    bar_chart(
        color_counts(df),
        f"Color identity: {deck_name} (nonland cards)",
        "Cards that include the color",
        colors_path,
    )

    for path in [curve_path, types_path, colors_path]:
        print(f"Saved {path}")


if __name__ == "__main__":
    main()