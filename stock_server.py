"""MCP server: live stock and prices for Campus Mart.

Run by agent.py through MCP (stdio). To test it alone:  python stock_server.py
"""
from fastmcp import FastMCP

mcp = FastMCP("stock-server")

# A tiny "database": product -> size, quantity on shelf, price in Rs.
STOCK = {
    "milk": {"size": "1 litre", "qty": 24, "price": 280},
    "rice": {"size": "5 kg", "qty": 0, "price": 1650},
    "eggs": {"size": "1 dozen", "qty": 40, "price": 420},
    "cooking oil": {"size": "1 litre", "qty": 15, "price": 610},
    "bread": {"size": "large loaf", "qty": 30, "price": 180},
    "tea": {"size": "500 g", "qty": 8, "price": 950},
}


@mcp.tool
def check_stock(item: str) -> dict:
    """Check whether one product is in stock, and its price in Rs.
    Use a short product name like "rice" or "cooking oil"."""
    query = item.lower()

    # TODO 4: loop over STOCK.items(). If a product name is inside `query`, return:
    #   {"item": name, "size": ..., "in_stock": qty > 0, "quantity": ..., "price_rs": ...}
    # If no product matches, return:
    #   {"error": "item not found", "available_items": list(STOCK)}
    return {"error": "TODO 4 not done yet"}


if __name__ == "__main__":
    mcp.run()
