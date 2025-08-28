# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Python CLI tool that creates photo mosaics by replacing grid regions of a target image with matching tile images from a folder collection. Features precise output size and DPI control.

## Core Architecture

### 1. CLI Interface (`cli.py`)
- Uses `argparse` for command-line argument parsing
- Required args: target image path, tiles folder path, output path
- Optional args: `--width`, `--height`, `--dpi`, `--tile-size`, `--grid-cols`, `--grid-rows`
- Size control: Either specify dimensions OR grid size (auto-calculate other)
- DPI control: Default 300 DPI for print quality, configurable via `--dpi`

### 2. Image Database (`image_db.py`) 
- **TileDatabase class**: Indexes all images in tiles folder
- **Color analysis**: Extract average RGB + dominant colors using K-means clustering
- **Caching**: Store analysis results in JSON/pickle to avoid recomputation
- **Supported formats**: JPG, PNG, BMP, TIFF via PIL
- **Preprocessing**: Resize tiles to standard size for consistent processing

### 3. Color Analysis (`color_analyzer.py`)
- **RGB averaging**: Simple mean of all pixel values
- **Dominant color extraction**: K-means clustering (k=3-5) on pixel data
- **Color space**: Implement both RGB and LAB color space matching
- **Distance metrics**: Euclidean distance for color matching

### 4. Mosaic Generator (`mosaic_generator.py`)
- **Grid division**: Split target image into NxM grid of regions
- **Region analysis**: Extract average color for each grid cell
- **Matching algorithm**: Find best tile match using color distance
- **Tile reuse**: Allow/prevent same tile appearing multiple times
- **Blending**: Optional alpha blending between original and mosaic

### 5. Output Controller (`output_manager.py`)
- **Size calculation**: Convert pixel dimensions to physical size using DPI
- **Resolution control**: Maintain aspect ratio while respecting size constraints
- **Format support**: Save as JPG (lossy), PNG (lossless), TIFF (print)
- **Metadata**: Embed DPI information in output file headers

## Technical Implementation Details

### Color Matching Algorithm
```python
def find_best_match(target_color, tile_colors):
    # Convert RGB to LAB for perceptually uniform matching
    # Calculate Euclidean distance: sqrt((L1-L2)² + (a1-a2)² + (b1-b2)²)
    # Return tile with minimum distance
```

### Size/DPI Control Logic
```python
def calculate_output_dimensions(target_width, target_height, dpi, grid_cols, grid_rows):
    # If physical size specified: pixels = inches * dpi  
    # If grid size specified: calculate tile size, then total dimensions
    # Maintain aspect ratio of original image
```

### Memory Management
- Process images in chunks to handle large collections
- Use generators for tile iteration
- Implement lazy loading for tile database
- Clear PIL image objects after processing

## Dependencies

Required Python packages:
- `Pillow` (PIL) - Image processing and format support
- `numpy` - Numerical operations for color analysis
- `scikit-learn` - K-means clustering for dominant colors
- `argparse` - Built-in CLI argument parsing
- `json` - Caching tile analysis results
- `os`, `pathlib` - File system operations
- `tqdm` - Progress bars for long operations

## Command Examples

```bash
# Basic mosaic with auto-sizing
python mosaic.py target.jpg tiles_folder/ output.jpg

# Specific output size and DPI
python mosaic.py target.jpg tiles/ output.jpg --width 4000 --height 3000 --dpi 300

# Grid-based sizing (50x40 tiles)
python mosaic.py target.jpg tiles/ output.jpg --grid-cols 50 --grid-rows 40

# High DPI for print
python mosaic.py target.jpg tiles/ output.tiff --dpi 600 --width 8 --height 6
```

## Performance Optimizations

1. **Tile preprocessing**: Resize and analyze tiles once, cache results
2. **Color space conversion**: Batch convert colors to LAB space
3. **Parallel processing**: Use multiprocessing for tile analysis
4. **Memory mapping**: For very large tile collections
5. **Progressive JPEG**: For faster loading of large target images

## File Structure

```
photo_mosaic/
├── mosaic.py              # Main CLI entry point
├── cli.py                 # Argument parsing and validation
├── image_db.py            # Tile database and indexing
├── color_analyzer.py      # Color extraction and matching
├── mosaic_generator.py    # Core mosaic creation algorithm
├── output_manager.py      # Size/DPI control and file output
├── utils.py               # Helper functions
├── requirements.txt       # Python dependencies
└── cache/                 # Tile analysis cache directory
```

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run with example
python mosaic.py examples/target.jpg examples/tiles/ output.jpg

# Test specific module
python -m pytest tests/

# Profile performance
python -m cProfile -o profile.stats mosaic.py args...
```