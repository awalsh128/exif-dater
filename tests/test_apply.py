import hashlib
import json
import shutil
import subprocess

import pytest
from conftest import TODAY

from exif_dater.apply import apply
from exif_dater.library import Group

ZONE = "-08:00"

needs_exiftool = pytest.mark.skipif(not shutil.which("exiftool"), reason="exiftool is not installed")


def read_tags(path, *tags):
    command = ["exiftool", "-s3", *(f"-{tag}" for tag in tags), str(path)]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.splitlines()


def read_link(path):
    """Return every field of the copy's "derived from" reference."""
    command = ["exiftool", "-j", "-struct", "-XMP-xmpMM:DerivedFrom", str(path)]
    output = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    return json.loads(output)[0].get("DerivedFrom")


def link_to(file, original):
    return {"FilePath": file, "InstanceID": f"sha256:{hashlib.sha256(original).hexdigest()}"}


@pytest.fixture
def approved_library(make_library):
    def make(taken, *files):
        library = make_library(*files)
        library.add_groups(list(files), [Group(list(files))])
        library.review(1, taken, "At the lake", True, TODAY)
        return library

    return make


@needs_exiftool
def test_apply_approved_group_writes_dated_copies(approved_library, write_photo):
    # A leading dash and brackets check that names aren't read as options or patterns.
    files = ["-a [1].jpg", "sub/b.jpg"]
    library = approved_library("1987-06", *files)
    original = write_photo(files[0])
    write_photo(files[1])

    written, errors = apply(library, ZONE, TODAY)

    assert (written, errors, library.groups[0].written) == (2, [], True)
    tags = read_tags(
        library.root / "dated/sub/b.jpg",
        "EXIF:DateTimeOriginal",
        "EXIF:OffsetTimeOriginal",
        "XMP-dc:Subject",
        "XMP-dc:Description",
    )
    assert tags == ["1987:06:01 12:00:01", ZONE, "date-estimated", "At the lake"]
    assert (library.root / files[0]).read_bytes() == original


@needs_exiftool
def test_apply_corrected_full_date_replaces_copy_without_estimate_keyword(approved_library, write_photo):
    library = approved_library("1987", "a.jpg")
    write_photo("a.jpg")
    apply(library, ZONE, TODAY)
    library.review(1, "1988-07-04", "", True, TODAY)

    written, errors = apply(library, ZONE, TODAY)

    assert (written, errors) == (1, [])
    tags = read_tags(library.root / "dated/a.jpg", "EXIF:DateTimeOriginal", "XMP-dc:Subject")
    assert tags == ["1988:07:04 12:00:00"]


@needs_exiftool
def test_apply_approved_photo_links_copy_to_original(approved_library, write_photo):
    file = "sub/-a, {b} é [1].jpg"
    library = approved_library("1987", file)
    original = write_photo(file)

    apply(library, ZONE, TODAY)

    assert read_link(library.root / "dated" / file) == link_to(file, original)


@needs_exiftool
def test_apply_rewritten_copy_keeps_same_link(approved_library, write_photo):
    library = approved_library("1987", "a.jpg")
    original = write_photo("a.jpg")
    apply(library, ZONE, TODAY)
    library.review(1, "1988-07-04", "", True, TODAY)

    apply(library, ZONE, TODAY)

    assert read_link(library.root / "dated/a.jpg") == link_to("a.jpg", original)


@needs_exiftool
def test_apply_original_with_own_source_link_is_replaced_in_copy(approved_library, write_photo):
    library = approved_library("1987", "a.jpg")
    write_photo("a.jpg")
    path = library.root / "a.jpg"
    earlier_link = ["-XMP-xmpMM:DerivedFromDocumentID=earlier", "-XMP-xmpMM:DerivedFromFilePath=earlier.tif"]
    subprocess.run(["exiftool", "-q", "-overwrite_original", *earlier_link, str(path)], check=True)
    original = path.read_bytes()

    apply(library, ZONE, TODAY)

    assert read_link(library.root / "dated/a.jpg") == link_to("a.jpg", original)
    assert path.read_bytes() == original


def test_apply_foreign_file_in_output_is_kept(approved_library, write_photo):
    library = approved_library("1987", "a.jpg")
    write_photo("a.jpg")
    foreign = write_photo("dated/a.jpg")

    written, errors = apply(library, ZONE, TODAY)

    assert (written, len(errors), library.groups[0].written) == (0, 1, False)
    assert (library.root / "dated/a.jpg").read_bytes() == foreign


def test_apply_unapproved_group_writes_nothing(make_library):
    library = make_library("a.jpg")
    library.add_groups(["a.jpg"], [])

    assert apply(library, ZONE, TODAY) == (0, [])
