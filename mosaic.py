#!/usr/bin/env python3

import sys
import time
from PIL import Image
from pathlib import Path

from cli import parse_arguments
from image_db import TileDatabase
from mosaic_generator import MosaicGenerator
from output_manager import OutputManager


def print_stats(tile_db, args):
    """Print database and processing statistics"""
    stats = tile_db.get_stats()
    print(f"\nTile Database Statistics:")
    print(f"  Total tiles: {stats['total_tiles']}")
    print(f"  Tiles folder: {stats['tiles_folder']}")
    print(f"  Cache file: {stats['cache_file']}")


def main():
    """Main application entry point"""
    try:
        # Parse command line arguments
        args = parse_arguments()
        
        if args.verbose:
            print(f"Photo Mosaic Generator")
            print(f"Target: {args.target_image}")
            print(f"Tiles: {args.tiles_folder}")
            print(f"Output: {args.output_path}")
        
        # Initialize components
        print("Initializing tile database...")
        tile_db = TileDatabase(args.tiles_folder, args.cache_dir)
        tile_db.build_database()
        
        if args.stats or args.verbose:
            print_stats(tile_db, args)
        
        # Load target image
        print(f"Loading target image: {args.target_image}")
        try:
            target_image = Image.open(args.target_image)
            if args.verbose:
                print(f"  Size: {target_image.size}")
                print(f"  Mode: {target_image.mode}")
        except Exception as e:
            print(f"Error loading target image: {e}", file=sys.stderr)
            return 1
        
        # Initialize mosaic generator
        generator = MosaicGenerator(tile_db)
        
        # Configure mosaic parameters
        if args.grid_cols and args.grid_rows:
            generator.set_grid_size(args.grid_cols, args.grid_rows)
            if args.verbose:
                print(f"Using grid size: {args.grid_cols}x{args.grid_rows}")
        elif args.grid_cols or args.grid_rows:
            # Calculate other dimension maintaining aspect ratio
            target_aspect = target_image.width / target_image.height
            if args.grid_cols:
                rows = int(args.grid_cols / target_aspect)
                generator.set_grid_size(args.grid_cols, rows)
            else:
                cols = int(args.grid_rows * target_aspect)
                generator.set_grid_size(cols, args.grid_rows)
        else:
            # Auto-calculate grid size
            cols, rows = generator.calculate_optimal_grid_size(target_image, args.max_tiles)
            generator.set_grid_size(cols, rows)
            if args.verbose:
                print(f"Auto-calculated grid size: {cols}x{rows}")
        
        # Set tile size
        generator.set_tile_size(args.tile_size, args.tile_size)
        
        # Configure tile reuse
        generator.set_tile_reuse(not args.no_reuse)
        
        # Set color method and space
        generator.set_color_method(args.color_method, args.color_space)
        if args.verbose:
            print(f"Color method: {args.color_method}, Color space: {args.color_space}")
        
        # Set blending
        if args.blend > 0:
            generator.set_blending(args.blend)
            if args.verbose:
                print(f"Blend ratio: {args.blend}")
        
        # Initialize output manager
        output_mgr = OutputManager()
        
        # Validate output path
        try:
            output_path = output_mgr.validate_output_path(args.output_path)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
        
        # Calculate output dimensions
        output_width = None
        output_height = None
        
        # Handle different unit types
        if args.width_mm and args.height_mm:
            output_width, output_height = output_mgr.calculate_dimensions_from_mm(
                args.width_mm, args.height_mm, args.dpi
            )
        elif args.width_mm:
            output_width, _ = output_mgr.calculate_dimensions_from_mm(
                args.width_mm, 0, args.dpi
            )
        elif args.height_mm:
            _, output_height = output_mgr.calculate_dimensions_from_mm(
                0, args.height_mm, args.dpi
            )
        elif args.width_inches and args.height_inches:
            output_width, output_height = output_mgr.calculate_dimensions_from_physical_size(
                args.width_inches, args.height_inches, args.dpi
            )
        elif args.width_inches:
            output_width, _ = output_mgr.calculate_dimensions_from_physical_size(
                args.width_inches, 0, args.dpi
            )
        elif args.height_inches:
            _, output_height = output_mgr.calculate_dimensions_from_physical_size(
                0, args.height_inches, args.dpi
            )
        elif args.width and args.height:
            output_width = args.width
            output_height = args.height
        elif args.width:
            output_width = args.width
        elif args.height:
            output_height = args.height
        
        # Generate mosaic
        print("Generating mosaic...")
        start_time = time.time()
        
        mosaic_image = generator.generate_mosaic(
            target_image, 
            output_width=output_width, 
            output_height=output_height
        )
        
        generation_time = time.time() - start_time
        
        # Apply final sizing and DPI
        if any([args.width_mm, args.height_mm, args.width_inches, args.height_inches, args.width, args.height]):
            mosaic_image, final_width, final_height, final_dpi = output_mgr.resize_image_with_dpi(
                mosaic_image,
                target_width=args.width,
                target_height=args.height,
                width_inches=args.width_inches,
                height_inches=args.height_inches,
                width_mm=args.width_mm,
                height_mm=args.height_mm,
                dpi=args.dpi
            )
        else:
            final_width, final_height = mosaic_image.size
            final_dpi = args.dpi
        
        # Save the result
        print(f"Saving mosaic to: {output_path}")
        try:
            output_mgr.save_image(
                mosaic_image, 
                output_path, 
                dpi=final_dpi,
                quality=args.quality
            )
        except Exception as e:
            print(f"Error saving image: {e}", file=sys.stderr)
            return 1
        
        # Final statistics
        total_time = time.time() - start_time
        
        if args.verbose or args.stats:
            print(f"\nProcessing Complete!")
            print(f"  Generation time: {generation_time:.1f} seconds")
            print(f"  Total time: {total_time:.1f} seconds")
            print(f"  Output size: {final_width}x{final_height} pixels")
            print(f"  Output DPI: {final_dpi}")
            
            if args.width_inches or args.height_inches or args.width_mm or args.height_mm:
                width_in, height_in = output_mgr.calculate_physical_size_from_dimensions(
                    final_width, final_height, final_dpi
                )
                width_mm, height_mm = output_mgr.calculate_mm_size_from_dimensions(
                    final_width, final_height, final_dpi
                )
                print(f"  Physical size: {width_in:.2f}\" x {height_in:.2f}\" ({width_mm:.1f}mm x {height_mm:.1f}mm)")
            
            # File size
            try:
                file_size = Path(output_path).stat().st_size
                print(f"  File size: {file_size / (1024*1024):.1f} MB")
            except:
                pass
        
        print("Mosaic generation completed successfully!")
        return 0
        
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())