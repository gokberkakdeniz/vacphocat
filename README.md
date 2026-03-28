# vacphocat (Vacation Photo Categorizer)

A fast, completely offline command-line tool written in Python that automatically sorts and copies your photos into folders based on their GPS coordinates (EXIF data). 

It uses the `reverse_geocoder` library to quickly map latitude and longitude coordinates into human-readable locations—down to the exact country, region, county, and city.

## Requirements

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (An extremely fast Python package and project manager)

## Usage

Simply run the tool using `uv` to let it handle the Python environment and dependencies automatically. No manual `pip install` required!

```bash
uv run main.py <input_folder> -o <output_folder> -f "<format_string>"
```

### Options

- `input`: **(Required)** Path to the folder containing the raw photos you want to sort.
- `-o`, `--output`: **(Required)** Path to the target output folder where the sorted folders and photos will be copied.
- `-f`, `--format`: Format string for creating location names. Default is `{cc} - {admin1} - {admin2} - {name}`.
  - *Tip: You can use `/` to automatically structure your images into nested subfolders! (e.g., `{cc}/{admin1}/{admin2}/{name}`)*
- `--dry-run`: Preview where the photos will be moved, without actually creating folders or copying any files.

### Available Format Variables

- `{name}`: City, town, or village name.
- `{admin1}`: State, province, or major region.
- `{admin2}`: County, subregion, or district.
- `{cc}`: Country code (e.g., IT, TR, CH).

## Examples

### 1. Dry Run (Preview)
If you just want to verify how the folders will be structured before actually copying gigabytes of photos, use the `--dry-run` flag. With the format string using slashes (`/`), nested directories will be dynamically assigned:

```bash
uv run main.py ~/Pictures/Europe_Trip_2025 -f "{cc}/{admin1}/{admin2}/{name}" -o ~/Pictures/Europe_Trip_2025_Sorted --dry-run
```

**Output:**
```text
Scanning photos in: /Users/username/Pictures/Europe_Trip_2025

[DRY-RUN] 20260103_125145.jpg -> CH/Zurich/Bezirk Zuerich/Zuerich (Kreis 1) - Lindenhof
[DRY-RUN] 20251231_122501.jpg -> IT/Lombardy/Citta metropolitana di Milano/Milano
[DRY-RUN] 20251227_123336.jpg -> IT/Trentino-Alto Adige/Bolzano/San Martino
[DRY-RUN] 20260104_134205.jpg -> CH/Saint Gallen/Wahlkreis See-Gaster/Rapperswil
[DRY-RUN] 20251229_161242.jpg -> IT/Trentino-Alto Adige/Provincia di Trento/Trento
[DRY-RUN] 20251229_164448.jpg -> IT/Trentino-Alto Adige/Provincia di Trento/Trento
```

### 2. Execution (Copying)
When you are ready, omit the `--dry-run` flag to execute the categorization.

```bash
uv run main.py ~/Pictures/Europe_Trip_2025 -f "{cc}/{admin1}/{admin2}/{name}" -o ~/Pictures/Europe_Trip_2025_Sorted
```

**Output:**
```text
Scanning photos in: /Users/username/Pictures/Europe_Trip_2025

20260103_125145.jpg -> CH/Zurich/Bezirk Zuerich/Zuerich (Kreis 1) - Lindenhof
20251231_122501.jpg -> IT/Lombardy/Citta metropolitana di Milano/Milano
20251227_123336.jpg -> IT/Trentino-Alto Adige/Bolzano/San Martino
```
