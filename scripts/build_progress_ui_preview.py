import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

fig, ax = plt.subplots(figsize=(13, 7.6), dpi=180)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")
fig.patch.set_facecolor("#f4f6f9")

def card(x, y, w, h, fc="#ffffff", ec="#cbd5e1", lw=1.2, r=1.5):
    box = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.3,rounding_size={r}",
                         facecolor=fc, edgecolor=ec, linewidth=lw)
    ax.add_patch(box)

# Outer App Shell
card(2, 2, 96, 96, fc="#f8fafc", ec="#94a3b8", lw=1.5, r=2.0)

# Top Header Bar
card(4, 88, 92, 8, fc="#1e293b", ec="#1e293b", r=1.2)
ax.text(6, 92.8, "CHISPA360 — Live Service Progress & Client Requests", color="#ffffff", fontsize=12, fontweight="bold", va="center")
ax.text(6, 89.8, "2026 Pet Care Operations Interactive Prototype (Click Preview to Launch Live App)", color="#94a3b8", fontsize=8.5, va="center")

# Role Toggle Pill
card(74, 89.5, 20, 5, fc="#334155", ec="#475569", r=1.0)
card(74.4, 89.9, 9.5, 4.2, fc="#2563eb", ec="#2563eb", r=0.8)
ax.text(79.15, 92.0, "Client View", color="#ffffff", fontsize=8.5, fontweight="bold", ha="center", va="center")
ax.text(89.0, 92.0, "Staff View", color="#cbd5e1", fontsize=8.5, fontweight="bold", ha="center", va="center")

# 4 Pet Selector Tabs
tabs = [
    ("Barnaby (DAYCARE)", "60%", "BKG-2026-101 • Beagle Mix", True, "#dbeafe", "#2563eb"),
    ("Luna (GROOMING)", "40%", "BKG-2026-102 • Goldendoodle", False, "#ffffff", "#cbd5e1"),
    ("Mateo (BOARDING)", "80%", "BKG-2026-103 • Senior Lab", False, "#ffffff", "#cbd5e1"),
    ("Cleo (TRANSPORT)", "60%", "BKG-2026-104 • Shorthair", False, "#ffffff", "#cbd5e1"),
]
for idx, (title, pct, sub, active, fc, ec) in enumerate(tabs):
    tx = 4 + idx * 23.3
    card(tx, 78, 22.1, 8, fc=fc, ec=ec, lw=1.8 if active else 1.0, r=1.0)
    ax.text(tx + 1.0, 83.4, title, color="#0f172a", fontsize=8.2, fontweight="bold", va="center")
    card(tx + 17.5, 82.1, 3.6, 2.4, fc="#2563eb" if active else "#e2e8f0", ec="none", r=0.6)
    ax.text(tx + 19.3, 83.3, pct, color="#ffffff" if active else "#334155", fontsize=7.2, fontweight="bold", ha="center", va="center")
    ax.text(tx + 1.0, 80.0, sub, color="#64748b", fontsize=7.2, va="center")

# Main Active Pet Profile Card
card(4, 5, 92, 71, fc="#ffffff", ec="#cbd5e1", lw=1.2, r=1.5)

# Profile Title & 2026 Billing Box
ax.text(6.5, 72.0, "Barnaby — DAYCARE Live Tracker", color="#0f172a", fontsize=12.5, fontweight="bold", va="center")
ax.text(6.5, 68.8, "Booking ID: BKG-2026-101  •  Pet ID: PET-501  •  Beagle Mix", color="#64748b", fontsize=8.5, va="center")

card(66, 67.2, 27.5, 6.8, fc="#f8fafc", ec="#cbd5e1", r=1.0)
ax.text(92.2, 71.8, "$74.00", color="#0f172a", fontsize=12.5, fontweight="bold", ha="right", va="center")
ax.text(92.2, 68.8, "Base: $52.00 + Add-On: $22.00 (PENDING_CHECKOUT)", color="#16a34a", fontsize=7.3, fontweight="bold", ha="right", va="center")

# Progress Bar Header & Track
ax.text(6.5, 63.5, "Current Milestone: Stage 3 of 5 — Nap & Lunch Check", color="#1e293b", fontsize=9, fontweight="bold", va="center")
ax.text(93.5, 63.5, "60% Complete", color="#2563eb", fontsize=9, fontweight="bold", ha="right", va="center")

card(6.5, 60.5, 87, 1.4, fc="#e2e8f0", ec="none", r=0.6)
card(6.5, 60.5, 52.2, 1.4, fc="#2563eb", ec="none", r=0.6)

# 5 Stepper Nodes
stages = [
    ("STAGE 1 (20%)", "Checked In &\nSettled", "DONE"),
    ("STAGE 2 (40%)", "Morning\nPlaygroup", "DONE"),
    ("STAGE 3 (60%)", "Nap & Lunch\nCheck", "ACTIVE"),
    ("STAGE 4 (80%)", "Afternoon Play\n& Enrichment", "PENDING"),
    ("STAGE 5 (100%)", "Ready for\nPickup", "PENDING"),
]
for i, (st_num, st_lbl, state) in enumerate(stages):
    sx = 6.5 + i * 17.6
    if state == "DONE":
        fc, ec, tc = "#dcfce7", "#86efac", "#14532d"
    elif state == "ACTIVE":
        fc, ec, tc = "#dbeafe", "#2563eb", "#1e3a8a"
    else:
        fc, ec, tc = "#f8fafc", "#e2e8f0", "#64748b"
    card(sx, 49.5, 16.4, 9.2, fc=fc, ec=ec, lw=1.8 if state == "ACTIVE" else 1.0, r=1.0)
    ax.text(sx + 8.2, 56.6, st_num, color=tc, fontsize=7.2, fontweight="bold", ha="center", va="center")
    ax.text(sx + 8.2, 52.6, st_lbl, color=tc, fontsize=7.6, fontweight="bold" if state != "PENDING" else "normal", ha="center", va="center")

# Stage 3 Expandable Care Log Drawer
card(6.5, 36.5, 87, 11.0, fc="#f8fafc", ec="#cbd5e1", r=1.0)
ax.text(8.2, 45.2, "Stage 3 Care Log: Nap & Lunch Check", color="#0f172a", fontsize=8.8, fontweight="bold", va="center")
ax.text(91.8, 45.2, "12:15 PM  •  Staff: STF-07", color="#64748b", fontsize=7.8, ha="right", va="center")
ax.text(8.2, 42.2, "Ate full lunch and completed requested Dremel nail grind during quiet time.", color="#334155", fontsize=8.2, va="center")

chips = ["meal_pct: 100%", "water: Normal", "addon_done: ADD-NAIL-GRIND (+$22.00)"]
cx = 8.2
for ch in chips:
    cw = len(ch) * 0.56 + 2.2
    card(cx, 38.0, cw, 2.5, fc="#ffffff", ec="#cbd5e1", r=0.5)
    ax.text(cx + cw / 2, 39.25, ch, color="#1e293b", fontsize=7.2, fontweight="bold", ha="center", va="center")
    cx += cw + 1.2

# 3 Client Quick-Action Panels
actions = [
    ("1. Photo Check-In", "Request non-disruptive live photo", "Request Photo Update", "#2563eb"),
    ("2. Add-On Service", "Cutoff enforced at Stage 3", "Request Add-On (+$)", "#2563eb"),
    ("3. Update Care Note", "Real-time flag on staff board", "Send Note to Staff", "#475569"),
]
for i, (atitle, asub, abtn, btn_fc) in enumerate(actions):
    ax_x = 6.5 + i * 29.5
    card(ax_x, 22.5, 28.0, 12.0, fc="#ffffff", ec="#cbd5e1", r=1.0)
    ax.text(ax_x + 1.5, 32.3, atitle, color="#0f172a", fontsize=8.5, fontweight="bold", va="center")
    ax.text(ax_x + 1.5, 29.6, asub, color="#64748b", fontsize=7.4, va="center")
    card(ax_x + 1.5, 24.0, 18.5, 3.4, fc=btn_fc, ec="none", r=0.7)
    ax.text(ax_x + 10.75, 25.7, abtn, color="#ffffff", fontsize=7.5, fontweight="bold", ha="center", va="center")

# Audit Log Row
card(6.5, 7.5, 87, 13.0, fc="#ffffff", ec="#cbd5e1", r=1.0)
ax.text(8.2, 18.2, "Live Client Requests & Billing Reconciliation Audit Log", color="#0f172a", fontsize=8.5, fontweight="bold", va="center")
card(8.2, 9.2, 83.6, 6.2, fc="#f8fafc", ec="#e2e8f0", r=0.8)
ax.text(9.8, 13.3, "ADD_ON_SERVICE  •  REQ-2026-401  •  10:45 AM", color="#0f172a", fontsize=7.8, fontweight="bold", va="center")
ax.text(9.8, 10.8, "Dremel Nail Grind ($22.00) — Synced directly into service_billings.csv (BIL-2026-8801)", color="#475569", fontsize=7.5, va="center")
card(81.5, 10.8, 8.8, 3.0, fc="#dcfce7", ec="none", r=0.6)
ax.text(85.9, 12.3, "FULFILLED", color="#16a34a", fontsize=7.4, fontweight="bold", ha="center", va="center")

plt.tight_layout(pad=0.2)
plt.savefig("diagrams/17_interactive_progress_ui.png", dpi=180)
print("Saved diagrams/17_interactive_progress_ui.png")
