# 0023. RSS without Atom or the full content

Status: Rejected · 2024 ([#62](https://github.com/adamghill/coltrane/issues/62))

## Context
A user added each page's HTML to an Atom feed, so that dev.to could copy the articles.

## Decision
Not added. There was no strong reason to support Atom, and `content` isn't part of the RSS 2.0
specification.

## Consequences
- A site can still replace the feed with its own.
- The full content can be added to RSS with a namespace. Look again if more people ask.
