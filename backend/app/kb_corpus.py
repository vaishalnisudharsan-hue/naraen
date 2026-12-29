from __future__ import annotations

KB_DOCUMENTS = [
    {
        "id": "ingres-overview",
        "title": "INGRES Platform Architecture & Mandate",
        "category": "Platform",
        "year": 2025,
        "source_type": "official_reference",
        "tags": ["ingres", "cgwb", "iit hyderabad", "jal shakti", "web-gis", "portal"],
        "content": (
            "INGRES (India-Groundwater Resource Estimation System) is a web-GIS platform jointly developed by "
            "the Central Ground Water Board (CGWB) and the Indian Institute of Technology (IIT) Hyderabad under "
            "the Ministry of Jal Shakti, Department of Water Resources, River Development & Ganga Rejuvenation. "
            "It provides a standardized national workspace for computing, validating, and disseminating dynamic "
            "groundwater resource assessments across Blocks, Taluks, Mandals, Tehsils, and Watersheds."
        ),
    },
    {
        "id": "gec-2015",
        "title": "GEC-2015 Ground Water Resource Estimation Methodology",
        "category": "Methodology",
        "year": 2015,
        "source_type": "official_reference",
        "tags": ["gec-2015", "gec", "methodology", "recharge", "extractable", "formula", "water level fluctuation"],
        "content": (
            "India's dynamic groundwater estimation follows the Ground Water Resource Estimation Committee (GEC-2015) "
            "methodology. Annual recharge is estimated separately for monsoon and non-monsoon seasons using the "
            "Water Table Fluctuation (WTF) method and Rainfall Infiltration Factor (RIF) method, incorporating recharge "
            "from rainfall, canal seepage, return flow from irrigation, tanks/ponds, and water conservation structures. "
            "Annual Extractable Ground Water Resource equals Total Annual Recharge minus Natural Discharges (typically 5%–10% "
            "for baseflow/ecological requirements). Standard volumetric units are Billion Cubic Meters (BCM) at national/state "
            "scale and Hectare-Meters (HAM) at block/taluk/mandal scale."
        ),
    },
    {
        "id": "soe-categorization",
        "title": "Stage of Ground Water Extraction (SoE) & Categorization Criteria",
        "category": "Methodology",
        "year": 2025,
        "source_type": "official_reference",
        "tags": ["soe", "stage of extraction", "safe", "semi-critical", "critical", "over-exploited", "saline", "category", "threshold"],
        "content": (
            "Stage of Ground Water Extraction (SoE) is calculated as: "
            "SoE (%) = (Annual Ground Water Extraction / Annual Extractable Ground Water Resource) × 100. "
            "Under CGWB/GEC-2015 criteria, assessment units are classified as: "
            "Safe (SoE <= 70%) — sustainable utilization with scope for regulated development; "
            "Semi-Critical (70% < SoE <= 90%) — moderate stress requiring targeted recharge and micro-irrigation; "
            "Critical (90% < SoE <= 100%) — high stress needing strict monitoring and artificial recharge; "
            "Over-Exploited (SoE > 100%) — annual extraction exceeds annual replenishable extractable resource; "
            "Saline — brackish/saline phreatic aquifers where water quality restricts freshwater abstraction regardless of SoE."
        ),
    },
    {
        "id": "cgwb-2025-highlights",
        "title": "Dynamic Ground Water Resources of India — 2025 Highlights",
        "category": "Assessment",
        "year": 2025,
        "source_type": "official_cgwb_2025",
        "tags": ["2025", "national", "bcm", "units", "report", "trends", "448.52", "247.22", "60.63"],
        "content": (
            "According to the CGWB 2025 National Dynamic Ground Water Resources assessment (Ministry of Jal Shakti), "
            "total annual groundwater recharge rose to 448.52 BCM (up from 446.90 BCM in 2024), annual extractable "
            "resources reached 407.75 BCM (up from 406.19 BCM in 2024), and total annual extraction stood at 247.22 BCM "
            "(up from 245.64 BCM in 2024), yielding a national Stage of Extraction of 60.63%. Across 6,762 assessed units, "
            "4,946 (73.14%) are Safe, 758 (11.21%) Semi-Critical, 201 (2.97%) Critical, 730 (10.80%) Over-Exploited, "
            "and 127 (1.88%) Saline. Agriculture accounts for roughly 87% of total groundwater extraction nationwide."
        ),
    },
    {
        "id": "atal-bhujal-yojana",
        "title": "Atal Bhujal Yojana (Atal Jal) — Community Groundwater Management",
        "category": "Policy",
        "year": 2024,
        "source_type": "official_reference",
        "tags": ["atal bhujal", "atal jal", "scheme", "policy", "demand side", "water security plan", "incentive"],
        "content": (
            "Atal Bhujal Yojana is a central sector scheme focusing on sustainable community-led groundwater management "
            "in water-stressed Gram Panchayats across priority states (Gujarat, Haryana, Karnataka, Madhya Pradesh, "
            "Maharashtra, Rajasthan, and Uttar Pradesh). It emphasizes demand-side interventions (micro-irrigation, crop "
            "diversification, participatory water budgeting, piezometer monitoring) paired with supply-side recharge works."
        ),
    },
    {
        "id": "jal-shakti-abhiyan",
        "title": "Jal Shakti Abhiyan: Catch the Rain & NAQUIM",
        "category": "Policy",
        "year": 2025,
        "source_type": "official_reference",
        "tags": ["jal shakti abhiyan", "catch the rain", "naquim", "aquifer mapping", "rainwater harvesting", "policy"],
        "content": (
            "Jal Shakti Abhiyan: Catch the Rain promotes nationwide construction and restoration of rainwater harvesting "
            "structures, check dams, percolation tanks, and Amrit Sarovars ahead of monsoon seasons. Complementing this, "
            "CGWB's National Aquifer Mapping and Management (NAQUIM) program produces high-resolution aquifer geometry "
            "and management plans to guide scientifically sited artificial recharge and abstraction regulation."
        ),
    },
    {
        "id": "cgwa-noc",
        "title": "CGWA NOC Guidelines for Groundwater Abstraction",
        "category": "Regulation",
        "year": 2024,
        "source_type": "official_reference",
        "tags": ["cgwa", "noc", "regulation", "industry", "infrastructure", "mining", "flow meter", "piezometer", "abstraction"],
        "content": (
            "The Central Ground Water Authority (CGWA) regulates industrial, infrastructure, and mining groundwater "
            "abstraction through No Objection Certificates (NOCs). Conditions depend on the assessment unit category "
            "(Safe, Semi-Critical, Critical, Over-Exploited, or Saline). Mandatory compliance measures typically include "
            "digital water flow meters with telemetry, piezometer installation for water-level monitoring, annual groundwater "
            "audits, abstraction/restoration charges, and prohibitions on fresh NOCs for water-intensive industries in "
            "Over-Exploited units except under notified exemptions (such as drinking water supply or MSME thresholds)."
        ),
    },
    {
        "id": "recharge-interventions",
        "title": "Artificial Recharge & Aquifer-Specific Management Measures",
        "category": "Technical Advisory",
        "year": 2025,
        "source_type": "official_reference",
        "tags": ["recharge", "artificial recharge", "check dam", "percolation tank", "alluvial", "hard rock", "basalt", "coastal", "intervention", "conservation"],
        "content": (
            "Effective groundwater restoration matches intervention type to aquifer hydrogeology: "
            "Alluvial Plains (Punjab, Haryana, UP, Bihar) respond well to recharge shafts, injection wells, canal "
            "conjunctive use, Direct-Seeded Rice (DSR), and paddy-to-millet/pulse diversification. "
            "Hard Rock Crystalline / Basalt Aquifers (Tamil Nadu, Karnataka, Telangana, Maharashtra, MP) benefit from "
            "check dams, percolation tanks, contour bunding, fracture-zone recharge trenches, and drip irrigation. "
            "Coastal & Saline Zones (Gujarat, AP, TN coastal belts) require subsurface dykes, tidal regulators, and "
            "controlled low-depth skimming wells to prevent saltwater intrusion."
        ),
    },
]
