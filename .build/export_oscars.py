import json
import re
import subprocess

from configuration import config
from export_notes import sanitize_filename
import utils


NOTE_TITLE = "Academy Award for Best Picture"
YEAR_PATTERN = re.compile(r"### (\d{4})(\*?)")
FILM_PATTERN = re.compile(r"\* ([*~]*)\[\[(.+?)\]\]([*~]*)")


def parse_note(content):
    decades = []
    current_year = None
    previous_year = 0

    for line in content.splitlines():
        year_match = YEAR_PATTERN.fullmatch(line)
        if year_match:
            year = int(year_match.group(1))
            if year <= previous_year:
                raise ValueError(f"Oscar years are not in ascending order: {line}")
            if current_year is not None and not current_year["films"]:
                raise ValueError(f"No films for {current_year['label']}")
            previous_year = year
            decade = year // 10 * 10
            if not decades or decades[-1]["decade"] != decade:
                decades.append({"decade": decade, "years": []})
            current_year = {"label": year_match.group(1) + year_match.group(2), "films": []}
            decades[-1]["years"].append(current_year)
            continue

        if current_year is None:
            continue
        if not line.strip():
            continue
        film_match = FILM_PATTERN.fullmatch(line)
        if not film_match:
            raise ValueError(f"Unrecognized Oscar note line: {line}")
        left, title, right = film_match.groups()
        if left != right[::-1] or left not in {"", "****", "~", "****~", "~****"}:
            raise ValueError(f"Unrecognized winner formatting: {line}")
        current_year["films"].append(
            {
                "title": title,
                "slug": utils.sanitize(sanitize_filename(title)).lower(),
                "academy_winner": "****" in left,
                "personal_winner": "~" in left,
            }
        )

    if current_year is None or not current_year["films"]:
        raise ValueError("Oscar note has no complete year of films")
    return decades


def main():
    try:
        result = subprocess.run(
            [config.paths.bear_cli, "cat", "--title", NOTE_TITLE, "--format", "json"],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            f"Failed to retrieve {NOTE_TITLE!r} from Bear: "
            f"{error.stdout.strip() or error.stderr.strip()}"
        ) from error
    note = json.loads(result.stdout)
    if not isinstance(note, dict) or not isinstance(note.get("content"), str):
        raise ValueError("Bear did not return the Oscar note content")
    decades = parse_note(note["content"])
    destination = config.paths.data_dir / "oscars.json"
    destination.write_text(
        json.dumps(decades, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    config.logger.info("Exported Oscar nominees to %s", destination)


if __name__ == "__main__":
    main()
