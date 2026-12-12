"""Campus Mart assistant: one RAG tool + one MCP tool + a grounded agent.

Run from this folder:  python agent.py
"""
import asyncio
from pathlib import Path

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain.mcp import MCPAdapter
from langchain.messages import AIMessage, HumanMessage
from langchain.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

HERE = Path(__file__).parent

# ---- Models: use the same ones as your course project --------------------
# Ollama (local):  ollama pull qwen3.5:4b   and   ollama pull nomic-embed-text
# Gemini (cloud):  CHAT_PROVIDER = "google_genai", set the GOOGLE_API_KEY variable
CHAT_MODEL = "qwen3.5:4b"
CHAT_PROVIDER = "ollama"
EMBED_MODEL = "nomic-embed-text"
EMBED_PROVIDER = "ollama"

# ---- Step 2: RAG over the store policy -----------------------------------
text = (HERE / "data" / "store_policy.txt").read_text(encoding="utf-8")

# TODO 1: split `text` into chunks of 300 characters with 50 characters of overlap.
#   Hint: RecursiveCharacterTextSplitter(chunk_size=..., chunk_overlap=...).split_text(text)
splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50
)

chunks = splitter.split_text(text)

embeddings = init_embeddings(model=EMBED_MODEL, provider=EMBED_PROVIDER)

# TODO 2: embed the chunks and keep them in an in-memory vector store.
#   Hint: InMemoryVectorStore.from_texts(chunks, embeddings)
store = InMemoryVectorStore.from_texts(chunks, embeddings)


@tool
def search_policy(query: str) -> str:
    """Search the Campus Mart store policy: opening hours, returns, refunds,
    home delivery and fees, payment methods, loyalty points, damaged products."""

    docs = store.similarity_search(query, k=3)

    return "\n---\n".join(
        doc.page_content for doc in docs
    )


# ---- Step 4: the agent -----------------------------------------------------
SYSTEM_PROMPT = """You are the customer assistant of Campus Mart.
- Store rules (hours, returns, refunds, delivery, payment, loyalty, damaged items): call search_policy.
- Questions about product availability, stock quantity, or price: call check_stock.
- A question with two parts: use a tool for each part.
- Use only facts returned by the tools. Copy numbers and prices exactly.
- Keep answers to 1-2 short sentences.
- If neither tool can answer the question, do not guess or use outside knowledge. Reply exactly:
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
    async with MCPAdapter(HERE / "stock_server.py") as mcp:
        mcp_tools = await mcp.list_tools()

        agent = create_agent(
            model=init_chat_model(
                CHAT_MODEL,
                model_provider=CHAT_PROVIDER
            ),
            tools=[search_policy, *mcp_tools],
            system_prompt=SYSTEM_PROMPT,
        )

        for question in QUESTIONS:
            await ask(agent, question)


if __name__ == "__main__":
    asyncio.run(main())
