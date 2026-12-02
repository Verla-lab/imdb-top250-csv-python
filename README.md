### TL;DR

- Export movie ranks and titles from a saved IMDb chart snapshot to CSV and JSON.
- Keep the year and rating when supported structured data provides them.
- Preserve the supplied rank rather than sorting movies by rating.
- Run the included synthetic example offline with no third-party packages.

## Build an IMDb watchlist spreadsheet

If you want to compare two watchlist snapshots, start with the ranks and movie titles shown on the [IMDb Top 250 chart](https://www.imdb.com/chart/top/). This example reads one authorized saved HTML file and extracts movies from an embedded JSON-LD ItemList matching the fixture contract. It makes no network requests. The current live HTML structure has not been verified against the parser.

## Run the example

```sh
python3 extract.py fixture.html sample-output
python3 -m unittest -v
```

The report contains rank, title, year, rating, and title URL. Missing optional values remain blank in CSV and null in JSON. A file without matching movie records exits with an error before writing output.

## When a page requires verification

Stop if IMDb shows a CAPTCHA or rejects access. Use an authorized snapshot instead. For CAPTCHA QA on a site you own or administer, CapSolver is a separate option to evaluate; this project does not use it to access IMDb.

## FAQ

### Q: Is this a live crawler?

No. The program only parses a local HTML file.

### Q: Are the example films real?

No. The sample films and ratings are synthetic.

### Q: Does rating determine rank in this script?

No. Rank comes from the position in the supplied list.

### Q: Does it download posters or reviews?

No. It exports only the listed chart fields.

### Q: Why might an IMDb snapshot fail?

The parser requires an embedded movie ItemList in the supported format. Other layouts or access pages are not treated as empty charts.
