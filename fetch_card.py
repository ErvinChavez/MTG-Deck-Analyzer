import sys

import requests

API_URL = "https://api.scryfall.com/cards/named"
HEADERS = {
    "User-Agent": "MTGDeckAnalyzer/0.1",
    "Accept": "application/json",
}
MAX_RETRIES = 3

def fetch_card(name):
    """Return the card as a dictionary, or None if no card has that name."""
    for attempt in range(MAX_RETRIES + 1):
        response = requests.get(
            API_URL,
            params={"exact": name},
            headers=HEADERS,
            timeout=10,
        )
        if response.status_code != 429:
            break
        if attempt < MAX_RETRIES:
            wait = 2 ** attempt
            print(f"    Rate limited, waiting {wait} second(s) before retrying...")
            time.sleep(wait)

    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json()

def get_mana_cost(card):
    """Return the mana cost, checking each face if there is no top-level cost."""
    if "mana_cost" in card:
        return card["mana_cost"]
    faces = card.get("card_faces", [])
    costs = [face["mana_cost"] for face in faces if face.get("mana_cost")]
    return " // ".join(costs)

def get_price(card):
    """Return the price in USD, or None if no price is available."""
    prices = card.get("prices", {})
    price = prices.get("usd") or prices.get("usd_foil") or prices.get("usd_etched")
    if price is None:
        return None
    return float(price)

def summarize_card(card):
    """Keep only the five fields this project needs."""
    return {
        "name": card["name"],
        "mana_cost": get_mana_cost(card),
        "mana_value": card["cmc"],
        "type": card["type_line"],
        "price": get_price(card),
        "colors": "".join(card.get("color_identity", [])),
    }

def print_card(summary):
    price = summary["price"]
    price_text = "not available" if price is None else f"${price:.2f}"

    print(f"Name: {summary['name']}")
    print(f"Mana Cost: {summary['mana_cost'] or 'none'}")
    print(f"Mana Value: {summary['mana_value']:g}")
    print(f"Type: {summary['type']}")
    print(f"Price: {price_text}")

def main():
    if len(sys.argv) < 2:
        print('Usage: python fetch_card.py "Card Name"')
        sys.exit(1)

    name = " ".join(sys.argv[1:])

    try:
        card = fetch_card(name)
    except requests.exceptions.RequestException as error:
        print(f"Request failed: {error}")
        sys.exit(1)

    if card is None:
        print(f'No card found with the name "{name}".')
        sys.exit(1)
    
    print_card(summarize_card(card))

if __name__ == "__main__":
    main()
