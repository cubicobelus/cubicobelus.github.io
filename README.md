# cubicobelus.github.io

A showcase of my projects. Live at https://cubicobelus.github.io/

Each card links to the game (Play) and its repo (Code). The games live in their own repos.

## How the cards stay current

- `games.json` is the hand-kept list: id, title and play path. To add a game, add a line. Optional: `btn` changes the button text, `ico` sets the icon path, `img` uses a picture from `images/`.
- `tools/refresh.py` fills in each card from the game itself: the description, screenshot and tab icon from its live page, the updated date from its latest commit, and the version from its latest release. Cards appear in the order of `games.json`, which is ranked by hand.
- A GitHub Action runs it every day, and whenever `games.json` changes, and commits any changes. It can also be run by hand from the Actions tab.

## License

MIT. See [LICENSE](LICENSE).
