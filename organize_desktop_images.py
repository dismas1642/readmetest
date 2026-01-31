#!/usr/bin/env python3
"""
macOS Desktop Image Organizer

This script scans your macOS desktop for image files, uses Claude AI to analyze
their content, and automatically organizes them into appropriate folders with
descriptive filenames.

Author: Claude
Date: 2026-01-31
"""

import os
import sys
import base64
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Tuple
import anthropic


# Configuration
DESKTOP_PATH = Path.home() / "Desktop"
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}
TARGET_FOLDERS = [
    "Admin",
    "Goodfit general",
    "Active deals",
    "Product knowledge",
    "Sales resources",
    "Onboarding",
    "Performance",
    "Personal dev",
    "Misc"
]

# Claude API configuration
MAX_TOKENS = 1024
MODEL_NAME = "claude-3-5-sonnet-20241022"

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def encode_image(image_path: Path) -> Tuple[str, str]:
    """
    Encode an image file to base64 for Claude API.

    Args:
        image_path: Path to the image file

    Returns:
        Tuple of (base64_encoded_data, media_type)
    """
    with open(image_path, 'rb') as image_file:
        image_data = base64.standard_b64encode(image_file.read()).decode('utf-8')

    # Determine media type from extension
    ext = image_path.suffix.lower()
    media_type_map = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.gif': 'image/gif',
        '.webp': 'image/webp'
    }
    media_type = media_type_map.get(ext, 'image/png')

    return image_data, media_type


def analyze_image_with_claude(client: anthropic.Anthropic, image_path: Path) -> dict:
    """
    Analyze an image using Claude's vision capabilities.

    Args:
        client: Anthropic API client
        image_path: Path to the image to analyze

    Returns:
        Dictionary with 'folder', 'description', and 'confidence' keys
    """
    logger.info(f"Analyzing image: {image_path.name}")

    try:
        # Encode the image
        image_data, media_type = encode_image(image_path)

        # Create the prompt for Claude
        prompt = f"""Analyze this image and help me organize it into the correct folder.

Current filename: {image_path.name}

Available folders:
{chr(10).join(f'- {folder}' for folder in TARGET_FOLDERS)}

Please provide:
1. The most appropriate folder from the list above
2. A short, descriptive name for the file (2-4 words, lowercase with hyphens)
3. Your confidence level (high/medium/low)

Folder descriptions:
- Admin: Administrative documents, forms, HR stuff
- Goodfit general: General information about Goodfit company
- Active deals: Sales deals in progress, proposals, quotes
- Product knowledge: Product specs, features, documentation
- Sales resources: Sales templates, playbooks, training materials
- Onboarding: New hire materials, onboarding checklists
- Performance: Metrics, dashboards, performance reviews
- Personal dev: Personal development, learning, courses
- Misc: Everything else that doesn't fit above categories

Respond in this exact format:
FOLDER: [folder name]
DESCRIPTION: [descriptive-name]
CONFIDENCE: [high/medium/low]"""

        # Call Claude API with vision
        message = client.messages.create(
            model=MODEL_NAME,
            max_tokens=MAX_TOKENS,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ],
                }
            ],
        )

        # Parse the response
        response_text = message.content[0].text
        logger.debug(f"Claude response: {response_text}")

        # Extract folder, description, and confidence
        lines = response_text.strip().split('\n')
        result = {}

        for line in lines:
            if line.startswith('FOLDER:'):
                result['folder'] = line.replace('FOLDER:', '').strip()
            elif line.startswith('DESCRIPTION:'):
                result['description'] = line.replace('DESCRIPTION:', '').strip()
            elif line.startswith('CONFIDENCE:'):
                result['confidence'] = line.replace('CONFIDENCE:', '').strip().lower()

        # Validate folder exists in our list
        if result.get('folder') not in TARGET_FOLDERS:
            logger.warning(f"Claude suggested invalid folder: {result.get('folder')}")
            result['folder'] = 'Misc'
            result['confidence'] = 'low'

        return result

    except Exception as e:
        logger.error(f"Error analyzing image {image_path.name}: {str(e)}")
        return {
            'folder': 'Misc',
            'description': 'unknown-image',
            'confidence': 'low'
        }


def display_image_for_manual_selection(image_path: Path) -> str:
    """
    Display an image and prompt user for manual folder selection.

    Args:
        image_path: Path to the image

    Returns:
        Selected folder name
    """
    print(f"\n{'='*60}")
    print(f"Manual selection needed for: {image_path.name}")
    print(f"{'='*60}")
    print(f"\nImage location: {image_path}")
    print("\nTo view the image, open it with:")
    print(f"  open '{image_path}'")

    print("\nAvailable folders:")
    for i, folder in enumerate(TARGET_FOLDERS, 1):
        print(f"  {i}. {folder}")

    while True:
        try:
            choice = input("\nSelect folder number (or 'skip' to skip this file): ").strip()

            if choice.lower() == 'skip':
                return None

            choice_num = int(choice)
            if 1 <= choice_num <= len(TARGET_FOLDERS):
                return TARGET_FOLDERS[choice_num - 1]
            else:
                print(f"Please enter a number between 1 and {len(TARGET_FOLDERS)}")
        except ValueError:
            print("Please enter a valid number or 'skip'")
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user")
            sys.exit(0)


def get_unique_filename(folder_path: Path, base_name: str, extension: str) -> Path:
    """
    Generate a unique filename by adding a counter if necessary.

    Args:
        folder_path: Destination folder
        base_name: Base filename (without extension)
        extension: File extension

    Returns:
        Unique file path
    """
    target_path = folder_path / f"{base_name}{extension}"

    if not target_path.exists():
        return target_path

    # Add counter to make it unique
    counter = 1
    while True:
        new_name = f"{base_name}-{counter}{extension}"
        target_path = folder_path / new_name
        if not target_path.exists():
            return target_path
        counter += 1


def organize_image(client: anthropic.Anthropic, image_path: Path, dry_run: bool = False) -> bool:
    """
    Organize a single image file.

    Args:
        client: Anthropic API client
        image_path: Path to the image file
        dry_run: If True, don't actually move files

    Returns:
        True if successful, False otherwise
    """
    try:
        # Analyze the image
        analysis = analyze_image_with_claude(client, image_path)

        folder = analysis.get('folder')
        description = analysis.get('description', 'image')
        confidence = analysis.get('confidence', 'low')

        logger.info(f"  Suggested folder: {folder}")
        logger.info(f"  Description: {description}")
        logger.info(f"  Confidence: {confidence}")

        # If confidence is low, ask for manual selection
        if confidence == 'low':
            logger.warning("Low confidence - requesting manual selection")
            folder = display_image_for_manual_selection(image_path)

            if folder is None:
                logger.info("Skipped by user")
                return False

        # Get today's date for the filename
        date_str = datetime.now().strftime('%Y-%m-%d')

        # Clean up the description (ensure it's safe for filenames)
        safe_description = "".join(c if c.isalnum() or c in '-_' else '-' for c in description)
        safe_description = safe_description.strip('-').lower()

        # Create new filename
        new_filename = f"{safe_description}_{date_str}{image_path.suffix}"

        # Ensure target folder exists
        target_folder = DESKTOP_PATH / folder
        if not dry_run:
            target_folder.mkdir(exist_ok=True)

        # Get unique filename
        target_path = get_unique_filename(target_folder, f"{safe_description}_{date_str}", image_path.suffix)

        # Move the file
        if dry_run:
            logger.info(f"[DRY RUN] Would move to: {target_path}")
        else:
            image_path.rename(target_path)
            logger.info(f"✓ Moved to: {target_path}")

        return True

    except Exception as e:
        logger.error(f"Error organizing {image_path.name}: {str(e)}")
        return False


def get_desktop_images() -> List[Path]:
    """
    Scan the desktop for image files (excluding those already in target folders).

    Returns:
        List of image file paths
    """
    logger.info(f"Scanning desktop: {DESKTOP_PATH}")

    if not DESKTOP_PATH.exists():
        logger.error(f"Desktop path does not exist: {DESKTOP_PATH}")
        return []

    image_files = []

    # Get all files on desktop (not in subdirectories)
    for item in DESKTOP_PATH.iterdir():
        # Skip if it's a directory
        if item.is_dir():
            continue

        # Check if it's an image file
        if item.suffix.lower() in IMAGE_EXTENSIONS:
            image_files.append(item)

    logger.info(f"Found {len(image_files)} image files to organize")
    return image_files


def main():
    """Main entry point for the script."""
    print("="*60)
    print("macOS Desktop Image Organizer")
    print("="*60)
    print()

    # Check for API key
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        logger.error("ANTHROPIC_API_KEY environment variable not set")
        print("\nPlease set your API key:")
        print("  export ANTHROPIC_API_KEY='your-api-key-here'")
        sys.exit(1)

    # Initialize Anthropic client
    try:
        client = anthropic.Anthropic(api_key=api_key)
        logger.info("Successfully initialized Anthropic client")
    except Exception as e:
        logger.error(f"Failed to initialize Anthropic client: {str(e)}")
        sys.exit(1)

    # Get images to organize
    images = get_desktop_images()

    if not images:
        logger.info("No images found to organize")
        return

    # Ask for confirmation
    print(f"\nFound {len(images)} images to organize:")
    for img in images[:10]:  # Show first 10
        print(f"  - {img.name}")
    if len(images) > 10:
        print(f"  ... and {len(images) - 10} more")

    response = input("\nProceed with organization? (yes/no): ").strip().lower()
    if response not in ['yes', 'y']:
        logger.info("Operation cancelled by user")
        return

    # Process each image
    successful = 0
    failed = 0

    for i, image_path in enumerate(images, 1):
        print(f"\n[{i}/{len(images)}] Processing: {image_path.name}")
        print("-" * 60)

        if organize_image(client, image_path, dry_run=False):
            successful += 1
        else:
            failed += 1

    # Summary
    print("\n" + "="*60)
    print("Organization Complete")
    print("="*60)
    print(f"Successfully organized: {successful}")
    print(f"Failed/Skipped: {failed}")
    print(f"Total: {len(images)}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        sys.exit(1)
