import argparse
import sys
from pathlib import Path


def validate_image_path(path):
    """Validate that image path exists and is readable"""
    path = Path(path)
    if not path.exists():
        raise argparse.ArgumentTypeError(f"Image file does not exist: {path}")
    if not path.is_file():
        raise argparse.ArgumentTypeError(f"Path is not a file: {path}")
    
    # Check file extension
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    if path.suffix.lower() not in valid_extensions:
        raise argparse.ArgumentTypeError(f"Unsupported image format: {path.suffix}")
    
    return str(path)


def validate_tiles_folder(path):
    """Validate that tiles folder exists and contains images"""
    path = Path(path)
    if not path.exists():
        raise argparse.ArgumentTypeError(f"Tiles folder does not exist: {path}")
    if not path.is_dir():
        raise argparse.ArgumentTypeError(f"Path is not a directory: {path}")
    
    # Check if folder contains any image files
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    has_images = any(
        f.suffix.lower() in valid_extensions 
        for f in path.rglob('*') 
        if f.is_file()
    )
    
    if not has_images:
        raise argparse.ArgumentTypeError(f"No supported image files found in: {path}")
    
    return str(path)


def validate_positive_int(value):
    """Validate positive integer"""
    try:
        ivalue = int(value)
        if ivalue <= 0:
            raise argparse.ArgumentTypeError(f"Must be positive integer: {value}")
        return ivalue
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid integer: {value}")


def validate_positive_float(value):
    """Validate positive float"""
    try:
        fvalue = float(value)
        if fvalue <= 0:
            raise argparse.ArgumentTypeError(f"Must be positive number: {value}")
        return fvalue
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid number: {value}")


def validate_dpi(value):
    """Validate DPI value (72-1200 range)"""
    try:
        dpi = int(value)
        if dpi < 72 or dpi > 1200:
            raise argparse.ArgumentTypeError("DPI must be between 72 and 1200")
        return dpi
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid DPI value: {value}")


def create_parser():
    """Create the command line argument parser"""
    parser = argparse.ArgumentParser(
        description="Create photo mosaics from a collection of tile images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic mosaic
  python mosaic.py target.jpg tiles/ output.jpg

  # Specific output dimensions
  python mosaic.py target.jpg tiles/ output.jpg --width 4000 --height 3000

  # Physical size with DPI
  python mosaic.py target.jpg tiles/ output.jpg --width-inches 8 --height-inches 6 --dpi 300

  # Metric size with DPI
  python mosaic.py target.jpg tiles/ output.jpg --width-mm 210 --height-mm 297 --dpi 300

  # Grid-based sizing
  python mosaic.py target.jpg tiles/ output.jpg --grid-cols 60 --grid-rows 40

  # High quality print output
  python mosaic.py target.jpg tiles/ output.tiff --dpi 600 --quality 100
        """
    )
    
    # Required arguments
    parser.add_argument(
        'target_image',
        type=validate_image_path,
        help='Path to the target image to convert to mosaic'
    )
    
    parser.add_argument(
        'tiles_folder',
        type=validate_tiles_folder,
        help='Path to folder containing tile images'
    )
    
    parser.add_argument(
        'output_path',
        help='Path for the output mosaic image'
    )
    
    # Size control options
    size_group = parser.add_argument_group('size options')
    
    # Pixel dimensions
    size_group.add_argument(
        '--width',
        type=validate_positive_int,
        help='Output width in pixels'
    )
    
    size_group.add_argument(
        '--height',
        type=validate_positive_int,
        help='Output height in pixels'
    )
    
    # Physical dimensions
    size_group.add_argument(
        '--width-inches',
        type=validate_positive_float,
        help='Output width in inches'
    )
    
    size_group.add_argument(
        '--height-inches',
        type=validate_positive_float,
        help='Output height in inches'
    )
    
    # Metric dimensions
    size_group.add_argument(
        '--width-mm',
        type=validate_positive_float,
        help='Output width in millimeters'
    )
    
    size_group.add_argument(
        '--height-mm',
        type=validate_positive_float,
        help='Output height in millimeters'
    )
    
    # Grid-based sizing
    grid_group = parser.add_argument_group('grid options')
    grid_group.add_argument(
        '--grid-cols',
        type=validate_positive_int,
        help='Number of tile columns in mosaic grid'
    )
    
    grid_group.add_argument(
        '--grid-rows',
        type=validate_positive_int,
        help='Number of tile rows in mosaic grid'
    )
    
    # Quality and output options
    parser.add_argument(
        '--dpi',
        type=validate_dpi,
        default=300,
        help='Output DPI (dots per inch) for print quality (default: 300)'
    )
    
    parser.add_argument(
        '--quality',
        type=int,
        choices=range(1, 101),
        help='Output quality 1-100 for JPEG, compression level for PNG'
    )
    
    parser.add_argument(
        '--tile-size',
        type=validate_positive_int,
        default=50,
        help='Size of individual tiles in pixels (default: 50)'
    )
    
    # Mosaic behavior options
    parser.add_argument(
        '--no-reuse',
        action='store_true',
        help='Prevent reusing the same tile image multiple times'
    )
    
    parser.add_argument(
        '--blend',
        type=float,
        default=0.0,
        help='Blend ratio with original image (0.0=full mosaic, 1.0=original)'
    )
    
    parser.add_argument(
        '--color-method',
        choices=['average', 'primary', 'dominant', 'pixel'],
        default='average',
        help='Color analysis method for matching: average (fast), primary/dominant (artistic), pixel (traditional photomosaic) (default: average)'
    )
    
    parser.add_argument(
        '--color-space',
        choices=['rgb', 'lab'],
        default='lab',
        help='Color space for matching algorithm (default: lab)'
    )
    
    # Performance options
    parser.add_argument(
        '--max-tiles',
        type=validate_positive_int,
        default=2500,
        help='Maximum number of tiles in mosaic grid (default: 2500)'
    )
    
    parser.add_argument(
        '--cache-dir',
        default='cache',
        help='Directory for tile analysis cache (default: cache)'
    )
    
    # Debug options
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show statistics about tile database and processing'
    )
    
    return parser


def validate_arguments(args):
    """Validate argument combinations and constraints"""
    errors = []
    
    # Check grid size constraints
    if args.grid_cols and args.grid_rows:
        total_tiles = args.grid_cols * args.grid_rows
        if total_tiles > args.max_tiles:
            errors.append(f"Grid size ({args.grid_cols}x{args.grid_rows}={total_tiles}) exceeds max_tiles ({args.max_tiles})")
    
    # Check blend ratio
    if not (0.0 <= args.blend <= 1.0):
        errors.append("Blend ratio must be between 0.0 and 1.0")
    
    # Check output path
    try:
        output_path = Path(args.output_path)
        # Try to create parent directory
        output_path.parent.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        errors.append(f"Cannot create output directory: {e}")
    
    # Check for conflicting size arguments (mixing different unit types)
    pixel_args = [args.width, args.height]
    inch_args = [args.width_inches, args.height_inches]
    mm_args = [args.width_mm, args.height_mm]
    
    # Count how many unit types are being used
    unit_types_used = sum([
        any(arg is not None for arg in pixel_args),
        any(arg is not None for arg in inch_args), 
        any(arg is not None for arg in mm_args)
    ])
    
    if unit_types_used > 1:
        errors.append("Cannot mix different size units (pixels, inches, mm). Use only one unit type.")
    
    return errors


def parse_arguments():
    """Parse and validate command line arguments"""
    parser = create_parser()
    args = parser.parse_args()
    
    # Validate argument combinations
    errors = validate_arguments(args)
    
    if errors:
        print("Error: Invalid arguments:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)
    
    return args