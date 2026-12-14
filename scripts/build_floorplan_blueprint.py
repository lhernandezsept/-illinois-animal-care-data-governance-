import matplotlib.pyplot as plt
import matplotlib.patches as patches


def build_floorplan_blueprint(output_path="diagrams/12_facility_floorplan_blueprint.png"):
    fig, ax = plt.subplots(figsize=(12, 8.2), dpi=220)
    ax.set_xlim(0, 70)
    ax.set_ylim(0, 50)
    ax.set_aspect("equal")
    ax.axis("off")

    # Title & Subtitle
    ax.text(
        35, 53.2,
        "3,500 Sq. Ft. Facility Floor Plan & Holiday Max-Capacity Blueprint (70' × 50')",
        ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A"
    )
    ax.text(
        35, 51.3,
        "Illinois Animal Welfare Act Compliant (8 Ill. Adm. Code § 25.120) | 50-Pet Holiday Boarding Max | Cohort-Aligned Zoning (n = 190)",
        ha="center", va="center", fontsize=9.2, color="#475569"
    )

    # Outer Perimeter Wall (70ft x 50ft = 3,500 sq ft)
    ax.add_patch(patches.Rectangle((0, 0), 70, 50, linewidth=2.5, edgecolor="#0F172A", facecolor="#F8FAFC"))

    def draw_zone(x, y, w, h, title, subtitle, bg, edge, title_color="#0F172A"):
        ax.add_patch(patches.Rectangle((x, y), w, h, linewidth=1.6, edgecolor=edge, facecolor=bg))
        ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=9.5, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h - 4.0, subtitle, ha="center", va="top", fontsize=7.8, color="#334155", linespacing=1.35)

    # BOTTOM ROW: Intake, Med-Prep, Isolation & Puppy Pen
    draw_zone(
        0, 0, 22, 13,
        "DOUBLE-GATE INTAKE LOBBY (286 sq. ft.)",
        "• Airlock Entry & Layer 4 QA Check-In\n• Holiday Surge: 6–8 Fold-Flat Crates (36\"–48\")\n• Rapid Peak Drop-Off / Pick-Up Staging",
        "#E0F2FE", "#0284C7"
    )
    draw_zone(
        22, 0, 14, 13,
        "MED-PREP & QA (182 sq. ft.)",
        "• Locked Pharmacy (250 Med Alerts)\n• Shift Handoff Terminal\n• Sanitary Handwash Sink",
        "#F1F5F9", "#475569"
    )
    draw_zone(
        36, 0, 8, 13,
        "ISOLATION\n(104 sq. ft.)",
        "Negative-Pressure\nVaccine Exceptions\n(n = 8) / Illness",
        "#FEE2E2", "#DC2626", title_color="#991B1B"
    )
    draw_zone(
        44, 0, 26, 13,
        "PUPPY SOCIALIZATION PEN (338 sq. ft.)",
        "• Target: Puppy < 1 yr (29 pets / 15.3%)\n• Non-Porous Epoxy Drain Floor & Chew-Safe Barriers\n• Booster-Protected Visual Isolation from Adult Yards",
        "#CCFBF1", "#0D9488"
    )

    # MIDDLE ROW: Cohort-Segmented Play Zones
    draw_zone(
        0, 13, 24, 19,
        "YARD A: SMALL & SENIOR ZONE\n(650 sq. ft. / 18.6%)",
        "• Target: <= 25 lbs (54.7%) & Seniors > 7 yrs (19.5%)\n• High-Care Density (r = -0.236, p < 0.0001)\n• Cushioned Non-Slip Rubber + Low-Angle Ramps\n• Strict Cap: max_pet_capacity = 8",
        "#EEF2FF", "#4F46E5"
    )
    draw_zone(
        24, 13, 23, 19,
        "ZONE B: MEDIUM ADULT YARD\n(550 sq. ft. / 15.7%)",
        "• Target: Medium 26–60 lbs (21.1%)\n• 90-Min Staggered Rotation Blocks\n• Solid 6-ft Acoustic Divider Wall",
        "#ECFEFF", "#0891B2"
    )
    draw_zone(
        47, 13, 23, 19,
        "ZONE C: LARGE ADULT YARD\n(550 sq. ft. / 15.7%)",
        "• Target: Large > 60 lbs (24.2%)\n• Heavy-Duty Agility & Trench Drain\n• Direct Transfer to Boarding Runs",
        "#F0FDFA", "#0F766E"
    )

    # TOP ROW: Holiday Peak Boarding & Recovery Zone (900 sq. ft. — 50 Max Pets)
    ax.add_patch(patches.Rectangle((0, 32), 70, 18, linewidth=1.8, edgecolor="#1E293B", facecolor="#FFFBEB"))
    ax.text(
        35, 48.8,
        "HOLIDAY PEAK BOARDING & RECOVERY ZONE (900 sq. ft. / 25.7% — 50 Max Pets | 577.5 Net Enclosure Sq. Ft. + 322.5 Sq. Ft. Aisles)",
        ha="center", va="top", fontsize=9.2, fontweight="bold", color="#92400E"
    )

    draw_zone(
        1.5, 37.5, 21, 9.5,
        "SMALL TIER (26 Pets / 52%)",
        "• 8× Double-Tier Stacks (16 pets, 48 sq. ft.)\n• 10× RUN-SM-01 (10 pets, 105 sq. ft.)\n• Enforces <= 25.0 lbs QA Cap",
        "#FEF3C7", "#D97706"
    )
    draw_zone(
        24, 37.5, 20, 9.5,
        "MEDIUM TIER (11 Pets / 22%)",
        "• 11× RUN-MD-01 (3' × 4.5' = 148.5 sq. ft.)\n• Removable Solid PVC Dividers\n  for Multi-Pet Family Bookings",
        "#FDE68A", "#B45309"
    )
    draw_zone(
        45.5, 37.5, 23, 9.5,
        "LARGE & XL TIER (13 Pets / 26%)",
        "• 9× RUN-LG-01 (4' × 5' = 180 sq. ft.)\n• 4× SUITE-XL-01 (4' × 6' = 96 sq. ft.)\n• Acoustic Quiet Wing for 11 Large Seniors",
        "#FED7AA", "#C2410C"
    )

    # 4-ft Sanitation Corridor Banner inside Boarding Zone
    ax.add_patch(patches.Rectangle((1.5, 33), 67, 3.3, linewidth=1.0, linestyle="--", edgecolor="#64748B", facecolor="#F8FAFC"))
    ax.text(
        35, 34.65,
        "4-FT SANITATION & TRANSFER CORRIDOR (322.5 sq. ft. / 35.8% Clearance) — Sloped Trench Drains & Direct Yard Access",
        ha="center", va="center", fontsize=8.0, fontweight="bold", color="#475569"
    )

    plt.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.02)
    plt.savefig(output_path, dpi=220)
    plt.close()
    print(f"Saved {output_path}")


if __name__ == "__main__":
    build_floorplan_blueprint()
