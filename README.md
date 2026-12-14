# cubicobelus.github.io

A showcase of my browser games. Live at https://cubicobelus.github.io/

Each card links to the game (Play) and its repo (Code). The games live in their own repos.

## How the cards stay current

- `games.json` is the hand-kept list: id, title, play path and genres. To add a game, add a line.
- `tools/refresh.py` fills in each card from the game itself: the description and screenshot from its live page's link-preview tags, the updated date from its latest commit, and the version from its latest release. Cards are sorted newest first.
- A GitHub Action runs it every day, and whenever `games.json` changes, and commits any changes. It can also be run by hand from the Actions tab.
