import os

# Tests must never send traces. Set before any test module creates the Langfuse client.
os.environ["LANGFUSE_TRACING_ENABLED"] = "false"
