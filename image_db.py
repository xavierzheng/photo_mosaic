import os
import json
import pickle
from pathlib import Path
from PIL import Image
from tqdm import tqdm
from color_analyzer import analyze_image_colors, color_distance, pixel_distance


class TileDatabase:
    def __init__(self, tiles_folder, cache_dir='cache'):
        self.tiles_folder = Path(tiles_folder)
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        self.tiles = []
        self.tile_colors = {}
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
        
        self.cache_file = self.cache_dir / f'tile_cache_{hash(str(self.tiles_folder))}.pkl'
    
    def _get_image_files(self):
        """Get all supported image files from tiles folder"""
        image_files = []
        for ext in self.supported_formats:
            image_files.extend(self.tiles_folder.glob(f'**/*{ext}'))
            image_files.extend(self.tiles_folder.glob(f'**/*{ext.upper()}'))
        return image_files
    
    def _load_cache(self):
        """Load cached tile analysis if available"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'rb') as f:
                    cache_data = pickle.load(f)
                    self.tile_colors = cache_data.get('tile_colors', {})
                    return cache_data.get('tiles', [])
            except:
                pass
        return []
    
    def _save_cache(self):
        """Save tile analysis to cache"""
        cache_data = {
            'tiles': self.tiles,
            'tile_colors': self.tile_colors
        }
        with open(self.cache_file, 'wb') as f:
            pickle.dump(cache_data, f)
    
    def _analyze_tile(self, tile_path):
        """Analyze a single tile image"""
        try:
            with Image.open(tile_path) as img:
                # Resize for consistent processing
                img.thumbnail((150, 150), Image.Resampling.LANCZOS)
                colors = analyze_image_colors(img)
                return colors
        except Exception as e:
            print(f"Error analyzing {tile_path}: {e}")
            return None
    
    def build_database(self):
        """Build the tile database with color analysis"""
        print(f"Building tile database from {self.tiles_folder}...")
        
        # Load existing cache
        cached_tiles = self._load_cache()
        existing_paths = {tile['path'] for tile in cached_tiles}
        
        # Get all image files
        image_files = self._get_image_files()
        new_files = [f for f in image_files if str(f) not in existing_paths]
        
        print(f"Found {len(image_files)} total images, {len(new_files)} new images to analyze")
        
        # Start with cached tiles
        self.tiles = cached_tiles
        
        # Analyze new files
        if new_files:
            for tile_path in tqdm(new_files, desc="Analyzing tiles"):
                colors = self._analyze_tile(tile_path)
                if colors:
                    tile_info = {
                        'path': str(tile_path),
                        'colors': colors
                    }
                    self.tiles.append(tile_info)
                    self.tile_colors[str(tile_path)] = colors
        
        # Update tile_colors dict for all tiles
        for tile in self.tiles:
            if tile['path'] not in self.tile_colors:
                self.tile_colors[tile['path']] = tile['colors']
        
        # Save cache
        self._save_cache()
        print(f"Database built with {len(self.tiles)} tiles")
    
    def find_best_match(self, target_data, method='average', color_space='lab', exclude_paths=None):
        """Find the best matching tile for target data (color or pixel data)"""
        if not self.tiles:
            raise ValueError("Tile database is empty. Call build_database() first.")
        
        exclude_paths = exclude_paths or set()
        best_tile = None
        min_distance = float('inf')
        
        for tile in self.tiles:
            if tile['path'] in exclude_paths:
                continue
            
            if method == 'pixel':
                # Pixel-level matching for traditional photomosaic style
                tile_pixels = tile['colors']['pixel_data']
                distance = pixel_distance(target_data, tile_pixels)
            else:
                # Color-based matching (original methods)
                tile_color = tile['colors'][method]
                distance = color_distance(target_data, tile_color, color_space)
            
            if distance < min_distance:
                min_distance = distance
                best_tile = tile
        
        return best_tile, min_distance
    
    def get_tile_image(self, tile_path, size=None):
        """Load and optionally resize a tile image"""
        try:
            img = Image.open(tile_path)
            if size:
                img = img.resize(size, Image.Resampling.LANCZOS)
            return img
        except Exception as e:
            print(f"Error loading tile {tile_path}: {e}")
            return None
    
    def get_stats(self):
        """Get database statistics"""
        return {
            'total_tiles': len(self.tiles),
            'cache_file': str(self.cache_file),
            'tiles_folder': str(self.tiles_folder)
        }