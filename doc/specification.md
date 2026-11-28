# py-photo-sorter — Consolidated Specifications

## 1. Purpose and Scope

`py-photo-sorter` is a Python command-line application for inspecting, editing, and organizing JPEG photographs. It reads photo metadata, determines when each photo was taken, and organizes files into a chronological year/month directory structure.

This document defines the project's ten main functional specifications, ten technical specifications, and one project organization specification.

---

## 2. Functional Specifications

### F01 — Photo Discovery

The application shall recursively scan a user-provided input directory and identify all JPEG images. Files with the `.jpg` and `.jpeg` extensions shall be supported, regardless of whether the extensions use uppercase or lowercase characters.

### F02 — Metadata Inspection

The application shall allow users to display the readable EXIF metadata associated with each discovered photo. The output shall identify the photo and present useful metadata values clearly. If a photo contains no EXIF metadata, the application shall explicitly report this condition.

### F03 — Metadata Reading and Editing

The application shall allow users to read and modify the main descriptive metadata of a photo. Supported information shall include the title, author or artist, copyright notice, original capture date, keywords, subject, and comments.

### F04 — Windows Metadata Compatibility

The application shall support the Windows XP metadata fields commonly displayed in Windows Explorer file properties. It shall be able to read and modify `XPAuthor`, `XPTitle`, `XPKeywords`, `XPSubject`, and `XPComment` while preserving compatibility with Windows.

### F05 — Photo Date Determination

The application shall determine a photo's classification date by first reading the EXIF `DateTimeOriginal` field. If this field is unavailable or cannot be used, the application shall fall back to the file's last modification date.

### F06 — Chronological Photo Organization

The application shall organize photos by year and month. For every processed photo, it shall calculate a destination directory using the structure `OUTPUT_DIR/YYYY/MM/` and create the required directories when they do not already exist.

### F07 — Output Directory Selection

The user shall be able to provide the destination directory used for photo organization. If no destination is specified, the application shall use `./output` as the default output directory.

### F08 — Operation Traceability

For each processed photo, the application shall display the source path and the calculated destination path. This information shall allow the user to understand and verify the operation performed or planned by the tool.

### F09 — Metadata Persistence

The application shall support both automatic and explicit persistence of EXIF changes. Automatic saving shall be enabled by default. Users or internal callers shall also be able to disable automatic saving and explicitly call a save operation when the changes are ready to be written to the JPEG file.

### F10 — Command-Line Interface

The application's main features shall be available through a clear command-line interface. The CLI shall provide, at minimum, one command for displaying photo metadata and one command for organizing photos from an input directory into an output directory.

---

## 3. Technical Specifications

### T01 — Python Runtime

The application shall be developed for Python 3.12 or a later compatible version. The supported Python version shall be declared in the project's package configuration.

### T02 — Command-Line Framework

The command-line interface shall be implemented with the Click library. Each major user operation shall be exposed as a dedicated command with validated arguments and understandable help text.

### T03 — Image and EXIF Libraries

JPEG image handling and EXIF metadata processing shall primarily rely on Pillow and piexif. The implementation shall isolate metadata operations behind a dedicated Python API rather than spreading direct library calls throughout the CLI code.

### T04 — Supported Media Formats

The current implementation scope shall be limited to JPEG images with `.jpg` or `.jpeg` extensions. PNG, HEIC, RAW images, and video files are outside the current project scope and shall not be treated as supported formats.

### T05 — Metadata Encoding

ASCII EXIF values shall be decoded correctly for display and use. Windows XP metadata values shall be encoded as null-terminated UTF-16 little-endian data and decoded using the corresponding format to remain compatible with piexif and Windows Explorer.

### T06 — Date Format

EXIF date and time values handled by the application shall use the standard EXIF representation `YYYY:MM:DD HH:MM:SS`. Conversion functions shall preserve this format when reading or writing `DateTimeOriginal`.

### T07 — Error Handling

Missing EXIF blocks, unreadable metadata, invalid file paths, and file access failures shall not cause uncontrolled application termination. Recoverable problems shall be handled gracefully and recorded with enough context to identify the affected file and operation.

### T08 — Logging

The application shall use Loguru for logging. Metadata operations and relevant function entry and exit information shall be traceable at the `DEBUG` level, while errors and unexpected exceptions shall be logged at an appropriate severity level.

### T09 — Testing and Code Quality

The main behavior shall be covered by pytest tests. Tests shall include metadata reading and writing, explicit and automatic saving, Windows XP field encoding, fallback date selection, and year/month calculation. The project shall support tox, pytest-cov, mypy, and isort for environment testing, coverage, static type checking, and import formatting.

### T10 — Dependency Management and Packaging

The project shall use Poetry and `pyproject.toml` for packaging, dependency management, and supported Python version declaration. Runtime dependencies shall include at least Click, Pillow, piexif, and Loguru. Development tools shall be separated from runtime dependencies where appropriate.

---

## 4. Project Organization Specification

### O01 — Maintainable Project Structure

The project shall separate the command-line interface, EXIF metadata management, utility functions, and automated tests into clearly identified modules or directories.

The `photo_sorter` directory shall be a valid Python package. Dependencies and development tools shall be explicitly declared, tests shall import code through the package namespace, and all documentation and package metadata shall consistently use the project name `py-photo-sorter`.

A recommended structure is:

```text
py-photo-sorter/
├── photo_sorter/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── photo_exif_metadata.py
│   └── utils.py
├── tests/
│   ├── test_photo_exif_metadata.py
│   ├── test_sorting.py
│   └── resources/
├── README.md
├── pyproject.toml
├── pytest.ini
└── tox.ini
```

---
