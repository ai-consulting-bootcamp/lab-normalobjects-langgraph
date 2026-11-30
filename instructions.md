# Chaos agent: tools, lore, less questionable judgments

> **How you'll submit this lab**
>
> This repo is your lab. Fork it, do the work described below in your fork, then open a pull
> request back into this repository. An AI reviewer will check your PR against `rubric.md` and
> leave feedback directly on the PR. See `README.md` for the full workflow.

**Scenario**  
Welcome back to the Downside Up Complaint Bureau! Now you're building "Bloyce's Protocol" - a structured, rule-based complaint processing system. Unlike the creative agent, this system must follow strict workflows and document every step.

**Learning Objectives**
- [ ] Build structured agent workflow using LangGraph state machine
- [ ] Implement defined nodes and edges for complaint processing
- [ ] Create rule-based complaint processing system
- [ ] Understand state management in agentic workflows
- [ ] Compare structured LangGraph approach with freeform LangChain agents

**Estimated Time:** 120-150 minutes

**Prerequisites:**
- [ ] Understanding of LangGraph concepts
- [ ] Familiarity with state machines
- [ ] Experience with LangChain (from previous lab)
- [ ] Basic Python programming

---

## Core path

1. Complete **Bloyce's Protocol Rules**.
2. Complete **Intake Rules**.
3. Complete **Validation Rules**.
4. Complete **Investigation Rules**.
5. Complete **Resolution Rules**.
6. Complete **Closure Rules**.
7. Complete **Step-by-Step Instructions**.
8. Complete **Step 1: Setup and State Definition**.

> **Work requirement:** The tips provide guidance and partial templates. They do not provide the complete solution. You must do the work, run the checks, and explain your own result.

## Introduction

This is Lab 2 of the NormalObjects project. While Lab 1 (Tuesday) used LangChain for creative, freeform problem-solving, this lab uses LangGraph to build a structured, rule-based workflow that must follow specific steps.

**Why this matters:**
- Real-world systems often need structured processes
- Compliance and auditing require traceable workflows
- Consistency is critical for certain applications
- Understanding both approaches helps you choose the right tool

**Success criteria:**
- [ ] Successfully built LangGraph state machine
- [ ] Workflow follows defined steps (intake → validate → investigate → resolve → close)
- [ ] State is properly managed throughout workflow
- [ ] System provides traceable, consistent results

---

## Reference Materials

**Documentation:**
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangGraph State Management](https://langchain-ai.github.io/langgraph/tutorials/state/)
- [Building Workflows](https://langchain-ai.github.io/langgraph/how-tos/build-workflows/)

**Project Context:**
This is Lab 2 of NormalObjects. Lab 1 (Tuesday) implemented the creative version using LangChain.

---

## Bloyce's Protocol Rules

These rules must be implemented in your LangGraph workflow to ensure consistent, traceable complaint processing.

### Intake Rules

- All complaints must be parsed and categorized into exactly one of five categories:
  - `portal`: Issues with portal timing, location, or behavior
  - `monster`: Issues with creature behavior (demogorgons, etc.)
  - `psychic`: Issues with psychic abilities or limitations
  - `environmental`: Issues with electricity, weather, or physical environment
  - `other`: Anything else
- Complaints missing essential details (who, what, when, where) should be flagged for clarification before proceeding
- Duplicate complaints (same issue from same person within 30 days) must be linked and consolidated

### Validation Rules

- **Portal complaints** are valid only if they reference specific location or timing anomalies
- **Monster complaints** require description of creature behavior or interactions
- **Psychic complaints** must reference specific ability limitations or malfunctions
- **Environmental complaints** need connection to electricity, weather, or observable physical phenomena
- **Other category** complaints are automatically escalated for manual review
- Complaints lacking sufficient detail to route properly → **REJECT** and request clarification

### Investigation Rules

- **Portal issues:** Investigate temporal patterns, location consistency, and environmental factors
- **Monster issues:** Gather behavioral data, interaction patterns, and environmental triggers
- **Psychic issues:** Document ability specifications, tested limitations, and contextual factors
- **Environmental issues:** Analyze power line activity, atmospheric conditions, and anomaly correlation
- Investigation must produce documented evidence before moving to resolution
- No investigation can proceed without successful validation

### Resolution Rules

- Resolutions must be specific to the categorized complaint type
- All resolutions must reference established Downside Up procedures or protocols
- Resolutions categorized as `environmental` or `monster` may require escalation to specialized teams
- Each resolution must include a predicted effectiveness rating: `high`, `medium`, or `low`
- No resolution can be applied without documented investigation results

### Closure Rules

- Closure requires confirmation that the resolution was applied
- Customer satisfaction verification must be attempted before closure
- Closed complaints must be logged with: category, resolution, outcome, and timestamp
- Complaints with low effectiveness ratings require 30-day follow-up checkpoints
- **No complaint can skip steps** — workflow must follow: `intake → validate → investigate → resolve → close`

---

## Step-by-Step Instructions

### Step 1: Setup and State Definition

**Objective:** Set up LangGraph and define the state structure.

**What to do:**
1. Create a new file: `normalobjects_langgraph.py`
2. Install required packages
3. Define the state TypedDict

---

### Step 2: Define Workflow Nodes

**Objective:** Create node functions for each step in the workflow.

**What to do:**
1. Create intake node (parse complaint)
2. Create validation node (check against rules)
3. Create investigation node (gather information)
4. Create resolution node (apply fix)
5. Create closure node (confirm completion)

**Code template:**
<details>
<summary>Show code for this step (python)</summary>

```python
def intake_node(state: ComplaintState) -> ComplaintState:
    """Step 1: Intake - Parse and categorize the complaint"""
    print("\n[INTAKE] Processing complaint...")
    
    complaint = state["complaint"]
    
    # Categorize complaint using LLM
    categorization_prompt = f"""Categorize this Downside Up complaint into one of these categories:
- portal: Issues with portal timing, location, or behavior
- monster: Issues with creature behavior (demogorgons, etc.)
- psychic: Issues with psychic abilities or limitations
- environmental: Issues with electricity, weather, or physical environment
- other: Anything else

Complaint: {complaint}

Respond with ONLY the category name (portal, monster, psychic, environmental, or other)."""

    response = llm.invoke([HumanMessage(content=categorization_prompt)])
    category = response.content.strip().lower()
    
    # Update state
    new_state = {
        **state,
        "category": category,
        "workflow_path": state.get("workflow_path", []) + ["intake"],
        "status": "intake"
    }
    
    print(f"[INTAKE] Categorized as: {category}")
    return new_state

```

</details>

---

### Step 3: Build the Graph

**Objective:** Connect nodes with edges to create the workflow graph.

**What to do:**
1. Create StateGraph
2. Add all nodes
3. Define edges (linear and conditional)
4. Compile the graph

**Code template:**
<details>
<summary>Show code for this step (python)</summary>

```python
# Create the graph, INCOMPLETE EXAMPLE - YOU MUST CONNECT AS YOU WISH
workflow = StateGraph(ComplaintState)

# Add nodes
workflow.add_node("intake", intake_node)

# Define edges
workflow.set_entry_point("intake")  # Start here

# Intake always goes to validate
workflow.add_edge("intake", "validate")

# Linear flow: investigate → resolve → close
workflow.add_edge("investigate", "resolve")
workflow.add_edge("resolve", "close")

# Close goes to end
workflow.add_edge("close", END)

# Compile the graph
app = workflow.compile()
```

</details>

---

### Step 4: Test the Workflow

**Objective:** Test the structured workflow with sample complaints.

**Code template:**
<details>
<summary>Show code for this step (python)</summary>

```python

test_complaints = [
    "The Downside Up portal opens at different times each day. How do I predict when?",
    "Demogorgons sometimes work together and sometimes fight. What's their deal?",
    "El can move things with her mind but can't lift heavy rocks. Why?",
    "Why do creatures and power lines react so strangely together?",
    "This is not a valid complaint about something random"  # Should be rejected
]

print("\nTesting workflow with sample complaints...\n")

```

</details>

---

### Step 5: Visualize Workflow Execution

**Objective:** Create a function to visualize the workflow path or monitor the workflow path via logging.

---

### Step 6: Compare with LangChain Approach

**Objective:** Document differences between structured and creative approaches.

---

## Submission Guidelines

Submit one `lab_proof.md` with the code or workflow export, one run or query with its input, the evidence it produced, the final output, and one failure or limitation you hit.

- Make `lab_proof.md` the entry point for the reviewer.
- Keep supporting files next to it and link them from `lab_proof.md`.

## Extension Activities (Optional)

1. **Add parallel processing:** Investigate multiple categories simultaneously
2. **Add retry logic:** Retry failed steps with error handling
3. **Add human approval:** Include human-in-the-loop for certain resolutions
4. **Add persistence:** Save workflow state to database
5. **Create web interface:** Build UI to submit and track complaints

---

## Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [State Management Tutorial](https://langchain-ai.github.io/langgraph/tutorials/state/)
- [Conditional Edges Guide](https://langchain-ai.github.io/langgraph/how-tos/add-conditional-edges/)

---

## Troubleshooting

**Issue:** Workflow stops at a node
- **Solution:** Check node return values match state structure, verify edges are properly defined

**Issue:** Conditional routing doesn't work
- **Solution:** Ensure routing function returns valid node names, check conditional edge mapping

**Issue:** State not updating between nodes
- **Solution:** Make sure nodes return updated state dictionaries, check state structure matches TypedDict

**Issue:** Workflow goes to wrong node
- **Solution:** Verify edge definitions, check conditional routing logic, review entry point

## Progressive tips and templates

Use this section after you try the core path.

### Tip 1: Complete one checkpoint

Finish one task and record its evidence before you start the next task.

### Tip 2: Open only the help for the current task

If the lab contains a collapsed code block, open the block for the current step. The block is a partial template. It is not the complete solution.

### Tip 3: Ask for one missing piece

If you are stuck, state the task, the result you expected, the result you observed, and the smallest check you tried.

## Learning flow and CFU

Use this workflow for the lab.

1. Complete the core path before you start optional work.
2. Work on one step at a time. Use a 20-minute work block.
3. After each block, write one sentence: what changed, what you observed, or what you will check next.
4. If you are stuck for 10 minutes, stop. Record the symptom, two possible causes, and the smallest next check.
5. Use AI for explanation, review, or debugging. Keep the final code, evidence, and decisions in your own files.

### CFU check

Submit `lab_proof.md` with these five items:

- The lab goal and the artifact that you changed.
- One input or run and the evidence that it produced.
- The final output.
- One failure, limitation, or unanswered question.
- One reusable rule for your next lab.

Use short sentences. Name files, commands, inputs, and outputs. This check supports clear technical writing, focused task steps, and structured reflection.
