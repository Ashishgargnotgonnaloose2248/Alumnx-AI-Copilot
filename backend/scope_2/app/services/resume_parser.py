
import io
from pathlib import Path

import fitz
from docx import Document


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


def extract_resume_text(file_bytes: bytes, filename: str) -> str:
    """
    Extract text from a PDF or DOCX resume.

    Args:
        file_bytes: Uploaded file content as bytes.
        filename: Original uploaded filename.

    Returns:
        Extracted and cleaned resume text.

    Raises:
        ValueError: If the file is unsupported, invalid, or empty.
    """

    if not file_bytes:
        raise ValueError("The uploaded file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("Resume file size cannot exceed 10 MB.")

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. Please upload a PDF or DOCX resume."
        )

    try:
        if extension == ".pdf":
            extracted_text = _extract_pdf_text(file_bytes)

        else:
            extracted_text = _extract_docx_text(file_bytes)

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            "Unable to read the uploaded resume. Please check that the file is valid."
        ) from error

    cleaned_text = "\n".join(
        line.strip()
        for line in extracted_text.splitlines()
        if line.strip()
    )

    if not cleaned_text:
        raise ValueError(
            "No readable text found. Scanned PDFs are not supported currently; "
            "please upload a text-based PDF or DOCX."
        )

    return cleaned_text


def _extract_pdf_text(file_bytes: bytes) -> str:
    """Extract text from a PDF file."""

    with fitz.open(
        stream=file_bytes,
        filetype="pdf"
    ) as document:

        if document.is_encrypted:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        pages_text = []

        for page in document:
            pages_text.append(page.get_text("text"))

    return "\n".join(pages_text)


def _extract_docx_text(file_bytes: bytes) -> str:
    """Extract text from DOCX paragraphs and tables."""

    document = Document(io.BytesIO(file_bytes))

    extracted_parts = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            extracted_parts.append(paragraph.text)

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    extracted_parts.append(cell.text)

    return "\n".join(extracted_parts)
