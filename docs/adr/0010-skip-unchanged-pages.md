# 0010. Skip pages that haven't changed, and build with threads

Status: Accepted · 2022-01-04 ([#7](https://github.com/adamghill/coltrane/issues/7), [`500bdd9`](https://github.com/adamghill/coltrane/commit/500bdd9)); [0013](0013-render-every-page.md) proposes replacing it

## Decision
`record` keeps each Markdown file's modified time and MD5 in `output.json`, and only renders the ones that
changed ([#5](https://github.com/adamghill/coltrane/issues/5)). It renders everything if a static file changed or with `--force`. Pages are given to a thread
pool ([#21](https://github.com/adamghill/coltrane/issues/21)), and `--threads` sets its size ([#23](https://github.com/adamghill/coltrane/issues/23)).

## Consequences
- Only the Markdown file is checked. A change to a template, a data file, or a page that is listed by
  another page leaves old HTML in the output.
- A deleted Markdown file leaves its HTML in the output, and can stay in `sitemap.xml`.
- The threads don't help: the loop waits for each page before it starts the next. With 400 pages, 1
  thread took 7.1s and 4 took 7.5s.
