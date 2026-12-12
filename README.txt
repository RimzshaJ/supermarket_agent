HCCDA-AI FINAL LAB 2 - CAMPUS MART ASSISTANT (45-60 minutes)
==============================================================
Name  : RIMSHA JAVED
Trade : HCCDA-AI-Morning Batch-2
Build a small AI agent for a supermarket. It answers store-policy questions
with RAG (search_policy) and stock/price questions with an MCP tool
(check_stock). If neither tool has the answer, it says it does not know.

FOLDER
  supermarket_agent/
    data/store_policy.txt   Store rules: the RAG source. Do not edit.
    stock_server.py         MCP server with the check_stock tool    -> TODO 4
    agent.py                RAG tool + agent + 5 test questions    -> TODO 1-3, 5-6

SETUP
  Use your course project environment (it already has these packages), or:
    pip install "langchain[mcp]" langchain-text-splitters fastmcp langchain-ollama langchain-google-genai
  Models (same as the course project):
    ollama pull nomic-embed-text
    ollama pull qwen3.5:4b
  To use Gemini for chat instead, change CHAT_MODEL and CHAT_PROVIDER at the
  top of agent.py and set the GOOGLE_API_KEY environment variable.

STEPS
  1. Read data/store_policy.txt.                                  (5 min)
  2. agent.py   TODO 1-3: chunk the policy, store the chunks in a
                vector store, finish search_policy.               (15 min)
  3. stock_server.py  TODO 4: finish check_stock.                 (10 min)
       Check the server starts:  python stock_server.py   (Ctrl+C to stop)
  4. agent.py   TODO 5-6: finish the prompt, load the MCP tool,
                build the agent with BOTH tools.                  (15 min)
  5. Run from inside this folder:  python agent.py                (5 min)
  6. Take screenshots of the answers to all 5 questions.          (5 min)

WHAT GOOD OUTPUT LOOKS LIKE
  Policy question       -> Tools used: ['search_policy']
  Stock / price         -> Tools used: ['check_stock']
  Two-part question     -> both tools
  Unknown question      -> Tools used: none, and the exact "I don't know" reply
  The FastMCP box at the start shows that your MCP server started.

COMMON ERRORS
  "connection refused" on embeddings/chat  -> Ollama is not running: start it.
  "No such file" for store_policy.txt     -> run python agent.py from inside supermarket_agent/.
  Agent never calls check_stock            -> check TODO 5a and that tools=[...] has the MCP tools.

SUBMIT (in the Google Form)
  - The code of agent.py and stock_server.py (copy and paste).
  - Your screenshots of the 5 answers.
  - Never submit an API key: remove it from the code first.
