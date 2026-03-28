import argparse
import string
import shutil
from pathlib import Path
from PIL import Image, ExifTags
import reverse_geocoder as rg


def to_degrees(value):
    d, m, s = float(value[0]), float(value[1]), float(value[2])
    return d + (m / 60.0) + (s / 3600.0)


def get_gps_coordinates(image_path: Path):
    try:
        with Image.open(image_path) as img:
            exif = img.getexif()
            if not exif:
                return None

            gps_ifd = exif.get_ifd(ExifTags.IFD.GPSInfo)
            if not gps_ifd:
                return None

            gps_info = {ExifTags.GPSTAGS.get(k, k): v for k, v in gps_ifd.items()}

            if "GPSLatitude" not in gps_info or "GPSLongitude" not in gps_info:
                return None

            lat = to_degrees(gps_info["GPSLatitude"])
            if gps_info.get("GPSLatitudeRef", "N") == "S":
                lat = -lat

            lon = to_degrees(gps_info["GPSLongitude"])
            if gps_info.get("GPSLongitudeRef", "E") == "W":
                lon = -lon

            return lat, lon
    except Exception:
        pass

    return None


def get_destination(gps, location_format: str) -> str:
    if not gps:
        return "Other - No GPS"

    try:
        results = rg.search((gps[0], gps[1]), mode=1, verbose=False)
    except Exception:
        return "Other - Error"

    if not results:
        return "Other - No Location"

    location = results[0]
    safe_location = {
        k: str(v).replace("/", "-").replace("\\", "-") for k, v in location.items()
    }
    try:
        return location_format.format(**safe_location)
    except KeyError as e:
        raise ValueError(f"Invalid format key used: {e}")


def validate_format_string(format_str: str):
    allowed_keys = {"lat", "lon", "name", "admin1", "admin2", "cc"}
    keys = set(
        fname for _, fname, _, _ in string.Formatter().parse(format_str) if fname
    )
    invalid_keys = keys - allowed_keys
    if invalid_keys:
        raise ValueError(
            f"Invalid format keys: {', '.join(invalid_keys)}. Allowed keys are: {', '.join(allowed_keys)}"
        )


def process_photos(
    input_folder: Path, output_folder: Path, location_format: str, dry_run: bool = False
):
    validate_format_string(location_format)

    if not input_folder.exists() or not input_folder.is_dir():
        raise NotADirectoryError(
            f"The directory '{input_folder}' does not exist or is not a directory."
        )

    print(f"Scanning photos in: {input_folder.absolute()}\n")

    valid_extensions = {".jpg", ".jpeg", ".png", ".heic"}

    for file_path in input_folder.iterdir():
        if not file_path.is_file() or file_path.suffix.lower() not in valid_extensions:
            continue

        gps = get_gps_coordinates(file_path)
        destination = get_destination(gps, location_format)
        dest_dir = (output_folder / destination).resolve()
        dest_file = (dest_dir / file_path.name).resolve()

        if dry_run:
            print(f"[DRY-RUN] {file_path.name} -> {destination}")
        else:
            print(f"{file_path.name} -> {destination}")
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, dest_file)


def main():
    parser = argparse.ArgumentParser(
        description="Sort vacation photos into folders based on their GPS coordinates."
    )

    parser.add_argument(
        "input",
        type=Path,
        help="Path to the folder containing the photos to be sorted.",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        required=True,
        help="Output folder where photos will be sorted.",
    )

    parser.add_argument(
        "-f",
        "--format",
        type=str,
        default="{cc} - {admin1} - {admin2} - {name}",
        help='Location format string. Ex: "{name}-{cc}". Keys: name, admin1, admin2, cc, lat, lon',
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be copied without actually copying files.",
    )

    args = parser.parse_args()

    process_photos(args.input, args.output, args.format, args.dry_run)


if __name__ == "__main__":
    main()
