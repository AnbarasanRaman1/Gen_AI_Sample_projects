import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_neo4j import Neo4jGraph, GraphCypherQAChain

load_dotenv(Path(__file__).parent / ".env")

# 1. Connect to Neo4j AuraDB
graph = Neo4jGraph(
    url=os.environ["NEO4J_URI"],
    username=os.environ["NEO4J_USERNAME"],
    password=os.environ["NEO4J_PASSWORD"],
    database=os.environ["NEO4J_DATABASE"],
)
graph.refresh_schema()

# 2. Initialize LLM & GraphCypherQAChain
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

chain = GraphCypherQAChain.from_llm(
    llm=llm,
    graph=graph,
    verbose=True,                # Shows the generated Cypher query (great for your assignment demo!)
    allow_dangerous_requests=True,
    return_intermediate_steps=True,
)

# 3. Interactive Chatbot Loop
print("=== Tamil Nadu Schemes KG RAG Chatbot ===")
print("Type 'exit' or 'quit' to stop.\n")

while True:
    question = input("You: ").strip()
    if question.lower() in {"exit", "quit"}:
        print("Goodbye!")
        break
    if not question:
        continue

    try:
        response = chain.invoke({"query": question})
        print(f"\nBot: {response['result']}\n")
    except Exception as e:
        print(f"\nBot (Error): Could not answer that question — {e}\n")