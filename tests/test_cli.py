import importlib.util
from pathlib import Path

import piexif
import pytest
from PIL import Image
from typer.testing import CliRunner


@pytest.fixture
def cli_module(monkeypatch):
    import sys

    spec = importlib.util.spec_from_file_location(
        "photo_sorter_cli", Path(__file__).resolve().parents[1] / "__main__.py"
    )
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("dry_run", [True, False])
@pytest.mark.parametrize("has_exif", [True, False])
def test_sort_preserves_sources(cli_module, tmp_path, monkeypatch, dry_run, has_exif):
    input_dir = tmp_path / "input"
    nested_dir = input_dir / "nested"
    nested_dir.mkdir(parents=True)
    source = nested_dir / "photo.JPG"
    with Image.new("RGB", (8, 8), "red") as image:
        if has_exif:
            image.save(source, exif=piexif.dump({
                "Exif": {piexif.ExifIFD.DateTimeOriginal: b"2024:03:15 12:00:00"}
            }))
        else:
            image.save(source)
    ignored = input_dir / "notes.txt"
    ignored.write_text("Not a photo")
    output_dir = tmp_path / "output"
    original_bytes = source.read_bytes()
    original_stat = source.stat()

    def forbid_save(self):
        pytest.fail("Sorting must not save source EXIF data")

    monkeypatch.setattr(cli_module.photo_exif_metadata.PhotoExifMetadata, "save", forbid_save)
    photo = cli_module.photo_exif_metadata.PhotoExifMetadata(str(source), auto_save=False)
    year, month = photo.get_photo_year_month()
    destination = output_dir / year / month / source.name
    arguments = ["sort", str(input_dir), str(output_dir)]
    if dry_run:
        arguments.append("--dry-run")

        def forbid_copy(*args, **kwargs):
            pytest.fail("Dry run must not copy files")

        monkeypatch.setattr(cli_module.shutil, "copy2", forbid_copy)

    result = CliRunner().invoke(cli_module.cli, arguments)

    assert result.exit_code == 0, (result.output, result.exception)
    assert "1 photo(s)" in result.output
    assert source.read_bytes() == original_bytes
    assert source.stat().st_mtime_ns == original_stat.st_mtime_ns
    if dry_run:
        assert "Would copy" in result.output
        assert not output_dir.exists()
    else:
        assert destination.read_bytes() == original_bytes
        assert not list(output_dir.rglob("notes.txt"))


def test_sort_default_output_and_empty_input(cli_module, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    result = CliRunner().invoke(cli_module.cli, ["sort", str(input_dir), "--dry-run"])
    assert result.exit_code == 0, (result.output, result.exception)
    assert "0 photo(s)" in result.output
    assert not (tmp_path / "output").exists()


def test_sort_copies_to_default_output(cli_module, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    source = input_dir / "photo.jpeg"
    with Image.new("RGB", (8, 8), "red") as image:
        image.save(source, exif=piexif.dump({
            "Exif": {piexif.ExifIFD.DateTimeOriginal: b"2022:07:18 09:30:00"}
        }))

    result = CliRunner().invoke(cli_module.cli, ["sort", str(input_dir)])

    assert result.exit_code == 0, (result.output, result.exception)
    assert "Copied 1 photo(s)." in result.output
    assert (tmp_path / "output" / "2022" / "07" / source.name).read_bytes() == source.read_bytes()


def test_show_meta_data_recurses_and_ignores_other_files(cli_module, tmp_path):
    input_dir = tmp_path / "input"
    nested_dir = input_dir / "nested"
    nested_dir.mkdir(parents=True)
    photo_with_exif = input_dir / "photo.JPEG"
    with Image.new("RGB", (8, 8), "red") as image:
        image.save(photo_with_exif, exif=piexif.dump({
            "0th": {piexif.ImageIFD.ImageDescription: b"Holiday photo"}
        }))
    photo_without_exif = nested_dir / "plain.jpg"
    with Image.new("RGB", (8, 8), "blue") as image:
        image.save(photo_without_exif)
    with Image.new("RGB", (8, 8), "green") as image:
        image.save(input_dir / "ignored.png")
    (input_dir / "notes.txt").write_text("Not a photo")

    result = CliRunner().invoke(cli_module.cli, ["show-meta-data", str(input_dir)])

    assert result.exit_code == 0, (result.output, result.exception)
    assert "For file 'photo.JPEG':" in result.output
    assert "Holiday photo" in result.output
    assert "For file 'plain.jpg':" in result.output
    assert "No EXIF data found in the image." in result.output
    assert "ignored.png" not in result.output
    assert "notes.txt" not in result.output


@pytest.mark.parametrize("command", ["show-meta-data", "sort"])
def test_cli_rejects_missing_input_directory(cli_module, tmp_path, command):
    missing_dir = tmp_path / "missing"

    result = CliRunner().invoke(cli_module.cli, [command, str(missing_dir)])

    assert result.exit_code != 0


def test_cli_help(cli_module):
    runner = CliRunner()
    result = runner.invoke(cli_module.cli, ["--help"])
    assert result.exit_code == 0
    assert "show-meta-data" in result.output
    assert "sort" in result.output
    result = runner.invoke(cli_module.cli, ["sort", "--help"])
    assert result.exit_code == 0
    assert "--dry-run" in result.output