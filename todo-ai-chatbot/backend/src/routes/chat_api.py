from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from src.tools.task_tools import add_task, list_tasks, complete_task, delete_task, update_task
from src.tools.conversation_tools import get_or_create_conversation, add_message_to_conversation, get_conversation_messages
from src.config.database import get_session
from openai import OpenAI
import os
import json
from dotenv import load_dotenv

# Load environment variables from backend directory
backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_path = os.path.join(backend_dir, '.env')
load_dotenv(env_path)

# Initialize OpenAI client
api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    client = OpenAI(api_key=api_key)
else:
    # For development without API key, we'll handle this in the endpoint
    client = None

# Create router
router = APIRouter(prefix="/api", tags=["chat"])

# Request and Response models
class ChatRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str


class ToolCallResult(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]
    result: Any


class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    tool_calls: List[ToolCallResult]


# Define the tools that the agent can use
tools = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a new task to the user's task list",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The ID of the user"},
                    "title": {"type": "string", "description": "The title of the task"},
                    "description": {"type": "string", "description": "An optional description of the task"}
                },
                "required": ["user_id", "title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "List tasks for a user based on status",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The ID of the user"},
                    "status": {"type": "string", "description": "Filter by status - 'all', 'pending', or 'completed'", "enum": ["all", "pending", "completed"]}
                },
                "required": ["user_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a task as complete",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The ID of the user"},
                    "task_id": {"type": "integer", "description": "The ID of the task to mark as complete"}
                },
                "required": ["user_id", "task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The ID of the user"},
                    "task_id": {"type": "integer", "description": "The ID of the task to delete"}
                },
                "required": ["user_id", "task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update a task's title or description",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "The ID of the user"},
                    "task_id": {"type": "integer", "description": "The ID of the task to update"},
                    "title": {"type": "string", "description": "New title (optional)"},
                    "description": {"type": "string", "description": "New description (optional)"}
                },
                "required": ["user_id", "task_id"]
            }
        }
    }
]


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat_endpoint(user_id: str, request: ChatRequest, session: Session = Depends(get_session)):
    """
    Main chat endpoint that processes user messages and returns AI responses with tool calls.
    """
    # Get or create conversation
    conversation = get_or_create_conversation(user_id, request.conversation_id)
    
    # Add user message to conversation
    add_message_to_conversation(conversation.id, user_id, "user", request.message)
    
    # Get previous messages for context
    messages = get_conversation_messages(conversation.id)
    chat_history = []
    for msg in messages:
        chat_history.append({"role": msg.role, "content": msg.content})
    
    # Add the current user message
    chat_history.append({"role": "user", "content": request.message})
    
    try:
        # Check if OpenAI client is available and API key is valid
        use_simulated_mode = client is None or api_key == "sk-placeholder-for-testing"
        
        # Initialize variables
        tool_calls = None
        response_message = None
        tool_call_results = []
        
        if use_simulated_mode:
            # For development without valid API key, simulate AI behavior with local tool calls
            ai_response = "Simulated mode - API key not configured"
            tool_call_results = []
            
            # Parse the message to determine action
            message_lower = request.message.lower()
            
            if "add" in message_lower and "task" in message_lower:
                # Extract task title from message
                title = request.message
                if "to " in title:
                    title = title.split("to ", 1)[1]
                elif "task " in title:
                    title = title.split("task ", 1)[1]
                
                result = add_task(user_id=user_id, title=title.strip())
                tool_call_results.append(ToolCallResult(tool_name="add_task", parameters={"title": title.strip()}, result=result))
                ai_response = f"I've added the task '{title.strip()}' to your list."
            
            elif "list" in message_lower or "show" in message_lower:
                status = "all"
                if "pending" in message_lower:
                    status = "pending"
                elif "completed" in message_lower:
                    status = "completed"
                
                result = list_tasks(user_id=user_id, status=status)
                tool_call_results.append(ToolCallResult(tool_name="list_tasks", parameters={"status": status}, result=result))
                
                if result:
                    task_list = "\n".join([f"- {task.id}: {task.title} ({'completed' if task.completed else 'pending'})" for task in result])
                    ai_response = f"Here are your tasks:\n{task_list}"
                else:
                    ai_response = "You don't have any tasks."
            
            elif "complete" in message_lower or "mark" in message_lower:
                # Extract task ID from message
                import re
                numbers = re.findall(r'\d+', request.message)
                if numbers:
                    task_id = int(numbers[0])
                    result = complete_task(user_id=user_id, task_id=task_id)
                    tool_call_results.append(ToolCallResult(tool_name="complete_task", parameters={"task_id": task_id}, result=result))
                    ai_response = "I've marked the task as complete." if result else "Sorry, I couldn't find that task."
                else:
                    ai_response = "Please specify a task number, e.g., 'Mark task 1 as complete'"
            
            elif "delete" in message_lower or "remove" in message_lower:
                import re
                numbers = re.findall(r'\d+', request.message)
                if numbers:
                    task_id = int(numbers[0])
                    result = delete_task(user_id=user_id, task_id=task_id)
                    tool_call_results.append(ToolCallResult(tool_name="delete_task", parameters={"task_id": task_id}, result=result))
                    ai_response = "I've deleted the task." if result else "Sorry, I couldn't find that task."
                else:
                    ai_response = "Please specify a task number, e.g., 'Delete task 1'"
            
            elif "update" in message_lower or "change" in message_lower:
                import re
                numbers = re.findall(r'\d+', request.message)
                if numbers:
                    task_id = int(numbers[0])
                    # Extract new title (everything after the task number)
                    new_title = request.message
                    for num in numbers:
                        new_title = new_title.replace(num, "").strip()
                    new_title = new_title.replace("update task", "").replace("change task", "").replace("to", "").strip()
                    
                    result = update_task(user_id=user_id, task_id=task_id, title=new_title)
                    tool_call_results.append(ToolCallResult(tool_name="update_task", parameters={"task_id": task_id, "title": new_title}, result=result))
                    ai_response = "I've updated the task." if result else "Sorry, I couldn't find that task."
                else:
                    ai_response = "Please specify a task number, e.g., 'Update task 1 to buy milk'"
            
            else:
                ai_response = "I'm in simulated mode. Try commands like: 'Add a task to buy groceries', 'List my tasks', 'Mark task 1 as complete', 'Delete task 1'"
        else:
            # Call OpenAI API with tools
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=chat_history,
                tools=tools,
                tool_choice="auto"
            )

            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls
        
        # Only process tool calls if we have a real response from OpenAI
        if client is not None and tool_calls:
            # Process tool calls
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                # Add user_id to function args if not present
                if "user_id" not in function_args:
                    function_args["user_id"] = user_id
                
                # Execute the appropriate tool function
                result = None
                if function_name == "add_task":
                    result = add_task(**function_args)
                elif function_name == "list_tasks":
                    result = list_tasks(**function_args)
                elif function_name == "complete_task":
                    result = complete_task(**function_args)
                elif function_name == "delete_task":
                    result = delete_task(**function_args)
                elif function_name == "update_task":
                    result = update_task(**function_args)
                
                # Store the result
                tool_call_results.append(
                    ToolCallResult(
                        tool_name=function_name,
                        parameters=function_args,
                        result=result
                    )
                )
            
            # Generate final response based on tool results
            # For simplicity, we'll just acknowledge the action taken
            if len(tool_call_results) == 1:
                tool_result = tool_call_results[0]
                if tool_result.tool_name == "add_task":
                    ai_response = f"I've added the task '{tool_result.parameters['title']}' to your list."
                elif tool_result.tool_name == "list_tasks":
                    tasks = tool_result.result
                    if tasks:
                        task_list = "\n".join([f"- {task.id}: {task.title} ({'completed' if task.completed else 'pending'})" for task in tasks])
                        ai_response = f"Here are your tasks:\n{task_list}"
                    else:
                        ai_response = "You don't have any tasks."
                elif tool_result.tool_name == "complete_task":
                    if tool_result.result:
                        ai_response = f"I've marked the task as complete."
                    else:
                        ai_response = "Sorry, I couldn't find that task to mark as complete."
                elif tool_result.tool_name == "delete_task":
                    if tool_result.result:
                        ai_response = f"I've deleted the task."
                    else:
                        ai_response = "Sorry, I couldn't find that task to delete."
                elif tool_result.tool_name == "update_task":
                    if tool_result.result:
                        ai_response = f"I've updated the task."
                    else:
                        ai_response = "Sorry, I couldn't find that task to update."
            else:
                ai_response = "I've processed your request."
        elif client is not None and tool_calls is not None:
            # If no tools were called but we have a real response, use it
            ai_response = response_message.content if response_message else "I received your message."
        # If in simulated mode, ai_response and tool_call_results are already set above
        
        # Add AI response to conversation
        add_message_to_conversation(conversation.id, user_id, "assistant", ai_response)
        
        return ChatResponse(
            conversation_id=conversation.id,
            response=ai_response,
            tool_calls=tool_call_results
        )
    
    except Exception as e:
        # Handle any errors
        error_msg = f"Sorry, I encountered an error processing your request: {str(e)}"
        add_message_to_conversation(conversation.id, user_id, "assistant", error_msg)
        
        return ChatResponse(
            conversation_id=conversation.id,
            response=error_msg,
            tool_calls=[]
        )