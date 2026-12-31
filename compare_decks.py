import sys
from pathlib import Path

import pandas as pd

from analyze_deck import (
    CURVE_CAP,
    add_main_type,
    average_mana_value,
    color_counts,
    load_csv,
    mana_curve,
    total_price,
    type_counts,
)

EXPORT_PATH = Path("deck_comparison.csv")


def summarize(df):
    """One deck's headline numbers as a Series."""
    summary = {
        "Cards": df["quantity"].sum(),
        "Total price": round(total_price(df), 2),
        "Average mana value": round(average_mana_value(df), 2),
        "Unpriced cards": df["price"].isna().sum(),
    }
    return pd.Series(summary, dtype=object)


def side_by_side(decks, analysis):
    """Run one analysis on every deck and put the results in columns, one per deck."""
    results = {name: analysis(df) for name, df in decks.items()}
    return pd.concat(results, axis=1)


def count_table(decks, analysis):
    """Side-by-side counts, with 0 where a deck has none of that category."""
    table = side_by_side(decks, analysis).fillna(0).astype(int)
    return table.rename_axis(None)


def curve_bucket(row):
    """Label each card for the mana curve: its mana value, the capped top bucket, or Land."""
    if row["main_type"] == "Land":
        return "Land"
    value = int(min(row["mana_value"], CURVE_CAP))
    if value == CURVE_CAP:
        return f"{CURVE_CAP}+"
    return str(value)


def build_export(decks):
    """Stack every deck into one long table, one row per card per deck."""
    frames = []
    for name, df in decks.items():
        export = df.copy()
        export.insert(0, "deck", name)
        export["curve_bucket"] = export.apply(curve_bucket, axis=1)
        export["total_value"] = export["price"] * export["quantity"]
        frames.append(export)
    return pd.concat(frames, ignore_index=True)


def print_table(title, table):
    print(title)
    print(table.to_string())
    print()


def main():
    if len(sys.argv) != 3:
        print("Usage: python compare_decks.py first_deck.csv second_deck.csv")
        sys.exit(1)

    decks = {}
    for arg in sys.argv[1:]:
        path = Path(arg)
        try:
            df = load_csv(path)
        except FileNotFoundError:
            print(f"File not found: {path}")
            sys.exit(1)
        decks[path.stem] = add_main_type(df)

    print_table("Summary", side_by_side(decks, summarize))
    print_table("Card types", count_table(decks, type_counts))
    print_table("Mana curve (nonland)", count_table(decks, mana_curve))
    print_table("Colors (nonland)", count_table(decks, color_counts))

    export = build_export(decks)
    export.to_csv(EXPORT_PATH, index=False, encoding="utf-8-sig")
    print(f"Saved {len(export)} rows to {EXPORT_PATH}")


if __name__ == "__main__":
    main()