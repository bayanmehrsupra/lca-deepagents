import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)

from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver

from models import model

agent = create_deep_agent(
    model=model,
    checkpointer=MemorySaver(),
)

thread = {"configurable": {"thread_id": "thread-1"}}

agent.invoke(
    {"messages": [{"role": "user", "content": "What is the second biggest city in Canada?"}]},
    config=thread,
)

agent.invoke(
    {"messages": [{"role": "user", "content": "What is the second biggest city in the United States?"}]},
    config=thread,
)

agent.invoke(
    {"messages": [{"role": "user", "content": "What is the second biggest city in Mexico?"}]},
    config=thread,
)

agent.invoke(
    {"messages": [{"role": "user", "content": "What is the second biggest city in Japan?"}]},
    config=thread,
)

agent.invoke(
    {"messages": [{"role": "user", "content": "What cities have you listed so far?"}]},
    config=thread,
)


# state = agent.get_state(thread)

# for message in state.values["messages"]:
#     if message.type in ("human", "ai") and message.text:
#         message.pretty_print()

history = list(agent.get_state_history(thread))


# Fork point: idle checkpoint after Mexico, before Japan.
fork = history[8]

# Branch 1. Slovakia is saved as a child of `fork`. The next turn has to use that new tip.
agent.invoke(
    {"messages": [{"role": "user", "content": "What is the second biggest city in Slovakia?"}]},
    config=fork.config,
)
branch_1 = agent.get_state(thread)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "What cities have you listed so far?"}]},
    config=branch_1.config,
)
print("Branch 1:")
print(result["messages"][-1].text)

# Branch 2. Same fork point, so this is a sibling of branch 1.
# Capture the tip immediately: get_state(thread) is whichever checkpoint was written last.
agent.invoke(
    {"messages": [{"role": "user", "content": "What is the second biggest city in Slovenia?"}]},
    config=fork.config,
)
branch_2 = agent.get_state(thread)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "What cities have you listed so far?"}]},
    config=branch_2.config,
)
print("\nBranch 2:")
print(result["messages"][-1].text)