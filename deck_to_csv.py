import sys
from pathlib import Path

import pandas as pd

from load_deck import load_deck

COLUMNS = ["name", "quantity", "mana_cost", "mana_value", "type", "colors", "price"]

def build_dataframe(cards):
    """Turn the list of card dictionaries into a DataFrame with a fixed column order."""
    return pd.DataFrame(cards, columns=COLUMNS)

def main():
    if len(sys.argv) != 2:
        print('Usage: python deck_to_csv.py "decklist.txt"')
        sys.exit(1)

    decklist_path = Path(sys.argv[1])

    try: 
        cards, missing = load_deck(decklist_path)
    except FileNotFoundError:
        print(f"File not found: {decklist_path}")
        sys.exit(1)
    
    df = build_dataframe(cards)
    csv_path = decklist_path.with_suffix(".csv")
    df.to_csv(csv_path, index=False)

    print()
    print(df.head(10).to_string(index=False))
    print()
    print(f"Saved {len(df)} rows ({df['quantity'].sum()} cards) to {csv_path}.")

    if missing:
        print(f"Not found: {', '.join(missing)}")

if __name__ == "__main__":
    main()