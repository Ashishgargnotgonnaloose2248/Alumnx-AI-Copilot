
import json
import re
from pathlib import Path


SCOPE_DIR = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    SCOPE_DIR
    / "knowledge_base"
    / "knowledge_base_extracted.txt"
)

OUTPUT_PATH = (
    SCOPE_DIR
    / "knowledge_base"
    / "knowledge_base_chunks.jsonl"
)

PREVIEW_PATH = (
    SCOPE_DIR
    / "knowledge_base"
    / "chunks_preview.txt"
)

MAX_WORDS = 220
OVERLAP_WORDS = 40

PARAGRAPH_PATTERN = re.compile(
    r"^\[Paragraph (\d+) \| ([^\]]+)\]$"
)


def read_paragraphs(file_path):
    content = file_path.read_text(encoding="utf-8")

    paragraphs = []
    current_paragraph = None
    current_text = []

    for line in content.splitlines():
        match = PARAGRAPH_PATTERN.match(line.strip())

        if match:
            if current_paragraph is not None:
                current_paragraph["text"] = " ".join(
                    current_text
                ).strip()

                paragraphs.append(current_paragraph)

            current_paragraph = {
                "number": int(match.group(1)),
                "style": match.group(2).strip(),
            }

            current_text = []

        elif current_paragraph is not None and line.strip():
            current_text.append(line.strip())

    if current_paragraph is not None:
        current_paragraph["text"] = " ".join(
            current_text
        ).strip()

        paragraphs.append(current_paragraph)

    return paragraphs


def create_section_groups(paragraphs):
    groups = []

    current_section = ""
    current_subsection = ""

    for paragraph in paragraphs:
        text = paragraph["text"]
        style = paragraph["style"]

        if not text:
            continue

        if style == "Heading 1":
            current_section = text
            current_subsection = ""
            continue

        if style == "Heading 2":
            current_subsection = text
            continue

        if not current_section:
            continue

        groups.append({
            "section": current_section,
            "subsection": current_subsection,
            "paragraph_number": paragraph["number"],
            "text": text,
        })

    return groups


def build_chunks_from_group(group):
    if not group:
        return []

    section = group[0]["section"]
    subsection = group[0]["subsection"]

    full_text = " ".join(
        item["text"] for item in group
    )

    words = full_text.split()

    chunks = []
    start = 0

    while start < len(words):
        end = min(start + MAX_WORDS, len(words))

        chunk_words = words[start:end]

        chunk_text = " ".join(chunk_words)

        contextual_text = (
            f"Section: {section}\n"
            f"Subsection: {subsection}\n"
            f"Content: {chunk_text}"
        )

        chunks.append({
            "chunk_id": None,
            "section": section,
            "subsection": subsection,
            "start_paragraph": group[0]["paragraph_number"],
            "end_paragraph": group[-1]["paragraph_number"],
            "text": contextual_text,
            "word_count": len(chunk_words),
        })

        if end == len(words):
            break

        start = end - OVERLAP_WORDS

    return chunks


def split_into_chunks(section_groups):
    chunks = []
    grouped_content = []

    for item in section_groups:
        if grouped_content:
            previous = grouped_content[-1]

            same_section = (
                previous["section"] == item["section"]
            )

            same_subsection = (
                previous["subsection"] == item["subsection"]
            )

            if not (same_section and same_subsection):
                chunks.extend(
                    build_chunks_from_group(grouped_content)
                )

                grouped_content = []

        grouped_content.append(item)

    if grouped_content:
        chunks.extend(
            build_chunks_from_group(grouped_content)
        )

    for index, chunk in enumerate(chunks, start=1):
        chunk["chunk_id"] = f"chunk_{index}"

    return chunks


def save_chunks(chunks):
    with OUTPUT_PATH.open(
        "w",
        encoding="utf-8"
    ) as output_file:

        for chunk in chunks:
            output_file.write(
                json.dumps(
                    chunk,
                    ensure_ascii=False
                ) + "\n"
            )

    with PREVIEW_PATH.open(
        "w",
        encoding="utf-8"
    ) as preview_file:

        for chunk in chunks:
            preview_file.write(
                f"\n{'=' * 70}\n"
            )

            preview_file.write(
                f"Chunk ID: {chunk['chunk_id']}\n"
            )

            preview_file.write(
                f"Section: {chunk['section']}\n"
            )

            preview_file.write(
                f"Subsection: {chunk['subsection']}\n"
            )

            preview_file.write(
                f"Word count: {chunk['word_count']}\n\n"
            )

            preview_file.write(
                chunk["text"] + "\n"
            )


def main():
    if not INPUT_PATH.exists():
        print("ERROR: Extracted text file not found.")
        print("Expected:", INPUT_PATH)
        return

    print("Reading extracted Knowledge Base...")

    paragraphs = read_paragraphs(INPUT_PATH)

    print("Paragraphs found:", len(paragraphs))

    section_groups = create_section_groups(paragraphs)

    print("Content groups created:", len(section_groups))

    chunks = split_into_chunks(section_groups)

    if not chunks:
        print("ERROR: No chunks were generated.")
        return

    save_chunks(chunks)

    print("\n========== CHUNKING COMPLETE ==========")
    print("Total chunks:", len(chunks))
    print("Maximum words per chunk:", MAX_WORDS)
    print("Overlap words:", OVERLAP_WORDS)

    print("\nFiles created:")
    print(OUTPUT_PATH)
    print(PREVIEW_PATH)

    print("\nFirst chunk preview:\n")
    print(chunks[0]["text"])


if __name__ == "__main__":
    main()
