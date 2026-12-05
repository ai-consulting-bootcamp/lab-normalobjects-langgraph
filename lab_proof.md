# Lab Proof: NormalObjects Strict Complaint Processor (LangGraph)

## 1. What I built

A LangGraph `StateGraph` that processes Downside Up complaints through fixed steps:

```
intake -> validate -> investigate -> resolve -> close
                 \
                  -> reject   (if category is not allowed)
```

| Node | What it does | LLM? |
|---|---|---|
| `intake` | Categorises the complaint (portal / monster / psychic / environmental / other) | Yes |
| `validate` | Checks the category against an allowed list in plain Python | **No (rule)** |
| `reject` | Ends the flow for invalid complaints and records the reason | No |
| `investigate` | Explains the likely cause, using only the complaint text | Yes |
| `resolve` | Proposes one fix, based only on the investigation findings | Yes |
| `close` | Marks the complaint closed | No |

Every node appends its name to `workflow_path` in the state, so each run leaves a trace.

**Files**
- [`normalobjects_langgraph.py`](normalobjects_langgraph.py): code (state, nodes, graph, tests)
- [`workflow_results.json`](workflow_results.json): full final state for all 5 test complaints (evidence)
- [`workflow_graph.mmd`](workflow_graph.mmd): Mermaid diagram of the graph (paste into https://mermaid.live)

**Run:** `pip install langgraph langchain langchain-openai python-dotenv`, add `OPENAI_API_KEY` to `.env`, then `python normalobjects_langgraph.py`.
Model: `gpt-4o-mini`, temperature 0.

## 2. One query traced end to end

**Query (Test 1):** "The Downside Up portal opens at different times each day. How do I predict when?"

**Trace (console log):**
```
[INTAKE] Categorized as: portal
[VALIDATE] Valid: True | Reason: category 'portal' is in allowed list ['portal', 'monster', 'psychic', 'environmental']
[INVESTIGATE] The most likely cause of the Downside Up portal opening at different times each day could be related to variable externa...
[RESOLVE] To improve predictability for the Downside Up portal's opening times, we recommend implementing a transparent schedule t...
[CLOSE] Complaint closed.
PATH: intake -> validate -> investigate -> resolve -> close
STATUS: closed
```

**Final output:** the full `investigation` and `resolution` text is stored in `workflow_results.json` (first entry).

To improve predictability for the Downside Up portal's opening times, we recommend implementing a transparent schedule that outlines the criteria or conditions influencing the portal's availability. This schedule should be communicated to users in advance, allowing them to anticipate when the portal will open based on the identified factors -->

## 3. Guardrail evidence: the rejected case

**Query (Test 5):** "This is not a valid complaint about something random"

```
[INTAKE] Categorized as: other
[VALIDATE] Valid: False | Reason: category 'other' is NOT in allowed list ['portal', 'monster', 'psychic', 'environmental']
[REJECT] Complaint rejected.
PATH: intake -> validate -> reject
STATUS: rejected
```

The rejection decision is made by a Python rule, not by the LLM. The reviewer can see the exact reason in `validation_reason`, and investigate/resolve were never called.

## 4. Summary of all runs

| # | Category | Path | Status |
|---|---|---|---|
| 1 | portal | intake → validate → investigate → resolve → close | closed |
| 2 | monster | intake → validate → investigate → resolve → close | closed |
| 3 | psychic | intake → validate → investigate → resolve → close | closed |
| 4 | environmental | intake → validate → investigate → resolve → close | closed |
| 5 | other | intake → validate → reject | rejected |

5/5 complaints followed the expected path.

## 5. Failure / limitation (where the answer is plausible but unsupported)

**The routing is grounded, but the investigation and resolution are not.**
- The path (which nodes ran, why a complaint was rejected) can be traced and checked against the state.
- The *content* of `investigate` and `resolve` has no source behind it. There is no lore document or tool result; the LLM invents a reasonable-sounding cause. In Test 1 it suggests "variable external" factors and a "transparent schedule". This sounds sensible, but nothing in the system supports it.
- The prompt says "use only what the complaint says", but the complaint has almost no facts, so the model fills the gap from general knowledge.

**Second risk: the validation rule trusts the LLM's category.** If a random complaint mentions a portal (e.g. "the portal café downtown is too loud"), intake may label it `portal` and it would pass validation.

**What I would add next:** a small lore file or a retrieval tool for `investigate`, so that every cause cites a source line, plus a check that rejects investigations with no citation.

## 6. LangGraph (structured) vs LangChain agent (creative)

| | LangChain agent | LangGraph workflow |
|---|---|---|
| Control flow | LLM decides which tools to call and when | Fixed by edges I defined |
| Predictability | Path can differ between runs | Same path for same category |
| Traceability | Must read the agent's tool calls | `workflow_path` shows every step |
| Rejecting bad input | Depends on the prompt | Hard rule in `validate` + conditional edge |
| Flexibility | High: good for open-ended questions | Lower: good for processes with required steps |

For a complaint process with mandatory steps (intake, validation, closure), LangGraph fits better because every complaint goes through the same auditable path.
