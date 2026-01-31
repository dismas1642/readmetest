# macOS Desktop Image Organizer

An AI-powered Python script that automatically organizes screenshots and images on your macOS desktop using Claude's vision capabilities.

## Features

- 🔍 **Intelligent Image Analysis**: Uses Claude AI to understand image content
- 📁 **Smart Organization**: Automatically categorizes images into appropriate folders
- 🏷️ **Descriptive Naming**: Renames files with descriptive names and dates
- 🖼️ **Manual Review**: Prompts for confirmation when AI is uncertain
- 📊 **Clear Logging**: See exactly what's happening at each step
- 🛡️ **Safe Operation**: Only processes loose files on desktop, skips already organized images

## Requirements

- Python 3.7 or higher
- macOS (uses `~/Desktop` path)
- Anthropic API key

## Installation

1. Clone this repository or download the script:
```bash
git clone <repository-url>
cd <repository-directory>
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your Anthropic API key:
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

Add this to your `~/.zshrc` or `~/.bash_profile` to make it permanent:
```bash
echo "export ANTHROPIC_API_KEY='your-api-key-here'" >> ~/.zshrc
source ~/.zshrc
```

## Usage

### Basic Usage

Simply run the script:
```bash
python organize_desktop_images.py
```

The script will:
1. Scan your desktop for image files (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`)
2. Show you a preview of files to be organized
3. Ask for confirmation before proceeding
4. Analyze each image and move it to the appropriate folder
5. Rename files with descriptive names and dates

### Target Folders

Images will be organized into these folders on your desktop:

- **Admin** - Administrative documents, forms, HR stuff
- **Goodfit general** - General information about Goodfit company
- **Active deals** - Sales deals in progress, proposals, quotes
- **Product knowledge** - Product specs, features, documentation
- **Sales resources** - Sales templates, playbooks, training materials
- **Onboarding** - New hire materials, onboarding checklists
- **Performance** - Metrics, dashboards, performance reviews
- **Personal dev** - Personal development, learning, courses
- **Misc** - Everything else that doesn't fit above categories

### File Naming Convention

Files are renamed to: `descriptive-name_YYYY-MM-DD.ext`

Examples:
- `screenshot-2024-01-15.png` → `sales-pipeline-dashboard_2026-01-31.png`
- `IMG_1234.jpg` → `product-feature-mockup_2026-01-31.jpg`

### Manual Selection

When the AI is uncertain about categorization (low confidence), it will:
1. Show you the filename and location
2. Provide instructions to open the image
3. Prompt you to select the correct folder
4. Allow you to skip the file if needed

Example:
```
Manual selection needed for: screenshot-123.png
============================================================

Image location: /Users/yourname/Desktop/screenshot-123.png

To view the image, open it with:
  open '/Users/yourname/Desktop/screenshot-123.png'

Available folders:
  1. Admin
  2. Goodfit general
  3. Active deals
  4. Product knowledge
  5. Sales resources
  6. Onboarding
  7. Performance
  8. Personal dev
  9. Misc

Select folder number (or 'skip' to skip this file):
```

## Configuration

You can easily modify the script behavior by editing these variables at the top of `organize_desktop_images.py`:

```python
# Change supported image formats
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}

# Modify target folders
TARGET_FOLDERS = [
    "Admin",
    "Goodfit general",
    # ... add or remove folders here
]

# Adjust Claude model (for different speed/cost tradeoffs)
MODEL_NAME = "claude-3-5-sonnet-20241022"
```

## Example Output

```
============================================================
macOS Desktop Image Organizer
============================================================

2026-01-31 10:15:23 - INFO - Scanning desktop: /Users/yourname/Desktop
2026-01-31 10:15:23 - INFO - Found 15 image files to organize

Found 15 images to organize:
  - screenshot-1.png
  - IMG_2345.jpg
  - photo.png
  ... and 12 more

Proceed with organization? (yes/no): yes

[1/15] Processing: screenshot-1.png
------------------------------------------------------------
2026-01-31 10:15:25 - INFO - Analyzing image: screenshot-1.png
2026-01-31 10:15:27 - INFO -   Suggested folder: Performance
2026-01-31 10:15:27 - INFO -   Description: q4-sales-metrics
2026-01-31 10:15:27 - INFO -   Confidence: high
2026-01-31 10:15:27 - INFO - ✓ Moved to: /Users/yourname/Desktop/Performance/q4-sales-metrics_2026-01-31.png

...

============================================================
Organization Complete
============================================================
Successfully organized: 14
Failed/Skipped: 1
Total: 15
```

## Troubleshooting

### API Key Not Found
```
Error: ANTHROPIC_API_KEY environment variable not set
```
**Solution**: Set your API key as shown in the Installation section.

### Desktop Not Found
```
Error: Desktop path does not exist: /Users/yourname/Desktop
```
**Solution**: This script is designed for macOS. Ensure you're running it on macOS with a standard Desktop folder.

### Permission Denied
```
Error: Permission denied when moving file
```
**Solution**: Ensure the script has permission to read/write files on your desktop. You may need to grant terminal permissions in System Preferences > Security & Privacy > Privacy > Files and Folders.

### Rate Limiting
If you have many images, you might hit API rate limits. The script processes images sequentially to help with this, but you can:
- Process in smaller batches
- Add delays between API calls (modify the script)
- Upgrade your Anthropic API tier

## Cost Considerations

This script uses the Claude API which has associated costs:
- Each image analysis uses Claude's vision capabilities
- Costs vary based on image size and model used
- Current model: `claude-3-5-sonnet-20241022`

Estimate: ~$0.01-0.03 per image (varies with image complexity)

For 50 images, expect approximately $0.50-1.50 in API costs.

## Safety Features

- **Read-only scan**: Only examines files directly on desktop, not in subdirectories
- **Confirmation required**: Asks before processing files
- **Skip already organized**: Won't re-process files already in target folders
- **Unique filenames**: Automatically handles name conflicts by adding counters
- **Manual override**: Low-confidence decisions require manual approval

## Customization Ideas

Here are some ways you can extend this script:

1. **Add more folder categories**: Edit the `TARGET_FOLDERS` list
2. **Change file naming**: Modify the `organize_image()` function
3. **Process other file types**: Add extensions to `IMAGE_EXTENSIONS`
4. **Add archive mode**: Instead of moving, copy files to organized folders
5. **Batch processing**: Add support for processing multiple desktops
6. **Dry run mode**: Test organization without actually moving files

## License

MIT License - feel free to modify and use as needed.

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the code comments in `organize_desktop_images.py`
3. Open an issue in this repository

## Acknowledgments

Built with:
- [Anthropic Claude API](https://www.anthropic.com/api) - AI vision and analysis
- Python 3 - Core functionality
