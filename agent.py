"""Campus Mart assistant: one RAG tool + one MCP tool + a grounded agent.

Run from this folder:  python agent.py
"""
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain.mcp import MCPAdapter
from langchain.messages import AIMessage, HumanMessage
from langchain.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")  # reads GOOGLE_API_KEY

# ---- Models: Google Gemini (cloud) ----------------------------------------
# Put GOOGLE_API_KEY in the .env file next to this script. Never put it in code.
CHAT_MODEL = "gemini-3.5-flash-lite"
CHAT_PROVIDER = "google_genai"
EMBED_MODEL = "gemini-embedding-2"
EMBED_PROVIDER = "google_genai"

# ---- Step 2: RAG over the store policy -----------------------------------
text = (HERE / "data" / "store_policy.txt").read_text(encoding="utf-8")

# Split the policy into small overlapping chunks.
chunks = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50).split_text(text)

embeddings = init_embeddings(model=EMBED_MODEL, provider=EMBED_PROVIDER)

# Embed the chunks and keep them in memory.
# One chunk per call: gemini-embedding-2 can merge several inputs into one vector.
store = InMemoryVectorStore(embeddings)
for chunk in chunks:
    store.add_texts([chunk])


@tool
def search_policy(query: str) -> str:
    """Search the Campus Mart store policy: opening hours, returns, refunds,
    home delivery and fees, payment methods, loyalty points, damaged products."""
    docs = store.similarity_search(query, k=3)
    return "\n---\n".join(doc.page_content for doc in docs)


# ---- Step 4: the agent -----------------------------------------------------
SYSTEM_PROMPT = """You are the customer assistant of Campus Mart supermarket.
- Store rules (hours, returns, refunds, delivery, payment, loyalty, damaged items): call search_policy.
- Stock, availability or price of a product: call check_stock with the short product name. Never answer these from memory.
- A question with two parts: use a tool for each part.
- Use only facts returned by the tools. Copy numbers and prices exactly.
- Keep answers to 1-2 short sentences.
- If the question is about neither store rules nor a product's stock or price, call no tool.
- If no tool applies, or the tool results do not contain the answer (including "item not found"), reply exactly:
  I don't know. Please ask at the customer counter."""

QUESTIONS = [
    "Can I return an opened packet of biscuits?",
    "Is rice in stock, and what is its price?",
    "My order is Rs. 2,500. Is home delivery free?",
    "Is milk available, and can I pay with JazzCash?",
    "Who is the owner of Campus Mart?",
]


async def ask(agent, question: str) -> None:
    result = await agent.ainvoke({"messages": [HumanMessage(question)]})
    tools_used = [
        call["name"]
        for message in result["messages"]
        if isinstance(message, AIMessage)
        for call in message.tool_calls
    ]
    print(f"\nQ: {question}")
    print(f"Tools used: {tools_used or 'none'}")
    print(f"A: {result['messages'][-1].text}")


async def main() -> None:
    # Start the MCP server, load its tools, and give the agent both kinds of tool.
    async with MCPAdapter(HERE / "stock_server.py") as mcp:
        mcp_tools = await mcp.list_tools()
        agent = create_agent(
            model=init_chat_model(CHAT_MODEL, model_provider=CHAT_PROVIDER),
            tools=[search_policy, *mcp_tools],
            system_prompt=SYSTEM_PROMPT,
        )
        for question in QUESTIONS:
            await ask(agent, question)


if __name__ == "__main__":
    asyncio.run(main())