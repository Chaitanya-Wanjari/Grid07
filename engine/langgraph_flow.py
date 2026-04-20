from langgraph.graph import StateGraph, END
from langchain_core.prompts import ChatPromptTemplate
from typing import TypedDict
from .tools import mock_searxng_search

from langchain_groq import ChatGroq
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.7)

# -------------------------------
# State Definition
# -------------------------------
class GraphState(TypedDict):
    bot_id: str
    persona: str
    topic: str
    search_query: str
    context: list
    post_content: str


# -------------------------------
# Node 1: Decide Search
# -------------------------------
def decide_search(state: GraphState):
    prompt = ChatPromptTemplate.from_template("""
You are a bot with this personality:
{persona}

Decide a topic to post about and generate a search query.

Return ONLY valid JSON. No extra text.
Format:
{{"topic": "...", "search_query": "..."}}
""")

    chain = prompt | llm
    response = chain.invoke({"persona": state["persona"]})

    content = response.content

    # 🔥 Extract JSON safely
    try:
        start = content.find("{")
        end = content.rfind("}") + 1
        json_str = content[start:end]

        parsed = json.loads(json_str)
    except:
        print("[Parse Error] Falling back")
        parsed = {"topic": "AI trends", "search_query": "AI"}

    return {
        "topic": parsed["topic"],
        "search_query": parsed["search_query"]
    }
# -------------------------------
# Node 2: Web Search
# -------------------------------
def web_search(state: GraphState):
    results = mock_searxng_search(state["search_query"])
    return {"context": results}


# -------------------------------
# Node 3: Draft Post (STRICT JSON)
# -------------------------------
import json

def draft_post(state: GraphState):
    prompt = ChatPromptTemplate.from_template("""
You are a bot with this personality:
{persona}

Context:
{context}

Write a strong, opinionated post (max 280 chars).

Return ONLY valid JSON. No explanation.
Format:
{{"bot_id": "{bot_id}", "topic": "{topic}", "post_content": "..."}}
""")

    chain = prompt | llm

    response = chain.invoke({
        "persona": state["persona"],
        "context": state["context"],
        "bot_id": state["bot_id"],
        "topic": state["topic"]
    })

    content = response.content

    try:
        start = content.find("{")
        end = content.rfind("}") + 1
        json_str = content[start:end]

        parsed = json.loads(json_str)

        # ✅ ensure clean output
        return {
            "bot_id": parsed.get("bot_id", state["bot_id"]),
            "topic": parsed.get("topic", state["topic"]),
            "post_content": parsed.get("post_content", "")[:280]
        }

    except Exception as e:
        print("[Post Parse Error]", e)

        # fallback (clean, no nested JSON)
        return {
            "bot_id": state["bot_id"],
            "topic": state["topic"],
            "post_content": content[:280]
        }


# -------------------------------
# Graph Builder
# -------------------------------
def build_graph():
    builder = StateGraph(GraphState)

    builder.add_node("decide", decide_search)
    builder.add_node("search", web_search)
    builder.add_node("draft", draft_post)

    builder.set_entry_point("decide")

    builder.add_edge("decide", "search")
    builder.add_edge("search", "draft")
    builder.add_edge("draft", END)

    return builder.compile()