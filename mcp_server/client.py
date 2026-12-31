import asyncio
import sys
from google import genai
from config import api_key
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

server_params = StdioServerParameters(
    command="python",
    args=["mcp_server/server.py"]
)

async def main():
    
    async with stdio_client(server_params) as (read,write):
        
        async with ClientSession(read,write) as session:
            
            await session.initialize()
            # Discover available tools
            tools = await session.list_tools()
            
            print("Available tools:")
            
            for tool in tools.tools:
                print(tool.name)
                
            # Execute add_numbers tool
            
            result = await session.call_tool(
                "filter_data",
                arguments={
                    "file_path": "data/test.xlsx",
                    "column": "Sales",
                    "operator": ">",
                    "value": 3000
                    
                }
            )

            print("Filtered Data:", result.content)
            

           
if __name__ == "__main__":
    
    asyncio.run(main())
            
