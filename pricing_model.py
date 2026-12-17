"""Price 1,000 one-second tasks, each in a fresh sandbox, from listed rates
(read Dec 17, 2026). Competitor figures are listed/documented, never measured."""
tasks, busy_s, exec_wall_s = 1000, 1.0, 2.434  # exec wall: measured Floo p50

# Floo small (1 vCPU, 512 MiB), listed $0.045/vCPU-hour + $0.015/GiB-hour,
# billed per second while a machine is attached. Exec wall is an upper bound.
floo = tasks * exec_wall_s * (0.045 + 0.5 * 0.015) / 3600

# Vercel Sandbox 1 vCPU / 2 GB, listed: provisioned memory $0.0212/GB-hour
# in 1-minute minimum increments, Active CPU $0.128/hour, creations
# $0.60 per million. A 1-second task still buys a minute of memory.
vercel = tasks * (2 * 0.0212 / 60 + busy_s * 0.128 / 3600 + 0.60 / 1_000_000)

# Modal Sandbox, listed non-preemptible: $0.00003942/core-second (1 core =
# 2 vCPU, so 0.5 core matches 1 vCPU) + $0.00000667/GiB-second, billed on
# max(request, actual) for the sandbox lifetime. Assumes prompt terminate
# at the measured exec wall; the default timeout is 5 minutes.
modal = tasks * exec_wall_s * (0.5 * 0.00003942 + 0.5 * 0.00000667)

for name, v in [("floo", floo), ("vercel_sandbox", vercel), ("modal_sandbox", modal)]:
    print(f"{name}: ${v:.4f} per 1000 tasks")
print(f"vercel/floo: {vercel/floo:.1f}x   modal/floo: {modal/floo:.2f}x")
