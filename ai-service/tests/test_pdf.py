# import pymupdf

# from app.services.pdf_service import extract_text_from_pdf


# # Create a temporary sample PDF
# doc = pymupdf.open()

# page = doc.new_page()

# page.insert_text(
#     (50, 50),
#     "Vaishnavi Wankhede\n"
#     "Full Stack Developer\n"
#     "Skills: React, Node.js, Python, MongoDB"
# )

# pdf_bytes = doc.tobytes()
# doc.close()


# # Test our extraction service
# result = extract_text_from_pdf(pdf_bytes)

# print("Extracted Resume Text:")
# print(result)


import pymupdf

from app.services.pdf_service import extract_text_from_pdf


def test_extract_text_from_pdf():
    # Create a temporary sample PDF
    doc = pymupdf.open()

    page = doc.new_page()

    page.insert_text(
        (50, 50),
        "Vaishnavi Wankhede\n"
        "Full Stack Developer\n"
        "Skills: React, Node.js, Python, MongoDB"
    )

    pdf_bytes = doc.tobytes()
    doc.close()

    # Extract text from PDF
    result = extract_text_from_pdf(pdf_bytes)

    # Verify extracted content
    assert "Vaishnavi Wankhede" in result
    assert "Full Stack Developer" in result
    assert "React" in result
    assert "Python" in result
    assert "MongoDB" in result