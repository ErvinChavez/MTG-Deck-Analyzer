import sys
import time

import requests

from fetch_card import fetch_card, summarize_card

DELAY_SECONDS = 0.5  # Delay between requests to avoid rate limiting


def parse_decklist(path):
    """Read a decklist file and return a list of (quantity, name) pairs."""
    entries = []
    with open(path, encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue
            parts = line.split(maxsplit=1)
            if len(parts) != 2 or not parts[0].isdigit():
                print(f"Skipping line {line_number}, not in '1 Card Name' format: {line}")
                continue
            quantity, name = parts
            entries.append((int(quantity), name))
    return entries

def load_deck(path):
    """Fetch every card in the decklist. Return (cards, missing_names)."""
    entries = parse_decklist(path)
    cards = []
    missing = []
    
    for index, (quantity, name) in enumerate(entries, start=1):
        print(f"[{index}/{len(entries)}]: {name}")

        try:
            card = fetch_card(name)
        except requests.RequestException as error:
            print(f" Request failed: {error}")
            card = None

        if card is None:
            missing.append(name)
        else:
            summary = summarize_card(card)
            summary["quantity"] = quantity
            cards.append(summary)

        time.sleep(DELAY_SECONDS)
    
    return cards, missing

def print_deck_summary(cards, missing):
    """Print a summary of the deck."""
    total_cards = sum(card["quantity"] for card in cards)
    total_price = sum(card["price"] * card["quantity"] for card in cards if card["price"] is not None)
    unpriced = [card["name"] for card in cards if card["price"] is None]

    print()
    print(f"Cards found: {total_cards}")
    print(f"Total price (USD): ${total_price:.2f}")

    if unpriced:
        print(f"No price for: {', '.join(unpriced)}")
    if missing:
        print(f"Not Found: {', '.join(missing)}")

def main():
    if len(sys.argv) != 2:
        print("Usage: python load_deck.py decklist.txt")
        sys.exit(1)

    path = sys.argv[1]

    try:
        cards, missing = load_deck(path)
    except FileNotFoundError:
        print(f"File not found: {path}")
        sys.exit(1)

    print_deck_summary(cards, missing)

if __name__ == "__main__":
    main()