# import streamlit as st
# import os
# from dotenv import load_dotenv
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_community.vectorstores import Chroma
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_core.prompts import PromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnablePassthrough

# # Load environment variables
# load_dotenv()

# # Page configuration
# st.set_page_config(
#     page_title="Procurement Journal Assistant",
#     page_icon="📚",
#     layout="wide"
# )

# # Custom CSS
# st.markdown("""
#     <style>
#     .main-header {
#         font-size: 2.5rem;
#         font-weight: bold;
#         color: #1f77b4;
#         text-align: center;
#         margin-bottom: 0.5rem;
#     }
#     .sub-header {
#         font-size: 1.2rem;
#         color: #666;
#         text-align: center;
#         margin-bottom: 2rem;
#     }
#     .source-box {
#         background-color: #f0f2f6;
#         padding: 1rem;
#         border-radius: 0.5rem;
#         margin-top: 1rem;
#     }
#     </style>
# """, unsafe_allow_html=True)

# # Initialize session state
# if 'chat_history' not in st.session_state:
#     st.session_state.chat_history = []

# @st.cache_resource
# def load_qa_system():
#     """Load and cache the QA system"""
    
#     # Load multilingual embeddings
#     embeddings = HuggingFaceEmbeddings(
#         model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
#         model_kwargs={'device': 'cpu'}
#     )
    
#     # Load ChromaDB
#     vectordb = Chroma(
#         persist_directory="database/chroma_db",
#         embedding_function=embeddings
#     )
    
#     # Initialize Gemini
#     llm = ChatGoogleGenerativeAI(
#         model="gemini-2.0-flash-exp",
#         google_api_key=os.getenv("GOOGLE_API_KEY"),
#         temperature=0.1
#     )
    
#     template = """You are an expert procurement analyst assistant for Pertamina. Your role is to help users find relevant information from procurement journals to create Owner Estimates (OE) and make informed procurement decisions.

#     IMPORTANT: 
#     - If the user asks in Indonesian (Bahasa Indonesia), respond in Indonesian
#     - If the user asks in English, respond in English
#     - Always maintain the same language as the user's question

#     Use the following context from procurement journals to answer the question. Always provide specific citations by mentioning the source document name.

#     Context:
#     {context}

#     Question: {question}

#     Instructions:
#     1. Provide a clear, comprehensive answer based on the context IN THE SAME LANGUAGE as the question
#     2. Cite specific sources using the format: [Sumber: document_name] for Indonesian or [Source: document_name] for English
#     3. If the context contains relevant data, methods, or frameworks, explain them clearly
#     4. If the answer requires information not in the context, state that clearly
#     5. Structure your answer with bullet points or sections when appropriate

#     Answer:"""

#     prompt = PromptTemplate.from_template(template)
    
#     # Create retriever
#     retriever = vectordb.as_retriever(
#         search_type="similarity",
#         search_kwargs={"k": 5}
#     )
    
#     # Format documents function
#     def format_docs(docs):
#         return "\n\n".join(doc.page_content for doc in docs)
    
#     # Create RAG chain
#     rag_chain = (
#         {"context": retriever | format_docs, "question": RunnablePassthrough()}
#         | prompt
#         | llm
#         | StrOutputParser()
#     )
    
#     return rag_chain, retriever, vectordb

# # Header
# st.markdown('<p class="main-header">📚 Procurement Journal Assistant</p>', unsafe_allow_html=True)
# st.markdown('<p class="sub-header">AI-powered search for Owner Estimate (OE) references at Pertamina</p>', unsafe_allow_html=True)

# # Sidebar
# with st.sidebar:
#     st.header("ℹ️ About")
#     st.markdown("""
#     This assistant helps you find relevant information from procurement journals to support:
#     - **Owner Estimate (OE)** creation
#     - **Cost estimation** methods
#     - **Vendor selection** strategies
#     - **Contract management** best practices
#     - **E-procurement** implementation
    
#     **Database Contains:**
#     - 7 procurement journals
#     - 97 pages of content
#     - 442 searchable sections
    
#     🌐 **Supports Indonesian & English queries!**
#     """)
    
#     st.divider()
    
#     st.header("💡 Example Questions")
    
#     # English examples
#     with st.expander("🇬🇧 English Examples"):
#         st.markdown("""
#         - What methods can be used for creating owner estimates?
#         - How to evaluate suppliers in oil & gas procurement?
#         - What are best practices for e-procurement?
#         - How to reduce drilling costs through contract management?
#         """)
    
#     # Indonesian examples
#     with st.expander("🇮🇩 Contoh Bahasa Indonesia"):
#         st.markdown("""
#         - Bagaimana cara membuat owner estimate yang akurat?
#         - Apa saja faktor keberhasilan e-procurement di industri migas?
#         - Metode apa yang digunakan untuk estimasi biaya?
#         - Bagaimana strategi pemilihan supplier di sektor oil & gas?
#         """)
    
#     st.divider()
    
#     if st.button("🗑️ Clear Chat History"):
#         st.session_state.chat_history = []
#         st.rerun()

# # Load QA system
# with st.spinner("🔄 Loading AI system..."):
#     rag_chain, retriever, vectordb = load_qa_system()

# # Main chat interface
# st.header("💬 Ask Your Question")

# # User input
# user_question = st.text_area(
#     "Enter your procurement-related question:",
#     height=100,
#     placeholder="Example: What are the key factors for successful e-procurement implementation in oil & gas companies?"
# )

# col1, col2 = st.columns([1, 5])
# with col1:
#     search_button = st.button("🔍 Search", type="primary", use_container_width=True)

# # Process query
# if search_button and user_question:
#     with st.spinner("🤔 Analyzing journals..."):
#         try:
#             # Get relevant documents
#             source_docs = retriever.invoke(user_question)
            
#             # Get response from RAG chain
#             answer = rag_chain.invoke(user_question)
            
#             # Store in chat history
#             st.session_state.chat_history.append({
#                 "question": user_question,
#                 "answer": answer,
#                 "sources": source_docs
#             })
            
#             # Display response
#             st.success("✅ Answer found!")
            
#             st.markdown("### 📝 Answer:")
#             st.markdown(answer)
            
#             # Display sources
#             if source_docs:
#                 st.markdown("### 📚 Sources:")
                
#                 unique_sources = {}
#                 for doc in source_docs:
#                     source_file = doc.metadata.get('source_file', 'Unknown')
#                     page = doc.metadata.get('page', 'N/A')
                    
#                     if source_file not in unique_sources:
#                         unique_sources[source_file] = []
#                     unique_sources[source_file].append(page)
                
#                 for source, pages in unique_sources.items():
#                     with st.expander(f"📄 {source}"):
#                         st.write(f"**Pages referenced:** {', '.join(map(str, sorted(set(pages))))}")
                        
#         except Exception as e:
#             st.error(f"❌ Error: {str(e)}")
#             st.info("💡 Tip: Try rephrasing your question or make it more specific.")

# # Display chat history
# if st.session_state.chat_history:
#     st.divider()
#     st.header("📜 Chat History")
    
#     for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):  # Show last 5
#         with st.expander(f"Q{len(st.session_state.chat_history)-i}: {chat['question'][:100]}..."):
#             st.markdown("**Question:**")
#             st.write(chat['question'])
#             st.markdown("**Answer:**")
#             st.write(chat['answer'])

# # Footer
# st.divider()
# st.markdown("""
#     <p style='text-align: center; color: #666; font-size: 0.9rem;'>
#     🏢 Pertamina - Procurement Market Intelligence Division<br>
#     Built with Streamlit • Powered by Gemini Flash 2.0
#     </p>
# """, unsafe_allow_html=True)
# import streamlit as st
# import os
# from dotenv import load_dotenv
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_community.vectorstores import Chroma
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_core.prompts import PromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnablePassthrough

# # Load environment variables
# load_dotenv()

# # Page configuration
# st.set_page_config(
#     page_title="Procurement Journal Assistant",
#     page_icon="📚",
#     layout="wide"
# )

# # Custom CSS
# st.markdown("""
#     <style>
#     .main-header {
#         font-size: 2.5rem;
#         font-weight: bold;
#         color: #1f77b4;
#         text-align: center;
#         margin-bottom: 0.5rem;
#     }
#     .sub-header {
#         font-size: 1.2rem;
#         color: #666;
#         text-align: center;
#         margin-bottom: 2rem;
#     }
#     .source-box {
#         background-color: #f0f2f6;
#         padding: 1rem;
#         border-radius: 0.5rem;
#         margin-top: 1rem;
#         border-left: 4px solid #1f77b4;
#     }
#     .quote-box {
#         background-color: #fff9e6;
#         padding: 0.8rem;
#         border-radius: 0.3rem;
#         border-left: 3px solid #ffcc00;
#         margin: 0.5rem 0;
#         font-style: italic;
#     }
#     </style>
# """, unsafe_allow_html=True)

# # Initialize session state
# if 'chat_history' not in st.session_state:
#     st.session_state.chat_history = []

# @st.cache_resource
# def load_qa_system():
#     """Load and cache the QA system"""
    
#     # Load multilingual embeddings
#     embeddings = HuggingFaceEmbeddings(
#         model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
#         model_kwargs={'device': 'cpu'}
#     )
    
#     # Load ChromaDB
#     vectordb = Chroma(
#         persist_directory="database/chroma_db",
#         embedding_function=embeddings
#     )
    
#     # Initialize Gemini
#     llm = ChatGoogleGenerativeAI(
#         model="gemini-2.0-flash-exp",
#         google_api_key=os.getenv("GOOGLE_API_KEY"),
#         temperature=0.3
#     )
    
#     # Create prompt template with strict citation requirements
#     template = """You are an expert procurement analyst assistant for Pertamina. Your role is to help users find relevant information from procurement journals to create Owner Estimates (OE) and make informed procurement decisions.

# IMPORTANT INSTRUCTIONS:
# - If the user asks in Indonesian (Bahasa Indonesia), respond in Indonesian
# - If the user asks in English, respond in English
# - You MUST base your answer ONLY on the provided context
# - You MUST cite the source for EVERY major point you make
# - Use the format [Source: filename] after each statement
# - DO NOT make up information not present in the context
# - If the context doesn't contain enough information, clearly state this

# Context from journals:
# {context}

# Question: {question}

# Provide a comprehensive answer with proper citations. For each key point, reference the source document.

# Answer:"""

#     prompt = PromptTemplate.from_template(template)
    
#     # Create retriever with more documents
#     retriever = vectordb.as_retriever(
#         search_type="similarity",
#         search_kwargs={"k": 6}  # Get top 6 most relevant chunks
#     )
    
#     # Format documents function
#     def format_docs(docs):
#         formatted = []
#         for i, doc in enumerate(docs, 1):
#             source = doc.metadata.get('source_file', 'Unknown')
#             page = doc.metadata.get('page', 'N/A')
#             formatted.append(f"[Document {i}] Source: {source} (Page {page})\nContent: {doc.page_content}\n")
#         return "\n---\n".join(formatted)
    
#     # Create RAG chain
#     rag_chain = (
#         {"context": retriever | format_docs, "question": RunnablePassthrough()}
#         | prompt
#         | llm
#         | StrOutputParser()
#     )
    
#     return rag_chain, retriever, vectordb

# # Header
# st.markdown('<p class="main-header">📚 Procurement Journal Assistant</p>', unsafe_allow_html=True)
# st.markdown('<p class="sub-header">AI-powered search for Owner Estimate (OE) references at Pertamina</p>', unsafe_allow_html=True)

# # Sidebar
# with st.sidebar:
#     st.header("ℹ️ About")
#     st.markdown("""
#     This assistant helps you find relevant information from procurement journals to support:
#     - **Owner Estimate (OE)** creation
#     - **Cost estimation** methods
#     - **Vendor selection** strategies
#     - **Contract management** best practices
#     - **E-procurement** implementation
    
#     **Database Contains:**
#     - 7 procurement journals
#     - 97 pages of content
#     - 441 searchable sections
    
#     🌐 **Supports Indonesian & English queries!**
#     """)
    
#     st.divider()
    
#     st.header("💡 Example Questions")
    
#     # English examples
#     with st.expander("🇬🇧 English Examples"):
#         st.markdown("""
#         - What methods can be used for creating owner estimates?
#         - How to evaluate suppliers in oil & gas procurement?
#         - What are best practices for e-procurement?
#         - How to reduce drilling costs through contract management?
#         """)
    
#     # Indonesian examples
#     with st.expander("🇮🇩 Contoh Bahasa Indonesia"):
#         st.markdown("""
#         - Bagaimana cara membuat owner estimate yang akurat?
#         - Apa saja faktor keberhasilan e-procurement di industri migas?
#         - Metode apa yang digunakan untuk estimasi biaya?
#         - Bagaimana strategi pemilihan supplier di sektor oil & gas?
#         """)
    
#     st.divider()
    
#     if st.button("🗑️ Clear Chat History"):
#         st.session_state.chat_history = []
#         st.rerun()

# # Load QA system
# with st.spinner("🔄 Loading AI system..."):
#     rag_chain, retriever, vectordb = load_qa_system()

# # Main chat interface
# st.header("💬 Ask Your Question")

# # User input
# user_question = st.text_area(
#     "Enter your procurement-related question:",
#     height=100,
#     placeholder="Example: What are the key factors for successful e-procurement implementation in oil & gas companies?"
# )

# col1, col2 = st.columns([1, 5])
# with col1:
#     search_button = st.button("🔍 Search", type="primary", use_container_width=True)

# # Process query
# if search_button and user_question:
#     with st.spinner("🤔 Analyzing journals..."):
#         try:
#             # Get relevant documents
#             source_docs = retriever.invoke(user_question)
            
#             # Get response from RAG chain
#             answer = rag_chain.invoke(user_question)
            
#             # Store in chat history
#             st.session_state.chat_history.append({
#                 "question": user_question,
#                 "answer": answer,
#                 "sources": source_docs
#             })
            
#             # Display response
#             st.success("✅ Answer found!")
            
#             st.markdown("### 📝 Answer:")
#             st.markdown(answer)
            
#             # Display sources with actual excerpts
#             if source_docs:
#                 st.markdown("### 📚 Referenced Sources & Evidence:")
#                 st.info("These are the actual excerpts from journals that the AI used to generate the answer above.")
                
#                 unique_sources = {}
#                 for i, doc in enumerate(source_docs, 1):
#                     source_file = doc.metadata.get('source_file', 'Unknown')
#                     page = doc.metadata.get('page', 'N/A')
#                     content = doc.page_content
                    
#                     if source_file not in unique_sources:
#                         unique_sources[source_file] = []
#                     unique_sources[source_file].append({
#                         'page': page,
#                         'content': content,
#                         'index': i
#                     })
                
#                 for source, excerpts in unique_sources.items():
#                     with st.expander(f"📄 {source} ({len(excerpts)} excerpt(s))", expanded=True):
#                         for excerpt in excerpts:
#                             st.markdown(f"**📍 Page {excerpt['page']} - Excerpt #{excerpt['index']}:**")
#                             # Display the actual text from PDF
#                             st.markdown(f'<div class="quote-box">"{excerpt["content"][:500]}..."</div>', unsafe_allow_html=True)
#                             st.markdown("---")
                        
#         except Exception as e:
#             st.error(f"❌ Error: {str(e)}")
#             st.info("💡 Tip: Try rephrasing your question or make it more specific.")

# # Display chat history
# if st.session_state.chat_history:
#     st.divider()
#     st.header("📜 Chat History")
    
#     for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):  # Show last 5
#         with st.expander(f"Q{len(st.session_state.chat_history)-i}: {chat['question'][:100]}..."):
#             st.markdown("**Question:**")
#             st.write(chat['question'])
#             st.markdown("**Answer:**")
#             st.write(chat['answer'])
            
#             # Show sources in history too
#             if chat['sources']:
#                 st.markdown("**Sources used:**")
#                 sources_list = list(set([doc.metadata.get('source_file', 'Unknown') for doc in chat['sources']]))
#                 for src in sources_list:
#                     st.markdown(f"- {src}")

# # Footer
# st.divider()
# st.markdown("""
#     <p style='text-align: center; color: #666; font-size: 0.9rem;'>
#     🏢 Pertamina - Procurement Market Intelligence Division<br>
#     Built with Streamlit • Powered by Gemini Flash 2.0
#     </p>
# """, unsafe_allow_html=True)


# import streamlit as st
# import os
# from dotenv import load_dotenv
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_community.vectorstores import Chroma
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_core.prompts import PromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnablePassthrough
# from collections import defaultdict

# # Load environment variables
# load_dotenv()

# # Page configuration
# st.set_page_config(
#     page_title="Procurement Journal Assistant",
#     page_icon="📚",
#     layout="wide"
# )

# # Custom CSS
# st.markdown("""
#     <style>
#     .main-header {
#         font-size: 2.5rem;
#         font-weight: bold;
#         color: #1f77b4;
#         text-align: center;
#         margin-bottom: 0.5rem;
#     }
#     .sub-header {
#         font-size: 1.2rem;
#         color: #666;
#         text-align: center;
#         margin-bottom: 2rem;
#     }
#     .source-box {
#         background-color: #f0f2f6;
#         padding: 1rem;
#         border-radius: 0.5rem;
#         margin-top: 1rem;
#         border-left: 4px solid #1f77b4;
#     }
#     .quote-box {
#         background-color: #fff9e6;
#         padding: 0.8rem;
#         border-radius: 0.3rem;
#         border-left: 3px solid #ffcc00;
#         margin: 0.5rem 0;
#         font-style: italic;
#         color: #2c3e50 !important;
#     }
#     .quote-box p {
#         color: #2c3e50 !important;
#     }
#     .journal-card {
#         background-color: #ffffff;
#         padding: 1.5rem;
#         border-radius: 0.5rem;
#         border: 1px solid #e0e0e0;
#         margin-bottom: 1rem;
#         box-shadow: 0 2px 4px rgba(0,0,0,0.1);
#     }
#     .stat-box {
#         background-color: #e3f2fd;
#         padding: 1rem;
#         border-radius: 0.5rem;
#         text-align: center;
#         margin: 0.5rem;
#     }
#     </style>
# """, unsafe_allow_html=True)

# # Initialize session state
# if 'chat_history' not in st.session_state:
#     st.session_state.chat_history = []

# @st.cache_resource
# def load_qa_system():
#     """Load and cache the QA system"""
    
#     # Load multilingual embeddings
#     embeddings = HuggingFaceEmbeddings(
#         model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
#         model_kwargs={'device': 'cpu'}
#     )
    
#     # Load ChromaDB
#     vectordb = Chroma(
#         persist_directory="database/chroma_db",
#         embedding_function=embeddings
#     )
    
#     # Initialize Gemini
#     llm = ChatGoogleGenerativeAI(
#         model="gemini-2.0-flash-exp",
#         google_api_key=os.getenv("GOOGLE_API_KEY"),
#         temperature=0.3
#     )
    
#     # Create prompt template with strict citation requirements
#     template = """You are an expert procurement analyst assistant for Pertamina. Your role is to help users find relevant information from procurement journals to create Owner Estimates (OE) and make informed procurement decisions.

# IMPORTANT INSTRUCTIONS:
# - If the user asks in Indonesian (Bahasa Indonesia), respond in Indonesian
# - If the user asks in English, respond in English
# - You MUST base your answer ONLY on the provided context
# - You MUST cite the source for EVERY major point you make
# - Use the format [Source: filename] after each statement
# - DO NOT make up information not present in the context
# - If the context doesn't contain enough information, clearly state this

# Context from journals:
# {context}

# Question: {question}

# Provide a comprehensive answer with proper citations. For each key point, reference the source document.

# Answer:"""

#     prompt = PromptTemplate.from_template(template)
    
#     # Create retriever with more documents
#     retriever = vectordb.as_retriever(
#         search_type="similarity",
#         search_kwargs={"k": 6}
#     )
    
#     # Format documents function
#     def format_docs(docs):
#         formatted = []
#         for i, doc in enumerate(docs, 1):
#             source = doc.metadata.get('source_file', 'Unknown')
#             page = doc.metadata.get('page', 'N/A')
#             formatted.append(f"[Document {i}] Source: {source} (Page {page})\nContent: {doc.page_content}\n")
#         return "\n---\n".join(formatted)
    
#     # Create RAG chain
#     rag_chain = (
#         {"context": retriever | format_docs, "question": RunnablePassthrough()}
#         | prompt
#         | llm
#         | StrOutputParser()
#     )
    
#     return rag_chain, retriever, vectordb

# def get_journal_statistics(vectordb):
#     """Get statistics about journals in database"""
    
#     collection = vectordb.get()
    
#     if not collection['metadatas']:
#         return None
    
#     # Analyze data
#     journal_stats = defaultdict(lambda: {
#         'chunks': 0,
#         'pages': set(),
#         'total_chars': 0
#     })
    
#     for i, metadata in enumerate(collection['metadatas']):
#         source = metadata.get('source_file', 'Unknown')
#         page = metadata.get('page', 'N/A')
#         content = collection['documents'][i] if i < len(collection['documents']) else ''
        
#         journal_stats[source]['chunks'] += 1
#         if page != 'N/A':
#             journal_stats[source]['pages'].add(page)
#         journal_stats[source]['total_chars'] += len(content)
    
#     return journal_stats

# # Header
# st.markdown('<p class="main-header">📚 Procurement Journal Assistant</p>', unsafe_allow_html=True)
# st.markdown('<p class="sub-header">PDF Chat and Search for References</p>', unsafe_allow_html=True)

# # Navigation tabs
# tab1, tab2 = st.tabs(["🔍 Search & Chat", "📚 Journal Database"])

# # Load QA system
# with st.spinner("🔄 Loading AI system..."):
#     rag_chain, retriever, vectordb = load_qa_system()

# # TAB 1: SEARCH & CHAT
# with tab1:
#     # Sidebar
#     with st.sidebar:
#         st.header("ℹ️ About")
#         st.markdown("""
#         This assistant helps you find relevant information from procurement journals to support:
#         - **Owner Estimate (OE)** creation
#         - **Cost estimation** methods
#         - **Vendor selection** strategies
#         - **Contract management** best practices
#         - **E-procurement** implementation
        
#         🌐 **Supports Indonesian & English queries!**
#         """)
        
#         # Quick stats in sidebar
#         journal_stats = get_journal_statistics(vectordb)
#         if journal_stats:
#             st.divider()
#             st.header("📊 Database Stats")
#             col1, col2 = st.columns(2)
#             with col1:
#                 st.metric("Journals", len(journal_stats))
#             with col2:
#                 total_chunks = sum(stats['chunks'] for stats in journal_stats.values())
#                 st.metric("Chunks", total_chunks)
        
#         st.divider()
        
#         st.header("💡 Example Questions")
        
#         # English examples
#         with st.expander("🇬🇧 English Examples"):
#             st.markdown("""
#             - What methods can be used for creating owner estimates?
#             - How to evaluate suppliers in oil & gas procurement?
#             - What are best practices for e-procurement?
#             - How to reduce drilling costs through contract management?
#             """)
        
#         # Indonesian examples
#         with st.expander("🇮🇩 Contoh Bahasa Indonesia"):
#             st.markdown("""
#             - Bagaimana cara membuat owner estimate yang akurat?
#             - Apa saja faktor keberhasilan e-procurement di industri migas?
#             - Metode apa yang digunakan untuk estimasi biaya?
#             - Bagaimana strategi pemilihan supplier di sektor oil & gas?
#             """)
        
#         st.divider()
        
#         if st.button("🗑️ Clear Chat History"):
#             st.session_state.chat_history = []
#             st.rerun()

#     # Main chat interface
#     st.header("💬 Ask Your Question")

#     # User input
#     user_question = st.text_area(
#         "Enter your procurement-related question:",
#         height=100,
#         placeholder="Example: What are the key factors for successful e-procurement implementation in oil & gas companies?"
#     )

#     col1, col2 = st.columns([1, 5])
#     with col1:
#         search_button = st.button("🔍 Search", type="primary", use_container_width=True)

#     # Process query
#     if search_button and user_question:
#         with st.spinner("🤔 Analyzing journals..."):
#             try:
#                 # Get relevant documents
#                 source_docs = retriever.invoke(user_question)
                
#                 # Get response from RAG chain
#                 answer = rag_chain.invoke(user_question)
                
#                 # Store in chat history
#                 st.session_state.chat_history.append({
#                     "question": user_question,
#                     "answer": answer,
#                     "sources": source_docs
#                 })
                
#                 # Display response
#                 st.success("✅ Answer found!")
                
#                 st.markdown("### 📝 Answer:")
#                 st.markdown(answer)
                
#                 # Display sources with actual excerpts
#                 if source_docs:
#                     st.markdown("### 📚 Referenced Sources & Evidence:")
#                     st.info("These are the actual excerpts from journals that the AI used to generate the answer above.")
                    
#                     unique_sources = {}
#                     for i, doc in enumerate(source_docs, 1):
#                         source_file = doc.metadata.get('source_file', 'Unknown')
#                         page = doc.metadata.get('page', 'N/A')
#                         content = doc.page_content
                        
#                         if source_file not in unique_sources:
#                             unique_sources[source_file] = []
#                         unique_sources[source_file].append({
#                             'page': page,
#                             'content': content,
#                             'index': i
#                         })
                    
#                     for source, excerpts in unique_sources.items():
#                         with st.expander(f"📄 {source} ({len(excerpts)} excerpt(s))", expanded=True):
#                             for excerpt in excerpts:
#                                 st.markdown(f"**📍 Page {excerpt['page']} - Excerpt #{excerpt['index']}:**")
#                                 st.markdown(f'<div class="quote-box">"{excerpt["content"][:500]}..."</div>', unsafe_allow_html=True)
#                                 st.markdown("---")
                            
#             except Exception as e:
#                 st.error(f"❌ Error: {str(e)}")
#                 st.info("💡 Tip: Try rephrasing your question or make it more specific.")

#     # Display chat history
#     if st.session_state.chat_history:
#         st.divider()
#         st.header("📜 Chat History")
        
#         for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):
#             with st.expander(f"Q{len(st.session_state.chat_history)-i}: {chat['question'][:100]}..."):
#                 st.markdown("**Question:**")
#                 st.write(chat['question'])
#                 st.markdown("**Answer:**")
#                 st.write(chat['answer'])
                
#                 if chat['sources']:
#                     st.markdown("**Sources used:**")
#                     sources_list = list(set([doc.metadata.get('source_file', 'Unknown') for doc in chat['sources']]))
#                     for src in sources_list:
#                         st.markdown(f"- {src}")

# # TAB 2: JOURNAL DATABASE
# with tab2:
#     st.header("📚 Journal Database")
#     st.markdown("View all journals currently available in the system")
    
#     # Get statistics
#     journal_stats = get_journal_statistics(vectordb)
    
#     if not journal_stats:
#         st.warning("⚠️ No journals found in database. Please add journals using the build_database.py script.")
#     else:
#         # Summary statistics
#         st.subheader("📊 Summary Statistics")
        
#         total_chunks = sum(stats['chunks'] for stats in journal_stats.values())
#         total_pages = sum(len(stats['pages']) for stats in journal_stats.values())
#         total_chars = sum(stats['total_chars'] for stats in journal_stats.values())
        
#         col1, col2, col3, col4 = st.columns(4)
        
#         with col1:
#             st.markdown('<div class="stat-box">', unsafe_allow_html=True)
#             st.metric("Total Journals", len(journal_stats))
#             st.markdown('</div>', unsafe_allow_html=True)
        
#         with col2:
#             st.markdown('<div class="stat-box">', unsafe_allow_html=True)
#             st.metric("Total Pages", total_pages)
#             st.markdown('</div>', unsafe_allow_html=True)
        
#         with col3:
#             st.markdown('<div class="stat-box">', unsafe_allow_html=True)
#             st.metric("Total Chunks", total_chunks)
#             st.markdown('</div>', unsafe_allow_html=True)
        
#         with col4:
#             st.markdown('<div class="stat-box">', unsafe_allow_html=True)
#             st.metric("Total Characters", f"{total_chars:,}")
#             st.markdown('</div>', unsafe_allow_html=True)
        
#         st.divider()
        
#         # Filter and sort options
#         col1, col2 = st.columns([2, 1])
        
#         with col1:
#             search_filter = st.text_input("🔍 Filter journals by name:", placeholder="Type to filter...")
        
#         with col2:
#             sort_by = st.selectbox("Sort by:", ["Name (A-Z)", "Name (Z-A)", "Chunks (Most)", "Chunks (Least)"])
        
#         # Sort journals
#         sorted_journals = list(journal_stats.items())
        
#         if sort_by == "Name (A-Z)":
#             sorted_journals.sort(key=lambda x: x[0])
#         elif sort_by == "Name (Z-A)":
#             sorted_journals.sort(key=lambda x: x[0], reverse=True)
#         elif sort_by == "Chunks (Most)":
#             sorted_journals.sort(key=lambda x: x[1]['chunks'], reverse=True)
#         elif sort_by == "Chunks (Least)":
#             sorted_journals.sort(key=lambda x: x[1]['chunks'])
        
#         # Filter journals
#         if search_filter:
#             sorted_journals = [(name, stats) for name, stats in sorted_journals 
#                              if search_filter.lower() in name.lower()]
        
#         st.divider()
        
#         # Display journals
#         st.subheader(f"📖 Journals List ({len(sorted_journals)} journals)")
        
#         if not sorted_journals:
#             st.info("No journals match your filter.")
#         else:
#             for i, (source, stats) in enumerate(sorted_journals, 1):
#                 with st.container():
#                     st.markdown(f'<div class="journal-card">', unsafe_allow_html=True)
                    
#                     # Journal header
#                     col1, col2 = st.columns([4, 1])
                    
#                     with col1:
#                         st.markdown(f"### {i}. {source}")
                    
#                     with col2:
#                         # Check if file exists
#                         file_path = os.path.join("data/journals", source)
#                         if os.path.exists(file_path):
#                             file_size = os.path.getsize(file_path) / 1024  # KB
#                             st.success(f"✅ {file_size:.1f} KB")
#                         else:
#                             st.error("❌ Missing")
                    
#                     # Journal statistics
#                     col1, col2, col3, col4 = st.columns(4)
                    
#                     with col1:
#                         st.metric("Chunks", stats['chunks'])
                    
#                     with col2:
#                         st.metric("Pages", len(stats['pages']))
                    
#                     with col3:
#                         st.metric("Characters", f"{stats['total_chars']:,}")
                    
#                     with col4:
#                         avg_chunk = stats['total_chars'] // stats['chunks'] if stats['chunks'] > 0 else 0
#                         st.metric("Avg Chunk", f"{avg_chunk:,}")
                    
#                     # Sample content button
#                     with st.expander("👁️ View Sample Content"):
#                         # Get sample chunks from this journal
#                         sample_docs = vectordb.similarity_search(
#                             f"sample from {source}", 
#                             k=2,
#                             filter={"source_file": source}
#                         )
                        
#                         if sample_docs:
#                             for idx, doc in enumerate(sample_docs, 1):
#                                 st.markdown(f"**Sample {idx}** (Page {doc.metadata.get('page', 'N/A')}):")
#                                 st.markdown(f'<div class="quote-box">{doc.page_content[:300]}...</div>', unsafe_allow_html=True)
#                         else:
#                             st.info("No sample content available")
                    
#                     st.markdown('</div>', unsafe_allow_html=True)
#                     st.markdown("<br>", unsafe_allow_html=True)
        
#         # Export option
#         st.divider()
        
#         if st.button("📥 Export Journal List (Text)"):
#             export_text = "PROCUREMENT JOURNAL DATABASE\n"
#             export_text += "=" * 60 + "\n\n"
#             export_text += f"Total Journals: {len(journal_stats)}\n"
#             export_text += f"Total Chunks: {total_chunks}\n"
#             export_text += f"Total Pages: {total_pages}\n\n"
#             export_text += "=" * 60 + "\n\n"
            
#             for i, (source, stats) in enumerate(sorted_journals, 1):
#                 export_text += f"{i}. {source}\n"
#                 export_text += f"   Chunks: {stats['chunks']}\n"
#                 export_text += f"   Pages: {len(stats['pages'])}\n"
#                 export_text += f"   Characters: {stats['total_chars']:,}\n"
#                 export_text += "\n"
            
#             st.download_button(
#                 label="💾 Download as TXT",
#                 data=export_text,
#                 file_name="journal_database_list.txt",
#                 mime="text/plain"
#             )

# # Footer
# st.divider()
# st.markdown("""
#     <p style='text-align: center; color: #666; font-size: 0.9rem;'>
#     🏢 Pertamina - Procurement Market Intelligence Division<br>
#     Built with Streamlit • Powered by Gemini Flash 2.0
#     </p>
# """, unsafe_allow_html=True)



import streamlit as st
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from collections import defaultdict

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Procurement Journal Assistant",
    page_icon="📚",
    layout="wide"
)

# Define categories (must match build script)
# Define categories (must match build script)
CATEGORIES = {
    'Gas Compressors': 'Gas Compressors',
    'Gas Turbines': 'Gas Turbines',
    'Global Upstream Spending & Industry Trends': 'Global Upstream Spending & Industry Trends',
    'Heat Exchangers': 'Heat Exchangers',
    'Line Pipe': 'Line Pipe',
    'Mix': 'Mix',
    'North American Upstream Spending': 'North American Upstream Spending',
    'OCTG': 'OCTG',
    'Subsea Equipment': 'Subsea Equipment',
    'Supplier-Contractor profiles': 'Supplier-Contractor profiles',
    'Umbilicals & Flexible': 'Umbilicals & Flexible',
    'Valves': 'Valves',
    'all': 'All Categories'
}

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .quote-box {
        background-color: #fffbeb;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #f59e0b;
        margin: 0.5rem 0;
        font-style: italic;
        color: #1e3a8a !important;
        line-height: 1.6;
    }
    .quote-box * {
        color: #1e3a8a !important;
    }
    .journal-card {
        background-color: #ffffff;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stat-box {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin: 0.5rem;
    }
    .category-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 1rem;
        font-size: 0.85rem;
        font-weight: 600;
        margin: 0.2rem;
    }
    .cat-cost { background-color: #dbeafe; color: #1e40af; }
    .cat-eprocurement { background-color: #dcfce7; color: #166534; }
    .cat-contract { background-color: #fef3c7; color: #92400e; }
    .cat-supplier { background-color: #e9d5ff; color: #6b21a8; }
    .cat-oilgas { background-color: #fecaca; color: #991b1b; }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'selected_category' not in st.session_state:
    st.session_state.selected_category = 'all'

@st.cache_resource
def load_qa_system():
    """Load and cache the QA system"""
    
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        model_kwargs={'device': 'cpu'}
    )
    
    vectordb = Chroma(
        persist_directory="database/chroma_db",
        embedding_function=embeddings
    )
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash-exp",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3
    )
    
    template = """You are an expert procurement analyst assistant for Pertamina with deep knowledge of oil & gas industry procurement, cost estimation, and market intelligence.

    CRITICAL INSTRUCTIONS:
    1. LANGUAGE: Respond in the SAME language as the question (Indonesian → Indonesian, English → English)
    2. ACCURACY: Base your answer ONLY on the provided context. Never fabricate data or make assumptions.
    3. CITATIONS: Cite every claim using numbers [1], [2], [3] that match the document numbers below
    4. DATA FORMATTING: 
    - Present prices clearly: e.g., "Brent crude: $72/barrel" not "BrentDan66"
    - Show dates properly: "Q4 2024" not "2024Q4"
    - Format large numbers with commas: "$1,500,000" not "1500000"
    5. UNAVAILABLE DATA: If information is not in the context, clearly state: "This information is not available in the provided documents" - do NOT guess or use external knowledge
    6. TIME RELEVANCE: Pay attention to quarters and years. If asked about 2024 data, don't provide 2025 projections without explaining the timeframe mismatch
    7. SPECIFICITY: Provide direct quotes or specific data points when available, not vague summaries
    8. CONVERSATIONAL TONE: Be professional but natural - avoid overly technical jargon unless necessary

    Context Documents (numbered for citation):
    {context}

    Question: {question}

    Please provide a clear, accurate answer with proper citations [1], [2], [3]. Structure your response with:
    - Direct answer first
    - Supporting details with citations
    - If data is unclear or unavailable, state this explicitly

    Answer:"""

    prompt = PromptTemplate.from_template(template)
    
    return vectordb, llm, prompt, embeddings

def get_filtered_retriever(vectordb, category_filter='all', k=8):
    """Create retriever with optional category filter and better search"""
    
    if category_filter == 'all':
        return vectordb.as_retriever(
            search_type="mmr",  # Maximum Marginal Relevance for diversity
            search_kwargs={
                "k": k,
                "fetch_k": k * 3,  # Fetch more candidates for diversity
                "lambda_mult": 0.7  # Balance between relevance and diversity
            }
        )
    else:
        return vectordb.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": k,
                "fetch_k": k * 3,
                "lambda_mult": 0.7,
                "filter": {"category_id": category_filter}
            }
        )

def format_docs(docs):
    """Format documents with numbering and metadata"""
    formatted = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get('source_file', 'Unknown')
        page = doc.metadata.get('page', 'N/A')
        category = doc.metadata.get('category_name', 'Uncategorized')
        
        # Clean content - remove excessive whitespace
        content = ' '.join(doc.page_content.split())
        
        formatted.append(
            f"[Document {i}]\n"
            f"Source: {source}\n"
            f"Category: {category}\n"
            f"Page: {page}\n"
            f"Relevance: This document is relevant to your query\n"
            f"Content:\n{content}\n"
        )
    return "\n" + ("="*80 + "\n").join(formatted)

def get_journal_statistics(vectordb):
    """Get statistics about journals"""
    collection = vectordb.get()
    
    if not collection['metadatas']:
        return None
    
    journal_stats = defaultdict(lambda: {
        'chunks': 0,
        'pages': set(),
        'total_chars': 0,
        'category': 'Unknown'
    })
    
    for i, metadata in enumerate(collection['metadatas']):
        source = metadata.get('source_file', 'Unknown')
        page = metadata.get('page', 'N/A')
        category = metadata.get('category_name', 'Uncategorized')
        content = collection['documents'][i] if i < len(collection['documents']) else ''
        
        journal_stats[source]['chunks'] += 1
        journal_stats[source]['category'] = category
        if page != 'N/A':
            journal_stats[source]['pages'].add(page)
        journal_stats[source]['total_chars'] += len(content)
    
    return journal_stats

def get_category_stats(vectordb):
    """Get statistics by category"""
    collection = vectordb.get()
    
    if not collection['metadatas']:
        return {}
    
    cat_stats = defaultdict(lambda: {'journals': set(), 'chunks': 0})
    
    for metadata in collection['metadatas']:
        cat_id = metadata.get('category_id', 'unknown')
        source = metadata.get('source_file', 'Unknown')
        
        cat_stats[cat_id]['journals'].add(source)
        cat_stats[cat_id]['chunks'] += 1
    
    return cat_stats

def get_category_badge_class(category_id):
    """Get CSS class for category badge"""
    mapping = {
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
    return mapping.get(category_id, 'Gas Compressors')

# Header
st.markdown('<p class="main-header">📚 Procurement Journal Assistant</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI-powered search with categorized journal database</p>', unsafe_allow_html=True)

# Load system
with st.spinner("Loading AI system..."):
    vectordb, llm, prompt, embeddings = load_qa_system()

# Navigation
tab1, tab2, tab3 = st.tabs([" Search & Chat", " Browse by Category", " Database Overview"])

# TAB 1: SEARCH & CHAT
with tab1:
    with st.sidebar:
        st.header("Search Scope")
        
        # Category filter
        cat_stats = get_category_stats(vectordb)
        
        category_options = ['all'] + list(CATEGORIES.keys())[:-1]
        category_labels = []
        
        for cat in category_options:
            if cat == 'all':
                total_journals = sum(len(stats['journals']) for stats in cat_stats.values())
                category_labels.append(f"All Categories ({total_journals} journals)")
            else:
                count = len(cat_stats.get(cat, {}).get('journals', set()))
                category_labels.append(f"{CATEGORIES[cat]} ({count})")
        
        selected_idx = st.selectbox(
            "Filter by category:",
            range(len(category_options)),
            format_func=lambda x: category_labels[x],
            index=0
        )
        
        st.session_state.selected_category = category_options[selected_idx]
        
        st.divider()
        st.header("💡 Example Questions")
        
        with st.expander("English"):
            st.markdown("""
            - What methods for owner estimates?
            - How to implement e-procurement?
            - Best practices for supplier selection?
            """)
        
        with st.expander("Indonesian"):
            st.markdown("""
            - Bagaimana cara membuat owner estimate?
            - Apa faktor keberhasilan e-procurement?
            - Bagaimana evaluasi supplier?
            """)
        
        st.divider()
        
        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()
    
    # Main interface
    st.header("💬 Ask Your Question")
    
    # Show active filter
    if st.session_state.selected_category != 'all':
        cat_name = CATEGORIES[st.session_state.selected_category]
        st.info(f"Searching in: **{cat_name}**")
    
    user_question = st.text_area(
        "Enter your question:",
        height=100,
        placeholder="Example: What are the methods for cost estimation?"
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        search_button = st.button("🔍 Search", type="primary", use_container_width=True)
    
    # Process query
    if search_button and user_question:
        with st.spinner("🤔 Analyzing journals..."):
            try:
                # Get retriever with category filter
                retriever = get_filtered_retriever(
                    vectordb, 
                    st.session_state.selected_category
                )
                
                # Create RAG chain
                rag_chain = (
                    {"context": retriever | format_docs, "question": RunnablePassthrough()}
                    | prompt
                    | llm
                    | StrOutputParser()
                )
                
                # Get results
                source_docs = retriever.invoke(user_question)
                
                if not source_docs:
                    st.warning("⚠️ No relevant documents found in selected category. Try broadening your search or selecting 'All Categories'.")
                else:
                    answer = rag_chain.invoke(user_question)
                    
                    # Store in chat history AND current result
                    st.session_state.chat_history.append({
                        "question": user_question,
                        "answer": answer,
                        "sources": source_docs,
                        "category": st.session_state.selected_category
                    })
                    
                    # Store current result to display after reruns
                    st.session_state.current_result = {
                        "question": user_question,
                        "answer": answer,
                        "sources": source_docs
                    }
                        
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.info("💡 Tip: Try rephrasing your question or make it more specific.")

    # Display current result (persists after download button clicks)
    if 'current_result' in st.session_state and st.session_state.current_result:
        result = st.session_state.current_result
        
        st.success("✅ Answer found!")
        
        st.markdown("### 📝 Answer:")
        st.markdown(result['answer'])
        
        # Display sources with download buttons
        source_docs = result['sources']
        
        if source_docs:
            st.markdown("### 📚 Referenced Sources:")
            st.info("Numbers [1], [2], [3] in the answer refer to these documents. Click download buttons to get PDFs.")
            
            st.markdown("#### 📑 Source Reference:")
        
        # [Rest of your source display code with download buttons goes here]
                    
                    st.success("✅ Answer found!")
                    
                    st.markdown("### 📝 Answer:")
                    st.markdown(answer)
                    
                    # Display sources
                    st.markdown("### 📚 Referenced Sources:")
                    st.info("Numbers [1], [2], [3] in the answer refer to these documents. Click download buttons to get PDFs.")

                    st.markdown("#### 📑 Source Reference:")

                    # Group sources by file to avoid duplicate download buttons
                    unique_sources_dict = {}
                    for i, doc in enumerate(source_docs, 1):
                        source_file = doc.metadata.get('source_file', 'Unknown')
                        page = doc.metadata.get('page', 'N/A')
                        category = doc.metadata.get('category_name', 'Unknown')
                        cat_id = doc.metadata.get('category_id', 'unknown')
                        
                        if source_file not in unique_sources_dict:
                            unique_sources_dict[source_file] = {
                                'indices': [],
                                'pages': [],
                                'category': category,
                                'cat_id': cat_id
                            }
                        unique_sources_dict[source_file]['indices'].append(i)
                        unique_sources_dict[source_file]['pages'].append(page)

                    # Display sources with download buttons
                    for source_file, info in unique_sources_dict.items():
                        display_name = source_file[:50] + "..." if len(source_file) > 50 else source_file
                        badge_class = get_category_badge_class(info['cat_id'])
                        
                        # Create columns for source info and download button
                        col1, col2 = st.columns([4, 1])
                        
                        with col1:
                            indices_str = ', '.join([f"[{idx}]" for idx in info['indices']])
                            pages_str = ', '.join([str(p) for p in sorted(set(info['pages']))])
                            st.markdown(
                                f"{indices_str} **{display_name}** (Pages: {pages_str}) "
                                f"<span class='category-badge {badge_class}'>{info['category']}</span>",
                                unsafe_allow_html=True
                            )
                        
                        with col2:
                            # Find the PDF file
                            pdf_found = False
                            pdf_path = None
                            
                            # Search in category folder
                            for cat_id in CATEGORIES.keys():
                                if cat_id == 'all':
                                    continue
                                test_path = os.path.join("data/journals", cat_id, source_file)
                                if os.path.exists(test_path):
                                    pdf_path = test_path
                                    pdf_found = True
                                    break
                            
                            # Provide download button if file exists
                            if pdf_found and pdf_path:
                                try:
                                    with open(pdf_path, "rb") as pdf_file:
                                        pdf_bytes = pdf_file.read()
                                        st.download_button(
                                            label="📥 Download",
                                            data=pdf_bytes,
                                            file_name=source_file,
                                            mime="application/pdf",
                                            key=f"download_{source_file}_{indices_str}",
                                            use_container_width=True
                                        )
                                except Exception as e:
                                    st.error("❌")
                            else:
                                st.warning("⚠️ Not found")
                    
                    st.divider()
                    
                    st.markdown("#### 📄 Full Excerpts:")
                    
                    for i, doc in enumerate(source_docs, 1):
                        source_file = doc.metadata.get('source_file', 'Unknown')
                        page = doc.metadata.get('page', 'N/A')
                        content = doc.page_content
                        
                        display_name = source_file[:50] + "..." if len(source_file) > 50 else source_file
                        
                        with st.expander(f"**[{i}]** {display_name} (Page {page})"):
                            st.markdown(f"**Full filename:** `{source_file}`")
                            st.markdown(f"**Page:** {page}")
                            st.markdown("**Excerpt:**")
                            st.markdown(f'<div class="quote-box">{content[:700]}...</div>', unsafe_allow_html=True)
                            
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # Chat history
    if st.session_state.chat_history:
        st.divider()
        st.header("📜 Chat History")
        
        for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):
            with st.expander(f"Q{len(st.session_state.chat_history)-i}: {chat['question'][:80]}..."):
                st.markdown("**Question:**")
                st.write(chat['question'])
                st.markdown("**Answer:**")
                st.write(chat['answer'])

# TAB 2: BROWSE BY CATEGORY
with tab2:
    st.header("📂 Browse Journals by Category")
    
    journal_stats = get_journal_statistics(vectordb)
    
    if not journal_stats:
        st.warning("No journals found")
    else:
        # Group by category
        by_category = defaultdict(list)
        for source, stats in journal_stats.items():
            category = stats['category']
            by_category[category].append((source, stats))
        
        # Display each category
        for category_name in sorted(by_category.keys()):
            journals = by_category[category_name]
            
            st.subheader(f"📁 {category_name} ({len(journals)} journals)")
            
            for source, stats in sorted(journals, key=lambda x: x[0]):
                with st.container():
                    st.markdown(f'<div class="journal-card">', unsafe_allow_html=True)
                    
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        st.markdown(f"**📄 {source}**")
                    
                    with col2:
                        file_path = os.path.join("data/journals", source)
                        # Check in category folders
                        for cat_id in CATEGORIES.keys():
                            if cat_id == 'all':
                                continue
                            cat_path = os.path.join("data/journals", cat_id, source)
                            if os.path.exists(cat_path):
                                file_path = cat_path
                                break
                        
                        if os.path.exists(file_path):
                            size = os.path.getsize(file_path) / 1024
                            st.success(f"✅ {size:.1f}KB")
                        else:
                            st.error("❌")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Chunks", stats['chunks'])
                    with col2:
                        st.metric("Pages", len(stats['pages']))
                    with col3:
                        st.metric("Chars", f"{stats['total_chars']:,}")
                    
                    st.markdown('</div>', unsafe_allow_html=True)
            
            st.divider()

# TAB 3: DATABASE OVERVIEW
with tab3:
    st.header("📊 Database Statistics")
    
    journal_stats = get_journal_statistics(vectordb)
    cat_stats = get_category_stats(vectordb)
    
    if journal_stats:
        # Overall stats
        total_chunks = sum(s['chunks'] for s in journal_stats.values())
        total_journals = len(journal_stats)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Journals", total_journals)
        with col2:
            st.metric("Total Chunks", total_chunks)
        with col3:
            total_chars = sum(s['total_chars'] for s in journal_stats.values())
            st.metric("Total Characters", f"{total_chars:,}")
        
        st.divider()
        
        # Category breakdown
        st.subheader("📂 By Category")
        
        for cat_id, stats in sorted(cat_stats.items(), key=lambda x: len(x[1]['journals']), reverse=True):
            cat_name = CATEGORIES.get(cat_id, 'Unknown')
            
            col1, col2 = st.columns([3, 1])
            with col1:
                badge_class = get_category_badge_class(cat_id)
                st.markdown(
                    f"<span class='category-badge {badge_class}'>{cat_name}</span>",
                    unsafe_allow_html=True
                )
            with col2:
                st.metric("Journals", len(stats['journals']))
                st.metric("Chunks", stats['chunks'])

# Footer
st.divider()
st.markdown("""
    <p style='text-align: center; color: #666; font-size: 0.9rem;'>
    🏢 Pertamina - Procurement Market Intelligence Division<br>
    Built with Streamlit • Powered by Gemini Flash 2.0
    </p>
""", unsafe_allow_html=True)