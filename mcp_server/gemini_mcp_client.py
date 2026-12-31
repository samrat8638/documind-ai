import asyncio
import sys
from pathlib import Path

from google import genai
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from config import api_key


client = genai.Client(api_key=api_key)

server_params = StdioServerParameters(
    command=sys.executable,
    args=["mcp_server/server.py"]
)


async def run_mcp_assistant(question):

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            response = await client.aio.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=question,
                config=genai.types.GenerateContentConfig(
                    temperature=0,
                    tools=[session]
                )
            )

            return response.text


if __name__ == "__main__":

    question = input("Ask your question: ")

    result = asyncio.run(
        run_mcp_assistant(question)
    )

    print("Gemini Answer:")
    print(result)