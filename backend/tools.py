"""Agents ke tools. Data fake (in-memory) hai taake project simple rahe."""
from langchain_core.tools import tool

from rag import search_policies

ORDERS = {
    "1001": {"status": "Shipped", "item": "Wireless Earbuds", "eta": "2 days", "total": 4500},
    "1002": {"status": "Processing", "item": "Cotton Kurta", "eta": "5 days", "total": 2200},
    "1003": {"status": "Delivered", "item": "Water Bottle", "eta": "-", "total": 1200},
}


@tool
def get_order_status(order_id: str) -> str:
    """Order ID se order ka status, item, delivery ETA aur total batata hai."""
    order = ORDERS.get(order_id.strip())
    if not order:
        return f"Order {order_id} nahi mila. Please ID dobara check karein."
    return (
        f"Order {order_id}: {order['item']} | Status: {order['status']} | "
        f"ETA: {order['eta']} | Total: Rs. {order['total']}"
    )


@tool
def create_return_request(order_id: str, reason: str) -> str:
    """Delivered order ke liye return request banata hai."""
    order = ORDERS.get(order_id.strip())
    if not order:
        return f"Order {order_id} nahi mila."
    if order["status"] != "Delivered":
        return f"Order {order_id} abhi '{order['status']}' hai, return sirf delivery ke baad ho sakta hai."
    return f"Return request ban gayi (Order {order_id}, reason: {reason}). Ticket: RET-{order_id}."


@tool
def search_store_policies(question: str) -> str:
    """Store ki policies (return, refund, shipping, payment, warranty) me se jawab dhoondta hai (RAG)."""
    return search_policies(question)


order_tools = [get_order_status, create_return_request]
policy_tools = [search_store_policies]
