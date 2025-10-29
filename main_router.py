# main_router.py
from servers.sales_analyzer import get_sales_response
from servers.hr_policy_qa import get_hr_response
from servers.content_generator import generate_content

def route_query(query: str):
    q = query.lower()
    if any(k in q for k in ["sales", "revenue", "profit", "report", "transaction", "customer", "quarter"]):
        return get_sales_response(query)
    elif any(k in q for k in ["policy", "leave", "holiday", "reimbursement", "finance", "expense", "it", "security", "guideline", "rule"]):
        return get_hr_response(query)
    elif any(k in q for k in ["email", "memo", "draft", "write", "announcement", "invite", "message"]):
        return generate_content(query)
    else:
        return "🤖 Sorry, I couldn't classify your query. Try asking about sales, policies, or drafting content."

if __name__ == "__main__":
    print("Smart Office Assistant (CLI) — type 'exit' to stop.")
    while True:
        query = input("You: ")
        if query.lower() in ("exit", "quit"):
            break
        print("\nAssistant:")
        print(route_query(query))
        print("-" * 50)
