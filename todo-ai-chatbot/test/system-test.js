import { add_task, list_tasks, complete_task, delete_task, update_task } from '../backend/tools/task_tools';

// Simple test to verify the system is working
async function testSystem() {
  console.log('Testing the AI Todo Chatbot system...');
  
  // Test creating a user ID
  const userId = 'test_user_123';
  
  console.log('\n1. Testing add_task...');
  try {
    const newTask = add_task(userId, 'Buy groceries', 'Need to buy milk, bread, and eggs');
    console.log('✓ Task added:', newTask);
  } catch (error) {
    console.error('✗ Error adding task:', error);
  }
  
  console.log('\n2. Testing list_tasks...');
  try {
    const tasks = list_tasks(userId, 'all');
    console.log('✓ Tasks retrieved:', tasks);
  } catch (error) {
    console.error('✗ Error listing tasks:', error);
  }
  
  console.log('\n3. Testing update_task...');
  try {
    // Assuming the first task has ID 1
    const updatedTask = update_task(userId, 1, 'Buy weekly groceries', 'Need to buy milk, bread, eggs, and fruits');
    console.log('✓ Task updated:', updatedTask);
  } catch (error) {
    console.error('✗ Error updating task:', error);
  }
  
  console.log('\n4. Testing complete_task...');
  try {
    const completedTask = complete_task(userId, 1);
    console.log('✓ Task completed:', completedTask);
  } catch (error) {
    console.error('✗ Error completing task:', error);
  }
  
  console.log('\n5. Testing list_tasks (completed)...');
  try {
    const completedTasks = list_tasks(userId, 'completed');
    console.log('✓ Completed tasks retrieved:', completedTasks);
  } catch (error) {
    console.error('✗ Error listing completed tasks:', error);
  }
  
  console.log('\n6. Testing delete_task...');
  try {
    const isDeleted = delete_task(userId, 1);
    console.log('✓ Task deletion result:', isDeleted);
  } catch (error) {
    console.error('✗ Error deleting task:', error);
  }
  
  console.log('\n✓ System test completed!');
}

// Run the test
testSystem().catch(console.error);