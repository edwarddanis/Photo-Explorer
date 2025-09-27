# Photo Explorer

A Python GUI application for finding and cataloging photos in directories with subdirectory selection capabilities.

## Features

- **GUI Interface**: Easy-to-use tkinter-based interface
- **Directory Browser**: File explorer integration for directory selection
- **Subdirectory Selection**: Choose which subdirectories to search with checkboxes
- **Comprehensive Photo Support**: Searches for all common photo formats (JPG, PNG, GIF, BMP, TIFF, WebP, SVG, RAW, etc.)
- **Results Window**: View found photos in a separate window
- **Export Functionality**: Save photo file paths to a text file
- **Threading**: Non-blocking search to keep GUI responsive

## Requirements

- Python 3.11 or higher
- No external dependencies (uses Python standard library only)

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/yourusername/Photo-Explorer.git
   cd Photo-Explorer
   ```

2. Run the application:
   ```bash
   python main.py
   ```

## Usage

1. **Select Directory**: Click "Browse" to choose the root directory to search
2. **Choose Subdirectories**: Use checkboxes to select which subdirectories to include in the search
3. **Search**: Click "Search Photos" to find all photo files
4. **View Results**: Photos will be displayed in a new window
5. **Export**: Save the list of photo file paths to a text file

## Supported Photo Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- BMP (.bmp)
- TIFF (.tiff, .tif)
- WebP (.webp)
- SVG (.svg)
- RAW formats (.raw, .cr2, .nef, .arw, .dng)

## License

MIT License