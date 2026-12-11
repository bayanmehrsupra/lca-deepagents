from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

from models import model

m3_dir = Path(__file__).parent
backend = FilesystemBackend(root_dir=str(m3_dir), virtual_mode=True)

agent = create_deep_agent(
    model=model,
    name="Chess_Strategist",
    backend=backend,
    skills=["/skills"],
    system_prompt="You are a chess strategist that can discuss general chess strategy.",
)

result = agent.invoke({"messages": [{"role": "user", "content": "What does the gameplan look like for Black in a Sicilian game?"}]})
print(result["messages"][-1].text)