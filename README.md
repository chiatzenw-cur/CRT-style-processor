# CRT Synthwave Style Processor / 赛博朋克复古滤镜处理器

[English](#english) | [中文](#中文)

---

## English

A powerful Python image processing tool that transforms modern photos into retro CRT/synthwave style artwork with vintage terminal aesthetics and cyberpunk vibes.

### ✨ Features

- **🎮 Authentic CRT Effects**: Scanlines, chromatic aberration, and phosphor glow
- **🌃 Synthwave Grading**: Green-tinted color palette with enhanced contrast
- **📺 Vintage Terminal Look**: Radial blur, vignetting, and CRT bezel simulation  
- **⚡ Batch Processing**: Process single files or entire directories
- **🎯 Customizable**: 15+ adjustable parameters for fine-tuning
- **🎲 Deterministic**: Reproducible results with seed-based randomization
- **🖼️ Format Support**: JPEG, PNG, WebP, BMP, TIFF input formats
- **🏷️ Optional Watermarking**: PNG stamp with glow effects

### 🎨 Effect Pipeline (11 Stages)

1. **Resize/Canvas Fit** - Smart aspect-ratio preservation
2. **Color Grading** - Green bias, contrast boost, gamma correction  
3. **Film Grain** - Gaussian noise simulation
4. **Radial Blur** - Center-weighted bloom effect
5. **Vignette** - Corner darkening
6. **CRT Scanlines** - Horizontal line pattern
7. **Chromatic Aberration** - R/B channel displacement
8. **Stamp Overlay** - Optional logo with glow
9. **CRT Bezel** - Multi-layer border fade
10. **JPEG Compression** - Vintage artifact simulation
11. **Final Grain** - Finishing texture pass

### 📸 Before & After Comparison

| Original | Default Style | Heavy Effects |
|:--------:|:-------------:|:-------------:|
| ![Original Photo](photo.webp) | ![Processed Result](result.jpg) | ![Heavy Effects](result_heavy.jpg) |
| Modern digital photo | Retro CRT terminal aesthetic | Enhanced cyberpunk look |

**Processing applied**: 
- **Default**: Standard settings with green bias, scanlines, chromatic aberration, vignette, and film grain
- **Heavy**: Enhanced effects (`--green_bias 30 --grain 0.08 --vignette 1.2 --seed 42`) for stronger cyberpunk aesthetic

### 🚀 Installation

```bash
# Install dependencies
pip install pillow opencv-python numpy

# Download the script
curl -O https://raw.githubusercontent.com/yourusername/crt-synth-style/main/crt_synth_style.py
```

### 💻 Usage Examples

#### Single Image Processing
```bash
# Basic processing with defaults
python crt_synth_style.py --in photo.jpg --out result.jpg

# Custom size and enhanced effects  
python crt_synth_style.py --in photo.webp --out styled.jpg --size 1920x1080 --grain 0.08 --vignette 1.2

# With logo stamp
python crt_synth_style.py --in image.png --out branded.jpg --stamp logo.png --stamp_scale 0.4
```

#### Batch Directory Processing
```bash
# Process all images in folder
python crt_synth_style.py --in_dir ./photos --out_dir ./processed

# Batch with custom settings
python crt_synth_style.py --in_dir ./input --out_dir ./output --size 1200x450 --green_bias 25 --seed 42
```

### ⚙️ Parameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `--size` | Original | WxH | Output dimensions |
| `--green_bias` | 20.0 | 0-50 | Green channel boost |
| `--contrast` | 1.08 | 0.8-1.3 | Contrast multiplier |
| `--gamma` | 0.95 | 0.7-1.2 | Gamma correction |
| `--grain` | 0.04 | 0.0-0.2 | Film grain strength |
| `--radial_blur` | 3 | 0-6 | Bloom blur radius |
| `--vignette` | 0.65 | 0.0-1.5 | Corner darkening |
| `--scan_gap` | 3 | 1+ | Scanline spacing |
| `--scan_alpha` | 70 | 0-255 | Scanline intensity |
| `--aberration_px` | 2 | 0+ | RGB shift amount |
| `--bezel_thickness` | 14 | 0+ | Border thickness |
| `--jpeg_quality` | 42 | 1-100 | Compression level |
| `--seed` | None | Any | Random seed |

### 📋 Requirements

- Python 3.7+
- Pillow (PIL)
- OpenCV (`opencv-python`) 
- NumPy

---

## 中文

一个功能强大的 Python 图像处理工具，可将现代照片转换为具有复古终端美学和赛博朋克氛围的 CRT/合成波风格艺术作品。

### ✨ 功能特色

- **🎮 真实 CRT 效果**：扫描线、色差和荧光屏光晕
- **🌃 合成波调色**：绿色色调配色方案，增强对比度
- **📺 复古终端外观**：径向模糊、暗角和 CRT 边框模拟
- **⚡ 批量处理**：支持单文件或整个目录处理
- **🎯 高度可定制**：15+ 个可调参数进行精细调整
- **🎲 确定性结果**：基于种子的随机化，结果可重现
- **🖼️ 格式支持**：支持 JPEG、PNG、WebP、BMP、TIFF 输入格式
- **🏷️ 可选水印**：支持带发光效果的 PNG 印章

### 🎨 效果流水线（11 个阶段）

1. **尺寸调整/画布适配** - 智能纵横比保持
2. **色彩分级** - 绿色偏移、对比度提升、伽马校正
3. **胶片颗粒** - 高斯噪声模拟
4. **径向模糊** - 中心加权光晕效果
5. **暗角效果** - 角落变暗
6. **CRT 扫描线** - 水平线条图案
7. **色差** - 红蓝通道位移
8. **印章叠加** - 可选带发光的标志
9. **CRT 边框** - 多层边框淡出
10. **JPEG 压缩** - 复古压缩痕迹模拟
11. **最终颗粒** - 完成纹理处理

### 📸 处理前后对比

| 原图 | 默认风格 | 重度效果 |
|:----:|:--------:|:--------:|
| ![原始照片](photo.webp) | ![处理结果](result.jpg) | ![重度效果](result_heavy.jpg) |
| 现代数字照片 | 复古 CRT 终端美学 | 增强赛博朋克外观 |

**应用处理**：
- **默认**：标准设置，包含绿色偏移、扫描线、色差、暗角和胶片颗粒
- **重度**：增强效果 (`--green_bias 30 --grain 0.08 --vignette 1.2 --seed 42`) 打造更强烈的赛博朋克美学

### 🚀 安装

```bash
# 安装依赖
pip install pillow opencv-python numpy

# 下载脚本
curl -O https://raw.githubusercontent.com/yourusername/crt-synth-style/main/crt_synth_style.py
```

### 💻 使用示例

#### 单张图片处理
```bash
# 使用默认设置进行基础处理
python crt_synth_style.py --in photo.jpg --out result.jpg

# 自定义尺寸和增强效果
python crt_synth_style.py --in photo.webp --out styled.jpg --size 1920x1080 --grain 0.08 --vignette 1.2

# 添加标志印章
python crt_synth_style.py --in image.png --out branded.jpg --stamp logo.png --stamp_scale 0.4
```

#### 批量目录处理
```bash
# 处理文件夹中的所有图片
python crt_synth_style.py --in_dir ./photos --out_dir ./processed

# 使用自定义设置进行批量处理
python crt_synth_style.py --in_dir ./input --out_dir ./output --size 1200x450 --green_bias 25 --seed 42
```

### ⚙️ 参数设置

| 参数 | 默认值 | 范围 | 说明 |
|------|-------|------|------|
| `--size` | 原始 | 宽x高 | 输出尺寸 |
| `--green_bias` | 20.0 | 0-50 | 绿色通道增强 |
| `--contrast` | 1.08 | 0.8-1.3 | 对比度倍数 |
| `--gamma` | 0.95 | 0.7-1.2 | 伽马校正 |
| `--grain` | 0.04 | 0.0-0.2 | 胶片颗粒强度 |
| `--radial_blur` | 3 | 0-6 | 光晕模糊半径 |
| `--vignette` | 0.65 | 0.0-1.5 | 暗角强度 |
| `--scan_gap` | 3 | 1+ | 扫描线间距 |
| `--scan_alpha` | 70 | 0-255 | 扫描线强度 |
| `--aberration_px` | 2 | 0+ | RGB 位移量 |
| `--bezel_thickness` | 14 | 0+ | 边框厚度 |
| `--jpeg_quality` | 42 | 1-100 | 压缩等级 |
| `--seed` | 无 | 任意 | 随机种子 |

### 📋 系统要求

- Python 3.7+
- Pillow (PIL)
- OpenCV (`opencv-python`)
- NumPy

### 🎯 最佳实践

- **肖像照片**：降低 `--grain` 到 0.02，增加 `--green_bias` 到 25
- **风景照片**：增加 `--vignette` 到 1.0，使用 `--radial_blur` 4-5
- **文本/截图**：减少 `--aberration_px` 到 1，降低 `--jpeg_quality` 到 60
- **批量处理**：使用 `--seed` 确保一致的随机效果

### 📄 许可证

MIT License - 可自由使用、修改和分发。

### 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

*让现代照片重现 80 年代终端屏幕的复古魅力* ✨