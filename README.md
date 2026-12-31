# MTG Commander Deck Analyzer

My first Python project. It reads a Magic: The Gathering Commander decklist, pulls card data from the [Scryfall API](https://scryfall.com/docs/api), and reports the deck's size and total price. I'm building it to learn Python, coming from a JavaScript, React and Node.js background.

## Status

- [x] Fetch a single card: name, mana cost, mana value, type and price
- [x] Read a decklist and fetch every card while respecting Scryfall's rate limit
- [x] Build a pandas DataFrame and save it as a CSV
- [ ] Analyze the deck: mana curve, colors, card types and total price
- [ ] Chart the results with matplotlib
- [ ] Compare two decks and export a CSV for Power BI

## Setup

Requires Python 3. From the project folder:

```bash
python -m venv venv
source venv/Scripts/activate   # Windows (Git Bash)
python -m pip install -r requirements.txt
```

On macOS or Linux, activate with `source venv/bin/activate`.

## Usage

Look up one card:

```bash
python fetch_card.py "Sol Ring"
```

Load a full decklist:

```bash
python load_deck.py omo.txt
```

The decklist is a plain text file with one card per line, written as a quantity followed by the card name:

```
1 Omo, Queen of Vesuva
1 Sol Ring
3 Forest
```

## Notes

- Scryfall limits card-name lookups to 2 requests per second, so the script waits half a second between cards and backs off if it gets rate limited. A 100-card deck takes about a minute.
- Prices are in USD and come from whichever printing Scryfall returns for each card, which isn't always the cheapest.
- Card data is provided by Scryfall. This project isn't affiliated with Scryfall or Wizards of the Coast.