# World map trainer

An interactive geography trainer: clickable maps of every continent, the 50 US states and the world's bodies of water, with Explore, Learn, Quiz and Flag card modes, a 3D globe and an Extreme quiz.

Live at https://worldmaptrainer.com (served by GitHub Pages from this repository's root).

- `index.html` is the whole app. The `.json` files and `capitals/` hold its data.
- `build-scripts/` holds the scripts used to build that data from public sources (Natural Earth, us-atlas, REST Countries, CIA World Factbook, World Bank, U.S. Census Bureau, Wikipedia, Wikimedia Commons, Pantheon). `census.py` needs a `CENSUS_API_KEY` environment variable.
- Progress is saved in the visitor's browser (localStorage).
