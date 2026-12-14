import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
ax.set_xlim(0, 12)
ax.set_ylim(0, 6.5)
ax.axis('off')
fig.patch.set_facecolor('#F8FAFC')

# Top Header Banner
header = patches.FancyBboxPatch((0.4, 5.5), 11.2, 0.7, boxstyle="round,pad=0.1", facecolor='#0F172A', edgecolor='none')
ax.add_patch(header)
ax.text(0.7, 5.85, "PET CARE OPERATIONS GOVERNANCE  |  DAILY TRANSPORT & DISPATCH ENGINE", color='#F8FAFC', fontsize=11, fontweight='bold', va='center')
ax.text(11.3, 5.85, "HUB: PORTAGE PARK (60641)", color='#38BDF8', fontsize=10, fontweight='bold', ha='right', va='center')

# Left Panel: Route Optimization & Governance Controls
left_card = patches.FancyBboxPatch((0.4, 0.5), 5.3, 4.7, boxstyle="round,pad=0.1", facecolor='#FFFFFF', edgecolor='#CBD5E1', linewidth=1.5)
ax.add_patch(left_card)
ax.text(0.7, 4.85, "1. Route Manifest & Lock Governance", color='#0F172A', fontsize=11, fontweight='bold')
ax.text(0.7, 4.5, "Vehicle: Van #02 (Chicago North/NW Loop)  |  Status: LOCKED", color='#059669', fontsize=9, fontweight='bold')

# Crate Capacity Bar
ax.text(0.7, 4.05, "Crate Capacity Utilization: 4 / 6 Crates Assigned", color='#334155', fontsize=9, fontweight='bold')
bar_bg = patches.FancyBboxPatch((0.7, 3.75), 4.7, 0.2, boxstyle="round,pad=0.02", facecolor='#E2E8F0', edgecolor='none')
bar_fill = patches.FancyBboxPatch((0.7, 3.75), 3.13, 0.2, boxstyle="round,pad=0.02", facecolor='#0284C7', edgecolor='none')
ax.add_patch(bar_bg)
ax.add_patch(bar_fill)

# Governance Rules List
rules = [
    ("Manifest Lock", "Frozen at 07:15 AM prior to hub departure"),
    ("Window Enforcement", "15-min pickup/dropoff SLA buffer validated"),
    ("Client Sync", "Stop check-ins auto-trigger live owner alerts"),
    ("Audit Trail", "Immutable GPS + timestamp logs in PostgreSQL")
]
y_pos = 3.2
for title, desc in rules:
    box = patches.FancyBboxPatch((0.7, y_pos - 0.35), 4.7, 0.5, boxstyle="round,pad=0.05", facecolor='#F1F5F9', edgecolor='#E2E8F0')
    ax.add_patch(box)
    ax.text(0.85, y_pos - 0.05, title, color='#0F172A', fontsize=9, fontweight='bold')
    ax.text(0.85, y_pos - 0.25, desc, color='#475569', fontsize=8)
    y_pos -= 0.65

# Right Panel: Mobile Driver Sequential Stop View
right_card = patches.FancyBboxPatch((6.1, 0.5), 5.5, 4.7, boxstyle="round,pad=0.1", facecolor='#FFFFFF', edgecolor='#CBD5E1', linewidth=1.5)
ax.add_patch(right_card)
ax.text(6.4, 4.85, "2. Driver Mobile Dispatch View (Live Stops)", color='#0F172A', fontsize=11, fontweight='bold')
ax.text(6.4, 4.5, "Sequential Execution Mode  •  Next Stop ETA: 08:12 AM", color='#64748B', fontsize=9)

stops = [
    ("STOP 1 • COMPLETED", "07:45 AM  |  Barnaby (PET-501) — Pickup", "Irving Park • Boarded & Crate Secured", "#DCFCE7", "#166534"),
    ("STOP 2 • IN TRANSIT", "08:12 AM  |  Cleo (PET-504) — Pickup", "Logan Square • En Route (Tap to Mark Arrived)", "#DBEAFE", "#1E40AF"),
    ("STOP 3 • QUEUED", "08:35 AM  |  Mateo (PET-503) — Pickup", "Avondale • Window 08:30–08:45 AM", "#F1F5F9", "#334155"),
    ("STOP 4 • HUB ARRIVAL", "08:55 AM  |  Portage Park Facility Intake", "Unload & Transition to Daycare / Boarding", "#FEF3C7", "#92400E")
]

y_stop = 3.85
for status, main_txt, sub_txt, bg_col, txt_col in stops:
    s_box = patches.FancyBboxPatch((6.4, y_stop - 0.5), 4.9, 0.68, boxstyle="round,pad=0.05", facecolor=bg_col, edgecolor='none')
    ax.add_patch(s_box)
    ax.text(6.55, y_stop + 0.02, status, color=txt_col, fontsize=7.5, fontweight='bold')
    ax.text(6.55, y_stop - 0.18, main_txt, color='#0F172A', fontsize=8.5, fontweight='bold')
    ax.text(6.55, y_stop - 0.38, sub_txt, color='#334155', fontsize=8)
    y_stop -= 0.85

plt.tight_layout()
plt.savefig('diagrams/18_transport_dispatch_ui.png', dpi=300, bbox_inches='tight')
print("Saved diagrams/18_transport_dispatch_ui.png")
