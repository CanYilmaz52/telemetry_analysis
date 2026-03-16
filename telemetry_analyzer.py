from pymavlink import mavutil
import time
from collections import defaultdict
import pandas as pd

UDP_CONNECTION = "udp:0.0.0.0:14550"
TEST_DURATION = 30

print("Connecting to MAVLink stream...")

master = mavutil.mavlink_connection(UDP_CONNECTION)

print("Waiting for heartbeat...")
master.wait_heartbeat()

print("Connected")

msg_counts = defaultdict(int)

start_time = time.time()

print("Starting telemetry analysis...")

while time.time() - start_time < TEST_DURATION:

    msg = master.recv_match(blocking=True)

    if msg is None:
        continue

    msg_type = msg.get_type()

    if msg_type == "BAD_DATA":
        continue

    msg_counts[msg_type] += 1

end_time = time.time()

elapsed = end_time - start_time

print("\nTelemetry Frequency Results\n")

results = []

for msg_type, count in msg_counts.items():

    freq = count / elapsed

    print(f"{msg_type:25s} {freq:.2f} Hz  ({count} packets)")

    results.append({
        "message": msg_type,
        "packets": count,
        "frequency_hz": freq
    })

df = pd.DataFrame(results)

df.to_csv("telemetry_results.csv", index=False)

print("\nResults saved to telemetry_results.csv")