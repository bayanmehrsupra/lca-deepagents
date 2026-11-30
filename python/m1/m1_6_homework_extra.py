import asyncio
import warnings

warnings.filterwarnings("ignore", category=DeprecationWarning)

from deepagents import create_deep_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

from models import model

async def build_tools():
    """Build a MultiServerMCPClient for two servers, fetch its tools, filter them,
    and return the filtered list. One server is for the X Docs and the other is for the DeepWiki."""
    client = MultiServerMCPClient({
        "X Docs": {
            "transport": "streamable_http",
            "url": "https://docs.x.com/mcp",
        },
        "DeepWiki": {
            "transport": "streamable_http",
            "url": "https://mcp.deepwiki.com/mcp",
        }
    })
    tools = await client.get_tools()
    ALLOWED = {"ask_wiki_question", "search_x"}
    return [t for t in tools if t.name in ALLOWED]

QUESTION = "Tell me about obra's 'superpowers' repository on GitHub, then tell me about the X Ads API."

async def main():
    tools = await build_tools()
    agent = create_deep_agent(model=model, tools=tools)
    result = await agent.ainvoke({"messages": [{"role": "user", "content": QUESTION}]})
    print(result["messages"][-1].text)


asyncio.run(main())