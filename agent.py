# agent.py
import time
import random
import os
import json

def simulate_workload(agent_id, workload_type):
    """Simulates resource usage based on workload type."""
    if workload_type == "cpu_intensive":
        cpu = random.uniform(70.0, 95.0)
        memory = random.uniform(20.0, 40.0)
    elif workload_type == "memory_intensive":
        cpu = random.uniform(10.0, 30.0)
        memory = random.uniform(60.0, 85.0)
    else: # idle
        cpu = random.uniform(1.0, 10.0)
        memory = random.uniform(5.0, 15.0)
    
    return {"cpu_percent": cpu, "memory_percent": memory}

def main():
    agent_id = os.environ.get("AGENT_ID", "unknown")
    workload_type = os.environ.get("WORKLOAD_TYPE", "idle")
    
    print(f"Starting agent {agent_id} with workload {workload_type}...")
    
    try:
        while True:
            metrics = simulate_workload(agent_id, workload_type)
            log_entry = {
                "timestamp": time.time(),
                "agent_id": agent_id,
                "workload_type": workload_type,
                "metrics": metrics
            }
            # Print log to stdout
            print(json.dumps(log_entry))
            
            # Simulate every 10 seconds
            time.sleep(10)
            
    except KeyboardInterrupt:
        print(f"Stopping agent {agent_id}...")

if __name__ == "__main__":
    main()