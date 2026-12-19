
from memory.hindsight_manager import store_incident, recall_incidents

print("Testing Hindsight memory...")

# Store a sample production incident
store_incident(
    "Incident: PostgreSQL connection pool exhausted. "
    "Root cause: Too many concurrent connections. "
    "Resolution: Increased pool capacity after checking database limits. "
    "Outcome: Successful."
)

print("Incident stored successfully!")

# Retrieve the previous incident
memories = recall_incidents(
    "Have we previously experienced PostgreSQL connection pool exhaustion?"
)

print("\nRetrieved historical incidents:")

for memory in memories:
    print("-", memory)

print("\nHindsight test completed!")
