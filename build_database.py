import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
import time

# Load environment variables
load_dotenv()

def build_database():
    """Process all PDFs in data/journals and create ChromaDB database"""
    
    print("🚀 Starting database build process...\n")
    
    # Initialize embeddings with HuggingFace (runs locally, no API limits!)
    # Initialize embeddings with Multilingual model
    print("🤖 Loading multilingual embedding model (this may take a minute first time)...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    print("   ✅ Multilingual embedding model loaded (supports Indonesian & English)\n")
    # Get all PDF files
    pdf_folder = "data/journals"
    pdf_files = [f for f in os.listdir(pdf_folder) if f.endswith('.pdf')]
    
    if not pdf_files:
        print("❌ No PDF files found in data/journals/")
        return
    
    print(f"📚 Found {len(pdf_files)} PDF files:\n")
    for pdf in pdf_files:
        print(f"   - {pdf}")
    print()
    
    # Process each PDF
    all_documents = []
    
    for pdf_file in pdf_files:
        pdf_path = os.path.join(pdf_folder, pdf_file)
        print(f"📄 Processing: {pdf_file}...")
        
        try:
            # Load PDF
            loader = PyPDFLoader(pdf_path)
            documents = loader.load()
            
            # Add source metadata
            for doc in documents:
                doc.metadata['source_file'] = pdf_file
            
            all_documents.extend(documents)
            print(f"   ✅ Loaded {len(documents)} pages\n")
            
        except Exception as e:
            print(f"   ❌ Error processing {pdf_file}: {e}\n")
            continue
    
    if not all_documents:
        print("❌ No documents were successfully loaded")
        return
    
    print(f"📊 Total pages loaded: {len(all_documents)}\n")
    
    # Split documents into chunks
    print("✂️  Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len
    )
    
    chunks = text_splitter.split_documents(all_documents)
    print(f"   ✅ Created {len(chunks)} text chunks\n")
    
    # Create ChromaDB database
    print("💾 Creating ChromaDB database...")
    print("   ⏳ This will take 2-3 minutes (creating embeddings locally)...\n")
    
    # Remove old database if exists
    db_path = "database/chroma_db"
    if os.path.exists(db_path):
        import shutil
        shutil.rmtree(db_path)
        print("   🗑️  Removed old database")
    
    # Create new database
    start_time = time.time()
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=db_path
    )
    
    elapsed_time = time.time() - start_time
    
    print(f"   ✅ Database created successfully!")
    print(f"   📁 Location: {db_path}")
    print(f"   📊 Total chunks stored: {len(chunks)}")
    print(f"   ⏱️  Time taken: {elapsed_time:.1f} seconds\n")
    
    print("✨ Database build complete! Ready for use.\n")

if __name__ == "__main__":
    build_database()