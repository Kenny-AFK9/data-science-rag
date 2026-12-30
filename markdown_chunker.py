import re
import textwrap


def split_markdown_sections(text: str) -> list[str]:
    sections = []
    current = []
    fence = None

    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,}|\$\$(?=\s*$))(.*)$", line)

        # Track fenced blocks.
        if marker:
            delimiter = marker.group(1)
            if fence is None:
                fence = delimiter
            elif delimiter[0] == fence[0] and len(delimiter) >= len(fence) and not marker.group(2).strip():
                fence = None

            current.append(line)
            continue

        # Split only on headings outside fenced blocks.
        if fence is None and re.match(r"^ {0,3}#{1,6}(?:\s|$)", line):
            section = "\n".join(current).strip()
            if section:
                sections.append(section)
            current = []

        current.append(line)

    section = "\n".join(current).strip()
    if section:
        sections.append(section)

    return sections


def split_markdown_blocks(text: str) -> list[str]:
    blocks = []
    current = []
    fence = None

    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,}|\$\$(?=\s*$))(.*)$", line)

        # Preserve all lines inside fenced blocks.
        if fence is not None:
            current.append(line)
            if marker:
                delimiter = marker.group(1)
                if delimiter[0] == fence[0] and len(delimiter) >= len(fence) and not marker.group(2).strip():
                    blocks.append("\n".join(current))
                    current = []
                    fence = None
            continue

        # Start a new fenced block.
        if marker:
            if current:
                blocks.append("\n".join(current))
            current = [line]
            fence = marker.group(1)
            continue

        # Split regular text on blank lines.
        if not line.strip():
            if current:
                blocks.append("\n".join(current))
                current = []
        else:
            current.append(line)

    if current:
        blocks.append("\n".join(current))

    return blocks


def chunk_markdown(text: str, max_size: int = 1000) -> list[str]:
    chunks = []

    for section in split_markdown_sections(text):
        # Keep short sections unchanged.
        if len(section) <= max_size:
            chunks.append(section)
            continue

        # Preserve the section heading.
        lines = section.splitlines()
        heading = lines[0] if lines[0].startswith("#") else ""
        body = "\n".join(lines[1:]) if heading else section
        paragraphs = split_markdown_blocks(body)

        # Keep images with the preceding paragraph.
        blocks = []
        for paragraph in paragraphs:
            if paragraph.lstrip().startswith("![") and blocks:
                blocks[-1] += "\n\n" + paragraph
            else:
                blocks.append(paragraph)

        # Split oversized plain-text blocks.
        available = max_size - (len(heading) + 2 if heading else 0)
        sized_blocks = []

        for block in blocks:
            protected = any(mark in block for mark in ("`", "$", "![", "[[", "](")) or block.lstrip().startswith("~~~")
            if available > 0 and len(block) > available and not protected:
                parts = textwrap.wrap(block, width=available, break_long_words=False, break_on_hyphens=False)
                sized_blocks.extend(parts)
            else:
                sized_blocks.append(block)

        blocks = sized_blocks
        current = heading

        # Combine complete blocks into chunks.
        for paragraph in blocks:
            candidate = "\n\n".join(filter(None, [current, paragraph]))
            if len(candidate) > max_size and current != heading:
                chunks.append(current)
                current = "\n\n".join(filter(None, [heading, paragraph]))
            else:
                current = candidate

        if current:
            chunks.append(current)

    return chunks