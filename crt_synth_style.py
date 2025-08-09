#!/usr/bin/env python3
"""
CRT Synthwave Style Image Processor

Applies retro CRT/synthwave grading to images without text overlays.
Supports single file or batch directory processing.

Author: Expert Python Image Processing Engineer
"""

import argparse
import sys
from pathlib import Path
from typing import Tuple, Optional, List
import io

import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import cv2


def parse_size(size_str: str) -> Tuple[int, int]:
    """Parse size string like '1200x450' into (width, height) tuple."""
    try:
        parts = size_str.lower().split('x')
        if len(parts) != 2:
            raise ValueError
        width, height = int(parts[0]), int(parts[1])
        if width <= 0 or height <= 0:
            raise ValueError
        return width, height
    except (ValueError, IndexError):
        raise argparse.ArgumentTypeError(f"Invalid size format: {size_str}. Use WIDTHxHEIGHT (e.g., 1200x450)")


def resize_with_fit(img: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
    """Resize image to fit target size while maintaining aspect ratio, then canvas fit."""
    target_w, target_h = target_size
    original_w, original_h = img.size
    
    # Calculate scaling to fit within target dimensions
    scale_w = target_w / original_w
    scale_h = target_h / original_h
    scale = min(scale_w, scale_h)
    
    # Resize maintaining aspect ratio
    new_w = int(original_w * scale)
    new_h = int(original_h * scale)
    img_resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # Create canvas and center the image
    canvas = Image.new('RGB', target_size, (0, 0, 0))
    x_offset = (target_w - new_w) // 2
    y_offset = (target_h - new_h) // 2
    canvas.paste(img_resized, (x_offset, y_offset))
    
    return canvas


def apply_color_grade(img: Image.Image, green_bias: float, contrast: float, gamma: float) -> Image.Image:
    """Apply CRT-style color grading with green bias, contrast, and gamma adjustment."""
    # Convert to numpy array for channel manipulation
    img_array = np.array(img, dtype=np.float32)
    
    # Apply green bias
    img_array[:, :, 1] = np.clip(img_array[:, :, 1] + green_bias, 0, 255)
    
    # Convert back to PIL for contrast and gamma
    img_graded = Image.fromarray(img_array.astype(np.uint8))
    
    # Apply contrast
    enhancer = ImageEnhance.Contrast(img_graded)
    img_graded = enhancer.enhance(contrast)
    
    # Apply gamma correction
    img_array = np.array(img_graded, dtype=np.float32) / 255.0
    img_array = np.power(img_array, gamma)
    img_array = (img_array * 255).astype(np.uint8)
    
    return Image.fromarray(img_array)


def add_film_grain(img: Image.Image, grain_strength: float, seed: Optional[int] = None) -> Image.Image:
    """Add film grain using Gaussian noise."""
    if grain_strength <= 0:
        return img
    
    if seed is not None:
        np.random.seed(seed)
    
    img_array = np.array(img, dtype=np.float32)
    height, width = img_array.shape[:2]
    
    # Generate Gaussian noise
    noise = np.random.normal(0, grain_strength * 255, (height, width, 3))
    
    # Add noise to image
    img_array += noise
    img_array = np.clip(img_array, 0, 255)
    
    return Image.fromarray(img_array.astype(np.uint8))


def apply_radial_blur(img: Image.Image, blur_radius: int) -> Image.Image:
    """Apply light radial blur for bloom effect."""
    if blur_radius <= 0:
        return img
    
    # Convert to OpenCV format
    img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    height, width = img_cv.shape[:2]
    
    # Create radial mask
    center_x, center_y = width // 2, height // 2
    y, x = np.ogrid[:height, :width]
    dist_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
    max_dist = np.sqrt(center_x**2 + center_y**2)
    radial_mask = dist_from_center / max_dist
    
    # Apply varying blur based on distance from center
    blurred = cv2.GaussianBlur(img_cv, (blur_radius*2+1, blur_radius*2+1), 0)
    
    # Blend original and blurred based on radial mask
    radial_mask = np.stack([radial_mask] * 3, axis=2)
    result = img_cv * (1 - radial_mask * 0.3) + blurred * (radial_mask * 0.3)
    
    # Convert back to PIL
    result_bgr = np.clip(result, 0, 255).astype(np.uint8)
    result_rgb = cv2.cvtColor(result_bgr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(result_rgb)


def apply_vignette(img: Image.Image, vignette_strength: float) -> Image.Image:
    """Apply radial vignette effect."""
    if vignette_strength <= 0:
        return img
    
    img_array = np.array(img, dtype=np.float32)
    height, width = img_array.shape[:2]
    
    # Create vignette mask
    center_x, center_y = width / 2, height / 2
    y, x = np.ogrid[:height, :width]
    dist_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
    max_dist = np.sqrt(center_x**2 + center_y**2)
    
    # Normalize and apply vignette curve
    normalized_dist = dist_from_center / max_dist
    vignette_mask = 1 - (normalized_dist * vignette_strength)
    vignette_mask = np.clip(vignette_mask, 0, 1)
    
    # Apply vignette
    vignette_mask = np.stack([vignette_mask] * 3, axis=2)
    img_array *= vignette_mask
    
    return Image.fromarray(img_array.astype(np.uint8))


def add_scanlines(img: Image.Image, scan_gap: int, scan_alpha: int) -> Image.Image:
    """Add CRT scanlines effect."""
    if scan_gap <= 0 or scan_alpha <= 0:
        return img
    
    img_array = np.array(img, dtype=np.float32)
    height, width = img_array.shape[:2]
    
    # Create scanline pattern
    for y in range(0, height, scan_gap + 1):
        if y < height:
            # Darken the scanline
            alpha_factor = 1.0 - (scan_alpha / 255.0)
            img_array[y, :] *= alpha_factor
    
    return Image.fromarray(img_array.astype(np.uint8))


def apply_chromatic_aberration(img: Image.Image, aberration_px: int) -> Image.Image:
    """Apply chromatic aberration by shifting R and B channels."""
    if aberration_px <= 0:
        return img
    
    img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    b, g, r = cv2.split(img_cv)
    
    # Shift red channel left, blue channel right
    r_shifted = np.roll(r, -aberration_px, axis=1)
    b_shifted = np.roll(b, aberration_px, axis=1)
    
    # Merge channels back
    result = cv2.merge([b_shifted, g, r_shifted])
    result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
    
    return Image.fromarray(result_rgb)


def add_stamp(img: Image.Image, stamp_path: Path, stamp_scale: float) -> Image.Image:
    """Add optional stamp with glow effect at bottom-right."""
    try:
        stamp = Image.open(stamp_path).convert('RGBA')
        
        # Scale stamp relative to output height
        target_height = int(img.height * stamp_scale)
        aspect_ratio = stamp.width / stamp.height
        target_width = int(target_height * aspect_ratio)
        stamp = stamp.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        # Create glow effect
        glow = stamp.copy()
        glow = glow.filter(ImageFilter.GaussianBlur(radius=3))
        enhancer = ImageEnhance.Brightness(glow)
        glow = enhancer.enhance(1.5)
        
        # Position at bottom-right with margin
        margin = 24
        x = img.width - stamp.width - margin
        y = img.height - stamp.height - margin
        
        # Composite glow first, then stamp
        img_rgba = img.convert('RGBA')
        img_rgba.paste(glow, (x-2, y-2), glow)
        img_rgba.paste(stamp, (x, y), stamp)
        
        return img_rgba.convert('RGB')
    
    except Exception as e:
        print(f"Warning: Could not apply stamp from {stamp_path}: {e}")
        return img


def add_bezel(img: Image.Image, bezel_thickness: int, bezel_alpha: int) -> Image.Image:
    """Add CRT bezel/border effect."""
    if bezel_thickness <= 0 or bezel_alpha <= 0:
        return img
    
    img_array = np.array(img, dtype=np.float32)
    height, width = img_array.shape[:2]
    
    # Create bezel mask
    mask = np.ones((height, width), dtype=np.float32)
    
    for i in range(bezel_thickness):
        alpha_factor = 1.0 - (bezel_alpha / 255.0) * (1.0 - i / bezel_thickness)
        
        # Top and bottom borders
        if i < height:
            mask[i, :] *= alpha_factor
            mask[height-1-i, :] *= alpha_factor
        
        # Left and right borders
        if i < width:
            mask[:, i] *= alpha_factor
            mask[:, width-1-i] *= alpha_factor
    
    # Apply bezel mask
    mask = np.stack([mask] * 3, axis=2)
    img_array *= mask
    
    return Image.fromarray(img_array.astype(np.uint8))


def jpeg_roundtrip(img: Image.Image, quality: int) -> Image.Image:
    """Apply JPEG compression artifacts."""
    if quality >= 100:
        return img
    
    # Save to bytes buffer as JPEG and reload
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=quality)
    buffer.seek(0)
    return Image.open(buffer)


def apply_crt_synth(
    img: Image.Image,
    size: Optional[Tuple[int, int]] = None,
    green_bias: float = 20.0,
    contrast: float = 1.08,
    gamma: float = 0.95,
    grain: float = 0.04,
    radial_blur: int = 3,
    vignette: float = 0.65,
    scan_gap: int = 3,
    scan_alpha: int = 70,
    aberration_px: int = 2,
    stamp_path: Optional[Path] = None,
    stamp_scale: float = 0.35,
    bezel_thickness: int = 14,
    bezel_alpha: int = 110,
    jpeg_quality: int = 42,
    final_grain: float = 0.02,
    seed: Optional[int] = None,
    **kwargs
) -> Image.Image:
    """
    Apply complete CRT/synthwave grading effect stack.
    
    Args:
        img: Input PIL Image
        size: Optional target size as (width, height)
        green_bias: Green channel bias (0-50)
        contrast: Contrast multiplier (0.8-1.3)
        gamma: Gamma correction (0.7-1.2)
        grain: Film grain strength (0.0-0.2)
        radial_blur: Radial blur radius (0-6)
        vignette: Vignette strength (0.0-1.5)
        scan_gap: Scanline gap in pixels
        scan_alpha: Scanline darkness (0-255)
        aberration_px: Chromatic aberration shift
        stamp_path: Optional stamp PNG path
        stamp_scale: Stamp scale relative to height (0.1-0.6)
        bezel_thickness: CRT bezel thickness
        bezel_alpha: Bezel darkness (0-255)
        jpeg_quality: JPEG compression quality (1-100)
        final_grain: Final grain pass strength
        seed: Random seed for reproducibility
    
    Returns:
        Processed PIL Image
    """
    result = img.copy()
    
    # 1. Resize/canvas fit
    if size is not None:
        result = resize_with_fit(result, size)
    
    # 2. Color grading
    result = apply_color_grade(result, green_bias, contrast, gamma)
    
    # 3. Film grain
    result = add_film_grain(result, grain, seed)
    
    # 4. Radial blur
    result = apply_radial_blur(result, radial_blur)
    
    # 5. Vignette
    result = apply_vignette(result, vignette)
    
    # 6. Scanlines
    result = add_scanlines(result, scan_gap, scan_alpha)
    
    # 7. Chromatic aberration
    result = apply_chromatic_aberration(result, aberration_px)
    
    # 8. Optional stamp
    if stamp_path and stamp_path.exists():
        result = add_stamp(result, stamp_path, stamp_scale)
    
    # 9. CRT bezel
    result = add_bezel(result, bezel_thickness, bezel_alpha)
    
    # 10. JPEG compression
    result = jpeg_roundtrip(result, jpeg_quality)
    
    # 11. Final grain pass
    result = add_film_grain(result, final_grain, seed)
    
    return result


def process_file(in_path: Path, out_path: Path, **kwargs) -> bool:
    """
    Process a single image file.
    
    Args:
        in_path: Input image file path
        out_path: Output image file path
        **kwargs: Parameters for apply_crt_synth
    
    Returns:
        True if successful, False otherwise
    """
    try:
        with Image.open(in_path) as img:
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Apply effects
            result = apply_crt_synth(img, **kwargs)
            
            # Ensure output directory exists
            out_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save result
            result.save(out_path, 'JPEG', quality=95)
            return True
            
    except Exception as e:
        print(f"Error processing {in_path}: {e}")
        return False


def is_image_file(path: Path) -> bool:
    """Check if file is a supported image format."""
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}
    return path.suffix.lower() in image_extensions


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Apply retro CRT/synthwave grading to images",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    # Input/Output
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--in', dest='input_file', type=Path,
                           help='Input image file')
    input_group.add_argument('--in_dir', dest='input_dir', type=Path,
                           help='Input directory for batch processing')
    
    output_group = parser.add_mutually_exclusive_group(required=True)
    output_group.add_argument('--out', dest='output_file', type=Path,
                            help='Output image file (for single file mode)')
    output_group.add_argument('--out_dir', dest='output_dir', type=Path,
                            help='Output directory (for batch mode)')
    
    # Size and stamp
    parser.add_argument('--size', type=parse_size, default=None,
                       help='Output size as WIDTHxHEIGHT (e.g., 1200x450). If omitted, keep original size')
    parser.add_argument('--stamp', type=Path, default=None,
                       help='Optional stamp PNG file to add at bottom-right')
    parser.add_argument('--stamp_scale', type=float, default=0.35,
                       help='Stamp scale relative to image height (0.1-0.6)')
    
    # Effect parameters
    parser.add_argument('--green_bias', type=float, default=20.0,
                       help='Green channel bias (0-50)')
    parser.add_argument('--contrast', type=float, default=1.08,
                       help='Contrast multiplier (0.8-1.3)')
    parser.add_argument('--gamma', type=float, default=0.95,
                       help='Gamma correction (0.7-1.2)')
    parser.add_argument('--grain', type=float, default=0.04,
                       help='Film grain strength (0.0-0.2)')
    parser.add_argument('--radial_blur', type=int, default=3,
                       help='Radial blur radius (0-6)')
    parser.add_argument('--vignette', type=float, default=0.65,
                       help='Vignette strength (0.0-1.5)')
    parser.add_argument('--scan_gap', type=int, default=3,
                       help='Scanline gap in pixels')
    parser.add_argument('--scan_alpha', type=int, default=70,
                       help='Scanline darkness (0-255)')
    parser.add_argument('--aberration_px', type=int, default=2,
                       help='Chromatic aberration shift in pixels')
    parser.add_argument('--bezel_thickness', type=int, default=14,
                       help='CRT bezel thickness')
    parser.add_argument('--bezel_alpha', type=int, default=110,
                       help='Bezel darkness (0-255)')
    parser.add_argument('--jpeg_quality', type=int, default=42,
                       help='JPEG compression quality (1-100)')
    parser.add_argument('--final_grain', type=float, default=0.02,
                       help='Final grain pass strength (0.0-0.2)')
    parser.add_argument('--seed', type=int, default=None,
                       help='Random seed for reproducible grain')
    
    args = parser.parse_args()
    
    # Validate input/output combinations
    if args.input_file and not args.output_file:
        parser.error("Single file mode requires --out")
    if args.input_dir and not args.output_dir:
        parser.error("Batch mode requires --out_dir")
    if args.output_file and not args.input_file:
        parser.error("--out can only be used with --in")
    if args.output_dir and not args.input_dir:
        parser.error("--out_dir can only be used with --in_dir")
    
    # Prepare effect parameters
    effect_params = {
        'size': args.size,
        'green_bias': args.green_bias,
        'contrast': args.contrast,
        'gamma': args.gamma,
        'grain': args.grain,
        'radial_blur': args.radial_blur,
        'vignette': args.vignette,
        'scan_gap': args.scan_gap,
        'scan_alpha': args.scan_alpha,
        'aberration_px': args.aberration_px,
        'stamp_path': args.stamp,
        'stamp_scale': args.stamp_scale,
        'bezel_thickness': args.bezel_thickness,
        'bezel_alpha': args.bezel_alpha,
        'jpeg_quality': args.jpeg_quality,
        'final_grain': args.final_grain,
        'seed': args.seed,
    }
    
    # Process files
    if args.input_file:
        # Single file mode
        if not args.input_file.exists():
            print(f"Error: Input file {args.input_file} does not exist")
            sys.exit(1)
        
        if not is_image_file(args.input_file):
            print(f"Error: {args.input_file} is not a supported image format")
            sys.exit(1)
        
        success = process_file(args.input_file, args.output_file, **effect_params)
        if success:
            print(f"Processed: {args.input_file} -> {args.output_file}")
        else:
            sys.exit(1)
    
    else:
        # Batch mode
        if not args.input_dir.exists() or not args.input_dir.is_dir():
            print(f"Error: Input directory {args.input_dir} does not exist or is not a directory")
            sys.exit(1)
        
        # Find all image files
        image_files = [f for f in args.input_dir.rglob('*') if f.is_file() and is_image_file(f)]
        
        if not image_files:
            print(f"No image files found in {args.input_dir}")
            sys.exit(1)
        
        print(f"Found {len(image_files)} image files to process...")
        
        # Process each file
        successful = 0
        for i, input_file in enumerate(image_files, 1):
            # Preserve directory structure
            rel_path = input_file.relative_to(args.input_dir)
            output_file = args.output_dir / rel_path.with_suffix('.jpg')
            
            print(f"[{i}/{len(image_files)}] Processing {input_file.name}...", end=' ')
            
            if process_file(input_file, output_file, **effect_params):
                print("✓")
                successful += 1
            else:
                print("✗")
        
        print(f"\nCompleted: {successful}/{len(image_files)} files processed successfully")
        
        if successful == 0:
            sys.exit(1)


if __name__ == '__main__':
    main()