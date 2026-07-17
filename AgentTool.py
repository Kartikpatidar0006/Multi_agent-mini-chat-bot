from llm import chat
from memory import load_memory, save_memory, add_message
from prompts import SYSTEM_PROMPT
from parser import parse_tool_call
from calculator import calculator, safe_calculate
from dataclasses import dataclass, field
from typing import Optional


# ─── Agent Response ───────────────────────────────────────────────────────────
@dataclass
class AgentResponse:
    answer: str
    used_tool: bool = False
    tool_name: Optional[str] = None
    expression: Optional[str] = None
    raw_result: Optional[str] = None
    error: Optional[str] = None
    steps: list = field(default_factory=list)


# ─── Agent ────────────────────────────────────────────────────────────────────
class Agent:
    """
    A ReAct-style agent that:
      1. Builds a message chain (system + history + user input).
      2. Calls the LLM.
      3. Parses the response for tool calls.
      4. Executes the tool (calculator) if needed.
      5. Feeds the result back to the LLM for a natural-language final answer.
      6. Persists the conversation in memory.
    """

    def run(self, user_input: str) -> AgentResponse:
        steps = []
        memory = load_memory()

        # ── 1. Build message chain ─────────────────────────────────────────
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(memory)
        messages.append({"role": "user", "content": user_input})
        steps.append({"stage": "llm_call", "detail": "Sending query to LLM..."})

        # ── 2. First LLM call ──────────────────────────────────────────────
        llm_response = chat(messages)
        steps.append({"stage": "llm_response", "detail": llm_response})

        # ── 3. Check for tool call ─────────────────────────────────────────
        tool_request = parse_tool_call(llm_response)

        if tool_request is None:
            # Pure conversational answer — no tool needed
            add_message(memory, "user", user_input)
            add_message(memory, "assistant", llm_response)
            save_memory(memory)
            steps.append({"stage": "done", "detail": "No tool required."})
            return AgentResponse(
                answer=llm_response,
                used_tool=False,
                steps=steps,
            )

        # ── 4. Execute tool ────────────────────────────────────────────────
        tool_name = tool_request.get("tool", "unknown")
        steps.append({"stage": "tool_detected", "detail": f"Tool: {tool_name}"})

        tool_result = ""
        expression = ""
        calc_result = None

        if tool_name == "calculator":
            expression = tool_request.get("expression", "")
            steps.append({"stage": "calc_expression", "detail": expression})
            calc_result = safe_calculate(expression)
            tool_result = calc_result.formatted()
            steps.append({"stage": "calc_result", "detail": tool_result})
        else:
            tool_result = f"Unknown tool requested: '{tool_name}'"
            steps.append({"stage": "tool_error", "detail": tool_result})

        # ── 5. Second LLM call with tool result ───────────────────────────
        messages.append({"role": "assistant", "content": llm_response})
        messages.append({
            "role": "user",
            "content": (
                f"Tool result:\n{tool_result}\n\n"
                "Now answer the user's original question based on the tool result. "
                "Be concise and clear."
            ),
        })

        final_response = chat(messages)
        steps.append({"stage": "final_answer", "detail": final_response})

        # ── 6. Persist memory ──────────────────────────────────────────────
        add_message(memory, "user", user_input)
        add_message(memory, "assistant", final_response)
        save_memory(memory)

        return AgentResponse(
            answer=final_response,
            used_tool=True,
            tool_name=tool_name,
            expression=expression,
            raw_result=tool_result,
            error=calc_result.error if calc_result else None,
            steps=steps,
        )


# ─── Quick self-test ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    agent = Agent()
    resp = agent.run("What is 25 * 18?")
    print("Answer  :", resp.answer)
    print("Used Tool:", resp.used_tool)
    print("Expression:", resp.expression)
    print("Raw Result:", resp.raw_result)