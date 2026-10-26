# AGENTS.md

## Scope

`img2epub.py` is the only application file: a small CLI that turns image folders plus a per-folder `.i2e` config into an EPUB. EbookLib 0.20.0 is an external dependency declared in `requirements.txt`, not vendored. There is no packaging manifest, test suite, linter, or CI.

## Setup and commands

- Install runtime deps with `python3 -m pip install -r requirements.txt` (`EbookLib==0.20.0` plus `lxml`/`six`). Use `python3` here; `python` is not installed.
- `python3 img2epub.py` or `... h` - help.
- `python3 img2epub.py t <path> [<path> ...]` - create a template in a directory as `.i2e`, or use a file path as the template filename. Existing targets and missing parent directories are skipped with a warning; repeated targets are processed once.
- `python3 img2epub.py g <path> [<path> ...]` - build from a directory's `.i2e` or from a specified config file. Missing/invalid configs are skipped with a warning. No path means `./`; multiple paths are handled independently.
- Nuitka reference build: `python3 -m nuitka --standalone --follow-imports --include-package=ebooklib --output-filename=img2epub img2epub.py` (also stored in `nuitka_command.txt`). `img2epub.build/` and `img2epub.dist/` are gitignored; test with the script, not the prebuilt Windows `.exe`.

## `.i2e` config semantics

- `>key value` metadata: `identifier`, `title`, `language`, `author` (repeatable), `filename`, `cover`.
- `|chapter title` starts a chapter. Following non-marker lines are image paths; absolute paths are used as-is, and relative paths are resolved from the `.i2e` file's directory, not the CWD.
- Images before the first `|` form an untitled chapter. Default output is `result.epub`; an omitted cover uses the first image. The cover path follows the same absolute/relative rules. The output `filename` path also supports absolute paths; relative output paths are resolved from the `.i2e` file's directory.
- A freshly generated template contains `>cover will use first image if cover not specified`; that sentence is parsed as a literal filename, so remove or blank the line before `g` or generation fails.

## Gotchas

- Image entries are flattened to their basename; duplicate filenames from different folders collide. XHTML references also use only the basename.
- `write_epub` swallows `OSError` unless `raise_exceptions` is set, and `img2epub.py:169` ignores its return value. "epub generated" is not proof of success; verify the output file exists.
- Chapter filenames and TOC hrefs are generated separately (`img2epub.py:129` and `img2epub.py:141`); keep both on `.xhtml`.
- Image MIME type is `image/<raw extension>`, so `.jpg` becomes `image/jpg` instead of `image/jpeg`.

## Verification

No tests. Run `t` then `g` in a temp directory with real images, then inspect the archive (for example `unzip -l result.epub`) and check chapter, TOC, and image paths.
