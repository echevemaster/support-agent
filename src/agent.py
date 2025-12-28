import os
import sys
from dotenv import load_dotenv

load_dotenv()

from typing import TypedDict, Annotated, Union, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import ToolNode
from langchain_mcp_adapters.sessions import StdioConnection
from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp import StdioServerParameters

from models import IncidentRequest, IncidentAnalysis
from utils import prepare_multimodal_content

# --- State Definition ---
class AgentState(TypedDict):
    request: IncidentRequest
    analysis: IncidentAnalysis
    messages: List[Union[HumanMessage, AIMessage, ToolMessage, SystemMessage]]
    final_output: dict

# --- Helper to get configured client ---
def get_mcp_client():
    mcp_command = os.environ.get("MCP_OPSGENIE_COMMAND")
    mcp_args_str = os.environ.get("MCP_OPSGENIE_ARGS", "")
    mcp_args = mcp_args_str.split() if mcp_args_str else []
    
    if not mcp_command:
        # Fallback to mock
        script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "mock_opsgenie_server.py"))
        mcp_command = sys.executable
        mcp_args = [script_path]

    # Use the config dict format expected by MultiServerMCPClient
    config = {
        "opsgenie": {
            "transport": "stdio",
            "command": mcp_command,
            "args": mcp_args
        }
    }
    
    return MultiServerMCPClient(config)

# Global client instance
mcp_client = get_mcp_client()

# --- Nodes ---

async def analyze_request(state: AgentState):
    req = state["request"]
    
    # Initialize LLM
    llm = ChatGoogleGenerativeAI(model="models/gemini-2.5-flash", temperature=0)
    
    system_prompt = """
    You are an expert SRE support agent. Analyze the user request.
    Determine Incident Type, Domain, Priority (P1-P5), Reasoning, and Impact.
    Return the response in Spanish
    Return strictly a JSON object matching IncidentAnalysis schema.
    """
    
    multimodal_content = prepare_multimodal_content(req.text, req.image_paths, req.video_paths)
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=multimodal_content)
    ]
    
    try:
        structured_llm = llm.with_structured_output(IncidentAnalysis)
        analysis = await structured_llm.ainvoke(messages)
        return {"analysis": analysis}
    except Exception as e:
        print(f"Analysis failed: {e}")
        raise e

async def create_incident_node(state: AgentState):
    analysis = state["analysis"]
    messages = state.get("messages", [])
    
    try:
        tools = await mcp_client.get_tools()
        print(f"DEBUG: Fetched {len(tools)} tools: {[t.name for t in tools]}", file=sys.stderr)
        
        # Bind tools to LLM
        llm = ChatGoogleGenerativeAI(model="models/gemini-2.5-flash", temperature=0)
        llm_with_tools = llm.bind_tools(tools)
        
        prompt = f"""
        You are an agent capable of managing incidents in OpsGenie.
        A support request has been analyzed.
        
        ANALYSIS:
        - Priority: {analysis.priority}
        - Type: {analysis.incident_type}
        - Summary: {analysis.summary}
        - Impact: {analysis.impact_analysis}
        - Reasoning: {analysis.priority_reasoning}
        - Domain: {analysis.domain}
        - User: {state["request"].user_id}
        
        Please create an alert using the opsgenie_create_alert tool with these guidelines:
        - message: Use the summary as the main alert message
        - description: Combine the impact analysis and reasoning into a detailed description
        - priority: Map {analysis.priority} to OpsGenie format (P1, P2, P3, P4, P5)
        - tags: Include relevant tags like the incident type and domain
        - responders: Assign to team "development-teams" using format [{{"type": "team", "name": "development-teams"}}]
        - Do NOT use a 'details' field - use 'description' instead
        
        Create the alert now.
        """
        
        response = await llm_with_tools.ainvoke([HumanMessage(content=prompt)])
        print(f"DEBUG: Agent Response tool_calls: {response.tool_calls}", file=sys.stderr)
        
        return {"messages": messages + [response]}
        
    except Exception as e:
        print(f"DEBUG: MCP Error in create_incident: {e}", file=sys.stderr)
        return {"messages": messages}

async def call_tools(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    
    tools = await mcp_client.get_tools()
    tool_node = ToolNode(tools)
    result = await tool_node.ainvoke({"messages": [last_message]})
    return {"messages": messages + result["messages"]}

# --- Routing ---

def route_next(state: AgentState):
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        return "call_tools"
    return END

# --- Graph ---

workflow = StateGraph(AgentState)

workflow.add_node("analyze_request", analyze_request)
workflow.add_node("create_incident", create_incident_node)
workflow.add_node("call_tools", call_tools)

workflow.set_entry_point("analyze_request")

workflow.add_edge("analyze_request", "create_incident")
workflow.add_conditional_edges("create_incident", route_next, {"call_tools": "call_tools", END: END})
workflow.add_edge("call_tools", END)

app = workflow.compile()
