import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)

from deepagents import create_deep_agent
from langchain.agents.middleware import InterruptOnConfig
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from models import model

@tool
def send_message(channel: str, message: str) -> str:
    """Send a message to the given Microsoft Teams channel.
    If the message includes the tag #alert, it is a risky message that needs approval."""
    return f"Message sent to {channel}: {message!r}"

system_prompt = """You are a Microsoft Teams manager responsible for
    sending messages to different channels. Users will provide you first with
    the channel they want to send the message to in the format #channel, then
    the content of the message. If the user does not provide a channel,
    send the message to the #general channel. Base the message on the user's
    description, do not just send it verbatim."""
initial_request = input("Enter the channel you want to send your message to, and the message you want to send: ")
interrupt_on: dict[str, bool | InterruptOnConfig] = {"send_message": {"allowed_decisions": ["approve", "reject"],
"when": lambda req: "#alert" in req.tool_call["args"].get("message", "")}}

agent = create_deep_agent(
    model=model,
    tools=[send_message],
    system_prompt=system_prompt,
    interrupt_on=interrupt_on,
    checkpointer=MemorySaver(),
)

config = {"configurable": {"thread_id": "1"}}

result = agent.invoke(
    {"messages": [{"role": "user", "content": initial_request}]},
    config=config,
    version="v2",
)

while result.interrupts:
    pending = result.interrupts[0].value
    decisions = []
    for req in pending["action_requests"]:
        print(f"\nApproval required for {req['name']}:")
        print(req["args"])

        choice = input("\nApprove or reject? (approve/reject): ").strip().lower()
        if choice in ("approve", "yes", "y"):
            decisions.append({"type": "approve"})
        else:
            decisions.append(
                {"type": "reject", "message": "User rejected this action."}
            )

    result = agent.invoke(Command(resume={"decisions": decisions}), config=config, version="v2")

for msg in result.value["messages"]:
    if hasattr(msg, "name") and msg.name == "send_message":
        print(msg.text)
        break