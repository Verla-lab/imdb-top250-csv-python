import argparse
import csv
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

FIELDS = ("rank", "title", "year", "rating", "url")


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = None
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type") == "application/ld+json":
            self.parts = []

    def handle_data(self, data):
        if self.parts is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.parts is not None:
            self.blocks.append("".join(self.parts))
            self.parts = None


def nodes(value):
    if isinstance(value, list):
        for item in value:
            yield from nodes(item)
    elif isinstance(value, dict):
        yield value
        yield from nodes(value.get("@graph"))


def extract(html):
    parser = Scripts()
    parser.feed(html)
    rows = {}
    for block in parser.blocks:
        try:
            data = json.loads(block)
        except ValueError:
            continue
        for chart in nodes(data):
            entries = chart.get("itemListElement")
            if chart.get("@type") != "ItemList" or not isinstance(entries, list):
                continue
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                movie, rank = entry.get("item"), entry.get("position")
                if type(rank) is not int or rank < 1 or not isinstance(movie, dict) or movie.get("@type") != "Movie":
                    continue
                title, link = movie.get("name"), movie.get("url")
                if not isinstance(title, str) or not title.strip() or not isinstance(link, str):
                    continue
                try:
                    url = urlsplit(urljoin("https://www.imdb.com", link))
                except ValueError:
                    continue
                if (url.scheme != "https" or url.netloc.lower() not in {"imdb.com", "www.imdb.com"}
                        or not re.fullmatch(r"/title/tt[0-9]+/?", url.path)):
                    continue
                date = movie.get("datePublished")
                year = re.match(r"^([0-9]{4})(?:-|$)", date) if isinstance(date, str) else None
                aggregate = movie.get("aggregateRating")
                rating = aggregate.get("ratingValue") if isinstance(aggregate, dict) else None
                if type(rating) not in (int, float) or not 0 <= rating <= 10:
                    rating = None
                canonical = "https://www.imdb.com" + url.path.rstrip("/") + "/"
                rows.setdefault(canonical, dict(zip(FIELDS, (
                    rank, title.strip(), int(year[1]) if year else None, rating, canonical,
                ))))
    return sorted(rows.values(), key=lambda row: row["rank"])


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    rows = extract(args.source.read_text(encoding="utf-8"))
    if not rows:
        cli.exit(1, "No supported IMDb chart records found.\n")
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "movies.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    with (args.output / "movies.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, FIELDS)
        writer.writeheader()
        for row in rows:
            title = row["title"]
            writer.writerow(dict(row, title="'" + title) if title.startswith(("=", "+", "-", "@")) else row)


if __name__ == "__main__":
    main()
