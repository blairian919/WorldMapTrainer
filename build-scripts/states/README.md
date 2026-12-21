# US state history, culture and food (Dec 21)

Same rules as the countries: every sentence is quoted from Wikipedia (CC BY-SA 4.0) and cited; nothing is written by us.

1. `st_fetch.py`: finds "History of X", "Culture of X" and state cuisine articles, fetches their text and the state article (stx.json, stpick.json). History of California is a set index, so "History of California before 1900" is used.
2. `st_compose.py`: 2 to 4 paragraphs per state (4 for states over 10 million people with a culture article or a long Culture section; 3 for over 4 million or with a culture article; else 2), plus food paragraphs (key `f`). Merged into history.json under `s:XX`. Britannica ids come from Wikidata P1417 (brit.json).
3. `st_food.py`, `st_food_fix.py`: articles and Commons photos for the official state foods in food.json.
4. `st_cards.py`: adds state food cards to foodcards.json (run after build-scripts/food/fc_build.py). Every photo was checked by eye; rejected ones are listed by contact-sheet number in `rej` (logos, botanical drawings, beef-cut diagrams, trees or flowers without the food).
