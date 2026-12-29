# Import regular expressions and project configuration
import re
from pathlib import Path
from config import NOTES_PATH

# Define supported image formats
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}

# Find images referenced in a Markdown chunk
def find_images(text):
    # Extract Obsidian image references
    references = re.findall(r'!\[\[([^\]]+)\]\]', text)
    images = []
    root = NOTES_PATH.resolve()

    for reference in references:
        # Extract the file name without display settings
        name = Path(reference.split('|')[0].strip()).name

        # Ignore unsupported file types
        if Path(name).suffix.lower() not in IMAGE_EXTENSIONS:
            continue

        # Search for the exact image name
        matches = [
            path for path in root.rglob('*')
            if path.name == name and path.is_file()
            and path.resolve().is_relative_to(root)
        ]

        # Return only unambiguous image matches
        if len(matches) == 1 and matches[0] not in images:
            images.append(matches[0])

    return images


# Assign unique identifiers to images in a text chunk
def prepare_image_context(text, source_id):
    images = []

    # Replace an image reference with an identifier
    def replace_reference(match):
        paths = find_images(match.group(0))
        if not paths:
            return match.group(0)

        image_id = f'IMG-S{source_id}-{len(images) + 1}'
        images.append({
            'id': image_id,
            'path': str(paths[0])
        })
        return f'[{image_id}]'

    # Preserve surrounding text and label the images
    context = re.sub(
        r'!\[\[([^\]]+)\]\]',
        replace_reference,
        text
    )

    # Remove Obsidian callout markers from the context
    context = re.sub(
        r'(?m)^[ \t]*>[ \t]*\[![^\]\n]+\][+-]?[ \t]*',
        '',
        context
    )

    return context, images