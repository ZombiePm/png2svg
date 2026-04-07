# png2svg

Convert PNG icons to clean vector SVG files using [potrace](http://potrace.sourceforge.net/) bitmap tracing.

Extracts shapes from PNG alpha channel and produces minimal SVG with customizable fill color. Any input resolution is supported. Also handles sprite sheets where the icon is in the right half of the image.

## Requirements

- Python 3.8+
- [Pillow](https://pypi.org/project/Pillow/)
- [potrace](http://potrace.sourceforge.net/) (CLI tool)

```bash
pip install Pillow
# Ubuntu/Debian
apt install potrace
# macOS
brew install potrace
# Windows (via chocolatey)
choco install potrace
```

## Usage

```bash
# Single file
python png2svg.py icon.png

# Multiple files
python png2svg.py *.png -o output/

# Custom color
python png2svg.py icon.png -c "#ff0000"

# Sprite sheet (use right half only)
python png2svg.py sprite.png --crop-right

# Batch convert with options
python png2svg.py icons/*.png -o svg/ -c "#cdd6f4" --crop-right --turdsize 3
```

## Options

| Flag | Description | Default |
|------|-------------|---------|
| `-o, --output` | Output directory | `.` |
| `-c, --color` | SVG fill color (hex) | `#000000` |
| `--crop-right` | Use only right half of image | off |
| `--turdsize` | Suppress speckles up to N pixels | `2` |
| `--alpha` | Alpha threshold (0-255) | `128` |

## How it works

1. Loads PNG and extracts alpha channel
2. Creates 1-bit bitmap (icon pixels = black, transparent = white)
3. Traces bitmap to vector paths using potrace
4. Outputs clean SVG with specified fill color

## Example

Converting sprite sheets (icon in right half):

```bash
python png2svg.py sprites/*.png -o svg/ -c "#cdd6f4" --crop-right
```

Input (PNG): transparent background, colored icon in right half
Output (SVG): transparent background, vector icon with custom fill color

## Support

If you find this useful, consider a donation:

- **SOL**: `BMvNKNK7zTRc6jQsdyUKFE6wFL6TJMKL1ZSRhW6pCpNJ`
- **ETH**: `0x743d66E349270355200b958FC1caC8427a9efe04`
- **BTC**: `bc1qset463vqdydrgpxy4m5hvke0cqvtlqztqrqw2v`

## License

MIT
