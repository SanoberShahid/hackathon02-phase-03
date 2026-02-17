import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from backend.tools.task_tools import add_task, list_tasks, complete_task, delete_task, update_task
from backend.tools.conversation_tools import create_conversation, add_message_to_conversation, get_conversation_messages

def test_system():
    print('Testing the AI Todo Chatbot system...')
    
    # Test creating a user ID
    user_id = 'test_user_123'
    
    print('\n1. Testing add_task...')
    try:
        new_task = add_task(user_id, 'Buy groceries', 'Need to buy milk, bread, and eggs')
        print('✓ Task added:', new_task)
    except Exception as e:
        print('✗ Error adding task:', e)
    
    print('\n2. Testing list_tasks...')
    try:
        tasks = list_tasks(user_id, 'all')
        print('✓ Tasks retrieved:', tasks)
    except Exception as e:
        print('✗ Error listing tasks:', e)
    
    print('\n3. Testing update_task...')
    try:
        # Assuming the first task has ID 1
        updated_task = update_task(user_id, 1, 'Buy weekly groceries', 'Need to buy milk, bread, eggs, and fruits')
        print('✓ Task updated:', updated_task)
    except Exception as e:
        print('✗ Error updating task:', e)
    
    print('\n4. Testing complete_task...')
    try:
        completed_task = complete_task(user_id, 1)
        print('✓ Task completed:', completed_task)
    except Exception as e:
        print('✗ Error completing task:', e)
    
    print('\n5. Testing list_tasks (completed)...')
    try:
        completed_tasks = list_tasks(user_id, 'completed')
        print('✓ Completed tasks retrieved:', completed_tasks)
    except Exception as e:
        print('✗ Error listing completed tasks:', e)
    
    print('\n6. Testing conversation creation...')
    try:
        conversation = create_conversation(user_id)
        print('✓ Conversation created:', conversation)
        
        # Add a message to the conversation
        message = add_message_to_conversation(conversation.id, user_id, 'user', 'Add a task to buy groceries')
        print('✓ Message added to conversation:', message)
        
        # Retrieve messages from the conversation
        messages = get_conversation_messages(conversation.id)
        print('✓ Messages retrieved from conversation:', messages)
    except Exception as e:
        print('✗ Error with conversation:', e)
    
    print('\n7. Testing delete_task...')
    try:
        is_deleted = delete_task(user_id, 1)
        print('✓ Task deletion result:', is_deleted)
    except Exception as e:
        print('✗ Error deleting task:', e)
    
    print('\n✓ System test completed!')

if __name__ == '__main__':
    test_system()