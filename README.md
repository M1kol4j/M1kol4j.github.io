# M1kol4j.github.io

Password-protected results pages, served from GitHub Pages at <https://m1kol4j.github.io/>.

This branch holds the generator only. The plaintext (markdown, images, movies,
passwords and keys) lives in `content/`, which git ignores. `make publish`
encrypts everything and force-pushes the result as a single commit to the
`gh-pages` branch, which Pages serves. Old movie versions therefore never pile
up in the history.

## A site of your own

Anyone can make a site like this one for their own results and plans, on their own
GitHub account. It takes about ten minutes.

**What you need.** A GitHub account with an SSH key (`ssh -T git@github.com` greets
you by name), and:

```sh
python3 -m pip install --user pyyaml markdown-it-py pillow cryptography   # Python 3.9 or newer
brew install ffmpeg          # for movies only; or: apt / dnf install ffmpeg, module load ffmpeg
```

Chrome or Chromium is needed only by `entry_pdf.py`, which prints a page section to PDF.

**1. A repository for the site.** On GitHub, make a new, empty, public repository
(no README). Name it `<user>.github.io` for a site at `https://<user>.github.io`,
or anything else, `results` say, for `https://<user>.github.io/results`. Public is
what GitHub Pages needs on a free account, and it is safe here: the repository holds
only this generator and ciphertext.

**2. The generator.** Copy it into your repository:

```sh
git clone --single-branch https://github.com/M1kol4j/M1kol4j.github.io.git results
cd results
git remote set-url origin git@github.com:<user>/<repository>.git
git remote set-branches origin '*'        # follow gh-pages too, once make publish makes it
git push -u origin master
```

Later, `git pull https://github.com/M1kol4j/M1kol4j.github.io.git master` brings in
what changed here.

**3. Content.** `make init` starts `content/` from `example/`: an example report with
every kind of element (figures, a movie, comparisons, a run card, a run log) and an
example plan. Set `title`, `tagline` and `url` in `content/site.yml`.

**4. Preview.** `make serve`, then open <http://localhost:8000>. The first build makes
a random password for every project and a master password for all of them; it prints
them and keeps them in `content/.secrets.yml`. On a remote machine, forward the port
first: `ssh -L 8000:localhost:8000 <host>`.

**5. Publish.** `make publish` encrypts the site and pushes it to the `gh-pages` branch.
Once, on GitHub, open the repository's Settings → Pages, choose *Deploy from a branch*,
branch `gh-pages`, folder `/ (root)`, and save. The site is up a minute later.

**6. Your own pages.** One folder in `content/` per project, with an `index.md` and its
media, listed in `content/site.yml`; delete the examples. Send readers the password
(`make passwd P=<project>` sets it) or a link that needs none (`make link P=<project>`).

**Keep `content/` safe.** It is the only copy of the pages, the passwords and the keys,
and git ignores it. Back it up. It can be a private repository of its own: its
`.gitignore` keeps the passwords and keys out, so keep `.secrets.yml` and `.keys.yml`
somewhere safe as well.

**Run cards from DISPATCH runs.** With a checkout of Dispatch-Bifrost, its photo_tr
tools write the run cards and run logs from the runs' namelists and snapshots. Name the
checkout in `local.mk` (git-ignored), and the data directory if the runs are elsewhere:

```make
DISPATCH = /path/to/dispatch-bifrost
DATA = /path/to/runs          # default: $(DISPATCH)/experiments/photo_tr/data
```

Without it, type the run blocks and logs by hand, as in the example.

**Credit.** Pages made from this generator carry a small line under the footer, *Theme
and idea: M1kol4j*, which links here. Please keep it.

## Use

```sh
make init                     # start content/ from example/ (a new site only)
make publish                  # build, encrypt, push to gh-pages
make serve                    # preview on http://localhost:8000
make link P=dynamo            # share link that opens a project without its password
make passwd P=dynamo          # new random password (PW='...' to choose one; P=master for all)
make rekey P=dynamo           # new content key: revokes remembered keys and old share links
```

Needs Python 3 with `pyyaml`, `markdown-it-py`, `pillow` and `cryptography`, and
`ffmpeg` / `ffprobe` for movies.

## Content

```
content/
  site.yml                    public: site title, tagline, list of projects (in order)
  .secrets.yml .keys.yml      passwords and content keys (mode 600, created on first build)
  <project>/index.md          front matter + markdown
  <project>/media/...         images and movies
```

Front matter: `title` and `summary` are public (index card and lock screen);
`subtitle`, `tags` and `authors` are encrypted with the page; `draft: true`
lists the project as "in preparation"; `updated` overrides the date, which is
otherwise the newest file of the project; `commits` (a URL ending in `/commit/`)
turns every inline code span that is a commit hash, `` `942fbe5700` ``, into a link
to that commit, in the text, the headings and the captions.

A paragraph holding only an image becomes a numbered figure, its alt text the
caption. Movies (`.mp4 .mov .webm .mkv .avi`) use the same syntax and are
converted to H.264 when needed; they play muted in a loop while on screen
(title `"still"` turns that off). Title `"wide"` widens a figure.

```markdown
![Caption with *markdown*, B<sub>z</sub> and τ = 1.](media/plot.png "wide")
![A movie.](media/i1xy.mp4)
```

A comparison of two images or two movies of the same size:

    ```compare
    a: media/stagger.mp4 | stagger
    b: media/hllx.mp4    | hllx
    mode: slider          # slider | blink | side | diff
    caption: Temperature at z = 2 Mm.
    ```

Several comparisons side by side, in one wide row (one column on a narrow screen),
are compare blocks separated by lines of `---`:

    ```compare-row
    a: media/bz.48km.png | 48 km
    b: media/bz.24km.png | 24 km
    caption: The first pair.
    ---
    a: media/bz.12km.png | 12 km
    b: media/bz.6km.png  | 6 km
    caption: The second pair.
    ```

Movie pairs are stacked into one file, so both halves stay on the same frame.
Keys in the widget: space play/pause, ←/→ one frame, 1-4 modes, b switch (blink),
+/- zoom, 0 reset; drag pans when zoomed, ctrl + wheel or pinch zooms.

## Run specs

A ```` ```run ```` block becomes a card with the run's box, grid, refinement,
numerics (Boris cap, B0 split, extra diffusion), radiation (RT rays and bins,
genrad terms read from its radtab, incrad), heating limits, physics, boundaries,
output, data (where the snapshots are, how many, MHD, the aux each one holds,
sizes) and initial condition (model, seed field, corona).

The blocks come from the Dispatch-Bifrost tool `experiments/photo_tr/utils/runspec.py`
(`RUNSPEC` in the Makefile, found from `DISPATCH` in `local.mk`), which reads the run's `params.nml`, its input
`<run>.nml` for what the code does not dump, and its snapshot directories:

    make spec RUN=stellar.12k     # the block for a page (a run extended from another
                                  # is followed by the source run, folded)
    make spec                     # the blank template
    runspec.py stellar.12k        # the same summary on screen; --format mkdocs for the docs

Empty values and hints after ` # ` are not shown, `[Section]` starts a box,
any key can be added, and `collapsed: yes` (under `name:`) folds the card.
`make refresh`, which `make publish` runs first, rewrites the lines that change
while a run goes on (status, switched on, the Data box) in every run block of
`content/*/index.md` and adds the folded source run of an extension; everything
typed by hand stays.

## Run logs

A ```` ```runlog ```` block shows a run's change log as a card:

    ```runlog
    name: stellar.6k          # content/runlogs/stellar.6k.md
    collapsed: yes            # optional: folded
    ```

The log is a markdown list in `content/runlogs/<run>.md`, one entry per line
starting with `**t = <time>**`. `make runlog` (and `make refresh` / `make publish`)
adds the new events of every run named in a block, found by the Dispatch-Bifrost
tool `experiments/photo_tr/utils/runlog.py` (`RUNLOG` in the Makefile) in the
`params.nml` each snapshot keeps: every restart with its binary hash and the
namelist values that changed (refinement on, finest level, cadence, MPI layout,
modules on or off), and the birth of a refinement band. New entries go in by
time; nothing already in the file is changed, so entries can be reworded,
deleted or added by hand (a changed input table under the same file name, the
reason for a restart). The closing comment lists the events written once, so a
deleted entry does not come back.

    make runlog                   # every log named on a page
    make runlog RUN=spicules      # that run only

## How the protection works

Each project has a random 256-bit content key. Every file of the project is
encrypted with it (AES-256-GCM), and the key itself is stored twice in
`<project>/lock.json`, wrapped under PBKDF2-SHA256 (600 000 rounds) of the
project password and of the master password. The browser derives the key from
the password and decrypts in place; nothing is sent to a server. Anyone can
download the ciphertext, so use passphrases (the default random ones are four
words).
