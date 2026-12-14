"""Archive the dictionary with UTF-8 filenames and without Finder metadata."""
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

package = Path(sys.argv[1]).resolve()
assert package.suffix == ".dictionary" and (package / "Contents/Info.plist").is_file()
with ZipFile("ai-dictionary-macos.zip", "w", compression=ZIP_DEFLATED) as archive:
    for item in sorted(package.rglob("*")):
        relative = item.relative_to(package.parent)
        if any(part.startswith(".") for part in relative.parts):
            continue
        if item.is_symlink():
            raise ValueError(f"Unexpected symlink: {relative}")
        if item.is_file():
            archive.write(item, relative.as_posix())
