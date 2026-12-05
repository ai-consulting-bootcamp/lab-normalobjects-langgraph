import os
import json
from typing import TypedDict, List
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END

load_dotenv()
assert os.getenv("OPENAI_API_KEY"), "OPENAI_API_KEY not found in .env"

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

VALID_CATEGORIES = ["portal", "monster", "psychic", "environmental"]


# ---------- State ----------
class ComplaintState(TypedDict, total=False):
    complaint: str
    category: str
    is_valid: bool
    validation_reason: str
    investigation: str
    resolution: str
    status: str
    workflow_path: List[str]


# ---------- Nodes ----------
def intake_node(state: ComplaintState) -> ComplaintState:
    """Step 1: Intake - Parse and categorize the complaint"""
    print("\n[INTAKE] Processing complaint...")

    complaint = state["complaint"]

    categorization_prompt = f"""Categorize this Downside Up complaint into one of these categories:
- portal: Issues with portal timing, location, or behavior
- monster: Issues with creature behavior (demogorgons, etc.)
- psychic: Issues with psychic abilities or limitations
- environmental: Issues with electricity, weather, or physical environment
- other: Anything else

Complaint: {complaint}

Respond with ONLY the category name (portal, monster, psychic, environmental, or other)."""

    response = llm.invoke([HumanMessage(content=categorization_prompt)])
    category = response.content.strip().lower().strip(".\"' ")

    print(f"[INTAKE] Categorized as: {category}")
    return {
        **state,
        "category": category,
        "workflow_path": state.get("workflow_path", []) + ["intake"],
        "status": "intake",
    }


def validate_node(state: ComplaintState) -> ComplaintState:
    """Step 2: Validate - rule-based check, no LLM"""
    print("[VALIDATE] Checking category against rules...")
    category = state.get("category", "")

    if category in VALID_CATEGORIES:
        is_valid = True
        reason = f"category '{category}' is in allowed list {VALID_CATEGORIES}"
    else:
        is_valid = False
        reason = f"category '{category}' is NOT in allowed list {VALID_CATEGORIES}"

    print(f"[VALIDATE] Valid: {is_valid} | Reason: {reason}")
    return {
        **state,
        "is_valid": is_valid,
        "validation_reason": reason,
        "workflow_path": state.get("workflow_path", []) + ["validate"],
        "status": "validated" if is_valid else "invalid",
    }


def reject_node(state: ComplaintState) -> ComplaintState:
    """Invalid complaints end here"""
    print("[REJECT] Complaint rejected.")
    return {
        **state,
        "resolution": "Rejected: not a recognised Downside Up issue. "
                      f"Reason: {state.get('validation_reason')}",
        "workflow_path": state.get("workflow_path", []) + ["reject"],
        "status": "rejected",
    }


def investigate_node(state: ComplaintState) -> ComplaintState:
    """Step 3: Investigate - find likely cause"""
    print("[INVESTIGATE] Looking for the cause...")
    prompt = f"""You investigate complaints about the Downside Up.
Category: {state['category']}
Complaint: {state['complaint']}

In 2-3 sentences, explain the most likely cause.
Use only what the complaint says. If information is missing, say what is missing."""

    response = llm.invoke([HumanMessage(content=prompt)])
    investigation = response.content.strip()
    print(f"[INVESTIGATE] {investigation[:120]}...")
    return {
        **state,
        "investigation": investigation,
        "workflow_path": state.get("workflow_path", []) + ["investigate"],
        "status": "investigated",
    }


def resolve_node(state: ComplaintState) -> ComplaintState:
    """Step 4: Resolve - propose a fix based on the investigation"""
    print("[RESOLVE] Proposing a fix...")
    prompt = f"""Complaint: {state['complaint']}
Investigation findings: {state['investigation']}

Propose ONE concrete fix in 2-3 sentences, based only on the findings above."""

    response = llm.invoke([HumanMessage(content=prompt)])
    resolution = response.content.strip()
    print(f"[RESOLVE] {resolution[:120]}...")
    return {
        **state,
        "resolution": resolution,
        "workflow_path": state.get("workflow_path", []) + ["resolve"],
        "status": "resolved",
    }


def close_node(state: ComplaintState) -> ComplaintState:
    """Step 5: Close - confirm completion"""
    print("[CLOSE] Complaint closed.")
    return {
        **state,
        "workflow_path": state.get("workflow_path", []) + ["close"],
        "status": "closed",
    }


# ---------- Routing ----------
def route_after_validate(state: ComplaintState) -> str:
    return "investigate" if state.get("is_valid") else "reject"


# ---------- Graph ----------
workflow = StateGraph(ComplaintState)

workflow.add_node("intake", intake_node)
workflow.add_node("validate", validate_node)
workflow.add_node("reject", reject_node)
workflow.add_node("investigate", investigate_node)
workflow.add_node("resolve", resolve_node)
workflow.add_node("close", close_node)

workflow.set_entry_point("intake")
workflow.add_edge("intake", "validate")
workflow.add_conditional_edges(
    "validate",
    route_after_validate,
    {"investigate": "investigate", "reject": "reject"},
)
workflow.add_edge("investigate", "resolve")
workflow.add_edge("resolve", "close")
workflow.add_edge("close", END)
workflow.add_edge("reject", END)

app = workflow.compile()


# ---------- Run tests ----------
if __name__ == "__main__":
    # Step 5: save the graph diagram (paste into mermaid.live to view)
    with open("workflow_graph.mmd", "w") as f:
        f.write(app.get_graph().draw_mermaid())

    test_complaints = [
        "The Downside Up portal opens at different times each day. How do I predict when?",
        "Demogorgons sometimes work together and sometimes fight. What's their deal?",
        "El can move things with her mind but can't lift heavy rocks. Why?",
        "Why do creatures and power lines react so strangely together?",
        "This is not a valid complaint about something random",  # should be rejected
    ]

    print("\nTesting workflow with sample complaints...\n")
    results = []

    for i, complaint in enumerate(test_complaints, 1):
        print("=" * 70)
        print(f"TEST {i}: {complaint}")
        final = app.invoke({"complaint": complaint, "workflow_path": []})
        print(f"PATH: {' -> '.join(final['workflow_path'])}")
        print(f"STATUS: {final['status']}")
        results.append(final)

    with open("workflow_results.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 70)
    print("SUMMARY")
    for r in results:
        print(f"- [{r['status']}] {r.get('category')} | {' -> '.join(r['workflow_path'])}")
    print("\nSaved: workflow_results.json, workflow_graph.mmd")
