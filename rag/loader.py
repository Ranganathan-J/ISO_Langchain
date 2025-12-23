from langchain_community.document_loaders import PyPDFLoader


def load_pdfs():
    docs = []

    files = [
        ("data\pdfs\Discussion_GST.pdf", "GST Act", "GSTN"),
        ("data\pdfs\TNGST.pdf", "TNGST Act", "TNGST"),
        ("data\pdfs\ISO_certificate.pdf", "ISO_C", "ISO"),
        ("data\pdfs\GST_DUE.pdf", "GST_DUE", "GSTN")
    ]

    for path, source, authority in files:
        loader = PyPDFLoader(path)
        for d in loader.load():
            d.metadata = {
                "source": source,
                "authority": authority,
                "jurisdiction": "India"
            }
            docs.append(d)

    return docs
