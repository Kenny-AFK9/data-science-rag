from markdown_chunker import split_markdown_sections, chunk_markdown
import textwrap

# Create a synthetic Markdown document with a heading,
# an explanation, and an image reference
text = (
    "# Synthetic demo\n\n"
    + "x" * 780
    + "\n\n## Gradient direction\n\n"
    + "The gradient points uphill; the negative gradient points downhill.\n\n"
    + "A local diagram illustrates this relationship. " * 3
    + "\n\n![[synthetic-gradient.png]]"
)

# Split the document into 1000-character chunks with 150-character overlap
chunks = [text[i:i + 1000] for i in range(0, len(text), 850)]

# Check whether each chunk contains all related elements
for i, chunk in enumerate(chunks, 1):
    print(f"Chunk {i}:")
    print("Heading:", "## Gradient direction" in chunk)
    print("Explanation:", "The gradient points uphill; the negative gradient points downhill." in chunk)
    print("Image:", "![[synthetic-gradient.png]]" in chunk)

# Split the synthetic document by Markdown headings
sections = split_markdown_sections(text)

# Check whether each section preserves related content
for i, section in enumerate(sections, 1):
    print(f"Section {i}:")
    print("Heading:", "## Gradient direction" in section)
    print("Explanation:", "The gradient points uphill; the negative gradient points downhill." in section)
    print("Image:", "![[synthetic-gradient.png]]" in section)

# Create a section that exceeds the target chunk size
long_text = "## Gradient descent\n\n" + "\n\n".join(
    ["Gradient descent updates model parameters. " * 12] * 4
)

# Split the long section while preserving its heading
long_chunks = chunk_markdown(long_text)

# Check chunk sizes and headings
for i, chunk in enumerate(long_chunks, 1):
    print(f"Long chunk {i}: {len(chunk)} characters")
    print("Heading:", chunk.startswith("## Gradient descent"))

# Test image placement near the chunk boundary.
heading = "## Image boundary"
intro = "A" * 350
caption = "The diagram shows gradient direction. " + "B" * 580
image_ref = "![[synthetic-gradient.png]]"

image_text = "\n\n".join([heading, intro, caption, image_ref])
image_chunks = chunk_markdown(image_text)

print("Image and explanation together:", any(caption in chunk and image_ref in chunk for chunk in image_chunks))

# Test headings inside fenced code blocks.
code_block = "```python\n# Python comment\nx = 10\n```"
code_text = "\n\n".join(["## Python example", code_block, "## Next section", "Another topic."])
code_sections = split_markdown_sections(code_text)

print("Sections:", len(code_sections))
print("Code block intact:", any(code_block in section for section in code_sections))

# Test code block preservation during chunking.
code_intro = "A" * 500
fenced_block = "```python\n# " + "B" * 380 + "\n\n# " + "C" * 220 + "\n```"
code_note = "\n\n".join(["## Code boundary", code_intro, fenced_block])
code_chunks = chunk_markdown(code_note)

print("Code block preserved in chunk:", any(fenced_block in chunk for chunk in code_chunks))


# Test multiline math block preservation.
math_intro = "A" * 850
math_block = "$$\n" + "a + " * 20 + "b\n\n" + "+ c " * 20 + "\n$$"
math_note = "\n\n".join(["## Formula boundary", math_intro, math_block])
math_chunks = chunk_markdown(math_note)

print("Math block preserved:", any(math_block in chunk for chunk in math_chunks))

# Test oversized plain-text paragraphs.
long_paragraph = "gradient descent " * 120
long_note = "## Optimization\n\n" + long_paragraph
paragraph_chunks = chunk_markdown(long_note)

print("Long paragraph chunk sizes:", [len(chunk) for chunk in paragraph_chunks])
print("All chunks within limit:", all(len(chunk) <= 1000 for chunk in paragraph_chunks))
print("Image chunks within limit:", all(len(chunk) <= 1000 for chunk in image_chunks))


# Regression checks.
assert chunk_markdown("") == []
assert chunk_markdown("## Empty section") == ["## Empty section"]
assert any(caption in c and image_ref in c for c in image_chunks)
assert all(len(c) <= 1000 for c in image_chunks)
assert len(code_sections) == 2
assert any(fenced_block in c for c in code_chunks)
assert any(math_block in c for c in math_chunks)
assert len(paragraph_chunks) > 1
assert all(len(c) <= 1000 for c in paragraph_chunks)

print("All regression checks passed")