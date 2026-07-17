from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from config import API_KEY, MODEL_NAME


# ─── LLM Client ───────────────────────────────────────────────────────────────
_client = None


def _get_client() -> ChatMistralAI:
    """Lazily initialize and return the LLM client (singleton)."""
    global _client
    if _client is None:
        _client = ChatMistralAI(
            api_key=API_KEY,
            model=MODEL_NAME,
            temperature=0,          # deterministic outputs for calculations
        )
    return _client


def _build_langchain_messages(messages: list) -> list:
    """Convert plain dict messages to LangChain message objects."""
    lc_messages = []
    for m in messages:
        role = m.get("role", "")
        content = m.get("content", "")
        if role == "system":
            lc_messages.append(SystemMessage(content=content))
        elif role == "user":
            lc_messages.append(HumanMessage(content=content))
        elif role == "assistant":
            lc_messages.append(AIMessage(content=content))
    return lc_messages


def chat(messages: list) -> str:
    """
    Send a list of messages (role/content dicts) to the LLM and
    return the assistant's response as a plain string.
    """
    client = _get_client()
    lc_messages = _build_langchain_messages(messages)
    response = client.invoke(lc_messages)
    return response.content.strip()


# ─── Quick self-test ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    msgs = [{"role": "user", "content": "What is 7 * 8?"}]
    print("LLM response:", chat(msgs))