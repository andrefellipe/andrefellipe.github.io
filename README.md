My personal website made with Pelican (https://blog.getpelican.com/), a static site generator powered by Python.

You can see it at https://andrefellipe.com/.

## Usage

- `andre reload` previews the site at http://localhost:8000, rebuilding on every change.
- `andre deploy "message"` builds the site, commits and pushes the source, then publishes to the `master` branch, which GitHub Pages serves. Without a message it asks for one.

On a new machine, install [uv](https://docs.astral.sh/uv/), clone the `dip` repository next to this one (some posts include code from it), and put the command on your PATH: `ln -s "$PWD/andre" ~/.local/bin/andre`.
