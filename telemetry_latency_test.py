from pymavlink import mavutil
import time
import statistics
import matplotlib
matplotlib.use("Agg")  # non-interactive, no Tkinter needed
import matplotlib.pyplot as plt
from collections import defaultdict

UDP_CONNECTION = "udp:0.0.0.0:14550"
TEST_DURATION = 30

print("Connecting to vehicle...")
master = mavutil.mavlink_connection(UDP_CONNECTION)
master.wait_heartbeat()
print("Connected to system:", master.target_system)

rtt_values = []
heartbeat_times = []
msg_counts = defaultdict(int)

ping_sent = 0
ping_received = 0

start_time = time.time()
print("Starting telemetry diagnostics...")

while time.time() - start_time < TEST_DURATION:

    # --- Send TIMESYNC request (tc1=0 = request, ts1 = our timestamp in ns) ---
    ts1 = int(time.time() * 1e9)
    master.mav.timesync_send(0, ts1)
    ping_sent += 1

    # --- Receive messages ---
    msg = master.recv_match(blocking=True, timeout=1)
    if msg is None:
        continue

    msg_type = msg.get_type()
    msg_counts[msg_type] += 1

    # --- RTT via TIMESYNC reply ---
    if msg_type == "TIMESYNC" and msg.tc1 != 0:
        ping_received += 1
        rtt = (int(time.time() * 1e9) - msg.ts1) / 1e6  # ns → ms
        if 0 < rtt < 5000:  # sanity filter: ignore bogus values
            rtt_values.append(rtt)

    # --- Heartbeat jitter ---
    if msg_type == "HEARTBEAT":
        heartbeat_times.append(time.time())

# ----------------------------
# Analysis
# ----------------------------
print("\n--- Telemetry Analysis Results ---")

if rtt_values:
    print(f"Average RTT : {statistics.mean(rtt_values):.2f} ms")
    print(f"Max RTT     : {max(rtt_values):.2f} ms")
    print(f"Min RTT     : {min(rtt_values):.2f} ms")
    print(f"Std Dev RTT : {statistics.stdev(rtt_values):.2f} ms" if len(rtt_values) > 1 else "")
else:
    print("No RTT data collected — vehicle may not support TIMESYNC")

if ping_sent > 0:
    packet_loss = 1 - (ping_received / ping_sent)
    print(f"Packet loss : {packet_loss * 100:.2f}%")

jitter_values = [
    heartbeat_times[i] - heartbeat_times[i - 1]
    for i in range(1, len(heartbeat_times))
]
if jitter_values:
    print(f"Heartbeat avg interval : {statistics.mean(jitter_values):.3f} s")
    print(f"Heartbeat jitter std   : {statistics.stdev(jitter_values):.4f} s" if len(jitter_values) > 1 else "")
else:
    print("No heartbeat jitter data")

# ----------------------------
# Graphs — saved to PNG files
# ----------------------------
if rtt_values:
    plt.figure()
    plt.hist(rtt_values, bins=20)
    plt.title("RTT Latency Distribution")
    plt.xlabel("RTT (ms)")
    plt.ylabel("Packet Count")
    plt.tight_layout()
    plt.savefig("rtt_distribution.png")
    plt.close()
    print("Saved: rtt_distribution.png")

if msg_counts:
    plt.figure(figsize=(10, 4))
    plt.bar(list(msg_counts.keys()), list(msg_counts.values()))
    plt.xticks(rotation=60, ha="right")
    plt.title("MAVLink Message Frequency")
    plt.tight_layout()
    plt.savefig("msg_frequency.png")
    plt.close()
    print("Saved: msg_frequency.png")

if jitter_values:
    plt.figure()
    plt.plot(jitter_values)
    plt.title("Heartbeat Jitter")
    plt.xlabel("Heartbeat Index")
    plt.ylabel("Interval (s)")
    plt.tight_layout()
    plt.savefig("heartbeat_jitter.png")
    plt.close()
    print("Saved: heartbeat_jitter.png")