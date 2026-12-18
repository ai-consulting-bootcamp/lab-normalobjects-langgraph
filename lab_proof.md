# Lab Proof — NormalObjects: Creative Complaint Handler

## 1. Project Overview

This exercise uses LangChain to build a creative complaint handler inspired by Stranger Things.

The agent receives a complaint, selects relevant tools and combines their responses to generate a creative answer.

## 2. Code and Workflow

The complete implementation is available here:

[normalobjects_langchain.py](normalobjects_langchain.py)

The script includes the four custom tools, the LangChain agent, sample complaints and the tool usage tracker.

## 3. Tools Created

Four custom tools were implemented:

1. **consult_demogorgon** — Provides humorous responses from the Demogorgon's perspective.
2. **check_hawkins_records** — Searches fictional Hawkins records for relevant information.
3. **cast_interdimensional_spell** — Generates creative spells to address a problem.
4. **gather_party_wisdom** — Collects advice from the D&D party.

## 4. Test Run

The script was executed successfully using:

`python normalobjects_langchain.py`

**Input — Sample complaint:**

"Why do demogorgons sometimes eat people and sometimes don't?"

The agent selected and combined several tools to respond to the complaint.

## 5. Evidence Produced

The terminal output showed the tools being invoked and their individual responses.

The Tool Usage Tracker recorded:

- Total tool calls: **8**
- consult_demogorgon: 3
- check_hawkins_records: 2
- cast_interdimensional_spell: 1
- gather_party_wisdom: 2

Most used tool: **consult_demogorgon**

The tool sequence was:

`consult_demogorgon → gather_party_wisdom → check_hawkins_records → cast_interdimensional_spell → consult_demogorgon → consult_demogorgon → check_hawkins_records → gather_party_wisdom`

## 6. Final Output

The agent generated a combined response explaining that the Demogorgon's feeding behaviour is inconsistent, included the party's advice and the information available in Hawkins records, and suggested three creative solutions:

- Chanting "Bemca Becma Becma" while holding a Walkman.
- Arranging three personal objects in a triangle.
- Creating a salt circle with a compass in the centre.

This demonstrated that the agent could combine multiple tool outputs into one final response.

## 7. Failure or Limitation Encountered

Initially, the tool usage tracker returned zero calls because it was not connected to the agent's execution results.

This was corrected by enabling `return_intermediate_steps=True` in the AgentExecutor and tracking the tools used in those intermediate steps.

After the correction, the tracker successfully recorded all eight tool calls.

## 8. LangChain Agent vs. LangGraph

The LangChain agent uses a flexible approach: the model decides which tools to call and in what order, depending on the complaint.

LangGraph provides a more structured approach, where workflows can be defined through nodes and transitions. This offers more control over the execution process.