# py-photo-sorter

`py-photo-sorter` is a command-line utility for inspecting the EXIF metadata of
JPEG photos and organizing them chronologically. It scans directories
recursively and supports `.jpg` and `.jpeg` extensions, regardless of case.

When sorting, each photo is copied into a `year/month` directory. The tool uses
the EXIF capture date when available; otherwise, it falls back to the file's
last modification date. Source files are not modified.

## Requirements

- Python 3.12 or later
- [Poetry](https://python-poetry.org/) to install the project and its dependencies

## Installation

From the repository root, install the dependencies:

```bash
poetry install
```

View the general help or the help for a specific command:

```bash
poetry run python __main__.py --help
poetry run python __main__.py sort --help
```

## Usage

### Display metadata

The `show-meta-data` command displays readable EXIF information for each JPEG
found in the specified directory and its subdirectories:

```bash
poetry run python __main__.py show-meta-data ./photos
```

If a photo has no EXIF block, the tool reports that no EXIF metadata was found.

### Preview sorting

Use `--dry-run` to preview destination paths without creating directories or
modifying files:

```bash
poetry run python __main__.py sort ./photos ./photos-classees --dry-run
```

### Copy and sort photos

Run the command without `--dry-run` to copy the photos. The directory structure
is `OUTPUT_DIR/YYYY/MM/`:

```bash
poetry run python __main__.py sort ./photos ./photos-classees
```

The output directory is optional. If omitted, copies are placed in `./output`:

```bash
poetry run python __main__.py sort ./photos
```

The command reports each copied photo and the total number processed. Files
with the same name and sorting date may resolve to the same destination path;
use `--dry-run` to check the results before copying if your source directories
may contain duplicates.

## Current limitations

- Only JPEG files (`.jpg` and `.jpeg`) are supported.
- Sorting copies files; it does not move them.
- PNG, HEIC, RAW, and video files are not supported.
