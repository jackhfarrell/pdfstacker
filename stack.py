#!/usr/bin/env python3
"""
pdfstacker — split two-column PDFs into single-column format for mobile reading.

Academic papers and similar documents are often laid out in two columns. This
tool splits each page vertically at a configurable percentage of the page width,
producing two output pages (left column then right column) for every input page.
The result has roughly twice as many pages but each one is narrow enough to read
comfortably on a phone or small tablet without zooming.

Usage:
    python stack.py <input.pdf> <output.pdf> <percent> [--skip-pages N,M,...]

    pdfstacker <input.pdf> <output.pdf> <percent> [--skip-pages N,M,...]  # after pip install

Arguments:
    input.pdf      Path to the source PDF.
    output.pdf     Path to write the converted PDF (will be overwritten).
    percent        Horizontal split point as a percentage of page width (1–99).
                   Use 50 for an even two-column layout; many two-column papers
                   split closer to 50 but some are slightly asymmetric.
    --skip-pages   Comma-separated list of 1-based page numbers to pass through
                   without splitting.  Use this for pages whose figures or tables
                   span the full page width and should not be divided.

Examples:
    python stack.py paper.pdf paper_mobile.pdf 50
    python stack.py paper.pdf paper_mobile.pdf 50 --skip-pages 3,7,12
"""

import argparse
import copy
import os
import sys

from PyPDF2 import PdfReader, PdfWriter


def stack_pdf(in_path: str, out_path: str, split: float,
              skip_pages: set[int] | None = None) -> int:
    """Split every page of *in_path* vertically at *split* and write to *out_path*.

    Pages listed in *skip_pages* are written to the output unsplit — useful for
    full-width figures or tables that span both columns in the source document.

    Args:
        in_path:    Path to the source PDF file.
        out_path:   Destination path for the converted PDF.
        split:      Fractional split point in the range (0, 1).  0.5 divides the
                    page exactly in half.
        skip_pages: Optional set of 1-based page numbers to copy through as-is.

    Returns:
        The total number of pages written to *out_path*.
    """
    if skip_pages is None:
        skip_pages = set()

    reader = PdfReader(in_path)
    writer = PdfWriter()

    for page_num, page in enumerate(reader.pages, start=1):
        if page_num in skip_pages:
            # Full-width page (e.g. a figure spanning both columns) — keep as-is.
            writer.add_page(page)
            continue

        # PDF coordinates have their origin at the bottom-left corner.
        # mediabox is the visible rectangle: (lower-left-x, lower-left-y,
        # upper-right-x, upper-right-y).  We crop only on the x-axis so the
        # full page height is preserved in both output pages.
        page_width = float(page.mediabox.upper_right[0])
        page_height = float(page.mediabox.upper_right[1])
        split_x = page_width * split

        # Left column: shrink the right edge inward to the split point.
        # The left edge (x=0) and both y edges stay unchanged.
        left = copy.deepcopy(page)
        left.mediabox.upper_right = (split_x, page_height)

        # Right column: push the left edge out to the split point.
        # The right edge stays at the original page width — do NOT set it,
        # or the visible area will be wrong for any split != 50 %.
        right = copy.deepcopy(page)
        right.mediabox.upper_left = (split_x, page_height)

        writer.add_page(left)
        writer.add_page(right)

    with open(out_path, "wb") as f:
        writer.write(f)

    return len(writer.pages)


def parse_skip_pages(value: str) -> set[int]:
    """Parse a comma-separated string of page numbers into a set of ints.

    Raises argparse.ArgumentTypeError on invalid input.
    """
    pages: set[int] = set()
    for token in value.split(","):
        token = token.strip()
        if not token:
            continue
        try:
            n = int(token)
        except ValueError:
            raise argparse.ArgumentTypeError(
                f"Invalid page number {token!r} in --skip-pages; expected integers."
            )
        if n < 1:
            raise argparse.ArgumentTypeError(
                f"Page numbers must be >= 1, got {n}."
            )
        pages.add(n)
    return pages


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdfstacker",
        description=(
            "Split two-column PDFs into single-column format for mobile reading.\n\n"
            "Each input page is divided vertically at PERCENT %% of the page width,\n"
            "producing a left-column page followed by a right-column page."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", help="Source PDF file.")
    parser.add_argument("output", help="Destination PDF file (will be overwritten).")
    parser.add_argument(
        "percent",
        type=float,
        help="Horizontal split point as a percentage of page width (1–99). Use 50 for an even split.",
    )
    parser.add_argument(
        "--skip-pages",
        metavar="PAGES",
        type=parse_skip_pages,
        default=set(),
        help=(
            "Comma-separated 1-based page numbers to copy through unsplit. "
            "Use for full-width figures or tables that span both columns.  "
            "Example: --skip-pages 3,7,12"
        ),
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not (1 <= args.percent <= 99):
        parser.error(f"percent must be between 1 and 99, got {args.percent}")

    if not os.path.isfile(args.input):
        parser.error(f"input file not found: {args.input!r}")

    try:
        total = stack_pdf(args.input, args.output, args.percent / 100, args.skip_pages)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    skipped = len(args.skip_pages)
    skip_note = f" ({skipped} page{'s' if skipped != 1 else ''} passed through unsplit)" if skipped else ""
    print(f"Wrote {total} pages to {args.output!r}{skip_note}.")


if __name__ == "__main__":
    main()
