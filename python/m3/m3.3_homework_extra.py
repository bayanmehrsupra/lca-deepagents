from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data
from langgraph.store.memory import InMemoryStore

from models import model

store = InMemoryStore()
memory_path = "/memories/AGENTS.md"
store_memory_path = "/AGENTS.md"

# Want different users on the same workspace to share the same memory, so don't return user_id
def namespace_from_context(context):
    return ("memory", context["workspace_id"])

def memory_namespace(runtime):
    return namespace_from_context(runtime.context)

CONTEXT_A = {"workspace_id": "homework", "user_id": "u_you"}
CONTEXT_B = {"workspace_id": "homework", "user_id": "u_teammate"}

store.put(("memory", "homework"), store_memory_path, create_file_data("# Project Notes"))

agent = create_deep_agent(
    model=model,
    name="Homework_Memory_Agent",
    backend=CompositeBackend(
        default=StateBackend(),
        routes={"/memories/": StoreBackend(namespace=memory_namespace)},
    ),
    store=store,
    memory=[memory_path],
    system_prompt="You are a helpful personal assistant for this project.",
)

QUESTION_1 = "We want to have this project done in three weeks time. Write that to memory. I'll give you a detailed plan in a moment."

result_a1 = agent.invoke({"messages": [{"role": "user", "content": QUESTION_1}]}, context=CONTEXT_A)
print("--- Context A, Question 1 ---")
print(result_a1["messages"][-1].text)

QUESTION_2 = "I haven't been keeping up with the project. How long do we have?"

result_b = agent.invoke({"messages": [{"role": "user", "content": QUESTION_2}]}, context=CONTEXT_B)
print("\n--- Context B, Question 2 ---")
print(result_b["messages"][-1].text)