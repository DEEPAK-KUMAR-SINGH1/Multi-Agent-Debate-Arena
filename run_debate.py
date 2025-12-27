from engine import debate_app

def start_debate():
    print("--- ATG Multi-Agent Debate DAG ---")
    topic = input("Enter topic for debate: ") 
    
    if len(topic) < 5:
        print("Error: Topic too short.")
        return

    initial_state = {
        "messages": [],
        "round_count": 0,
        "topic": topic,
        "memory_snapshots": [],
        "next_agent": "AgentA"
    }

    print(f"\nStarting debate between Scientist and Philosopher on: {topic}\n")

    # Stream the execution to show round-by-round output [cite: 46, 68]
    for event in debate_app.stream(initial_state):
        for node, output in event.items():
            if "messages" in output:
                msg = output["messages"][-1]
                name = getattr(msg, 'name', 'System')
                print(f"[{name}] Round {output.get('round_count', 'Judge')}: {msg.content[:150]}...")
                print("-" * 30)

if __name__ == "__main__":
    start_debate()