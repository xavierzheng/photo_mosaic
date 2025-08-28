# Photo Mosaic Generator

A Python CLI tool that creates stunning photo mosaics by replacing regions of a target image with matching images from your tile collection. Features precise output size and DPI control for both digital and print applications.

## Features

- **Dual Mosaic Styles**: Choose between artistic color-blending or traditional photomosaic appearance
- **Traditional Photomosaic**: Pixel-level matching where individual tile images are clearly visible
- **Advanced Color Matching**: Uses LAB color space for perceptually accurate color matching
- **Flexible Sizing Options**: Control output by pixels, physical dimensions, or grid size
- **Print Quality Control**: Precise DPI settings for professional printing
- **Smart Caching**: Tile analysis caching for improved performance on repeated runs
- **Multiple Formats**: Support for JPG, PNG, BMP, and TIFF input/output
- **Progress Tracking**: Real-time progress bars for long operations
- **Comprehensive CLI**: Rich command-line interface with validation

## Installation

1. **Clone or download** this repository
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

### Basic Usage
```bash
python mosaic.py target_image.jpg tiles_folder/ output_mosaic.jpg
```

### Common Examples

**Standard web image (auto-sizing):**
```bash
python mosaic.py portrait.jpg family_photos/ mosaic_output.jpg
```

**High-resolution output:**
```bash
python mosaic.py landscape.jpg nature_pics/ hires_mosaic.jpg --width 4000 --height 3000 --dpi 300
```

**Print-ready mosaic (8"×10" at 600 DPI):**
```bash
python mosaic.py photo.jpg tiles/ print_mosaic.tiff --width-inches 8 --height-inches 10 --dpi 600
```

**A4 size mosaic (210×297mm at 300 DPI):**
```bash
python mosaic.py document.jpg tiles/ a4_mosaic.jpg --width-mm 210 --height-mm 297 --dpi 300
```

**Custom grid size:**
```bash
python mosaic.py image.jpg tiles/ grid_mosaic.jpg --grid-cols 60 --grid-rows 40
```

## Mosaic Styles

This tool offers two distinct approaches to photo mosaic creation:

### Traditional Photomosaic Style (`--color-method pixel`)
Creates classic photomosaics where individual tile images are clearly visible and recognizable. Each region of the target image is matched against the actual pixel content of tile images.

```bash
# Traditional photomosaic - individual tiles clearly visible
python mosaic.py flower.jpg plants/ traditional_mosaic.jpg --color-method pixel --grid-cols 30 --grid-rows 20
```

**Characteristics:**
- **Individual tiles visible**: Each tile image appears as a distinct element
- **Detailed texture matching**: Matches based on actual image content, not just color
- **Gallery-worthy results**: Professional appearance suitable for display
- **Slower processing**: Takes longer due to pixel-level comparisons (1-2 minutes for large grids)
- **Larger file sizes**: More detail preservation results in larger output files

### Artistic Color-Based Style (Default)
Creates impressionistic, painterly effects by matching average colors rather than detailed textures. Tiles blend together to form smooth color gradients.

```bash
# Artistic color-based mosaic - smooth color blending
python mosaic.py flower.jpg plants/ artistic_mosaic.jpg --color-method average --grid-cols 30 --grid-rows 20
```

**Characteristics:**
- **Smooth color blending**: Tiles merge to create fluid color transitions
- **Abstract appearance**: More painterly and artistic effect
- **Fast processing**: Quick generation (seconds) due to simple color matching
- **Smaller file sizes**: Color averaging results in more efficient compression
- **Multiple methods**: Choose from `average`, `dominant`, or `primary` color analysis

### Style Comparison Examples

**Traditional Photomosaic:**
```bash
python mosaic.py portrait.jpg family_photos/ classic.jpg --color-method pixel --width-mm 210 --height-mm 297 --dpi 300
```
*Result: Individual family photos clearly visible, forming the portrait composition*

**Artistic Color Mosaic:**
```bash
python mosaic.py portrait.jpg family_photos/ artistic.jpg --color-method average --width-mm 210 --height-mm 297 --dpi 300
```
*Result: Smooth color gradients with abstract, painterly appearance*

## Command Line Options

### Required Arguments
- `target_image` - Path to the image you want to convert to a mosaic
- `tiles_folder` - Directory containing your collection of tile images
- `output_path` - Where to save the generated mosaic

### Size Control (choose one)
- `--width WIDTH` - Output width in pixels
- `--height HEIGHT` - Output height in pixels  
- `--width-inches INCHES` - Physical width for printing (inches)
- `--height-inches INCHES` - Physical height for printing (inches)
- `--width-mm MM` - Physical width for printing (millimeters)
- `--height-mm MM` - Physical height for printing (millimeters)
- `--grid-cols COLS` - Number of tile columns
- `--grid-rows ROWS` - Number of tile rows

### Quality & Output
- `--dpi DPI` - Output DPI (default: 300, range: 72-1200)
- `--quality QUALITY` - JPEG quality 1-100, PNG compression level
- `--tile-size SIZE` - Individual tile size in pixels (default: 50)

### Mosaic Behavior
- `--no-reuse` - Prevent reusing the same tile multiple times
- `--blend RATIO` - Blend with original image (0.0=full mosaic, 1.0=original)
- `--color-method METHOD` - Mosaic style: `pixel` (traditional photomosaic), `average` (artistic), `primary`, `dominant` (default: average)
- `--color-space SPACE` - Color matching: `rgb` or `lab` (default: lab)

### Performance & Debug
- `--max-tiles COUNT` - Maximum tiles in grid (default: 2500)
- `--cache-dir DIR` - Cache directory for tile analysis (default: cache)
- `--verbose, -v` - Enable detailed output
- `--stats` - Show processing statistics

## How It Works

1. **Tile Analysis**: Scans your tile folder and analyzes the color characteristics of each image
2. **Grid Division**: Divides the target image into a grid of regions
3. **Color Matching**: For each grid region, finds the best-matching tile based on color similarity
4. **Mosaic Assembly**: Places matched tiles to create the final mosaic image
5. **Output Processing**: Applies size, DPI, and format settings to save the result

## Parameter Optimization Guide

Choosing the right parameters is crucial for creating high-quality mosaics. Here's how to optimize your settings:

### Grid Size: The Key to Detail and Variety

**Problem**: Mosaic looks repetitive with few distinct tiles
**Solution**: Increase grid size to use more tiles from your collection

```bash
# Poor detail (9×15 = 135 tiles total)
python mosaic.py flower.jpg plants/ output.jpg --width-mm 210 --height-mm 297 --dpi 300

# Better detail (30×20 = 600 tiles total)  
python mosaic.py flower.jpg plants/ output.jpg --width-mm 210 --height-mm 297 --dpi 300 --grid-cols 30 --grid-rows 20

# High detail (50×75 = 3750 tiles total)
python mosaic.py flower.jpg plants/ output.jpg --width-mm 210 --height-mm 297 --dpi 300 --grid-cols 50 --grid-rows 75
```

**Grid Size Guidelines:**
- **Small grids (10×15)**: Abstract, artistic effect, faster processing
- **Medium grids (30×20)**: Good balance of detail and recognizability  
- **Large grids (50×75)**: High detail, longer processing time
- **Max recommended**: Limited by `--max-tiles` (default: 2500)

### Tile Collection Diversity

**Problem**: Mosaic uses only a few similar-looking tiles repeatedly
**Root cause**: Limited color variety in your tile collection

```bash
# Example: Scientific plant photos (mostly green/white/orange)
# Result: Repetitive appearance, even with large grid

# Better: Mixed collection with diverse colors
# Include: landscapes, portraits, objects, abstract images
# Colors needed: blues, reds, yellows, purples, blacks, whites
```

**Tile Collection Best Practices:**
- **Quantity**: 500-5000 images for good variety
- **Color diversity**: Include full spectrum of colors
- **Subject variety**: Mix portraits, landscapes, objects, textures
- **Avoid**: Too many similar photos (same lighting, composition, subject)

### Mosaic Style Selection

**For traditional photomosaic (individual tiles visible):**
```bash
python mosaic.py target.jpg tiles/ output.jpg --color-method pixel --grid-cols 30 --grid-rows 20
```

**For artistic color blending:**
```bash
python mosaic.py target.jpg tiles/ output.jpg --color-method average --color-space lab
```

**For maximum color variety:**
```bash
python mosaic.py target.jpg tiles/ output.jpg --color-method dominant --color-space lab
```

### Size and DPI Combinations

**High-resolution print (detailed):**
```bash
python mosaic.py photo.jpg tiles/ print.tiff --width-mm 210 --height-mm 297 --dpi 600 --grid-cols 40 --grid-rows 60
```

**Large poster (visible tiles):**
```bash
python mosaic.py image.jpg tiles/ poster.jpg --width-inches 24 --height-inches 36 --dpi 150 --grid-cols 25 --grid-rows 37
```

**Web display (balanced):**
```bash
python mosaic.py photo.jpg tiles/ web.jpg --width 2000 --height 1500 --grid-cols 35 --grid-rows 26
```

### Troubleshooting Common Issues

#### Issue: "Mosaic looks repetitive, only uses few tiles"
```bash
# ❌ Wrong: Small grid, auto-calculated
python mosaic.py flower.jpg plants/ output.jpg --width-mm 212 --height-mm 172 --dpi 300

# ✅ Better: Explicit larger grid
python mosaic.py flower.jpg plants/ output.jpg --width-mm 212 --height-mm 172 --dpi 300 --grid-cols 30 --grid-rows 20

# ✅ Best: Large grid + diverse tile collection
python mosaic.py flower.jpg diverse_photos/ output.jpg --width-mm 212 --height-mm 172 --dpi 300 --grid-cols 40 --grid-rows 32
```

#### Issue: "Tiles don't match colors well"
```bash
# Try traditional photomosaic style for better visual matching
python mosaic.py target.jpg tiles/ output.jpg --color-method pixel

# Or try different color analysis methods
python mosaic.py target.jpg tiles/ output.jpg --color-method dominant
python mosaic.py target.jpg tiles/ output.jpg --color-method primary  
python mosaic.py target.jpg tiles/ output.jpg --color-space rgb
```

#### Issue: "Mosaic is too abstract, can't see original"
```bash
# Use traditional photomosaic style for more recognizable result
python mosaic.py photo.jpg tiles/ traditional.jpg --color-method pixel --grid-cols 25 --grid-rows 20

# Use blending to maintain some original image
python mosaic.py photo.jpg tiles/ subtle.jpg --blend 0.3 --grid-cols 20 --grid-rows 15

# Or use smaller grid with larger tiles
python mosaic.py photo.jpg tiles/ visible.jpg --grid-cols 15 --grid-rows 10
```

### Recommended Workflows by Use Case

#### Scientific/Technical Documentation
```bash
# Traditional photomosaic - individual specimens clearly visible
python mosaic.py specimen.jpg diverse_tiles/ scientific.tiff \
  --width-mm 210 --height-mm 297 --dpi 600 \
  --grid-cols 40 --grid-rows 60 \
  --color-method pixel
```

#### Artistic Portrait
```bash
# Traditional photomosaic - individual photos visible in portrait
python mosaic.py portrait.jpg photo_collection/ traditional_portrait.jpg \
  --width 3000 --height 4000 \
  --grid-cols 30 --grid-rows 40 \
  --color-method pixel

# Artistic color-blended portrait
python mosaic.py portrait.jpg photo_collection/ artistic.jpg \
  --width 3000 --height 4000 \
  --grid-cols 30 --grid-rows 40 \
  --blend 0.2 --color-method dominant
```

#### Large Format Display
```bash
# Visible individual tiles, fast processing
python mosaic.py landscape.jpg tiles/ display.jpg \
  --width-inches 48 --height-inches 36 --dpi 72 \
  --grid-cols 20 --grid-rows 15 \
  --tile-size 100
```

## Performance Tips

- **First Run**: Initial tile analysis takes time but results are cached for future runs
- **Tile Collection**: 1000-5000 tiles typically provide good variety without excessive processing time
- **Image Sizes**: For large outputs, consider using `--tile-size` to balance detail vs. processing time
- **Memory**: For very large mosaics, the tool automatically manages memory usage

## File Formats

### Supported Input Formats
- JPEG (.jpg, .jpeg)
- PNG (.png) 
- BMP (.bmp)
- TIFF (.tiff, .tif)

### Output Format Selection
- **JPEG**: Best for photographs, smaller file sizes
- **PNG**: Lossless compression, supports transparency
- **TIFF**: Professional printing, highest quality

## Example Workflows

### Digital Display
```bash
# Social media post (1080×1080) - traditional photomosaic style
python mosaic.py selfie.jpg instagram_pics/ social_mosaic.jpg --width 1080 --height 1080 --color-method pixel

# Desktop wallpaper (1920×1080) - artistic style  
python mosaic.py landscape.jpg nature_collection/ wallpaper.jpg --width 1920 --height 1080 --color-method average
```

### Print Projects
```bash
# Photo print (4"×6" at 300 DPI) - traditional photomosaic for detailed viewing
python mosaic.py family_photo.jpg memories/ print.jpg --width-inches 4 --height-inches 6 --dpi 300 --color-method pixel

# A4 document (210×297mm at 300 DPI) - traditional style
python mosaic.py document.jpg office_pics/ a4_print.pdf --width-mm 210 --height-mm 297 --dpi 300 --color-method pixel

# Large format poster (24"×36" at 150 DPI) - artistic style for distance viewing
python mosaic.py poster_base.jpg tile_library/ poster.tiff --width-inches 24 --height-inches 36 --dpi 150 --color-method average

# Business card size (85×55mm at 300 DPI) - artistic style due to small size
python mosaic.py logo.jpg company_photos/ card.jpg --width-mm 85 --height-mm 55 --dpi 300 --color-method average
```

### Artistic Effects
```bash
# Fine detail traditional photomosaic (100×75 tiles) - individual faces clearly visible
python mosaic.py portrait.jpg faces/ detailed.png --grid-cols 100 --grid-rows 75 --color-method pixel

# Abstract artistic mosaic with color blending
python mosaic.py landscape.jpg nature_pics/ abstract.jpg --grid-cols 50 --grid-rows 30 --color-method dominant

# Subtle blend effect (30% mosaic, 70% original)
python mosaic.py photo.jpg tiles/ subtle.jpg --blend 0.7 --color-method average
```

## Project Structure

```
photo_mosaic/
├── mosaic.py              # Main CLI application
├── cli.py                 # Command-line interface
├── image_db.py            # Tile database management
├── color_analyzer.py      # Color analysis algorithms
├── mosaic_generator.py    # Core mosaic generation
├── output_manager.py      # Output formatting and DPI control
├── requirements.txt       # Python dependencies
├── cache/                 # Tile analysis cache (auto-created)
└── README.md             # This file
```

## Troubleshooting

### Common Error Messages

**"No supported image files found"**: Check that your tiles folder contains JPG, PNG, BMP, or TIFF images

**"Memory Error"**: Reduce `--max-tiles` or use smaller `--tile-size` for very large outputs

**"Permission denied"**: Ensure you have write access to the output directory

**"argument --height-mm: not allowed with argument --width-mm"**: This was a bug in earlier versions. Update to latest version or ensure you're not mixing different unit types (pixels + inches + mm).

### Quality Issues

**"Mosaic only shows black area with small image corner"**: 
- **Cause**: Dimension calculation bug with mm/inches input
- **Solution**: Use explicit grid size: `--grid-cols 30 --grid-rows 20`

**"Only a few tiles are used repeatedly"**:
- **Cause**: Small auto-calculated grid size or limited tile color diversity  
- **Solution**: Use larger grid: `--grid-cols 40 --grid-rows 30`
- **Better**: Add more diverse tile images with different colors

**"Tiles don't match the target image colors well"**:
- **Cause**: Limited color range in tile collection
- **Solution**: Add images with missing colors (blues, reds, yellows, etc.)
- **Alternative**: Try `--color-method dominant` or `--color-space rgb`

**"Mosaic looks too abstract, can't recognize original"**:
- **Solution**: Use blending `--blend 0.2` or smaller grid size `--grid-cols 15 --grid-rows 10`

### Performance Issues

**Slow performance**: Tile analysis is cached after first run. Use `--verbose` to monitor progress

**"Takes too long to process"**: 
- Use artistic color methods (`--color-method average`) instead of `pixel` for faster processing
- Reduce grid size or use `--max-tiles 1000`  
- Consider smaller tile collection (500-2000 images optimal)
- For pixel method: expect 1-2 minutes for 30×20 grids, 5+ minutes for 50×75 grids

**"File size too large"**:
- Use JPEG format instead of PNG/TIFF
- Reduce DPI: `--dpi 150` instead of `--dpi 600`
- Lower quality: `--quality 85`

## License

This project is provided as-is for educational and personal use.

## Contributing

Feel free to submit issues, feature requests, or improvements to enhance this photo mosaic generator!