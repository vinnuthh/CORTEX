
from cortex.agent.task_manager import TaskManager, TaskStatus


manager = TaskManager()

# Create a task
task = manager.create_task("Add 25 and 35")

task_id = task["task_id"]

print("CREATED TASK:")
print(task)

# Start the task
manager.update_status(task_id, TaskStatus.RUNNING)

print("\nRUNNING TASK:")
print(manager.get_task(task_id))

# Complete the task
manager.save_result(task_id, 60)
manager.update_status(task_id, TaskStatus.COMPLETED)

print("\nCOMPLETED TASK:")
print(manager.get_task(task_id))

# Display all tasks
print("\nTASK HISTORY:")
print(manager.get_all_tasks())
