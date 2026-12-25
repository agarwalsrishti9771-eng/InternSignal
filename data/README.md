# Data

## postings.csv

50 real internship postings found through web searches on 25 December 2026.

- `authorization_text` is a short excerpt, not the full wording. An ellipsis (…) marks words left out. Open `source_url` to read the posting.
- Excerpts came from search result text, and some links go to job boards that copy employer postings. Details may have changed since then.
- "Not shown" means the search result didn't give that detail. Two listings didn't name the employer.
- `expected_signal` is the answer the rules are tested against. It was labelled with AI help before the rules were run, and it follows this project's definitions, where "no sponsorship" alone is Grey.
- `label_by` shows who labelled the row. Change it after you review one.
- `split` is `develop` for postings used to improve the rules and `test` for postings held back.

## sample_postings.csv

48 made-up postings with placeholder employer names, used to build the first version of the rules. Run them with `python src/build.py --input data/sample_postings.csv`.

## Adding more postings

Add rows to `postings.csv`. Leave `is_sample` blank for real postings, and decide `expected_signal` before you run the rules. Collect by hand, keep excerpts short, and check a site's terms before publishing anything from it.
