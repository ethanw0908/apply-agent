"""Make a tiny searchable PDF without using an applicant's documents."""
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject


def fixture_pdf(path):
    writer = PdfWriter()
    page = writer.add_blank_page(width=360, height=480)
    font = DictionaryObject()
    for key, value in (('/Type','/Font'),('/Subtype','/Type1'),('/BaseFont','/Helvetica')):
        font[NameObject(key)] = NameObject(value)
    page[NameObject('/Resources')] = DictionaryObject({
        NameObject('/Font'): DictionaryObject({NameObject('/F1'): font})
    })
    stream = DecodedStreamObject()
    stream.set_data(b'BT /F1 12 Tf 10 400 Td (fixture marker alex@example.invalid) Tj ET')
    page[NameObject('/Contents')] = stream
    writer.write(str(path))
    return path
