from image_utils import sanitize_image_references

images = [{'id': 'IMG-S1-1', 'path': 'gradient.png'}]

# Test valid and invalid image references
assert sanitize_image_references('[IMG-S1-1]', images) == '[IMG-S1-1]'
assert sanitize_image_references('[IMG-S9-9]', images) == ''
assert sanitize_image_references('![[gradient.png]]', images) == ''
assert sanitize_image_references('![Image](https://example.com/image.png)', images) == ''
assert sanitize_image_references('![Image][ref]', images) == ''
assert sanitize_image_references('<img src="fake.png">', images) == ''
assert sanitize_image_references('Gradient points uphill [S1].', images) == 'Gradient points uphill [S1].'

print('All image validation tests passed.')