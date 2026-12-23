import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI
from langchain_neo4j import LLMGraphTransformer, Neo4jGraph

# Load .env from the same folder
load_dotenv(Path(__file__).parent / ".env")

URL = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="

# 1. Load webpage (verify_ssl=False avoids Windows SSL chain errors on gov sites)
print(f"Loading webpage: {URL}")
loader = WebBaseLoader(
    web_paths=[URL],
    requests_kwargs={"verify": False, "timeout": 30},
)
raw_documents = loader.load()

# 2. Split into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
)
documents = text_splitter.split_documents(raw_documents)
print(f"Total chunks created: {len(documents)}")

# 3. Extract entities & relationships tailored to Government Schemes
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

transformer = LLMGraphTransformer(
    llm=llm,
    allowed_nodes=["Scheme", "Department", "Beneficiary", "Benefit", "Eligibility", "Document"],
    allowed_relationships=[
        "OFFERED_BY",
        "FOR_BENEFICIARY",
        "PROVIDES",
        "REQUIRES_ELIGIBILITY",
        "NEEDS_DOCUMENT",
    ],
)

print("Extracting Knowledge Graph from chunks (this may take a minute)...")
graph_documents = transformer.convert_to_graph_documents(documents)

# Quick preview of extracted count
total_nodes = sum(len(d.nodes) for d in graph_documents)
total_rels = sum(len(d.relationships) for d in graph_documents)
print(f"Extracted {total_nodes} nodes and {total_rels} relationships.")

# 4. Connect to Neo4j AuraDB & store the graph
graph = Neo4jGraph(
    url=os.environ["NEO4J_URI"],
    username=os.environ["NEO4J_USERNAME"],
    password=os.environ["NEO4J_PASSWORD"],
    database=os.environ["NEO4J_DATABASE"],
)

# Optional: clear old demo nodes (Alice/Bob) before loading schemes
# graph.query("MATCH (n) DETACH DELETE n")

graph.add_graph_documents(graph_documents, include_source=True)
graph.refresh_schema()

print("\n=== UPDATED NEO4J SCHEMA ===")
print(graph.schema)
print("\nDone! You can now run 5_tn_scheme_chatbot.py")