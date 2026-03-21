
# TCG Top Cards Scout

Simple desktop app to find the top 10 most valuable cards (by market price) from selected TCG sets.

Supports **Magic: The Gathering** (via Scryfall) and **Pokémon TCG** (via pokemontcg.io).

## Features
- Choose game (MTG / Pokémon)
- Live search + multi-select sets from official APIs
- Choose product type (cosmetic – not used in filtering yet)
- Fetches cards, extracts highest price (nonfoil/foil or variant)
- Generates nice HTML report with images and opens in browser

## Install
1. Python 3.8+
2. `pip install requests`
3. Run: `python main.py`

## Usage
- Select game
- Search / add sets
- Pick product (for labeling only)
- Click "Fetch Top 10"
- HTML file opens automatically

## Notes
- Prices are approximate market values (Scryfall USD / Pokémon TCGplayer market)
- No rate limiting sleeps – core sets are small enough
- Images pulled directly from API (may hotlink)

Enjoy!
MIT License

Copyright (c) 2026 Gabe Raymer (or whoever forks this)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
