# 3,500 Sq. Ft. Facility Layout & Supply Chain Proposal

* **Operational Scope:** Illinois Animal Care Facility (Boarding, Daycare & Grooming)
* **Regulatory Baseline:** Illinois Animal Welfare Act (`8 Ill. Adm. Code § 25.120`) & Illinois Animal Control Act
* **Data Source:** Zero-PII Partner & Sponsor Population Snapshot (`vw_partner_population_insights`, $n = 190$ active pets; $n = 282$ active stays)

---

## 1. Zero-PII Population Snapshot ($n = 190$)

Aggregating active pet profiles by **weight tier** and **veterinary life stage** (snapshot anchored to `2026-12-13`) provides the empirical foundation for enclosure sizing, play-yard capacity caps, and vendor par levels:

| Weight Tier | Puppy (< 1 yr) | Adult (1–7 yrs) | Senior (> 7 yrs) | Total (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Small ($\le 25\text{ lbs}$)** | 17 (8.9%) | 68 (35.8%) | 19 (10.0%) | **104 (54.7%)** |
| **Medium ($26\text{–}60\text{ lbs}$)** | 8 (4.2%) | 25 (13.2%) | 7 (3.7%) | **40 (21.1%)** |
| **Large ($> 60\text{ lbs}$)** | 4 (2.1%) | 31 (16.3%) | 11 (5.8%) | **46 (24.2%)** |
| **Total (%)** | **29 (15.3%)** | **124 (65.3%)** | **37 (19.5%)** | **190 (100.0%)** |

---

## 2. 3,500 Sq. Ft. Spatial Allocation & Biosecurity Zoning

Square footage is proportioned directly to cohort volume and our statistical care-density findings ($r = -0.236, p < 0.0001$ linking lighter/senior pets to higher medication and mobility alerts):

* **Small & Senior Low-Impact Zone (`Yard A` — 650 sq. ft. / 18.6%):** Serves the **54.7% Small** and **19.5% Senior** cohorts (`19` Small Seniors, `7` Medium Seniors, `11` Large Seniors). Outfitted with cushioned, non-slip rubber flooring, low-threshold entry ramps, and a strict `max_pet_capacity = 8` enforced via `facility_play_blocks`.
* **Main Adult Play Yards (`Zones B & C` — 1,100 sq. ft. / 31.4%):** Serves the **65.3% Adult** cohort (`25` Medium Adults, `31` Large Adults, plus active Small Adults). Divided by solid 6-ft acoustic barriers to separate medium and large playgroups during staggered 90-minute rotation blocks.
* **Puppy Socialization & Isolation Pen (300 sq. ft. / 8.6%):** Dedicated to the **15.3% Puppy (`< 1 yr`)** cohort (`29` pets). Built with non-porous, rapid-drainage epoxy flooring and visual barriers to protect young dogs awaiting final `DHPP`/`FVRCP` boosters.
* **Tiered Boarding Runs & Quiet Recovery Suites (900 sq. ft. / 25.7%):** Allocates ~55% of enclosure inventory to small runs (`RUN-SM-01 <= 25.0 lbs`, `XCHK_FACILITY_ENCLOSURE_CAP`) and ~45% to medium/large runs (`> 25.0 lbs`), placing senior and post-medication suites away from lobby acoustics.
* **Med-Prep, Biosecurity Isolation & Double-Gate Intake (550 sq. ft. / 15.7%):** Houses a locked medication station (`250` active med/handling alerts), an Illinois-mandated negative-pressure isolation room (for `8` vaccine-audit exceptions or sudden illness), and a double-gate check-in lobby.

---

## 3. Supply Chain & Sponsor Partner Par Levels

* **Nutrition & Sample Tiers:** Allocate **55% small-bite formulas** (`104` Small pets), **15% growth/puppy formulas** (`29` Puppies), and **20% senior/joint-support diets** (`37` Seniors) across monthly vendor shipments.
* **Sanitation & Consumables Buffer:** Maintain a 14-day rolling buffer of veterinary-grade enzymatic cleaners for the 300 sq. ft. Puppy Pen and heavy-duty waste/bedding liners scaled to the `46` Large (`> 60 lbs`) profiles.

---

## 4. Holiday Peak Enclosure Schedule (50-Pet Max Capacity in 900 Sq. Ft.)

To handle Thanksgiving and winter holiday surges without violating `XCHK_FACILITY_ENCLOSURE_CAP` (`RUN-SM-01 <= 25.0 lbs`) or Illinois enclosure floor standards (`8 Ill. Adm. Code § 25.120`), the 900 sq. ft. boarding zone allocates **577.5 net sq. ft.** to enclosures and **322.5 sq. ft. (35.8%)** to 4-foot sanitation aisles:

| Enclosure Class & ID Prefix | Target Cohort | Dimensions (`W × L`) | Units | Max Pet Capacity | Net Sq. Ft. | Capacity Share |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Small Double-Tier Bank (`CRATE-SM-STK`)** | Toy/Small ($\le 15\text{ lbs}$) & Felines | `2' × 3'` (2-tier stack) | 8 stacks | **16** | 48.0 | **52.0% Small** |
| **Small Floor Run (`RUN-SM-01`)** | Small ($16\text{–}25\text{ lbs}$) & Small Seniors | `3' × 3.5'` | 10 runs | **10** | 105.0 | *(Matches 54.7% snapshot)* |
| **Medium Kennel Run (`RUN-MD-01`)** | Medium ($26\text{–}60\text{ lbs}$) | `3' × 4.5'` | 11 runs | **11** | 148.5 | **22.0% Medium** |
| **Large Kennel Run (`RUN-LG-01`)** | Large ($61\text{–}85\text{ lbs}$) | `4' × 5'` | 9 runs | **9** | 180.0 | **26.0% Large/XL** |
| **X-Large Suite (`SUITE-XL-01`)** | Giant Breeds ($> 85\text{ lbs}$) & Large Seniors | `4' × 6'` | 4 suites | **4** | 96.0 | *(Matches 24.2% snapshot)* |
| **Total Boarding Capacity** | **All Cohorts** | — | **42 footprints** | **50 pets** | **577.5** | **100.0%** |

* **Holiday Surge & Multi-Pet Flexibility:** Medium and Large runs feature removable solid PVC dividers to combine adjacent runs for `is_multi_pet_booking = TRUE` family stays, supplemented by **6–8 fold-flat heavy-duty crates (`36"` Medium & `42"–48"` XL)** in the intake/grooming holding area during peak holiday check-in waves.

---

## 5. 3,500 Sq. Ft. Spatial Zoning & Holiday Capacity Blueprint

The diagram below maps intake biosecurity gates (`vw_vaccine_compliance_audit`), cohort-segmented play yards (`facility_play_blocks`), and the 50-unit holiday boarding layout (`577.5` net enclosure sq. ft. + `322.5` sq. ft. sanitation aisles):

```mermaid
flowchart TB
    subgraph INTAKE["1. Double-Gate Intake & Biosecurity (550 sq. ft. / 15.7%)"]
        direction LR
        LOBBY["<b>Double-Gate Check-In Lobby</b><br/>Holiday Surge Staging: 6–8 Fold-Flat Crates (36-48 in.)"]
        QA_GATE{"<b>Layer 4 QA Gate</b><br/>Rabies / Distemper & Weight Check"}
        ISO["<b>Biosecurity Isolation Room</b><br/>Negative-Pressure / Vaccine Exceptions (n = 8)"]
        MED["<b>Locked Med-Prep Station</b><br/>250 Active Med & Handling Alerts"]
        LOBBY --> QA_GATE
        QA_GATE -- "Flagged / Unverified" --> ISO
        QA_GATE -- "Verified Clear" --> MED
    end

    subgraph PLAY["2. Cohort-Segmented Play & Enrichment Zones (2,050 sq. ft. / 58.6%)"]
        direction LR
        YARD_A["<b>Yard A: Small & Senior Low-Impact</b><br/>650 sq. ft. (18.6%) | Cushioned Non-Slip Rubber<br/>Small (<= 25 lbs: 54.7%) and Seniors (> 7 yrs: 19.5%)<br/>Cap: max_pet_capacity = 8"]
        YARD_BC["<b>Zones B and C: Main Adult Play Yards</b><br/>1,100 sq. ft. (31.4%) | 6-ft Solid Acoustic Divider<br/>Medium (26–60 lbs) and Large (> 60 lbs) Adults<br/>90-Min Staggered Rotation Blocks"]
        PUPPY["<b>Puppy Socialization Pen</b><br/>300 sq. ft. (8.6%) | Non-Porous Epoxy Drain Floor<br/>Puppies (< 1 yr: 15.3% / 29 pets)<br/>Booster-Protected Visual Barrier"]
    end

    subgraph BOARD["3. Holiday Peak Boarding & Recovery Zone (900 sq. ft. / 25.7% — 50 Max Pets)"]
        direction LR
        SM_BANK["<b>Small Tier (26 Pets / 52%)</b><br/>8× Double-Tier Stacks (16) + 10× RUN-SM-01 (10)<br/>153.0 net sq. ft. | Enforces <= 25.0 lbs QA Cap"]
        MD_RUN["<b>Medium Tier (11 Pets / 22%)</b><br/>11× RUN-MD-01 (3' × 4.5')<br/>148.5 net sq. ft. | Convertible Multi-Pet Dividers"]
        LG_SUITE["<b>Large and XL Tier (13 Pets / 26%)</b><br/>9× RUN-LG-01 (4' × 5') + 4× SUITE-XL-01 (4' × 6')<br/>276.0 net sq. ft. | Quiet Senior and Giant-Breed Wing"]
        AISLES["<b>Sanitation and Transfer Aisles</b><br/>322.5 sq. ft. (35.8%) | 4-ft Wide Drain Corridors"]
    end

    MED --> YARD_A
    MED --> YARD_BC
    MED --> PUPPY
    YARD_A <--> SM_BANK
    YARD_BC <--> MD_RUN
    YARD_BC <--> LG_SUITE
    PUPPY <--> SM_BANK
```

---

## 6. Architectural Floor-Plan Blueprint, Shift Staffing & Peak Revenue Model

![3,500 Sq. Ft. Facility Floor Plan & Holiday Max-Capacity Blueprint](../diagrams/12_facility_floorplan_blueprint.png)

### Holiday Shift Staffing Ratios (Illinois Animal Welfare Alignment)
* **Peak Daycare & Intake Windows (`7:00 AM – 7:00 PM`):** Maintain a **1:10 staff-to-pet ratio** in `Zones B & C` (2 handlers rotating staggered 90-minute play blocks) and a dedicated **1:8 ratio** in `Yard A` (1 senior/medication-certified specialist overseeing the `max_pet_capacity = 8` cap and `250` active medication/handling protocols).
* **Overnight & Holiday Surge Coverage (`7:00 PM – 7:00 AM`):** Maintain on-site overnight supervision during 100% holiday occupancy (`50` boarded pets) with 2-hour wellness checks logged in `vw_active_shift_handoff` for `SUITE-XL-01` senior residents and post-medication stays.

### Holiday Peak Nightly Revenue Capacity (Chicago Metro Benchmark)
At 100% holiday occupancy across all **50 enclosures** (excluding optional daycare/grooming add-ons and holiday peak surcharges):

| Enclosure Tier | Max Units | Nightly Holiday Rate (Chicago Benchmark) | Gross Nightly Revenue (100% Occupancy) | 10-Day Holiday Surge Total |
| :--- | :---: | :---: | :---: | :---: |
| **Small Double-Tier Bank (`CRATE-SM-STK`)** | 16 | $55 / night | $880 | $8,800 |
| **Small Floor Run (`RUN-SM-01`)** | 10 | $65 / night | $650 | $6,500 |
| **Medium Kennel Run (`RUN-MD-01`)** | 11 | $75 / night | $825 | $8,250 |
| **Large Kennel Run (`RUN-LG-01`)** | 9 | $85 / night | $765 | $7,650 |
| **X-Large Senior/Giant Suite (`SUITE-XL-01`)** | 4 | $105 / night | $420 | $4,200 |
| **Total Boarding Capacity** | **50** | **$70.80 avg / night** | **$3,540 / night** | **$35,400** |

---

### Finicky & Long-Stay Feeding Protocol (`CHK_PET_WEIGHT_LOSS_ALERT`)

Across our active population (`n = 190`), **`21` pets (`11.1%`)** exhibit baseline-to-latest weight dips of `>= 3.0%` (`weight_delta_pct <= -3.0%`), including **`3` high-priority animals (`1.6%`)** exceeding `5.0%` loss. To prevent stress-induced weight loss during extended stays (`7+ days`) and maintain welfare compliance under `8 Ill. Adm. Code § 25.120`:

* **Scheduled Scale Audits (`Day 1`, `Day 4`, `Day 7+`, `Checkout`):** Log platform scale weights during morning transfers before feeding to flag `>= 3.0%` loss (`Yellow Alert`) and `>= 5.0%` loss (`Red Alert` requiring immediate `store_manager` and owner/vet escalation).
* **Quiet-Zone Dining & Visual Barriers:** Relocate finicky or anxious eaters to acoustically buffered runs in `Yard A` / `SUITE-XL-01` with door privacy screens to reduce mealtime cortisol.
* **Pre-Approved Toppers & Micro-Meals:** Capture signed intake consent for low-sodium bone broth, plain pumpkin puree, or warm wet-food toppers, and split rations into 3–4 micro-meals served via snuffle/lick mats with shift-by-shift intake logging (`0%–100%`).
