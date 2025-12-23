import pandas as pd
from rag.loader import load_pdfs
from rag.vector_store import create_retriever
from rag.llm_chain import build_rag_chain
from rag.llm_parser import parse_response

FILE_PATH = "data/company_compliances.xlsx"

def main():
    df = pd.read_excel(FILE_PATH)

    docs = load_pdfs()
    retriever = create_retriever(docs)
    rag_chain = build_rag_chain(retriever)

    if "RAG Output" not in df.columns:
        df["RAG Output"] = ""
        df["Last Checked"] = ""

    for idx, row in df.iterrows():
        compliance = row["Compliance Name"]

        print(f"🔍 Processing: {compliance}")

        query = f"""
        For {compliance} under Indian regulations:

        1. Does this compliance have an expiry or validity period?
        2. If yes, explain the expiry or validity condition.
        3. What are the prerequisites for renewal or continuation?

        Answer strictly based on the provided documents.
        """

        result = rag_chain.invoke(query)
        parsed = parse_response(result)

        df.at[idx, "RAG Output"] = parsed["raw_response"]
        df.at[idx, "Last Checked"] = pd.Timestamp.today()

    df.to_excel(FILE_PATH, index=False)
    print("✅ RAG processing completed")

if __name__ == "__main__":
    main()
