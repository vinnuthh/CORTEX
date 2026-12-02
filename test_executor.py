
from cortex.agent.executor import AgentExecutor


executor = AgentExecutor()

plan = [
    "Identify the recipient",
    "Prepare the WhatsApp message",
    "Send the WhatsApp message"
]

results = executor.execute_plan(plan)

# Request approval for the sending step
executor.request_approval(results, 2)

print("\nBEFORE APPROVAL:\n")

for result in results:
    print(result)

# Simulate user approval
executor.process_approval(results, 2, approved=True)

print("\nAFTER APPROVAL:\n")

for result in results:
    print(result)
