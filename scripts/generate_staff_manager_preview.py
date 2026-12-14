import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs("diagrams", exist_ok=True)
fig, ax = plt.subplots(figsize=(12, 6.2), dpi=300)
ax.set_xlim(0, 12); ax.set_ylim(0, 6.2); ax.axis("off")
fig.patch.set_facecolor("#F8FAFC")

# Top Header Banner
ax.add_patch(patches.FancyBboxPatch((0.4, 5.2), 11.2, 0.7, boxstyle="round,pad=0.1", facecolor="#0F172A", edgecolor="none"))
ax.text(0.7, 5.55, "CHISPA360  |  STAFF REGIMENS, FLOOR ROSTER & MANAGER OVERSIGHT", color="#F8FAFC", fontsize=10.5, fontweight="bold", va="center")
ax.text(11.3, 5.55, "IL 8 ADM. CODE § 25.120  •  PORTAGE PARK", color="#38BDF8", fontsize=9.2, fontweight="bold", ha="right", va="center")

# Left Panel: Manager Oversight & Zone Capacity Bars (12-13-26)
ax.add_patch(patches.FancyBboxPatch((0.4, 0.4), 5.3, 4.5, boxstyle="round,pad=0.1", facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.5))
ax.text(0.7, 4.55, "1. Live Floor Roster & Zone Caps (2026-12-13)", color="#0F172A", fontsize=10.8, fontweight="bold")
ax.text(0.7, 4.2, "Daycare Occupancy: 30 / 36 (83.3%)  |  Open Alerts: 1", color="#059669", fontsize=8.8, fontweight="bold")

zones = [
    ("Yard A (Small & Senior <=25 lbs)", "7 / 8 Pets", 7/8, "#0284C7"),
    ("Yard B (Medium Active 26–60 lbs)", "10 / 12 Pets", 10/12, "#0284C7"),
    ("Yard C (Large Breed >60 lbs)", "8 / 10 Pets", 8/10, "#0284C7"),
    ("Puppy Pen (<1 yr Verified Series)", "5 / 6 Puppies", 5/6, "#059669"),
    ("Med, Grooming & Quiet Suites", "2 / 4 Stations", 2/4, "#D97706")
]
for i, (z_name, ratio_txt, frac, col) in enumerate(zones):
    y = 3.72 - i * 0.65
    ax.text(0.7, y, z_name, color="#0F172A", fontsize=8.4, fontweight="bold")
    ax.text(5.4, y, ratio_txt, color="#334155", fontsize=8.2, fontweight="bold", ha="right")
    ax.add_patch(patches.FancyBboxPatch((0.7, y - 0.24), 4.7, 0.16, boxstyle="round,pad=0.02", facecolor="#E2E8F0", edgecolor="none"))
    ax.add_patch(patches.FancyBboxPatch((0.7, y - 0.24), 4.7 * frac, 0.16, boxstyle="round,pad=0.02", facecolor=col, edgecolor="none"))

# Right Panel: Floor Staff Regimens & Manager-Only Alert Clearance
ax.add_patch(patches.FancyBboxPatch((6.1, 0.4), 5.5, 4.5, boxstyle="round,pad=0.1", facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=1.5))
ax.text(6.4, 4.55, "2. Floor Regimens & Manager Alert Lock", color="#0F172A", fontsize=10.8, fontweight="bold")
ax.text(6.4, 4.2, "Shift STF-01 (Maya R.) • Progress: 75% (3 / 4 Verified)", color="#059669", fontsize=8.8, fontweight="bold")

items = [
    ("SANITATION • COMPLETED", "07:30 AM | Yard A Disinfectant Wash & Footbath Reset", "Verified by STF-01 • Biosecurity Gate Cleared", "#DCFCE7", "#166534"),
    ("ALERT • MANAGER LOCK", "09:00 AM | Mateo (PET-503) Insulin & Mobility Ramp", "Yard A (Slot A-01) • Requires MGR-* Sign-Off", "#FEE2E2", "#B91C1C"),
    ("ROSTER • ACTIVE SLOT", "09:00 AM | Barnaby (PET-501) -> 02:30 PM Nail Grind", "Yard B (Slot B-01) • VAN-02 AM/PM Transport", "#E0F2FE", "#0369A1"),
    ("QUIET SUITE • ISOLATED", "08:50 AM | Cleo (PET-504) Anxiety Cover Suite", "Med/Isolation Bay (Slot G-02) • IL § 25.120 Pass", "#FEF3C7", "#92400E")
]
for i, (badge, main_txt, sub_txt, bg, fg) in enumerate(items):
    y = 3.55 - i * 0.78
    ax.add_patch(patches.FancyBboxPatch((6.4, y - 0.45), 4.9, 0.62, boxstyle="round,pad=0.05", facecolor=bg, edgecolor="none"))
    ax.text(6.55, y + 0.02, badge, color=fg, fontsize=7.5, fontweight="bold")
    ax.text(6.55, y - 0.16, main_txt, color="#0F172A", fontsize=8.2, fontweight="bold")
    ax.text(6.55, y - 0.34, sub_txt, color="#334155", fontsize=7.8)

plt.tight_layout()
plt.savefig("diagrams/20_staff_manager_ui.png", dpi=300, bbox_inches="tight")
print("Regenerated diagrams/20_staff_manager_ui.png successfully.")
