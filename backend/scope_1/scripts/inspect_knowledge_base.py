
from pathlib import Path
from docx import Document


SCOPE_DIR = Path(__file__).resolve().parents[1]

DOCUMENT_PATH = (
    SCOPE_DIR
    / "knowledge_base"
    / "Alumnx-AI-Labs-Overview.docx"
)

OUTPUT_PATH = (
    SCOPE_DIR
    / "knowledge_base"
    / "knowledge_base_extracted.txt"
)


def main():
    if not DOCUMENT_PATH.exists():
        print("ERROR: Knowledge Base document not found.")
        print("Expected:", DOCUMENT_PATH)
        return

    print("Reading Knowledge Base document...")

    try:
        document = Document(DOCUMENT_PATH)

        extracted_content = []
        paragraph_number = 0

        for paragraph in document.paragraphs:
            text = paragraph.text.strip()

            if text:
                paragraph_number += 1

                extracted_content.append(
                    f"[Paragraph {paragraph_number} | "
                    f"{paragraph.style.name}]\n{text}\n"
                )

        for table_number, table in enumerate(
            document.tables,
            start=1
        ):
            extracted_content.append(
                f"\n--- TABLE {table_number} ---\n"
            )

            for row in table.rows:
                cells = [
                    cell.text.strip().replace("\n", " ")
                    for cell in row.cells
                ]

                extracted_content.append(
                    " | ".join(cells) + "\n"
                )

        OUTPUT_PATH.write_text(
            "\n".join(extracted_content),
            encoding="utf-8"
        )

        print("\nExtraction successful!")
        print("Paragraphs:", paragraph_number)
        print("Characters:", sum(
            len(item) for item in extracted_content
        ))
        print("Saved to:", OUTPUT_PATH)

    except Exception as error:
        print("Extraction failed:", error)


if __name__ == "__main__":
    main()
