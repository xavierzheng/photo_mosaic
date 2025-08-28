import os
from PIL import Image
from pathlib import Path


class OutputManager:
    def __init__(self):
        self.default_dpi = 300
        self.quality_settings = {
            'jpg': 95,
            'jpeg': 95,
            'png': 9,  # PNG compression level
            'tiff': None  # Lossless
        }
    
    def mm_to_inches(self, mm):
        """Convert millimeters to inches (1 inch = 25.4 mm)"""
        return mm / 25.4
    
    def inches_to_mm(self, inches):
        """Convert inches to millimeters (1 inch = 25.4 mm)"""
        return inches * 25.4
    
    def calculate_dimensions_from_physical_size(self, width_inches, height_inches, dpi):
        """Calculate pixel dimensions from physical size and DPI"""
        pixel_width = int(width_inches * dpi)
        pixel_height = int(height_inches * dpi)
        return pixel_width, pixel_height
    
    def calculate_dimensions_from_mm(self, width_mm, height_mm, dpi):
        """Calculate pixel dimensions from millimeter size and DPI"""
        width_inches = self.mm_to_inches(width_mm)
        height_inches = self.mm_to_inches(height_mm)
        return self.calculate_dimensions_from_physical_size(width_inches, height_inches, dpi)
    
    def calculate_physical_size_from_dimensions(self, pixel_width, pixel_height, dpi):
        """Calculate physical size from pixel dimensions and DPI"""
        width_inches = pixel_width / dpi
        height_inches = pixel_height / dpi
        return width_inches, height_inches
    
    def calculate_mm_size_from_dimensions(self, pixel_width, pixel_height, dpi):
        """Calculate millimeter size from pixel dimensions and DPI"""
        width_inches, height_inches = self.calculate_physical_size_from_dimensions(pixel_width, pixel_height, dpi)
        return self.inches_to_mm(width_inches), self.inches_to_mm(height_inches)
    
    def maintain_aspect_ratio(self, original_width, original_height, target_width=None, target_height=None):
        """Calculate dimensions maintaining aspect ratio"""
        aspect_ratio = original_width / original_height
        
        if target_width and target_height:
            # Both specified - choose the constraining dimension
            width_ratio = target_width / original_width
            height_ratio = target_height / original_height
            ratio = min(width_ratio, height_ratio)
            return int(original_width * ratio), int(original_height * ratio)
        elif target_width:
            # Width specified, calculate height
            return target_width, int(target_width / aspect_ratio)
        elif target_height:
            # Height specified, calculate width
            return int(target_height * aspect_ratio), target_height
        else:
            return original_width, original_height
    
    def resize_image_with_dpi(self, image, target_width=None, target_height=None, 
                             width_inches=None, height_inches=None, 
                             width_mm=None, height_mm=None, dpi=None):
        """Resize image with precise size and DPI control"""
        if dpi is None:
            dpi = self.default_dpi
        
        original_width, original_height = image.size
        
        # Calculate target dimensions
        if width_mm or height_mm:
            # Millimeter size specified
            if width_mm and height_mm:
                target_width, target_height = self.calculate_dimensions_from_mm(
                    width_mm, height_mm, dpi
                )
            elif width_mm:
                width_inches = self.mm_to_inches(width_mm)
                target_width = int(width_inches * dpi)
                target_width, target_height = self.maintain_aspect_ratio(
                    original_width, original_height, target_width=target_width
                )
            elif height_mm:
                height_inches = self.mm_to_inches(height_mm)
                target_height = int(height_inches * dpi)
                target_width, target_height = self.maintain_aspect_ratio(
                    original_width, original_height, target_height=target_height
                )
        elif width_inches or height_inches:
            # Physical size specified
            if width_inches and height_inches:
                target_width, target_height = self.calculate_dimensions_from_physical_size(
                    width_inches, height_inches, dpi
                )
            elif width_inches:
                target_width = int(width_inches * dpi)
                target_width, target_height = self.maintain_aspect_ratio(
                    original_width, original_height, target_width=target_width
                )
            elif height_inches:
                target_height = int(height_inches * dpi)
                target_width, target_height = self.maintain_aspect_ratio(
                    original_width, original_height, target_height=target_height
                )
        elif target_width or target_height:
            # Pixel dimensions specified
            target_width, target_height = self.maintain_aspect_ratio(
                original_width, original_height, target_width, target_height
            )
        else:
            # No sizing specified, use original
            target_width, target_height = original_width, original_height
        
        # Resize image
        if (target_width, target_height) != (original_width, original_height):
            image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        return image, target_width, target_height, dpi
    
    def save_image(self, image, output_path, dpi=None, quality=None):
        """Save image with proper DPI metadata and format-specific settings"""
        if dpi is None:
            dpi = self.default_dpi
        
        output_path = Path(output_path)
        file_extension = output_path.suffix.lower().lstrip('.')
        
        # Prepare save parameters
        save_kwargs = {
            'dpi': (dpi, dpi)
        }
        
        # Format-specific settings
        if file_extension in ['jpg', 'jpeg']:
            save_kwargs['format'] = 'JPEG'
            save_kwargs['quality'] = quality or self.quality_settings['jpg']
            save_kwargs['optimize'] = True
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'P'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                image = background
        
        elif file_extension == 'png':
            save_kwargs['format'] = 'PNG'
            save_kwargs['optimize'] = True
            if quality is not None:
                save_kwargs['compress_level'] = min(9, max(0, quality // 10))
            else:
                save_kwargs['compress_level'] = self.quality_settings['png']
        
        elif file_extension in ['tiff', 'tif']:
            save_kwargs['format'] = 'TIFF'
            save_kwargs['compression'] = 'lzw'
        
        else:
            # Default to JPEG for unknown extensions
            save_kwargs['format'] = 'JPEG'
            save_kwargs['quality'] = 95
            if image.mode in ('RGBA', 'P'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                image = background
        
        # Create output directory if needed
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save the image
        image.save(output_path, **save_kwargs)
        
        return str(output_path)
    
    def get_image_info(self, image_path):
        """Get information about an image file"""
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                mode = img.mode
                format_name = img.format
                
                # Try to get DPI
                dpi = img.info.get('dpi', (72, 72))
                if isinstance(dpi, (list, tuple)):
                    dpi = dpi[0]
                
                return {
                    'width': width,
                    'height': height,
                    'mode': mode,
                    'format': format_name,
                    'dpi': dpi,
                    'file_size': os.path.getsize(image_path)
                }
        except Exception as e:
            return {'error': str(e)}
    
    def validate_output_path(self, output_path):
        """Validate output path and create directories if needed"""
        output_path = Path(output_path)
        
        # Check if parent directory exists or can be created
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise ValueError(f"Cannot create output directory: {e}")
        
        # Check if we can write to the location
        if output_path.exists() and not os.access(output_path, os.W_OK):
            raise ValueError(f"Cannot write to output path: {output_path}")
        
        return str(output_path)