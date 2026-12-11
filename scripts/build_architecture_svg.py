import xml.etree.ElementTree as ET

svg_part1 = '''<?xml version="1.0" encoding="UTF-8"?>
<svg width="1920" height="1080" viewBox="0 0 1920 1080" xmlns="http://w3.org">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#64748B"/>
    </marker>
    <style>
      .title { font-family: Helvetica, Arial, sans-serif; font-size: 28px; font-weight: 700; fill: #0F172A; }
      .subtitle { font-family: Helvetica, Arial, sans-serif; font-size: 15px; fill: #475569; }
      .zone-hdr { font-family: Helvetica, Arial, sans-serif; font-size: 14px; font-weight: 700; letter-spacing: 1.2px; fill: #334155; }
      .card-hdr { font-family: Helvetica, Arial, sans-serif; font-size: 16px; font-weight: 700; fill: #FFFFFF; }
      .mono-bold { font-family: Menlo, Monaco, monospace; font-size: 13px; font-weight: 700; fill: #0F172A; }
      .body-txt { font-family: Helvetica, Arial, sans-serif; font-size: 13px; fill: #1E293B; }
      .gate-txt { font-family: Menlo, Monaco, monospace; font-size: 11px; font-weight: 700; fill: #0F172A; }
    </style>
  </defs>

  <g id="Layer_1_Background">
    <rect x="0" y="0" width="1920" height="1080" fill="#F8FAFC"/>
    <rect x="40" y="25" width="1840" height="95" rx="8" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5"/>
    <text x="65" y="65" class="title">Illinois Animal Care Services: 4-Layer Data Governance &amp; QA Architecture</text>
    <text x="65" y="95" class="subtitle">Normalized 3-Table Relational Schema | Illinois Animal Welfare Act (225 ILCS 605 / 8 Ill. Adm. Code § 25.120) &amp; Privacy-by-Design</text>
  </g>

  <g id="Layer_2_Zones">
    <rect x="40" y="145" width="480" height="895" rx="10" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6,4"/>
    <text x="60" y="178" class="zone-hdr">ZONE 1: INGESTION &amp; QA PIPELINE</text>

    <rect x="580" y="145" width="540" height="895" rx="10" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6,4"/>
    <text x="600" y="178" class="zone-hdr">ZONE 2: CORE NORMALIZED SCHEMA (3NF)</text>

    <rect x="1180" y="145" width="700" height="895" rx="10" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="6,4"/>
    <text x="1200" y="178" class="zone-hdr">ZONE 3: 4-LAYER GOVERNANCE VIEWS</text>
  </g>

  <g id="Layer_3_Cards">
    <rect x="65" y="200" width="430" height="310" rx="8" fill="#FEF2F2" stroke="#DC2626" stroke-width="2"/>
    <path d="M 65 208 A 8 8 0 0 1 73 200 L 487 200 A 8 8 0 0 1 495 208 L 495 238 L 65 238 Z" fill="#B91C1C"/>
    <text x="82" y="225" class="card-hdr">Raw Synthetic CSVs (Dirty QA Stress Test)</text>
    <text x="82" y="265" class="mono-bold">• dirty_clients_n120_v2.csv (120 rows)</text>
    <text x="95" y="286" class="body-txt">Injected: 15% missing/dup emergency agent phones</text>
    <text x="82" y="318" class="mono-bold">• dirty_pets_n190_v2.csv (190 rows)</text>
    <text x="95" y="339" class="body-txt">Injected: 12% expired rabies, 10% distemper gaps</text>
    <text x="82" y="371" class="mono-bold">• dirty_service_bookings_n320_30d_v2.csv</text>
    <text x="95" y="392" class="body-txt">Injected: 15% missing arrivals, 12% med chronology errors</text>
    <text x="95" y="413" class="body-txt">14% unconsented group play, 8% weight limit violations</text>
    <rect x="82" y="440" width="396" height="48" rx="6" fill="#FEE2E2" stroke="#EF4444" stroke-width="1"/>
    <text x="96" y="469" class="mono-bold" fill="#991B1B">Audit Manifest: dirty_qa_manifest.json</text>

    <rect x="65" y="570" width="430" height="440" rx="8" fill="#ECFDF5" stroke="#059669" stroke-width="2"/>
    <path d="M 65 578 A 8 8 0 0 1 73 570 L 487 570 A 8 8 0 0 1 495 578 L 495 608 L 65 608 Z" fill="#047857"/>
    <text x="82" y="595" class="card-hdr">Automated QA &amp; Cleaning Gate</text>
    <text x="82" y="635" class="mono-bold">Script: scripts/run_qa_pipeline.py</text>
    <text x="82" y="668" class="body-txt">1. Free-Text NLP Normalization &amp; Badge Extraction:</text>
    <text x="98" y="690" class="mono-bold">"  BLIND L EYE !! " → BLIND_LEFT | DEAF</text>
    <text x="82" y="724" class="body-txt">2. Illinois Animal Welfare Act (8 Ill. Adm. Code § 25.120):</text>
    <text x="98" y="746" class="body-txt">• Rabies &amp; Distemper validity at check-in date</text>
    <text x="98" y="768" class="body-txt">• Prior written group-housing consent check</text>
    <text x="98" y="790" class="body-txt">• Distinct secondary emergency contact check</text>
    <text x="82" y="824" class="body-txt">3. ALCOA+ Chronology &amp; Physical Capacity Rules:</text>
    <text x="98" y="846" class="body-txt">• Med timestamp &gt;= arrival; weight &lt;= station max_lbs</text>
    <rect x="82" y="885" width="396" height="95" rx="6" fill="#D1FAE5" stroke="#059669" stroke-width="1.5"/>
    <text x="102" y="920" class="mono-bold" fill="#065F46">STATUS: 100% QA DETECTION RECALL VERIFIED</text>
    <text x="102" y="945" class="body-txt">Quarantines non-compliant rows (is_qa_quarantined)</text>
    <text x="102" y="965" class="body-txt">Exports clean baseline to data/clean/porfolio_*.csv</text>

    <rect x="610" y="200" width="480" height="230" rx="8" fill="#EFF6FF" stroke="#2563EB" stroke-width="2"/>
    <path d="M 610 208 A 8 8 0 0 1 618 200 L 1082 200 A 8 8 0 0 1 1090 208 L 1090 238 L 610 238 Z" fill="#1D4ED8"/>
    <text x="628" y="225" class="card-hdr">core.clients (Household Account — n=120)</text>
    <text x="628" y="264" class="mono-bold">PK: client_id (CLI-1001)</text>
    <text x="628" y="288" class="body-txt">full_name, email (UNIQUE), primary_phone, city, state (IL), zip_code</text>
    <text x="628" y="312" class="body-txt">emergency_agent_name, emergency_agent_phone (!= primary)</text>
    <text x="628" y="336" class="body-txt">vet_clinic_name, vet_auth_limit_usd ($250–$1,000)</text>
    <text x="628" y="360" class="mono-bold" fill="#6D28D9">Gate Flag: newsletter_opt_in (BOOLEAN)</text>
    <text x="628" y="384" class="body-txt">created_at (ISO-8601) | Data Minimization: No SSN/PCI stored</text>
'''

svg_part2 = '''
    <rect x="610" y="475" width="480" height="245" rx="8" fill="#EFF6FF" stroke="#2563EB" stroke-width="2"/>
    <path d="M 610 483 A 8 8 0 0 1 618 475 L 1082 475 A 8 8 0 0 1 1090 483 L 1090 513 L 610 513 Z" fill="#1D4ED8"/>
    <text x="628" y="500" class="card-hdr">core.pets (Animal Health &amp; Consent — n=190)</text>
    <text x="628" y="539" class="mono-bold">PK: pet_id (PET-2001)  |  FK: client_id → core.clients</text>
    <text x="628" y="563" class="body-txt">pet_name, species (Canine/Feline), breed, weight_lbs</text>
    <text x="628" y="587" class="mono-bold" fill="#0F766E">Masked Token: public_display_token → PT-8F3A9C (Biscuit)</text>
    <text x="628" y="611" class="body-txt">rabies_exp_date, distemper_verified, distemper_vet_exemption</text>
    <text x="628" y="635" class="mono-bold" fill="#BE123C">IL Consent: group_housing_consent, photo_social_consent</text>
    <text x="628" y="659" class="body-txt">handling_notes → Parsed Badges (BLIND_LEFT, DEAF, ESCAPE_RISK)</text>

    <rect x="610" y="765" width="480" height="245" rx="8" fill="#EFF6FF" stroke="#2563EB" stroke-width="2"/>
    <path d="M 610 773 A 8 8 0 0 1 618 765 L 1082 765 A 8 8 0 0 1 1090 773 L 1090 803 L 610 803 Z" fill="#1D4ED8"/>
    <text x="628" y="790" class="card-hdr">core.service_bookings (Schedule &amp; Care — n=300)</text>
    <text x="628" y="829" class="mono-bold">PK: booking_id (SRV-30001)  |  FK: pet_id, client_id</text>
    <text x="628" y="853" class="body-txt">booking_group_id (GRP-40001 multi-pet), is_multi_pet_booking</text>
    <text x="628" y="877" class="mono-bold" fill="#1D4ED8">UI Grid Key: block_slot_id (YYYYMMDD-STATION-HHMM)</text>
    <text x="628" y="901" class="body-txt">station_id (RUN-LG-01, RUN-SM-01, YARD-GRP-A), facility_zone</text>
    <text x="628" y="925" class="body-txt">scheduled_checkin, actual_arrival, scheduled_checkout, status</text>
    <text x="628" y="949" class="body-txt">med_administered_name, route (PO/SQ), schedule_label, time</text>

    <rect x="1280" y="200" width="575" height="180" rx="8" fill="#F0FDFA" stroke="#0D9488" stroke-width="2"/>
    <path d="M 1280 208 A 8 8 0 0 1 1288 200 L 1847 200 A 8 8 0 0 1 1855 208 L 1855 236 L 1280 236 Z" fill="#0F766E"/>
    <text x="1298" y="224" class="card-hdr">Layer 1: Public Website &amp; Booking Grid (vw_public_calendar)</text>
    <text x="1298" y="262" class="mono-bold">Audience: Anonymous Web Visitors &amp; Live Playgroup Board</text>
    <text x="1298" y="286" class="body-txt">• Exposed: block_slot_id, station_id, facility_zone, checkin/out, ui_color_hex</text>
    <text x="1298" y="308" class="body-txt">• Consent Mask: Shows public_display_token only if photo_social_consent = TRUE</text>
    <text x="1298" y="330" class="body-txt">• Restricted: Zero owner PII, phone numbers, vaccine dates, or handling notes</text>

    <rect x="1280" y="405" width="575" height="180" rx="8" fill="#F5F3FF" stroke="#7C3AED" stroke-width="2"/>
    <path d="M 1280 413 A 8 8 0 0 1 1288 405 L 1847 405 A 8 8 0 0 1 1855 413 L 1855 441 L 1280 441 Z" fill="#6D28D9"/>
    <text x="1298" y="429" class="card-hdr">Layer 2: Newsletter &amp; Marketing CRM (vw_marketing_audience)</text>
    <text x="1298" y="467" class="mono-bold">Audience: Email Platform (Mailchimp / Klaviyo) — CAN-SPAM Compliant</text>
    <text x="1298" y="491" class="body-txt">• Filter Gate: Strictly WHERE newsletter_opt_in = TRUE AND valid email</text>
    <text x="1298" y="513" class="body-txt">• Exposed: client_id, first_name, email, city, pet_names, last_service_date</text>
    <text x="1298" y="535" class="body-txt">• Restricted: Phone numbers, emergency contacts, rabies dates, medications</text>

    <rect x="1280" y="610" width="575" height="190" rx="8" fill="#FFFBEB" stroke="#D97706" stroke-width="2"/>
    <path d="M 1280 618 A 8 8 0 0 1 1288 610 L 1847 610 A 8 8 0 0 1 1855 618 L 1855 646 L 1280 646 Z" fill="#B45309"/>
    <text x="1298" y="634" class="card-hdr">Layer 3: Authenticated Owner Portal (vw_owner_portal_self)</text>
    <text x="1298" y="672" class="mono-bold">Audience: Logged-In Pet Owners — Row-Level Security (auth.uid = client_id)</text>
    <text x="1298" y="696" class="body-txt">• Exposed (Self Only): Family bookings (booking_group_id), emergency agent,</text>
    <text x="1310" y="716" class="body-txt">rabies_exp_date, distemper status, and scheduled pet medications</text>
    <text x="1298" y="740" class="body-txt">• Restricted: Other households' records &amp; internal staff safety/behavioral notes</text>

    <rect x="1280" y="825" width="575" height="185" rx="8" fill="#FFF1F2" stroke="#E11D48" stroke-width="2"/>
    <path d="M 1280 833 A 8 8 0 0 1 1288 825 L 1847 825 A 8 8 0 0 1 1855 833 L 1855 861 L 1280 861 Z" fill="#BE123C"/>
    <text x="1298" y="849" class="card-hdr">Layer 4: Staff Operations &amp; IL IDOA Audit (vw_staff_compliance_ops)</text>
    <text x="1298" y="887" class="mono-bold">Audience: Facility Care Staff, Admins &amp; Illinois Dept. of Agriculture Auditors</text>
    <text x="1298" y="911" class="body-txt">• Exposed: Full joined care record, parsed safety badges (BLIND_LEFT, DEAF),</text>
    <text x="1310" y="931" class="body-txt">medication administration logs, and admin-customizable cutoff status</text>
    <text x="1298" y="955" class="body-txt">• Compliance: Surfaces 8 Ill. Adm. Code § 25.120 violation &amp; quarantine flags</text>
  </g>

  <g id="Layer_4_Connectors">
    <line x1="280" y1="510" x2="280" y2="565" stroke="#64748B" stroke-width="2.5" marker-end="url(#arrow)"/>
    <path d="M 495 790 L 550 790 L 550 595 L 605 595" fill="none" stroke="#059669" stroke-width="2.5" marker-end="url(#arrow)"/>
    <line x1="850" y1="430" x2="850" y2="470" stroke="#2563EB" stroke-width="2.5" marker-end="url(#arrow)"/>
    <text x="862" y="455" class="mono-bold" fill="#1D4ED8">1:N (client_id)</text>
    <line x1="850" y1="720" x2="850" y2="760" stroke="#2563EB" stroke-width="2.5" marker-end="url(#arrow)"/>
    <text x="862" y="745" class="mono-bold" fill="#1D4ED8">1:N (pet_id)</text>

    <path d="M 1090 290 L 1275 290" fill="none" stroke="#0D9488" stroke-width="2" marker-end="url(#arrow)"/>
    <rect x="1125" y="276" width="135" height="24" rx="12" fill="#FFFFFF" stroke="#0D9488" stroke-width="1.5"/>
    <text x="1136" y="292" class="gate-txt">Gate: Zero PII</text>

    <path d="M 1090 495 L 1275 495" fill="none" stroke="#7C3AED" stroke-width="2" marker-end="url(#arrow)"/>
    <rect x="1125" y="481" width="135" height="24" rx="12" fill="#FFFFFF" stroke="#7C3AED" stroke-width="1.5"/>
    <text x="1134" y="497" class="gate-txt">Gate: opt_in=T</text>

    <path d="M 1090 705 L 1275 705" fill="none" stroke="#D97706" stroke-width="2" marker-end="url(#arrow)"/>
    <rect x="1125" y="691" width="135" height="24" rx="12" fill="#FFFFFF" stroke="#D97706" stroke-width="1.5"/>
    <text x="1136" y="707" class="gate-txt">Gate: RLS Self</text>

    <path d="M 1090 915 L 1275 915" fill="none" stroke="#E11D48" stroke-width="2" marker-end="url(#arrow)"/>
    <rect x="1125" y="901" width="135" height="24" rx="12" fill="#FFFFFF" stroke="#E11D48" stroke-width="1.5"/>
    <text x="1133" y="917" class="gate-txt">Gate: IL Part25</text>
  </g>
</svg>
'''

full_svg = svg_part1 + svg_part2
ET.fromstring(full_svg)
with open("diagrams/architecture_blueprint.svg", "w", encoding="utf-8") as f:
    f.write(full_svg)

print("XML validated and saved cleanly!")
