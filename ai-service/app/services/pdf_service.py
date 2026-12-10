import pymupdf


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract text from an uploaded PDF file.
    """

    if not pdf_bytes:
        raise ValueError("Uploaded PDF is empty.")

    try:
        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:

            if document.is_encrypted:
                raise ValueError("Password-protected PDFs are not supported.")

            extracted_text = []

            for page in document:
                page_text = page.get_text("text")
                extracted_text.append(page_text)

            full_text = "\n".join(extracted_text).strip()

            if not full_text:
                raise ValueError(
                    "No readable text found in PDF. It may be a scanned document."
                )

            return full_text

    except ValueError:
        raise

    except Exception as error:
        raise ValueError("Invalid or corrupted PDF file.") from error