# analyzer.py
import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

import json
import os
import numpy as np
from collections import defaultdict
import google.generativeai as genai

# --- CONFIGURE YOUR API KEY ---
genai.configure(api_key = api_key)
model = genai.GenerativeModel('gemini-1.5-pro-latest')

LOG_FILE = "simulation_metrics.log"

def parse_and_aggregate_logs(file_path):
    """
    Reads the raw JSON line log file and aggregates it into a
    structured summary for the LLM.
    """
    
    # Use defaultdict to easily collect lists of metrics for each agent
    # agents_data['agent-001']['cpu'] will be a list [85.4, 91.2, ...]
    agents_data = defaultdict(lambda: {
        "cpu": [], 
        "memory": [], 
        "workload_type": "unknown"
    })

    print(f"--- Parsing log file: {file_path} ---")
    try:
        with open(file_path, 'r') as f:
            for line in f:
                try:
                    # Try to load the line as JSON
                    log = json.loads(line)
                    agent_id = log.get("agent_id")
                    
                    if agent_id and "metrics" in log:
                        # Add metrics to our lists
                        agents_data[agent_id]["cpu"].append(log["metrics"]["cpu_percent"])
                        agents_data[agent_id]["memory"].append(log["metrics"]["memory_percent"])
                        agents_data[agent_id]["workload_type"] = log["workload_type"]
                        
                except json.JSONDecodeError:
                    # Ignore non-JSON lines (like "Starting agent...")
                    pass
    except FileNotFoundError:
        print(f"Error: Log file '{file_path}' not found.")
        return None

    print("--- Aggregating metrics for summary... ---")
    
    # This is the final JSON structure we designed
    final_summary = {
        "simulation_id": "sim-run-local-01",
        "simulated_duration_hours": 0.016, # (60 seconds)
        "total_simulated_cost": 0.0, # (We didn't simulate cost yet)
        "agents": []
    }

    # Now, process the collected data into the summary
    for agent_id, data in agents_data.items():
        if not data["cpu"]:
            continue # Skip if no metrics found

        # Use numpy for easy stats
        cpu_p95 = np.percentile(data["cpu"], 95)
        cpu_avg = np.mean(data["cpu"])
        mem_max = np.max(data["memory"])
        mem_avg = np.mean(data["memory"])
        
        # --- MOCKING DATA ---
        # Our simple agent didn't provide this, so we "mock" it
        # A more advanced agent would report this
        mock_config = {
            "instance_type": "vm-general-medium (2 vCPU, 8GB RAM)",
            "storage_tier": "Standard-SSD (gp2)",
            "total_storage_gb": 100
        }
        mock_storage_metrics = {
            "data_access_frequency": "UNKNOWN" # We didn't simulate this
        }

        # Build the structured entry for this agent
        agent_entry = {
            "agent_id": agent_id,
            "service_role": data["workload_type"],
            "current_config": mock_config,
            "utilization_metrics": {
                "cpu_percent_avg": round(cpu_avg, 2),
                "cpu_percent_p95": round(cpu_p95, 2),
                "memory_percent_avg": round(mem_avg, 2),
                "memory_percent_max": round(mem_max, 2),
            },
            "storage_metrics": mock_storage_metrics,
            "performance_metrics": {
                "slo_p99_latency_ms": 150, # Mocked
                "slo_target_latency_ms": 200, # Mocked
                "error_rate_percent": 0.0 # Mocked
            }
        }
        final_summary["agents"].append(agent_entry)

    return final_summary

def get_llm_recommendation(summary_data):
    """Sends the summary data to the LLM and asks for recommendations."""
    
    # Convert the Python dictionary to a JSON string for the prompt
    summary_string = json.dumps(summary_data, indent=2)
    
    system_prompt = """
    You are a senior Cloud FinOps Expert. Analyze the following JSON summary 
    of a resource usage simulation.
    
    Your goal is to provide actionable cost-saving recommendations. Focus on:
    1.  **Rightsizing:** Recommend downsizing instances (CPU/Memory) if the
        P95 CPU or Max Memory is low.
    2.  **Storage Tiering:** (Note: Storage metrics are limited in this sim).
    
    Provide a brief analysis and then a bulleted list of recommendations.
    """
    
    full_prompt = f"{system_prompt}\n\nDATA:\n{summary_string}"
    
    print("\n--- Sending summary to LLM for analysis... ---")
    try:
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        return f"Error connecting to LLM: {e}"

def main():
    # 1. Parse log file and create the summary dictionary
    summary = parse_and_aggregate_logs(LOG_FILE)
    
    if summary:
        print("--- Generated Simulation Summary ---")
        print(json.dumps(summary, indent=2))
        
        # 2. Send that summary to the LLM
        recommendation = get_llm_recommendation(summary)
        
        print("\n" + "="*30)
        print("   LLM COST-SAVING RECOMMENDATIONS")
        print("="*30)
        print(recommendation)

if __name__ == "__main__":
    main()