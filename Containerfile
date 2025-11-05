# Containerfile
FROM python:3.10-slim

WORKDIR /app

# Copy the agent script into the container
COPY agent.py .

# No external libraries needed for this simple example

# The command to run when the container starts
CMD ["python", "-u", "agent.py"]