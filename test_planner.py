from cortex.agent.task_understanding import understand_task
from cortex.planner.planner import create_plan


request = "Open WhatsApp and send my friend a message saying I will be late."

print("\nCORTEX IS UNDERSTANDING THE TASK...\n")

analysis = understand_task(request)

print("\nCORTEX IS CREATING THE PLAN...\n")

plan = create_plan(analysis)

print("\nCORTEX EXECUTION PLAN:\n")
print(plan)