from pathlib import Path
from typing import List, Any
from langchain_community.document_loaders import TextLoader, UnstructuredMarkdownLoader, JSONLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import ast

jq_schema=".data"

def load_all_documents(data_dir: str) -> List[Any]:
    """
    Load all supported files from the data directory and convert to LangChain document structure.
    Supported: PDF, TXT, CSV, Excel, Word, JSON
    """
    # Use project root data folder
    data_path = Path(data_dir).resolve()
    print(f"[DEBUG] Data path: {data_path}")
    documents = []

    # TXT files
    txt_files = list(data_path.glob('**/*.txt'))
    print(f"[DEBUG] Found {len(txt_files)} TXT files: {[str(f) for f in txt_files]}")
    for txt_file in txt_files:
        print(f"[DEBUG] Loading TXT: {txt_file}")
        try:
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=5000,
                chunk_overlap=0,
                separators=["\n\n", "\n", ".", "?", "!", " ", ""]
            )
            loader = TextLoader(str(txt_file))
            loaded = loader.load()
            loaded = text_splitter.split_documents(loaded)
            print(f"[DEBUG] Loaded {len(loaded)} TXT docs from {txt_file}")
            for i,doc in enumerate(loaded):
                doc.metadata['page'] = i + 1
            documents.extend(loaded)
            # print("[INFO] text document metadata:",loaded[0].metadata)
        except Exception as e:
            print(f"[ERROR] Failed to load TXT {txt_file}: {e}")

    # JSON files
    json_files = list(data_path.glob('**/*.json'))
    print(f"[DEBUG] Found {len(json_files)} JSON files: {[str(f) for f in json_files]}")
    for json_file in json_files:
        print(f"[DEBUG] Loading JSON: {json_file}")
        try:
            loader = JSONLoader(
                str(json_file),           # Path to the JSON file
                jq_schema=jq_schema,      # Specify the jq_schema
                content_key="paragraphs", # Specify which field in JSON should be used as content
                text_content=False        # Set to False if you want to extract other types of data
            )
            loaded = loader.load()
            print(f"[DEBUG] Loaded {len(loaded)} JSON docs from {json_file}")
            # print("[INFO] json document metadata:",loaded[0].metadata)
            para_list = ast.literal_eval(loaded[0].page_content)
            combined_content = "\n\n".join(para_list)
            loaded[0].page_content = combined_content
            documents.extend(loaded)
        except Exception as e:
            print(f"[ERROR] Failed to load JSON {json_file}: {e}")

    print(f"[INFO] Total loaded documents: {len(documents)}")
    
    return documents

