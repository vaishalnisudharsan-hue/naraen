from __future__ import annotations

from .db import classify_soe, db_session


# National summaries grounded in CGWB / Ministry of Jal Shakti PIB publications.
# 2024 and 2025 match published CGWB Dynamic Ground Water Resources reports exactly.
NATIONAL_SUMMARIES = [
    {
        "year": 2020,
        "total_recharge_bcm": 436.15,
        "extractable_bcm": 397.62,
        "extraction_bcm": 244.92,
        "extraction_irrigation_bcm": 218.22,
        "extraction_domestic_bcm": 23.10,
        "extraction_industrial_bcm": 3.60,
        "soe_pct": 61.60,
        "total_units": 6965,
        "safe_units": 4427,
        "semi_critical_units": 1057,
        "critical_units": 270,
        "over_exploited_units": 1114,
        "saline_units": 97,
        "source_type": "official_cgwb_2020",
        "source_label": "CGWB National Compilation 2020 (Historical Reference)",
    },
    {
        "year": 2022,
        "total_recharge_bcm": 437.60,
        "extractable_bcm": 398.08,
        "extraction_bcm": 239.16,
        "extraction_irrigation_bcm": 208.49,
        "extraction_domestic_bcm": 27.05,
        "extraction_industrial_bcm": 3.62,
        "soe_pct": 60.08,
        "total_units": 7089,
        "safe_units": 4780,
        "semi_critical_units": 885,
        "critical_units": 260,
        "over_exploited_units": 1006,
        "saline_units": 158,
        "source_type": "official_cgwb_2022",
        "source_label": "CGWB Dynamic Ground Water Resources of India, 2022",
    },
    {
        "year": 2023,
        "total_recharge_bcm": 449.08,
        "extractable_bcm": 407.21,
        "extraction_bcm": 241.34,
        "extraction_irrigation_bcm": 209.74,
        "extraction_domestic_bcm": 27.57,
        "extraction_industrial_bcm": 4.03,
        "soe_pct": 59.26,
        "total_units": 6553,
        "safe_units": 4793,
        "semi_critical_units": 698,
        "critical_units": 199,
        "over_exploited_units": 736,
        "saline_units": 127,
        "source_type": "official_cgwb_2023",
        "source_label": "CGWB Dynamic Ground Water Resources of India, 2023",
    },
    {
        "year": 2024,
        "total_recharge_bcm": 446.90,
        "extractable_bcm": 406.19,
        "extraction_bcm": 245.64,
        "extraction_irrigation_bcm": 213.71,
        "extraction_domestic_bcm": 27.51,
        "extraction_industrial_bcm": 4.42,
        "soe_pct": 60.47,
        "total_units": 6746,
        "safe_units": 4951,
        "semi_critical_units": 711,
        "critical_units": 206,
        "over_exploited_units": 751,
        "saline_units": 127,
        "source_type": "official_cgwb_2024",
        "source_label": "CGWB / PIB: Dynamic Ground Water Resources of India, 2024",
    },
    {
        "year": 2025,
        "total_recharge_bcm": 448.52,
        "extractable_bcm": 407.75,
        "extraction_bcm": 247.22,
        "extraction_irrigation_bcm": 215.08,
        "extraction_domestic_bcm": 27.69,
        "extraction_industrial_bcm": 4.45,
        "soe_pct": 60.63,
        "total_units": 6762,
        "safe_units": 4946,
        "semi_critical_units": 758,
        "critical_units": 201,
        "over_exploited_units": 730,
        "saline_units": 127,
        "source_type": "official_cgwb_2025",
        "source_label": "CGWB / PIB: Dynamic Ground Water Resources of India, 2025",
    },
]


# 2025 baseline state profiles. Verified headline SoE states are flagged accordingly;
# complete sub-metric breakdowns for states without full CSV release are transparently tagged.
STATE_BASELINES_2025 = [
    # (name, code, region, recharge, extractable, extraction, irr%, dom%, ind%, safe, sc, crit, oe, sal, aquifer, source_type, source_label)
    ("Punjab", "PB", "North", 19.65, 17.68, 27.64, 94.8, 3.8, 1.4, 22, 12, 4, 115, 0, "Alluvial", "cgwb_2025_reported_soe", "CGWB 2025 Reported SoE (156.36%) + Compiled Unit Breakdown"),
    ("Rajasthan", "RJ", "West", 12.64, 11.42, 16.80, 86.2, 11.9, 1.9, 37, 21, 27, 214, 3, "Arid Alluvial / Hard Rock", "cgwb_2025_reported_soe", "CGWB 2025 Reported SoE (147.11%) + Compiled Unit Breakdown"),
    ("Haryana", "HR", "North", 9.61, 8.68, 11.87, 90.4, 7.2, 2.4, 34, 20, 14, 72, 3, "Alluvial", "cgwb_2025_reported_soe", "CGWB 2025 Reported SoE (136.75%) + Compiled Unit Breakdown"),
    ("Delhi", "DL", "North", 0.34, 0.31, 0.31, 24.5, 68.0, 7.5, 3, 6, 4, 21, 0, "Alluvial / Quartzite", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Tamil Nadu", "TN", "South", 20.72, 18.65, 13.71, 80.5, 15.8, 3.7, 130, 56, 20, 102, 5, "Hard Rock Crystalline", "cgwb_2025_reported_soe", "CGWB 2025 Reported SoE (~73.5%) + Compiled Unit Breakdown"),
    ("Uttar Pradesh", "UP", "North", 73.15, 66.20, 45.41, 89.2, 9.1, 1.7, 566, 165, 46, 59, 0, "Indo-Gangetic Alluvial", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Karnataka", "KA", "South", 19.34, 17.52, 11.65, 86.0, 11.4, 2.6, 118, 41, 18, 57, 0, "Hard Rock / Deccan", "cgwb_2025_reported_soe", "CGWB 2025 Reported SoE (~66.5%) + Compiled Unit Breakdown"),
    ("Telangana", "TS", "South", 22.84, 20.68, 9.48, 84.3, 13.1, 2.6, 462, 104, 19, 27, 0, "Hard Rock Granite", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Madhya Pradesh", "MP", "Central", 36.12, 32.85, 19.12, 90.8, 7.8, 1.4, 215, 67, 12, 23, 0, "Basalt / Vindhyan", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Gujarat", "GJ", "West", 27.64, 25.10, 14.08, 88.1, 9.6, 2.3, 166, 36, 9, 23, 18, "Alluvial / Coastal / Basalt", "cgwb_2025_reported_soe", "CGWB 2025 Reported SoE (~56.1%) + Compiled Unit Breakdown"),
    ("Maharashtra", "MH", "West", 32.88, 29.82, 16.45, 89.4, 8.8, 1.8, 302, 41, 7, 8, 1, "Deccan Basalt", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Kerala", "KL", "South", 5.84, 5.29, 2.74, 49.5, 47.2, 3.3, 118, 30, 3, 1, 0, "Laterite / Coastal", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Bihar", "BR", "East", 33.42, 30.38, 14.02, 85.4, 13.2, 1.4, 492, 40, 2, 0, 0, "Indo-Gangetic Alluvial", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("West Bengal", "WB", "East", 29.74, 26.95, 12.18, 87.0, 10.9, 2.1, 240, 48, 3, 0, 0, "Alluvial Deltaic", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Odisha", "OR", "East", 17.34, 15.82, 7.12, 81.2, 16.5, 2.3, 298, 10, 0, 0, 6, "Hard Rock / Coastal", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Andhra Pradesh", "AP", "South", 25.18, 22.90, 7.82, 83.7, 13.9, 2.4, 578, 52, 12, 17, 11, "Hard Rock / Coastal", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Chhattisgarh", "CG", "Central", 13.95, 12.68, 5.86, 84.0, 13.6, 2.4, 118, 24, 3, 1, 0, "Hard Rock / Sedimentary", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Jharkhand", "JH", "East", 6.42, 5.86, 1.98, 67.2, 29.3, 3.5, 245, 12, 3, 0, 0, "Hard Rock Chota Nagpur", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Himachal Pradesh", "HP", "North", 1.12, 1.02, 0.36, 48.0, 39.2, 12.8, 11, 2, 0, 1, 0, "Himalayan Intermontane", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
    ("Assam", "AS", "North-East", 26.82, 24.48, 3.12, 72.1, 24.8, 3.1, 248, 0, 0, 0, 0, "Brahmaputra Alluvial", "compiled_estimate", "Compiled Reference Estimate (CGWB Assessment Context)"),
]


# Historical multipliers for generating consistent 2020-2024 state trend series
YEAR_FACTORS = {
    2020: (0.968, 1.010),
    2022: (0.976, 0.978),
    2023: (0.996, 0.985),
    2024: (0.995, 0.994),
    2025: (1.000, 1.000),
}

# Illustrative block/taluk/mandal records for drill-down queries, CSV export, and analytics testing.
ILLUSTRATIVE_BLOCKS_2025 = [
    # Punjab (Blocks)
    ("Punjab", "Ludhiana", "Ludhiana-1", "Block", 14280, 12850, 26120, 612, 24.8, 26.4, "Alluvial"),
    ("Punjab", "Ludhiana", "Jagraon", "Block", 16840, 15160, 24980, 580, 21.5, 22.9, "Alluvial"),
    ("Punjab", "Ludhiana", "Khanna", "Block", 12190, 10970, 19840, 565, 22.1, 23.6, "Alluvial"),
    ("Punjab", "Sangrur", "Sangrur", "Block", 11420, 10280, 22950, 485, 31.4, 33.2, "Alluvial"),
    ("Punjab", "Sangrur", "Sunam", "Block", 13650, 12285, 25610, 460, 32.8, 34.9, "Alluvial"),
    ("Punjab", "Patiala", "Patiala", "Block", 15920, 14330, 24180, 620, 26.3, 27.8, "Alluvial"),
    ("Punjab", "Patiala", "Nabha", "Block", 12450, 11205, 19450, 595, 25.0, 26.5, "Alluvial"),
    ("Punjab", "Hoshiarpur", "Dasuya", "Block", 14800, 13320, 11250, 910, 10.2, 9.4, "Alluvial"),
    ("Punjab", "Hoshiarpur", "Talwara", "Block", 11620, 10460, 6420, 995, 8.6, 7.2, "Piedmont Alluvial"),
    ("Punjab", "Bathinda", "Bathinda", "Block", 15100, 13590, 12890, 390, 13.8, 13.2, "Alluvial"),
    ("Punjab", "Amritsar", "Majitha", "Block", 14920, 13430, 19110, 605, 17.4, 18.6, "Alluvial"),
    ("Punjab", "Jalandhar", "Nakodar", "Block", 13180, 11860, 23180, 610, 24.1, 25.7, "Alluvial"),
    # Rajasthan (Blocks)
    ("Rajasthan", "Jaipur", "Jhotwara", "Block", 8940, 8046, 17940, 510, 38.4, 39.8, "Arid Alluvial"),
    ("Rajasthan", "Jaipur", "Sanganer", "Block", 7680, 6912, 14880, 525, 34.2, 35.6, "Arid Alluvial"),
    ("Rajasthan", "Jaipur", "Amber", "Block", 9420, 8478, 13140, 540, 28.9, 30.1, "Quartzite / Alluvial"),
    ("Rajasthan", "Jodhpur", "Luni", "Block", 6120, 5508, 9860, 310, 42.1, 43.0, "Sandstone / Alluvial"),
    ("Rajasthan", "Jodhpur", "Osian", "Block", 5840, 5256, 11920, 285, 48.6, 49.9, "Sandstone"),
    ("Rajasthan", "Udaipur", "Girwa", "Block", 7850, 7065, 6280, 645, 11.4, 8.9, "Hard Rock"),
    ("Rajasthan", "Udaipur", "Mavli", "Block", 6420, 5778, 6040, 615, 14.2, 12.6, "Hard Rock"),
    ("Rajasthan", "Alwar", "Behror", "Block", 7260, 6534, 12810, 560, 35.6, 36.8, "Alluvial"),
    ("Rajasthan", "Nagaur", "Merta", "Block", 6980, 6282, 10840, 405, 39.2, 40.4, "Alluvial"),
    ("Rajasthan", "Barmer", "Siwana", "Block", 4210, 3789, 5980, 265, 44.0, 44.8, "Arid Alluvial"),
    ("Rajasthan", "Banswara", "Bagidora", "Block", 9140, 8226, 4680, 920, 8.5, 6.2, "Basalt"),
    ("Rajasthan", "Churu", "Rajgarh", "Block", 3840, 3456, 3120, 330, 32.0, 31.8, "Saline Alluvial"),
    # Haryana (Blocks)
    ("Haryana", "Karnal", "Karnal", "Block", 13450, 12105, 18940, 690, 18.4, 19.6, "Alluvial"),
    ("Haryana", "Karnal", "Assandh", "Block", 11220, 10098, 16850, 640, 21.6, 22.8, "Alluvial"),
    ("Haryana", "Kurukshetra", "Thanesar", "Block", 12180, 10962, 22140, 675, 29.5, 31.2, "Alluvial"),
    ("Haryana", "Gurugram", "Sohna", "Block", 6480, 5832, 7420, 590, 22.4, 23.1, "Alluvial / Quartzite"),
    ("Haryana", "Gurugram", "Pataudi", "Block", 5940, 5346, 8280, 560, 25.8, 26.9, "Alluvial"),
    ("Haryana", "Hisar", "Hansi-1", "Block", 9680, 8712, 8120, 410, 12.1, 11.4, "Alluvial"),
    ("Haryana", "Ambala", "Naraingarh", "Block", 10420, 9378, 8640, 980, 11.8, 9.6, "Alluvial"),
    ("Haryana", "Rohtak", "Meham", "Block", 8120, 7308, 4920, 495, 7.6, 6.8, "Alluvial"),
    ("Haryana", "Sirsa", "Ellenabad", "Block", 9140, 8226, 12650, 345, 22.0, 23.1, "Alluvial"),
    ("Haryana", "Panipat", "Samalkha", "Block", 8760, 7884, 12140, 660, 20.4, 21.7, "Alluvial"),
    # Tamil Nadu (Blocks/Taluks)
    ("Tamil Nadu", "Coimbatore", "Sulur", "Block", 8420, 7578, 9640, 680, 18.2, 16.5, "Hard Rock"),
    ("Tamil Nadu", "Coimbatore", "Annur", "Block", 6890, 6201, 7920, 645, 20.6, 18.9, "Hard Rock"),
    ("Tamil Nadu", "Coimbatore", "Pollachi North", "Block", 11240, 10116, 6420, 980, 9.4, 7.1, "Hard Rock"),
    ("Tamil Nadu", "Coimbatore", "Mettupalayam", "Block", 10150, 9135, 5120, 1050, 8.2, 6.0, "Hard Rock"),
    ("Tamil Nadu", "Chennai", "Sholinganallur", "Taluk", 4120, 3708, 4860, 1340, 7.8, 5.2, "Coastal Alluvial"),
    ("Tamil Nadu", "Vellore", "Gudiyatham", "Block", 7460, 6714, 7890, 920, 14.2, 11.4, "Hard Rock"),
    ("Tamil Nadu", "Salem", "Omalur", "Block", 8940, 8046, 7620, 890, 12.6, 9.8, "Hard Rock"),
    ("Tamil Nadu", "Madurai", "Melur", "Block", 9680, 8712, 6840, 860, 10.4, 7.9, "Hard Rock"),
    ("Tamil Nadu", "Thanjavur", "Pattukkottai", "Block", 15420, 13878, 8140, 1040, 6.2, 4.1, "Deltaic Alluvial"),
    ("Tamil Nadu", "Ramanathapuram", "Paramakudi", "Block", 5840, 5256, 3680, 760, 7.4, 5.8, "Coastal Sedimentary"),
    # Karnataka (Taluks)
    ("Karnataka", "Bengaluru Rural", "Devanahalli", "Taluk", 7240, 6516, 9280, 840, 31.2, 29.8, "Hard Rock Granite"),
    ("Karnataka", "Bengaluru Rural", "Doddaballapura", "Taluk", 8150, 7335, 9140, 870, 26.8, 25.2, "Hard Rock Granite"),
    ("Karnataka", "Kolar", "Kolar", "Taluk", 7420, 6678, 10480, 745, 36.4, 34.8, "Hard Rock Granite"),
    ("Karnataka", "Kolar", "Malur", "Taluk", 6980, 6282, 9120, 760, 33.1, 31.9, "Hard Rock Granite"),
    ("Karnataka", "Chikkaballapur", "Chintamani", "Taluk", 6540, 5886, 8640, 720, 32.0, 30.8, "Hard Rock Granite"),
    ("Karnataka", "Tumakuru", "Sira", "Taluk", 8920, 8028, 7210, 635, 16.4, 14.8, "Hard Rock"),
    ("Karnataka", "Mysuru", "Nanjangud", "Taluk", 11480, 10332, 6240, 810, 9.8, 7.4, "Hard Rock"),
    ("Karnataka", "Dakshina Kannada", "Mangaluru", "Taluk", 14920, 13428, 5620, 3420, 6.2, 3.8, "Laterite / Coastal"),
    # Uttar Pradesh (Blocks)
    ("Uttar Pradesh", "Meerut", "Daurala", "Block", 13240, 11916, 12840, 810, 15.8, 14.9, "Indo-Gangetic Alluvial"),
    ("Uttar Pradesh", "Meerut", "Mawana", "Block", 14680, 13212, 11420, 825, 13.4, 12.1, "Indo-Gangetic Alluvial"),
    ("Uttar Pradesh", "Muzaffarnagar", "Budhana", "Block", 12180, 10962, 12640, 790, 19.6, 18.8, "Indo-Gangetic Alluvial"),
    ("Uttar Pradesh", "Agra", "Fatehabad", "Block", 10450, 9405, 11120, 680, 21.2, 20.4, "Alluvial"),
    ("Uttar Pradesh", "Lucknow", "Mohanlalganj", "Block", 15840, 14256, 10820, 940, 9.2, 7.6, "Indo-Gangetic Alluvial"),
    ("Uttar Pradesh", "Varanasi", "Kashi Vidyapeeth", "Block", 11240, 10116, 7840, 995, 10.6, 8.9, "Indo-Gangetic Alluvial"),
    ("Uttar Pradesh", "Gorakhpur", "Pipraich", "Block", 16420, 14778, 7420, 1210, 5.2, 3.4, "Indo-Gangetic Alluvial"),
    ("Uttar Pradesh", "Jhansi", "Babina", "Block", 9640, 8676, 5120, 860, 8.8, 6.4, "Bundelkhand Hard Rock"),
    # Maharashtra (Taluks)
    ("Maharashtra", "Pune", "Haveli", "Taluk", 16420, 14778, 11240, 980, 11.6, 8.4, "Deccan Basalt"),
    ("Maharashtra", "Pune", "Baramati", "Taluk", 13180, 11862, 10680, 520, 13.8, 11.2, "Deccan Basalt"),
    ("Maharashtra", "Ahmednagar", "Kopargaon", "Taluk", 11240, 10116, 10980, 560, 14.2, 11.8, "Deccan Basalt"),
    ("Maharashtra", "Nashik", "Niphad", "Taluk", 14860, 13374, 10420, 680, 10.4, 7.8, "Deccan Basalt"),
    ("Maharashtra", "Amravati", "Warud", "Taluk", 9840, 8856, 10440, 740, 22.8, 19.6, "Deccan Basalt"),
    ("Maharashtra", "Nagpur", "Kamptee", "Taluk", 10420, 9378, 4980, 1090, 7.4, 5.2, "Basalt / Alluvial"),
    ("Maharashtra", "Latur", "Ausa", "Taluk", 9680, 8712, 6840, 780, 12.2, 8.9, "Deccan Basalt"),
    # Gujarat (Taluks)
    ("Gujarat", "Mehsana", "Vijapur", "Taluk", 9420, 8478, 11920, 640, 31.8, 30.6, "Alluvial"),
    ("Gujarat", "Mehsana", "Visnagar", "Taluk", 8680, 7812, 10460, 620, 29.4, 28.2, "Alluvial"),
    ("Gujarat", "Banaskantha", "Deesa", "Taluk", 11240, 10116, 13120, 560, 26.8, 25.9, "Alluvial"),
    ("Gujarat", "Ahmedabad", "Daskroi", "Taluk", 10840, 9756, 7840, 760, 14.2, 12.4, "Alluvial"),
    ("Gujarat", "Rajkot", "Gondal", "Taluk", 9680, 8712, 6420, 650, 10.4, 7.8, "Deccan Basalt"),
    ("Gujarat", "Surat", "Bardoli", "Taluk", 15840, 14256, 5420, 1380, 6.4, 4.2, "Alluvial"),
    ("Gujarat", "Kutch", "Mundra", "Taluk", 5420, 4878, 3420, 390, 12.8, 11.9, "Coastal Saline"),
    # Telangana (Mandals)
    ("Telangana", "Hyderabad", "Shaikpet", "Mandal", 3120, 2808, 3680, 820, 16.4, 13.8, "Hard Rock Granite"),
    ("Telangana", "Nalgonda", "Miryalaguda", "Mandal", 11840, 10656, 6120, 760, 9.8, 7.4, "Hard Rock Granite"),
    ("Telangana", "Rangareddy", "Ibrahimpatnam", "Mandal", 8460, 7614, 7120, 790, 18.6, 15.8, "Hard Rock Granite"),
    ("Telangana", "Medak", "Siddipet", "Mandal", 9240, 8316, 7840, 810, 14.8, 11.6, "Hard Rock Granite"),
    # Madhya Pradesh (Blocks)
    ("Madhya Pradesh", "Indore", "Sanwer", "Block", 10840, 9756, 11240, 920, 18.4, 15.6, "Deccan Basalt"),
    ("Madhya Pradesh", "Mandsaur", "Sitamau", "Block", 9420, 8478, 9120, 860, 16.2, 13.8, "Deccan Basalt"),
    ("Madhya Pradesh", "Ujjain", "Tarana", "Block", 11240, 10116, 8420, 910, 12.8, 9.6, "Deccan Basalt"),
    ("Madhya Pradesh", "Bhopal", "Phanda", "Block", 12680, 11412, 6840, 1140, 8.6, 5.8, "Deccan Basalt"),
    # Andhra Pradesh (Mandals)
    ("Andhra Pradesh", "Anantapur", "Dharmavaram", "Mandal", 8240, 7416, 6890, 560, 15.4, 13.2, "Hard Rock Granite"),
    ("Andhra Pradesh", "Chittoor", "Madanapalle", "Mandal", 7920, 7128, 7840, 740, 21.8, 19.6, "Hard Rock Granite"),
    ("Andhra Pradesh", "East Godavari", "Kakinada", "Mandal", 14280, 12852, 4620, 1180, 4.8, 3.1, "Deltaic Alluvial"),
    # Bihar / West Bengal / Odisha / Kerala
    ("Bihar", "Patna", "Danapur", "Block", 12640, 11376, 8920, 1020, 7.6, 5.9, "Indo-Gangetic Alluvial"),
    ("Bihar", "Gaya", "Bodh Gaya", "Block", 10840, 9756, 6240, 960, 8.4, 6.2, "Alluvial / Hard Rock"),
    ("West Bengal", "Murshidabad", "Berhampore", "Block", 14280, 12852, 9120, 1380, 8.8, 6.4, "Alluvial Deltaic"),
    ("West Bengal", "Purulia", "Balarampur", "Block", 9640, 8676, 3840, 1290, 6.2, 4.1, "Hard Rock"),
    ("Odisha", "Khordha", "Bhubaneswar", "Block", 12420, 11178, 5420, 1510, 5.8, 3.9, "Laterite / Alluvial"),
    ("Kerala", "Palakkad", "Chittur", "Block", 8640, 7776, 6420, 1420, 10.6, 8.1, "Hard Rock"),
    ("Kerala", "Ernakulam", "Aluva", "Block", 11840, 10656, 4820, 3120, 5.4, 3.1, "Laterite / Coastal"),
    # Saline sample flags handled cleanly
    ("Rajasthan", "Churu", "Taranagar", "Block", 3620, 3258, 2140, 315, 29.8, 29.5, "Saline Alluvial"),
    ("Gujarat", "Kutch", "Anjar", "Taluk", 5180, 4662, 2980, 410, 14.2, 13.6, "Coastal Saline"),
]

SALINE_UNITS = {("Rajasthan", "Churu", "Rajgarh"), ("Rajasthan", "Churu", "Taranagar"), ("Gujarat", "Kutch", "Mundra"), ("Gujarat", "Kutch", "Anjar")}


def seed_database() -> None:
    with db_session() as conn:
        for row in NATIONAL_SUMMARIES:
            conn.execute(
                """
                INSERT OR IGNORE INTO national_summary (
                    year, total_recharge_bcm, extractable_bcm, extraction_bcm,
                    extraction_irrigation_bcm, extraction_domestic_bcm, extraction_industrial_bcm,
                    soe_pct, total_units, safe_units, semi_critical_units, critical_units,
                    over_exploited_units, saline_units, source_type, source_label
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["year"],
                    row["total_recharge_bcm"],
                    row["extractable_bcm"],
                    row["extraction_bcm"],
                    row["extraction_irrigation_bcm"],
                    row["extraction_domestic_bcm"],
                    row["extraction_industrial_bcm"],
                    row["soe_pct"],
                    row["total_units"],
                    row["safe_units"],
                    row["semi_critical_units"],
                    row["critical_units"],
                    row["over_exploited_units"],
                    row["saline_units"],
                    row["source_type"],
                    row["source_label"],
                ),
            )

        for item in STATE_BASELINES_2025:
            (
                name, code, region, recharge, extractable, extraction,
                irr_pct, dom_pct, ind_pct, safe, sc, crit, oe, sal,
                aquifer, source_type, source_label
            ) = item

            for year, (r_fac, e_fac) in YEAR_FACTORS.items():
                # Keep 2025 exact; slight hydrogeologic variation in historical years
                year_recharge = round(recharge * r_fac, 2)
                year_extractable = round(extractable * r_fac, 2)
                year_extraction = round(extraction * e_fac, 2)
                soe = round((year_extraction / year_extractable) * 100.0, 2)
                category = classify_soe(soe)

                # Smooth unit drift for historical years
                drift = 0 if year == 2025 else (2025 - year)
                y_oe = max(0, oe + (1 if oe > 15 and drift >= 3 else 0) - (1 if oe > 50 and year == 2023 else 0))
                y_crit = max(0, crit + (1 if crit > 10 and year == 2020 else 0))
                y_sc = max(0, sc)
                y_sal = sal
                y_safe = max(0, (safe + sc + crit + oe + sal) - (y_oe + y_crit + y_sc + y_sal))
                total_units = y_safe + y_sc + y_crit + y_oe + y_sal

                y_source_type = source_type if year == 2025 else "compiled_trend"
                y_source_label = (
                    source_label
                    if year == 2025
                    else f"Historical Trend Estimate ({year}) — Verify against INGRES Annual Report"
                )

                conn.execute(
                    """
                    INSERT OR IGNORE INTO state_assessments (
                        state_name, state_code, region, year,
                        recharge_bcm, extractable_bcm, extraction_bcm,
                        irrigation_pct, domestic_pct, industrial_pct,
                        soe_pct, category,
                        total_units, safe_units, semi_critical_units,
                        critical_units, over_exploited_units, saline_units,
                        aquifer_type, source_type, source_label
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        name, code, region, year,
                        year_recharge, year_extractable, year_extraction,
                        irr_pct, dom_pct, ind_pct,
                        soe, category,
                        total_units, y_safe, y_sc,
                        y_crit, y_oe, y_sal,
                        aquifer, y_source_type, y_source_label,
                    ),
                )

        for row in ILLUSTRATIVE_BLOCKS_2025:
            (
                state, district, unit, unit_type,
                r_ham, ex_ham, ext_ham, rain_mm, pre_m, post_m, aquifer
            ) = row
            soe = round((ext_ham / ex_ham) * 100.0, 2)
            is_saline = (state, district, unit) in SALINE_UNITS
            category = classify_soe(soe, is_saline=is_saline)
            conn.execute(
                """
                INSERT OR IGNORE INTO block_assessments (
                    state_name, district_name, unit_name, unit_type, year,
                    recharge_ham, extractable_ham, extraction_ham, soe_pct,
                    category, rainfall_mm, water_level_pre_m, water_level_post_m,
                    aquifer_type, source_type, source_label
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    state, district, unit, unit_type, 2025,
                    r_ham, ex_ham, ext_ham, soe,
                    category, rain_mm, pre_m, post_m,
                    aquifer,
                    "illustrative_sample",
                    "Illustrative Sub-District Sample (Import official INGRES CSV to replace)",
                ),
            )
