# mcp_bridge.py
import subprocess
import json
import sys
import os

# Path to your MCP server
MCP_SERVER_PATH = r"C:\Users\sagni\Github\New folder\MCPDataLakeAgent-main\src"

print(f">>> Launching MCP subprocess in: {MCP_SERVER_PATH}")

try:
    # Launch the MCP server as a subprocess
    mcp_process = subprocess.Popen(
        [sys.executable, "mcp_server.py"],
        cwd=MCP_SERVER_PATH,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )
    print(f">>> MCP subprocess started with PID: {mcp_process.pid}")
except Exception as e:
    print(f">>> Failed to start MCP subprocess: {e}")
    mcp_process = None

def send_mcp_request(method, params):
    """
    Send a JSON-RPC request to the MCP server
    """
    if not mcp_process:
        return {"error": "MCP process not running"}
    
    try:
        # For FastMCP, the method format is different
        # Use "call_tool" method with tool name and arguments
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "call_tool",
            "params": params  # params should have "name" and "arguments"
        }
        
        print(f">>> Sending to MCP: {json.dumps(request)}")
        
        # Send request
        request_str = json.dumps(request) + "\n"
        mcp_process.stdin.write(request_str)
        mcp_process.stdin.flush()
        
        # Read response
        response_str = mcp_process.stdout.readline()
        
        print(f">>> MCP response: {response_str.strip()}")
        
        if not response_str:
            return {"error": "No response from MCP server"}
        
        response = json.loads(response_str)
        
        if "error" in response:
            return {"error": response["error"]}
        
        return response.get("result", {})
        
    except Exception as e:
        print(f">>> MCP request error: {e}")
        return {"error": str(e)}

def cleanup_mcp():
    """Terminate the MCP subprocess"""
    if mcp_process:
        mcp_process.terminate()
        print(">>> MCP subprocess terminated")

# Export for use in ai_api.py
__all__ = ['mcp_process', 'send_mcp_request', 'cleanup_mcp']