"""
Script to add new journal PDFs to existing database without rebuilding
"""
import os
import sys
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma

load_dotenv()

def add_new_journals():
    """Add new PDF journals to existing database"""
    
    print("🔄 Adding new journals to database...\n")
    
    # Load embeddings (must be same as build_database.py)
    print("🤖 Loading embedding model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        model_kwargs={'device': 'cpu'}
    )
    print("   ✅ Model loaded\n")
    
    # Load existing database
    db_path = "database/chroma_db"
    if not os.path.exists(db_path):
        print("❌ Database not found! Please run build_database.py first.")
        sys.exit(1)
    
    print("📁 Loading existing database...")
    vectordb = Chroma(
        persist_directory=db_path,
        embedding_function=embeddings
    )
    print("   ✅ Database loaded\n")
    
    # Get list of already processed PDFs from database metadata
    existing_collection = vectordb.get()
    existing_sources = set()
    if existing_collection['metadatas']:
        existing_sources = set(meta.get('source_file', '') for meta in existing_collection['metadatas'])
    
    print(f"📚 Currently in database: {len(existing_sources)} files")
    for source in sorted(existing_sources):
        print(f"   - {source}")
    print()
    
    # Get all PDFs in folder
    pdf_folder = "data/journals"
    all_pdfs = set(f for f in os.listdir(pdf_folder) if f.endswith('.pdf'))
    
    # Find new PDFs (not in database)
    new_pdfs = all_pdfs - existing_sources
    
    if not new_pdfs:
        print("✅ No new PDFs found. Database is up to date!")
        return
    
    print(f"🆕 Found {len(new_pdfs)} new PDF(s) to add:\n")
    for pdf in new_pdfs:
        print(f"   - {pdf}")
    print()
    
    # Process new PDFs
    all_new_chunks = []
    
    for pdf_file in new_pdfs:
        pdf_path = os.path.join(pdf_folder, pdf_file)
        print(f"📄 Processing: {pdf_file}...")
        
        try:
            # Load PDF
            loader = PyPDFLoader(pdf_path)
            documents = loader.load()
            
            # Add source metadata
            for doc in documents:
                doc.metadata['source_file'] = pdf_file
            
            print(f"   ✅ Loaded {len(documents)} pages")
            
            # Split into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len
            )
            
            chunks = text_splitter.split_documents(documents)
            all_new_chunks.extend(chunks)
            
            print(f"   ✅ Created {len(chunks)} chunks\n")
            
        except Exception as e:
            print(f"   ❌ Error processing {pdf_file}: {e}\n")
            continue
    
    if not all_new_chunks:
        print("❌ No new chunks to add.")
        return
    
    # Add to existing database
    print(f"💾 Adding {len(all_new_chunks)} new chunks to database...")
    
    vectordb.add_documents(all_new_chunks)
    
    print("   ✅ Successfully added new documents!\n")
    
    # Get updated stats
    updated_collection = vectordb.get()
    total_chunks = len(updated_collection['ids']) if updated_collection['ids'] else 0
    
    print("✨ Update complete!")
    print(f"   📊 Total chunks in database: {total_chunks}")
    print(f"   📚 Total PDFs: {len(existing_sources) + len(new_pdfs)}\n")

if __name__ == "__main__":
    add_new_journals()