import numpy as np
from PIL import Image
from tqdm import tqdm
from color_analyzer import extract_average_color, extract_pixel_data


class MosaicGenerator:
    def __init__(self, tile_database):
        self.tile_db = tile_database
        self.grid_cols = 50
        self.grid_rows = 50
        self.tile_size = (50, 50)
        self.allow_reuse = True
        self.blend_alpha = 0.0  # 0 = full mosaic, 1 = original image
        self.color_method = 'average'
        self.color_space = 'lab'
        
    def set_grid_size(self, cols, rows):
        """Set the grid dimensions for the mosaic"""
        self.grid_cols = cols
        self.grid_rows = rows
    
    def set_tile_size(self, width, height):
        """Set the size of individual tiles in pixels"""
        self.tile_size = (width, height)
    
    def calculate_grid_from_image_size(self, image_width, image_height):
        """Calculate grid size based on desired tile dimensions"""
        self.grid_cols = image_width // self.tile_size[0]
        self.grid_rows = image_height // self.tile_size[1]
        
        # Ensure minimum grid size
        self.grid_cols = max(self.grid_cols, 10)
        self.grid_rows = max(self.grid_rows, 10)
    
    def divide_image_into_regions(self, image):
        """Divide target image into grid regions and extract data for matching"""
        width, height = image.size
        regions = []
        
        tile_width = width // self.grid_cols
        tile_height = height // self.grid_rows
        
        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                left = col * tile_width
                top = row * tile_height
                right = min(left + tile_width, width)
                bottom = min(top + tile_height, height)
                
                # Extract region
                region = image.crop((left, top, right, bottom))
                
                if self.color_method == 'pixel':
                    # Extract pixel data for pixel-level matching - use fixed size to match database
                    region_data = extract_pixel_data(region, size=(50, 50))
                else:
                    # Extract color data for color-based matching
                    region_data = extract_average_color(region).tolist()
                
                regions.append({
                    'position': (left, top, right, bottom),
                    'data': region_data,
                    'row': row,
                    'col': col
                })
        
        return regions
    
    def generate_mosaic(self, target_image, output_width=None, output_height=None):
        """Generate the photo mosaic"""
        if not self.tile_db.tiles:
            raise ValueError("Tile database is empty")
        
        # If specific output dimensions are requested, calculate appropriate tile size
        if output_width is not None and output_height is not None:
            tile_width = output_width // self.grid_cols
            tile_height = output_height // self.grid_rows
            self.tile_size = (tile_width, tile_height)
        elif output_width is not None:
            tile_width = output_width // self.grid_cols
            # Maintain tile aspect ratio
            tile_height = tile_width
            self.tile_size = (tile_width, tile_height)
            output_height = self.grid_rows * tile_height
        elif output_height is not None:
            tile_height = output_height // self.grid_rows
            # Maintain tile aspect ratio
            tile_width = tile_height
            self.tile_size = (tile_width, tile_height)
            output_width = self.grid_cols * tile_width
        else:
            # Use default tile size
            output_width = self.grid_cols * self.tile_size[0]
            output_height = self.grid_rows * self.tile_size[1]
        
        print("Analyzing target image regions...")
        regions = self.divide_image_into_regions(target_image)
        
        # Create output image
        mosaic = Image.new('RGB', (output_width, output_height))
        
        # Track used tiles if reuse is disabled
        used_tiles = set()
        
        print("Generating mosaic...")
        for region in tqdm(regions, desc="Placing tiles"):
            # Find best matching tile
            exclude_paths = used_tiles if not self.allow_reuse else None
            best_tile, distance = self.tile_db.find_best_match(
                region['data'],
                method=self.color_method,
                color_space=self.color_space,
                exclude_paths=exclude_paths
            )
            
            if best_tile is None:
                continue
            
            # Load and resize tile
            tile_img = self.tile_db.get_tile_image(best_tile['path'], self.tile_size)
            if tile_img is None:
                continue
            
            # Calculate position in output mosaic
            left = region['col'] * self.tile_size[0]
            top = region['row'] * self.tile_size[1]
            
            # Ensure tile fits in output bounds
            right = min(left + self.tile_size[0], output_width)
            bottom = min(top + self.tile_size[1], output_height)
            
            # Resize tile if needed to fit exactly
            if (right - left, bottom - top) != self.tile_size:
                tile_img = tile_img.resize((right - left, bottom - top), Image.Resampling.LANCZOS)
            
            # Place tile in mosaic
            mosaic.paste(tile_img, (left, top))
            
            # Track used tile
            if not self.allow_reuse:
                used_tiles.add(best_tile['path'])
        
        # Apply blending if requested
        if self.blend_alpha > 0:
            original_resized = target_image.resize((output_width, output_height), Image.Resampling.LANCZOS)
            mosaic = Image.blend(mosaic, original_resized, self.blend_alpha)
        
        return mosaic
    
    def calculate_optimal_grid_size(self, target_image, max_tiles=2500):
        """Calculate optimal grid size based on image aspect ratio"""
        width, height = target_image.size
        aspect_ratio = width / height
        
        # Calculate grid dimensions maintaining aspect ratio
        total_tiles = min(max_tiles, len(self.tile_db.tiles))
        cols = int(np.sqrt(total_tiles * aspect_ratio))
        rows = int(total_tiles / cols)
        
        return cols, rows
    
    def set_blending(self, alpha):
        """Set alpha blending between original and mosaic (0-1)"""
        self.blend_alpha = max(0.0, min(1.0, alpha))
    
    def set_tile_reuse(self, allow_reuse):
        """Enable/disable tile reuse"""
        self.allow_reuse = allow_reuse
    
    def set_color_method(self, method, color_space='lab'):
        """Set the color matching method and color space"""
        self.color_method = method
        self.color_space = color_space