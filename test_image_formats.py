from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
import image_utils

# Build an isolated test corpus
with TemporaryDirectory() as directory:
    workspace = Path(directory)
    root = workspace / 'corpus'
    assets = root / 'assets'
    assets.mkdir(parents=True)
    (root / 'notes').mkdir()

    image_path = assets / 'gradient.png'
    spaced_path = assets / 'gradient direction.png'
    outside_path = workspace / 'outside.png'

    for path in (image_path, spaced_path, outside_path):
        Image.new('RGB', (20, 20), 'blue').save(path)

    original_root = image_utils.NOTES_PATH

    try:
        image_utils.NOTES_PATH = root

        # Test supported references
        valid_cases = [
            ('Obsidian', '![[gradient.png]]', 'notes/test.md', image_path),
            ('Markdown local', '![Gradient](assets/gradient.png)', 'test.md', image_path),
            ('Markdown relative', '![Gradient](../assets/gradient.png)', 'notes/test.md', image_path),
            ('Markdown encoded', '![Gradient](../assets/gradient%20direction.png)', 'notes/test.md', spaced_path),
            ('Markdown angle brackets', '![Gradient](<../assets/gradient direction.png>)', 'notes/test.md', spaced_path),
        ]

        for name, reference, note_path, expected_path in valid_cases:
            context, images = image_utils.prepare_image_context(reference, 1, note_path)
            assert context == '[IMG-S1-1]', name
            assert len(images) == 1, name
            assert Path(images[0]['path']).resolve() == expected_path.resolve(), name
            print(f'{name}: PASS')

        # Test rejected references
        invalid_cases = [
            ('Missing image', '![Missing](missing.png)'),
            ('External URL', '![External](https://example.com/gradient.png)'),
            ('Outside corpus', '![Outside](../../outside.png)'),
        ]

        for name, reference in invalid_cases:
            context, images = image_utils.prepare_image_context(reference, 1, 'notes/test.md')
            assert context == '', name
            assert images == [], name
            print(f'{name}: PASS')

    finally:
        image_utils.NOTES_PATH = original_root

print('All image format tests passed.')