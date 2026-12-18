# Folded Map Panel Index

Index synthetic map grid references to panel numbers and flag positions ambiguous at fold boundaries.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Provide positive column widths and row heights in the same units as the references. The origin is the map's upper-left corner. X increases rightward and Y increases downward. Use at most six decimal places. Panel numbers start at the upper-left corner and increase across each row. The default snake order alternates direction between rows, while row-major order reads every row from left to right.

A fold tolerance of zero includes all panels that touch an exact boundary. A larger tolerance includes each panel whose closed rectangle touches the coordinate uncertainty box. The report records local coordinates from each candidate panel's upper-left corner and identifies which panels contain the exact point. Reference positions outside the map always remain outside.

## Report field `review_labels`

List references that fall outside the map or require a choice between panels. JSON input supports UTF-8 with or without a byte order mark.
