from cortex.agent.task_understanding import understand_task

request = "Open WhatsApp and send a message to my friend saying I will be late."

result = understand_task(request)

print("\nCORTEX TASK ANALYSIS:\n")
print(result)