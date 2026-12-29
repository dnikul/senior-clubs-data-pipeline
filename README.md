# Senior Bot · Directory reconciliation

**Python 3.12 · Standard library · Offline demo**

Two clubs can share a name, and two profile URLs can differ by one digit. A wrong join silently puts the wrong information into a directory. This pipeline keeps uncertain records separate for review.

The [original project](https://github.com/dnikul/applied-portfolio/blob/main/cases/directory.md) collected 1,144 listings in Poland. This public edition rebuilds the matching stage with fictional CSV exports. It excludes the live scraper, contact lists and private spreadsheets.

## Run locally

Download **Code → Download ZIP**, extract the archive and open a terminal in the folder containing [pipeline.py](pipeline.py).

```sh
python search_merge.py
python pipeline.py
python -m unittest -v
```

On Windows you can use `py -3.12` in place of `python`. Each run replaces two files under `output/`. Open them in a spreadsheet or text editor.

## From search results to a profile

[search_merge.py](search_merge.py) demonstrates the original export layout using fictional search terms, result URLs and page IDs. Run it to see four decisions. Oak resolves to P1. Elm has two candidate pages and needs review. Lake has one candidate but no corresponding profile. Hill has no candidate. The script prints the results and checks all four outcomes without contacting any service.

## Read the results

[Clubs](sample/clubs.csv) and [profiles](sample/profiles.csv) are joined by normalized URL. The results file preserves every input club. The review file contains only unresolved rows.

| Club | Status | Decision |
|---|---|---|
| C1 | matched | Repeated copies of P1 count once |
| C2 | unmatched | A similar path is insufficient |
| C3 | conflict | Two different profile IDs claim one URL |
| C4 | invalid_url | No usable page URL |
| C5, C6 | shared_url | Two clubs share a page |
| C7 | matched | Query parameters distinguish P7 from P8 |

**Try a change.** In a local copy of the profiles CSV, remove the P3 line and run the pipeline again. C3 now matches P2. Restore the sample before running the [regression tests](test_pipeline.py).

## Engineering trade-offs

The original merge used substring comparisons. This version indexes profile IDs by URL and counts repeated club keys before making a decision. Expected runtime is linear in the combined row count for bounded URL lengths.

For these exports HTTP and HTTPS, fragments and trailing slashes are treated as equivalent. Path case, explicit ports and query strings are preserved. Tracking parameters may therefore leave genuine pairs unmatched. A shared URL also requires review even when the underlying clubs are related.

The seven test rows illustrate edge cases. They cannot establish accuracy on the original directory.
