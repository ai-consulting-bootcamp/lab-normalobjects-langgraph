
import asyncio
from datetime import datetime, timezone
from typing import TypedDict, List, Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END


# Load OpenAI API key
load_dotenv(
    "/Users/ritasousa/Desktop/AI Consulting & Integration/WEEK_8/.env"
)

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# 1. DEFINE WORKFLOW STATE

class ComplaintState(TypedDict):
    complaint: str
    category: Optional[str]
    status: str
    validation_result: Optional[str]
    investigation_evidence: Optional[str]
    resolution: Optional[str]
    effectiveness: Optional[str]
    resolution_applied: bool
    customer_satisfaction: Optional[str]
    duplicate_of: Optional[str]
    workflow_path: List[str]
    timestamp: Optional[str]
    known_complaints: List[dict]


# 2. DEFINE WORKFLOW NODES

def intake_node(state: ComplaintState) -> ComplaintState:
    """Step 1: Parse and categorize the complaint."""

    print("\n[INTAKE] Processing complaint...")

    complaint = state["complaint"]
    complaint_lower = complaint.lower()

    categorization_prompt = f"""
Categorize this Downside Up complaint into exactly one category:

- portal: Portal timing, location or behavior
- monster: Creature behavior or interactions
- psychic: Psychic abilities or limitations
- environmental: Electricity, weather or physical environment
- other: Anything else

Complaint: {complaint}

Respond with ONLY the category name.
"""

    response = llm.invoke(
        [HumanMessage(content=categorization_prompt)]
    )

    category = response.content.strip().lower()

    # Apply explicit environmental indicators from Bloyce's Protocol
    if any(word in complaint_lower for word in [
        "power lines", "electricity", "weather", "power line"
    ]):
        category = "environmental"

    if category not in [
        "portal", "monster", "psychic", "environmental", "other"
    ]:
        category = "other"

    # Check for duplicate complaints from the same person
    duplicate_of = None
    known_complaints = state.get("known_complaints", [])

    person = (
        complaint_lower.split("who:")[-1]
        .split("what:")[0].strip()
    )

    for previous in known_complaints:
        previous_date = datetime.fromisoformat(previous["timestamp"])
        days_old = (
            datetime.now(timezone.utc) - previous_date
        ).days

        if (
            previous["person"] == person
            and previous["category"] == category
            and days_old <= 30
        ):
            duplicate_of = previous["id"]
            break

    new_state = {
        **state,
        "category": category,
        "duplicate_of": duplicate_of,
        "workflow_path": state.get("workflow_path", []) + ["intake"],
        "status": "intake"
    }

    print(f"[INTAKE] Category: {category}")

    if duplicate_of:
        print(f"[INTAKE] Duplicate linked to: {duplicate_of}")

    return new_state


def validate_node(state: ComplaintState) -> ComplaintState:
    """Step 2: Validate the complaint against protocol rules."""

    print("\n[VALIDATE] Checking complaint...")

    complaint = state["complaint"].lower()
    category = state["category"]

    required_details = ["who:", "what:", "when:", "where:"]

    if not all(detail in complaint for detail in required_details):
        result = "REJECTED: Missing essential details."

    elif category == "portal" and not any(
        word in complaint for word in ["portal", "time", "location", "opens"]
    ):
        result = "REJECTED: No portal anomaly described."

    elif category == "monster" and not any(
        word in complaint for word in [
            "demogorgon", "creature", "monster", "behavior", "fight"
        ]
    ):
        result = "REJECTED: No creature behavior described."

    elif category == "psychic" and not any(
        word in complaint for word in [
            "psychic", "mind", "ability", "lift", "power"
        ]
    ):
        result = "REJECTED: No psychic ability limitation described."

    elif category == "environmental" and not any(
        word in complaint for word in [
            "electricity", "power", "weather", "light", "lines"
        ]
    ):
        result = "REJECTED: No environmental anomaly described."

    elif category == "other":
        result = "ESCALATED: Manual review required."

    else:
        result = "VALIDATED"

    new_state = {
        **state,
        "validation_result": result,
        "workflow_path": state["workflow_path"] + ["validate"],
        "status": "validated" if result == "VALIDATED" else (
            "manual_review" if result.startswith("ESCALATED") else "rejected"
        )
    }

    print(f"[VALIDATE] {result}")

    return new_state


def investigate_node(state: ComplaintState) -> ComplaintState:
    """Step 3: Investigate the complaint and document evidence."""

    print("\n[INVESTIGATE] Gathering evidence...")

    category = state["category"]

    investigation_rules = {
        "portal": (
            "Investigate temporal patterns, location consistency "
            "and environmental factors."
        ),
        "monster": (
            "Gather creature behavioral data, interaction patterns "
            "and environmental triggers."
        ),
        "psychic": (
            "Document ability specifications, tested limitations "
            "and contextual factors."
        ),
        "environmental": (
            "Analyze power line activity, atmospheric conditions "
            "and anomaly correlation."
        ),
        "other": "Escalate evidence gathering to the manual review team."
    }

    evidence = investigation_rules[category]

    new_state = {
        **state,
        "investigation_evidence": evidence,
        "workflow_path": state["workflow_path"] + ["investigate"],
        "status": "investigated"
    }

    print(f"[INVESTIGATE] Evidence: {evidence}")

    return new_state


def resolve_node(state: ComplaintState) -> ComplaintState:
    """Step 4: Apply a category-specific resolution."""

    print("\n[RESOLVE] Preparing resolution...")

    category = state["category"]

    resolutions = {
        "portal": (
            "Apply Portal Monitoring Protocol: record timing "
            "and location anomalies."
        ),
        "monster": (
            "Apply Creature Containment Protocol: refer behavioral "
            "findings to the specialized creature team."
        ),
        "psychic": (
            "Apply Psychic Ability Assessment Protocol: document "
            "tested limits and arrange controlled assessment."
        ),
        "environmental": (
            "Apply Environmental Anomaly Protocol: refer power-line "
            "and atmospheric findings to the specialist team."
        ),
        "other": (
            "Apply Manual Review Protocol: escalate the complaint "
            "to the appropriate review team."
        )
    }

    effectiveness = (
        "medium" if category in ["monster", "environmental", "other"]
        else "high"
    )

    new_state = {
        **state,
        "resolution": resolutions[category],
        "effectiveness": effectiveness,
        "resolution_applied": True,
        "workflow_path": state["workflow_path"] + ["resolve"],
        "status": "resolved"
    }

    print(f"[RESOLVE] {resolutions[category]}")
    print(f"[RESOLVE] Predicted effectiveness: {effectiveness}")

    return new_state


def close_node(state: ComplaintState) -> ComplaintState:
    """Step 5: Confirm and log complaint closure."""

    print("\n[CLOSE] Processing closure...")

    if not state["resolution_applied"]:
        raise ValueError("Cannot close without an applied resolution.")

    satisfaction = "Customer satisfaction verification attempted."

    if state["effectiveness"] == "low":
        satisfaction += " A 30-day follow-up is required."

    timestamp = datetime.now(timezone.utc).isoformat()

    new_state = {
        **state,
        "customer_satisfaction": satisfaction,
        "timestamp": timestamp,
        "workflow_path": state["workflow_path"] + ["close"],
        "status": "closed"
    }

    print("[CLOSE] Resolution application confirmed.")
    print(f"[CLOSE] {satisfaction}")
    print(f"[CLOSE] Timestamp: {timestamp}")

    return new_state


# 3. BUILD THE LANGGRAPH WORKFLOW

workflow = StateGraph(ComplaintState)

workflow.add_node("intake", intake_node)
workflow.add_node("validate", validate_node)
workflow.add_node("investigate", investigate_node)
workflow.add_node("resolve", resolve_node)
workflow.add_node("close", close_node)

workflow.set_entry_point("intake")

workflow.add_edge("intake", "validate")


def route_after_validation(state: ComplaintState) -> str:
    """Only validated complaints proceed to investigation."""

    if state["validation_result"].startswith("REJECTED"):
        return "reject"

    if state["validation_result"].startswith("ESCALATED"):
        return "manual_review"

    return "investigate"


workflow.add_conditional_edges(
    "validate",
    route_after_validation,
    {
        "investigate": "investigate",
        "reject": END,
        "manual_review": END
    }
)

workflow.add_edge("investigate", "resolve")
workflow.add_edge("resolve", "close")
workflow.add_edge("close", END)

app = workflow.compile()


# 4. TEST WORKFLOW

test_complaints = [
    (
        "Who: Alex. What: The Downside Up portal opens at different "
        "times each day. When: 12 December 2026. Where: Hawkins Lab."
    ),
    (
        "Who: Sam. What: Demogorgons sometimes work together and "
        "sometimes fight. When: 13 December 2026. Where: Hawkins Forest."
    ),
    (
        "Who: El. What: She can move things with her mind but cannot "
        "lift heavy rocks. When: 14 December 2026. Where: Hawkins Lab."
    ),
    (
        "Who: Joyce. What: Creatures and power lines react strangely "
        "together. When: 15 December 2026. Where: Hawkins."
    ),
    (
        "This is not a valid complaint about something random."
    )
]


def visualize_workflow():
    """Display the workflow structure and execution logging."""

    print("\nWORKFLOW GRAPH:")
    print(app.get_graph().draw_mermaid())


async def main():

    known_complaints = []

    print("\nTesting workflow with sample complaints...\n")

    for number, complaint in enumerate(test_complaints, start=1):

        print("\n" + "=" * 60)
        print(f"COMPLAINT {number}")
        print("=" * 60)

        initial_state = {
            "complaint": complaint,
            "category": None,
            "status": "new",
            "validation_result": None,
            "investigation_evidence": None,
            "resolution": None,
            "effectiveness": None,
            "resolution_applied": False,
            "customer_satisfaction": None,
            "duplicate_of": None,
            "workflow_path": [],
            "timestamp": None,
            "known_complaints": known_complaints
        }

        result = await app.ainvoke(initial_state)

        print("\nFINAL RESULT:")
        print("Category:", result["category"])
        print("Status:", result["status"])
        print("Validation:", result["validation_result"])
        print("Workflow path:", " -> ".join(result["workflow_path"]))

        if result["investigation_evidence"]:
            print("Evidence:", result["investigation_evidence"])

        if result["resolution"]:
            print("Resolution:", result["resolution"])

        if result["status"] == "closed":
            known_complaints.append({
                "id": f"complaint_{number}",
                "person": (
                    complaint.lower().split("who:")[-1]
                    .split("what:")[0].strip()
                ),
                "category": result["category"],
                "timestamp": result["timestamp"]
            })

    visualize_workflow()


if __name__ == "__main__":
    asyncio.run(main())
