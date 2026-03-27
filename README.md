# pdfstacker

Split two-column PDFs into single-column format for comfortable reading on phones and small tablets.

Academic papers and similar documents are often laid out in two columns.  `pdfstacker` takes each page, divides it vertically at a configurable split point, and writes the left column and right column as separate pages.  The output has roughly twice as many pages, but each one is narrow and easy to read without zooming.

## Installation

```bash
pip install .
```

This registers a `pdfstacker` command on your PATH.  Alternatively, run the script directly with `python stack.py`.

**Requirements:** Python 3.10+, PyPDF2 >= 3.0.0 (`pip install -r requirements.txt`)

## Usage

```
pdfstacker <input.pdf> <output.pdf> <percent> [--skip-pages N,M,...]
```

| Argument | Description |
|---|---|
| `input.pdf` | Source PDF to convert. |
| `output.pdf` | Destination file (will be overwritten). |
| `percent` | Horizontal split point as a percentage of page width (1–99). Use `50` for an even two-column layout. |
| `--skip-pages` | Comma-separated 1-based page numbers to copy through without splitting. Use for full-width figures or tables that span both columns. |

## Examples

Split a standard 50/50 two-column paper:
```bash
pdfstacker paper.pdf paper_mobile.pdf 50
```

Skip pages 3 and 7 (full-width figures):
```bash
pdfstacker paper.pdf paper_mobile.pdf 50 --skip-pages 3,7
```

Show help:
```bash
pdfstacker --help
```

## How it works

PDF pages have a *mediaBox* that defines the visible rectangle.  `pdfstacker` deep-copies each page twice and adjusts the mediaBox crop on each copy:

- **Left column** — the right edge is moved inward to `page_width × (percent / 100)`.
- **Right column** — the left edge is moved outward to the same split point; the right edge stays at the original page width.

No re-encoding or rasterisation occurs, so text stays sharp and selectable in the output.

## Windows

Use `pdfstack.bat` as a convenience wrapper that activates the conda `base` environment before running the script:

```bat
pdfstack.bat paper.pdf paper_mobile.pdf 50
```
