from dataclasses import dataclass
from pathlib import Path
from typing import Annotated

import os
import shutil
import typer
from loguru import logger
from rich.console import Console
import photo_sorter.photo_exif_metadata as photo_exif_metadata

cli = typer.Typer(help="A command line interface for photo_sorter tool.")
console = Console()


@dataclass(frozen=True)
class CopyOperation:
    source: Path
    destination: Path

# ----------------------------------------------------------------------------#
@cli.command()
def show_meta_data(
    input_dir: Annotated[Path, typer.Argument(exists=True, file_okay=False)],
):
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg')):
                photo = photo_exif_metadata.PhotoExifMetadata(os.path.join(root, file), auto_save=False)
                console.print(f"For file '{file}':", markup=False)
                for line in str(photo).split(' | '):
                    if line:
                        console.print(f" * {line}", markup=False)

# ----------------------------------------------------------------------------#
@cli.command()
def sort(
    input_dir: Annotated[Path, typer.Argument(exists=True, file_okay=False)],
    output_dir: Annotated[Path, typer.Argument(file_okay=False)] = Path("./output"),
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Preview copies without modifying files or creating directories.")
    ] = False,
):
    count = 0
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg')):
                input_file = os.path.join(root, file)
                photo = photo_exif_metadata.PhotoExifMetadata(input_file, auto_save=False)
                year, month = photo.get_photo_year_month()

                operation = CopyOperation(Path(input_file), output_dir / year / month / file)
                if dry_run:
                    console.print(
                        f"Would copy {operation.source} to {operation.destination}",
                        style="yellow", markup=False,
                    )
                else:
                    operation.destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(operation.source, operation.destination)
                    console.print(
                        f"Copied {operation.source} to {operation.destination}",
                        style="green", markup=False,
                    )
                count += 1
    logger.info("Sort completed: dry_run={}, photos={}", dry_run, count)
    console.print(
        f"{'Dry run: would copy' if dry_run else 'Copied'} {count} photo(s).",
        style="yellow" if dry_run else "green",
    )

# ----------------------------------------------------------------------------#
@cli.command()
def test():
    photo = photo_exif_metadata.PhotoExifMetadata("./input_clean/clean_1.jpg")
    photo.set_artist("John Doe")

    photo = photo_exif_metadata.PhotoExifMetadata("./input_clean/clean_3.jpg", auto_save=False)
    photo.set_artist("John Doe")



# ----------------------------------------------------------------------------#
if __name__=='__main__':
    cli()
