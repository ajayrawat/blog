# Theoretical Physics Notes

A GitHub Pages blog built with Jekyll, laid out like MathPages: one main index
of notes grouped by subject, and plain long-form articles with MathJax.

## Add a post

Create a Markdown file in `_posts/` named `YYYY-MM-DD-title.md`.

```yaml
---
title: "Post title"
topic: relativity        # an id from _data/topics.yml (defaults to notebook)
summary: "A short summary, shown on the index and under the title."
---

Post content
```

The layout defaults to `post`, so you don't need to set it. On the index,
notes appear under their subject in the order they were written. Each article
links to the previous and next notes in the same subject.

## Subjects

Subjects, their order and their descriptions live in `_data/topics.yml`.
A subject with no posts is hidden.

## Math

Inline equations use `$...$`; display equations use `$$ ... $$` on their own
lines. Numbered equations use `\begin{equation} ... \end{equation}` (or
`align`); refer to them with `\label{...}` and `\eqref{...}`.

Predefined macros: `\R`, `\C`, `\dd` (upright d), `\ket{ψ}`, `\bra{ψ}`, and
`\braket{φ}{ψ}`. Add more in `_includes/head.html`.

Optional callout box:

```html
<div class="note" markdown="1">
**Remark.** Something worth setting apart.
</div>
```

## Local preview

GitHub Pages does the real build. To check the design locally without Ruby,
run the approximate preview with [uv](https://docs.astral.sh/uv/):

```sh
uv run tools/preview.py          # build into _site/ and serve at http://127.0.0.1:4000/blog/
uv run tools/preview.py --no-serve
```

It uses Python-Markdown instead of kramdown, so rare edge cases can render
slightly differently from the live site.
