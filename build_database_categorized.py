"""
Build database with category support
"""
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
import time

load_dotenv()

# Define categories
CATEGORIES = {
    'Gas Compressors': 'Gas Compressors',
    'Gas Turbines': 'Gas Turbines',
    'Global Upstream Spending & Industry Trends': 'Global Upstream Spending & Industry Trends',
    'Heat Exchangers': 'Heat Exchangers',
    'Line Pipe': 'Line Pipe',
    'Mix':'Mix',
    'North American Upstream Spending': 'North American Upstream Spending',
    'OCTG': 'OCTG',
    'Subsea Equipment': 'Subsea Equipment',
    'Supplier-Contractor profiles': 'Supplier-Contractor profiles',
    'Umbilicals & Flexible': 'Umbilicals & Flexible',
    'Valves': 'Valves'
}

def build_database_with_categories():
    """Process all PDFs with category metadata"""
    
    print("🚀 Starting categorized database build process...\n")
    
    # Initialize embeddings
    print("🤖 Loading multilingual embedding model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    print("   ✅ Model loaded\n")
    
    # Process each category
    all_documents = []
    category_stats = {}
    
    base_folder = "data/journals"
    
    for category_id, category_name in CATEGORIES.items():
        category_path = os.path.join(base_folder, category_id)
        
        if not os.path.exists(category_path):
            print(f"⚠️  Category folder not found: {category_path}")
            print(f"   Creating folder...\n")
            os.makedirs(category_path, exist_ok=True)
            continue
        
        pdf_files = [f for f in os.listdir(category_path) if f.endswith('.pdf')]
        
        if not pdf_files:
            print(f"📁 Category: {category_name}")
            print(f"   ⚠️  No PDFs found in this category\n")
            continue
        
        print(f"📁 Category: {category_name}")
        print(f"   Found {len(pdf_files)} PDF(s)\n")
        
        category_docs = 0
        
        for pdf_file in pdf_files:
            pdf_path = os.path.join(category_path, pdf_file)
            print(f"   📄 Processing: {pdf_file}...")
            
            try:
                loader = PyPDFLoader(pdf_path)
                documents = loader.load()
                
                # Add metadata: source file, category
                for doc in documents:
                    doc.metadata['source_file'] = pdf_file
                    doc.metadata['category_id'] = category_id
                    doc.metadata['category_name'] = category_name
                
                all_documents.extend(documents)
                category_docs += len(documents)
                print(f"      ✅ Loaded {len(documents)} pages\n")
                
            except Exception as e:
                print(f"      ❌ Error: {e}\n")
                continue
        
        category_stats[category_name] = category_docs
    
    if not all_documents:
        print("❌ No documents were loaded!")
        return
    
    print("=" * 70)
    print(f"📊 Total pages loaded: {len(all_documents)}")
    print("\n📈 Pages by Category:")
    for cat, count in category_stats.items():
        print(f"   • {cat}: {count} pages")
    print("=" * 70)
    print()
    
    # Split into chunks
    print("✂️  Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len
    )
    
    chunks = text_splitter.split_documents(all_documents)
    print(f"   ✅ Created {len(chunks)} text chunks\n")
    
    # Create database
    print("💾 Creating ChromaDB database...")
    db_path = "database/chroma_db"
    
    if os.path.exists(db_path):
        import shutil
        shutil.rmtree(db_path)
        print("   🗑️  Removed old database")
    
    start_time = time.time()
    
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=db_path
    )
    
    elapsed = time.time() - start_time
    
    print(f"   ✅ Database created successfully!")
    print(f"   📁 Location: {db_path}")
    print(f"   📊 Total chunks: {len(chunks)}")
    print(f"   ⏱️  Time: {elapsed:.1f}s\n")
    
    print("✨ Categorized database build complete!\n")

if __name__ == "__main__":
    build_database_with_categories()