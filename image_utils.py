# Import regular expressions and project configuration
import re
from pathlib import Path
from config import NOTES_PATH
from urllib.parse import unquote, urlsplit

# Define supported image formats
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}
IMAGE_REFERENCE_PATTERN = re.compile(
    r'!\[\[([^\]\n]+)\]\]|!\[[^\]\n]*\]\((<[^<>\n]+>|[^()\s]+)\)'
)

def find_images(text, note_path=None):
    images = []
    root = NOTES_PATH.resolve()
    base = (root / note_path).resolve().parent if note_path else root

    for match in IMAGE_REFERENCE_PATTERN.finditer(text):
        obsidian_ref, markdown_ref = match.groups()

        if obsidian_ref is not None:
            name = Path(obsidian_ref.split('|')[0].strip()).name
            if Path(name).suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            matches = [
                path for path in root.rglob('*')
                if path.name == name and path.is_file()
                and path.resolve().is_relative_to(root)
            ]
            if len(matches) == 1 and matches[0] not in images:
                images.append(matches[0])

        else:
            try:
                parsed = urlsplit(markdown_ref.strip('<>'))
            except ValueError:
                continue
            if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
                continue
            relative_path = Path(unquote(parsed.path))
            if relative_path.is_absolute():
                continue
            candidate = (base / relative_path).resolve()
            if not candidate.is_relative_to(root):
                continue
            if candidate.suffix.lower() in IMAGE_EXTENSIONS and candidate.is_file():
                if candidate not in images:
                    images.append(candidate)

    return images


# Assign unique identifiers to images in a text chunk
def prepare_image_context(text, source_id, note_path=None):
    images = []

    def replace_reference(match):
        paths = find_images(match.group(0), note_path)
        if not paths:
            return ''

        image_id = f'IMG-S{source_id}-{len(images) + 1}'
        images.append({
            'id': image_id,
            'path': str(paths[0])
        })
        return f'[{image_id}]'

    context = IMAGE_REFERENCE_PATTERN.sub(replace_reference, text)

    # Remove Obsidian callout markers
    context = re.sub(
        r'(?m)^[ \t]*>[ \t]*\[![^\]\n]+\][+-]?[ \t]*',
        '',
        context
    )

    context = sanitize_image_references(context, images)
    return context, images


# Validate generated image references

def sanitize_image_references(text, images):
    allowed = {f'[{image["id"]}]' for image in images}

    text = re.sub(r'!\[\[[^\]\n]*\]\]', '', text)
    text = re.sub(r'!\[[^\]\n]*\]\([^\n)]*\)', '', text)
    text = re.sub(r'!\[[^\]\n]*\]\[[^\]\n]*\]', '', text)
    text = re.sub(r'<img\b[^>]*>', '', text, flags=re.IGNORECASE)
    text = text.replace('![', r'\![')

    def validate_id(match):
        image_id = match.group(0)
        return image_id if image_id in allowed else ''

    return re.sub(r'\[IMG-S\d+-\d+\]', validate_id, text)