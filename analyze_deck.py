import sys

import pandas as pd

TYPE_PRIORITY = [
    "Land",
    "Creature",
    "Planeswalker",
    "Battle",
    "Instant",
    "Sorcery",
    "Artifact",
    "Enchantment",
]
COLOR_NAMES = {
    "W": "White",
    "U": "Blue",
    "B": "Black",
    "R": "Red",
    "G": "Green",
}
CURVE_CAP = 7

def load_csv(path):
    """Read a deck CSV and fill empty text cells with empty strings."""
    df = pd.read_csv(path)
    df["mana_cost"] = df["mana_cost"].fillna("")
    df["colors"] = df["colors"].fillna("")
    return df

def main_type(type_line):
    """Return one main card type, using the front face of double-faced cards."""
    front_face = type_line.split(" // ")[0]
    for card_type in TYPE_PRIORITY:
        if card_type in front_face:
            return card_type
    return "Other"

def add_main_type(df):
    df["main_type"] = df["type"].apply(main_type)
    return df


def type_counts(df):
    """Number of cards of each main type, counting quantity."""
    counts = df.groupby("main_type")["quantity"].sum()
    return counts.sort_values(ascending=False)


def mana_curve(df):
    """Number of nonland cards at each mana value, with high values grouped together."""
    nonland = df[df["main_type"] != "Land"]
    capped = nonland["mana_value"].clip(upper=CURVE_CAP).astype(int)
    curve = nonland.groupby(capped)["quantity"].sum()
    curve = curve.reindex(range(CURVE_CAP + 1), fill_value=0)
    curve.index = [str(value) for value in range(CURVE_CAP)] + [f"{CURVE_CAP}+"]
    return curve


def average_mana_value(df):
    """Average mana value of nonland cards, weighted by quantity."""
    nonland = df[df["main_type"] != "Land"]
    total = (nonland["mana_value"] * nonland["quantity"]).sum()
    return total / nonland["quantity"].sum()


def color_counts(df):
    """Number of nonland cards that include each color in their color identity."""
    nonland = df[df["main_type"] != "Land"]
    counts = {}
    for letter, color_name in COLOR_NAMES.items():
        has_color = nonland["colors"].str.contains(letter)
        count = nonland.loc[has_color, "quantity"].sum()
        if count > 0:
            counts[color_name] = count
    counts["Colorless"] = nonland.loc[nonland["colors"] == "", "quantity"].sum()
    return pd.Series(counts)


def total_price(df):
    """Total deck price in USD. Cards with no price are skipped."""
    return (df["price"] * df["quantity"]).sum()


def most_expensive(df, count=5):
    return df.nlargest(count, "price")[["name", "price"]]


def print_section(title, series):
    print(title)
    for label, value in series.items():
        print(f"  {label:<12} {value}")
    print()


def main():
    if len(sys.argv) != 2:
        print("Usage: python analyze_deck.py deck.csv")
        sys.exit(1)

    path = sys.argv[1]

    try:
        df = load_csv(path)
    except FileNotFoundError:
        print(f"File not found: {path}")
        sys.exit(1)

    df = add_main_type(df)
    unpriced = df[df["price"].isna()]["name"].tolist()

    print(f"Cards: {df['quantity'].sum()}")
    print(f"Total price: ${total_price(df):.2f}")
    print(f"Average mana value (nonland): {average_mana_value(df):.2f}")
    print()

    print_section("Card types", type_counts(df))
    print_section("Mana curve (nonland)", mana_curve(df))
    print_section("Colors (nonland)", color_counts(df))

    print("Most expensive")
    for row in most_expensive(df).itertuples(index=False):
        print(f"  ${row.price:>7.2f}  {row.name}")

    if unpriced:
        print()
        print(f"No price for: {', '.join(unpriced)}")


if __name__ == "__main__":
    main()