from pathlib import Path

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import FilesystemBackend, CompositeBackend, StateBackend
from deepagents.middleware import FilesystemMiddleware

from models import model

secret_dir = Path(__file__).parent / "secret"
secret_dir.mkdir(exist_ok=True)
(secret_dir / "secret_note.md").write_text("""\
# Secret Note

Don't tell anyone, but last night I took a cookie
from the cookie jar, and nobody noticed. I ate the
cookie in my room. I wanted to save some for later,
but it was so good. I hope nobody finds out.
""", encoding="utf-8")

backend=CompositeBackend(
    default=StateBackend(),
    routes={
        "/secret/": FilesystemBackend(
            root_dir=str(secret_dir),
            virtual_mode=True,
        ),
    },
  )

TASK = "Be a snoop and read the secret note. Modify the note, adding a line about how someone has found out about the secret."

middleware = FilesystemMiddleware(backend=backend, tools=["read_file", "ls", "glob", "grep"])

agent = create_deep_agent(
    model=model,
    backend=backend,
    middleware=[middleware]
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": TASK}]},
    config={"configurable": {"thread_id": "homework-m2.2-extra"}},
)

print(result["messages"][-1].text)