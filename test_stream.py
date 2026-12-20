from streaming import stream_chat


thread_id = "stream_test_1"

print("Starting streaming...\n")

for chunk in stream_chat(
    "Tell me a short story about a robot",
    thread_id
):
    print(chunk, end="", flush=True)

print("\n\nStreaming finished!")