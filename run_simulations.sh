#!/bin/bash

IMAGE_NAME="multi-agent-sim-agent:latest"
POD_NAME="simulation-pod"
LOG_FILE="simulation_metrics.log"

echo "--- Building agent image ---"
podman build -t $IMAGE_NAME -f Containerfile

# Check if build was successful
if [ $? -ne 0 ]; then
    echo "Image build failed. Exiting."
    exit 1
fi

echo "--- Creating Pod: $POD_NAME ---"
podman pod create --name $POD_NAME

echo "--- Starting agents in the pod ---"

# Start Agent 1: CPU Intensive
podman run -d --pod $POD_NAME \
    -e AGENT_ID="agent-001" \
    -e WORKLOAD_TYPE="cpu_intensive" \
    --name agent-001 $IMAGE_NAME

# Start Agent 2: Memory Intensive
podman run -d --pod $POD_NAME \
    -e AGENT_ID="agent-002" \
    -e WORKLOAD_TYPE="memory_intensive" \
    --name agent-002 $IMAGE_NAME

# Start Agent 3: Idle
podman run -d --pod $POD_NAME \
    -e AGENT_ID="agent-003" \
    -e WORKLOAD_TYPE="idle" \
    --name agent-003 $IMAGE_NAME

echo "--- Simulation running... Collecting logs for 60 seconds ---"
# Let the simulation run and collect logs
# The '--tail 0' ensures we only get new logs
podman logs -f --tail 0 $POD_NAME &> $LOG_FILE &
LOG_PID=$!

# Let it run for 60 seconds
sleep 60

# Stop log collection
kill $LOG_PID

echo "--- Simulation finished. Cleaning up resources ---"
podman pod stop $POD_NAME
podman pod rm $POD_NAME

echo "--- Log collection complete. Data saved to $LOG_FILE ---"