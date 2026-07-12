"""
KrishiMitra AI - RAG Knowledge Base Setup
Seeds ChromaDB with farming knowledge from ICAR, KVK, and government sources
"""
import asyncio
import uuid
from typing import List, Dict
from loguru import logger
from app.services.chroma_service import chroma_service
from app.core.config import settings


# ── Farming Knowledge Documents ───────────────────────────────────────
FARMING_KNOWLEDGE = [
    # ICAR Crop Documents
    {
        "id": "rice-cultivation-icar",
        "content": """Rice Cultivation in India - ICAR Guidelines
Rice (Oryza sativa) is the most important food crop in India. India grows rice in about 44 million hectares.
SEASONS: Kharif (June-November), Rabi in some areas, Boro in NE India.
CLIMATE: Tropical, 20-37°C, high humidity, 1000-2000mm rainfall.
SOIL: Loamy, clay loam, pH 5.5-7.0. Waterlogging tolerance.
VARIETIES: IR36, Swarna, MTU 7029, Pusa Basmati 1121, DRR Dhan 310 (drought tolerant).
SEED RATE: 40-50 kg/ha (transplanting), 80-100 kg/ha (direct seeding).
FERTILIZER: N:P:K = 120:60:60 kg/ha. Apply 50% N + full P + K as basal. 25% N at tillering, 25% at panicle initiation.
WATER MANAGEMENT: 5cm standing water during vegetative stage. AWD (Alternate Wetting Drying) saves 25-30% water.
PEST: Brown Planthopper (BPH), Stem borer, Leaf folder. Use pheromone traps.
DISEASE: Blast (Magnaporthe oryzae) - use Tricyclazole 75WP @ 0.6g/L. Bacterial Leaf Blight - use copper oxychloride.
YIELD: 5-8 tonnes/ha (transplanted), 3-5 t/ha (upland). MSP 2024-25: ₹2300/quintal.
HARVEST: At 80-85% grain maturity. Moisture 20-22%. Use combine harvester.""",
        "metadata": {"source": "ICAR-NRRI Cuttack", "crop": "rice", "category": "cultivation"},
    },
    {
        "id": "wheat-cultivation-icar",
        "content": """Wheat Cultivation Guide - ICAR
Wheat (Triticum aestivum) is India's second most important cereal after rice.
AREA: 29 million hectares, mainly Punjab, Haryana, UP, MP, Rajasthan.
SEASON: Rabi crop, sown October-December, harvested March-April.
CLIMATE: Cool moist during growth (10-15°C), warm dry during maturity (25-30°C). Frost sensitive.
SOIL: Well-drained loam/clay loam, pH 6.0-7.5. Deep, fertile.
VARIETIES: HD 2967, HD 3086 (heat tolerant), GW 496, PBW 343, K 0307.
SEED RATE: 100-125 kg/ha. Treat with Carbendazim 2.5g/kg seed.
FERTILIZER: N:P:K = 120:60:40 kg/ha. Apply full P+K + 1/3 N at sowing. 1/3 N at CRI stage (21 DAS). 1/3 N at tiller stage.
IRRIGATION: 6 critical irrigations - CRI (21DAS), tillering, jointing, booting, flowering, grain filling.
WEED CONTROL: Apply Isoproturon 75 WP @ 1.5 kg/ha at 35 DAS.
DISEASE: Rust (Puccinia) - apply Propiconazole 25 EC @ 1mL/L. Karnal Bunt - seed treatment.
PEST: Aphids, termites, Hessian fly.
YIELD: 4-6 tonnes/ha irrigated, 2-3 t/ha rainfed. MSP 2024-25: ₹2275/quintal.
HARVEST: When grain moisture is 12-14%.""",
        "metadata": {"source": "ICAR-IIWBR Karnal", "crop": "wheat", "category": "cultivation"},
    },
    {
        "id": "tomato-cultivation",
        "content": """Tomato Production Technology - ICAR
Tomato (Lycopersicon esculentum) is India's most important vegetable.
AREA: 700,000 ha, major states: Andhra Pradesh, Karnataka, Maharashtra, Bihar.
CLIMATE: 15-30°C optimum. Frost sensitive. High temperature above 35°C affects fruit set.
SOIL: Well-drained loamy soil, pH 6.0-7.0. High organic matter.
VARIETIES: Pusa Ruby, Pusa-120, Arka Vikas, Hybrid: COTH2, Abhilash.
NURSERY: Sow seeds in raised beds. Transplant at 25-30 days.
FERTILIZER: FYM 25 t/ha. N:P:K = 120:90:120 kg/ha. Apply in splits.
IRRIGATION: Drip irrigation preferred. 400-600mm total. Avoid water stress at flowering.
STAKING: Stake plants at 30cm height. Use bamboo or wire trellis.
DISEASE: Early Blight (Alternaria) - Mancozeb 2.5g/L. Late Blight (Phytophthora) - Metalaxyl+Mancozeb.
PEST: Fruit borer (Helicoverpa) - use HaNPV @ 250LE/ha. Whitefly - Imidacloprid 0.3mL/L.
YIELD: 25-35 t/ha hybrid, 15-20 t/ha open-pollinated.
HARVEST: At breaker stage for long-distance, full red for local market.""",
        "metadata": {"source": "ICAR-IIVR Varanasi", "crop": "tomato", "category": "cultivation"},
    },
    {
        "id": "organic-farming-india",
        "content": """Organic Farming in India - ICAR Guidelines
DEFINITION: Production system sustaining productivity and suppressing pests through management of organic matter and biological activity.
CERTIFICATION: India Organic (NPOP - National Programme for Organic Production), USDA-NOP, EU Organic.
CONVERSION PERIOD: 2-3 years to get certification.

ZERO BUDGET NATURAL FARMING (ZBNF) - by Padma Shri Subhash Palekar:
1. BIJAMRIT: Seed treatment with cow dung, cow urine, lime, soil
2. JIVAMRIT: Fermented microbial culture from cow dung, cow urine, jaggery, pulses flour
3. MULCHING: Covering soil with dry biomass to retain moisture
4. WAAPHASA: Creating micro-atmosphere of 50% soil water + 50% air

SOIL HEALTH IMPROVEMENT:
- Vermicompost: 5-10 t/ha. Rich in N, P, K.
- FYM (Farm Yard Manure): 10-15 t/ha. Apply 3-4 weeks before planting.
- Green Manure: Dhaincha, Sesbania. Incorporate at flowering.
- Biofertilizers: Rhizobium (legumes), PSB (phosphate solubilizing bacteria), Azotobacter (non-legumes).

BIOPESTICIDES:
- Neem formulations: Neem oil 5mL/L + soap 5mL/L
- Bt (Bacillus thuringiensis): 1kg/ha for lepidopteran pests
- Trichoderma: 4 kg/ha soil application
- NPV (Nuclear Polyhedrosis Virus): 250 LE/ha

BENEFITS: Reduces input costs 30-40%, improves soil health, premium market price, export opportunities.
GOVERNMENT SUPPORT: Paramparagat Krishi Vikas Yojana (PKVY) - ₹50,000/ha/3years.""",
        "metadata": {"source": "ICAR Organic Farming Division", "crop": "all", "category": "organic"},
    },
    {
        "id": "drip-irrigation-pmksy",
        "content": """Drip Irrigation Technology - PMKSY Guidelines
OBJECTIVE: Har Khet Ko Pani, More Crop Per Drop - PM Krishi Sinchayee Yojana

DRIP IRRIGATION BENEFITS:
- Water savings: 40-60% compared to flood irrigation
- Fertilizer efficiency: 30-40% savings through fertigation
- Yield increase: 20-50% due to precise water delivery
- Weed reduction: 80-90% reduction in weed infestation
- Labor savings: 50% reduction in irrigation labor

SUITABLE CROPS: Sugarcane, cotton, banana, tomato, onion, grapes, pomegranate, citrus.

COMPONENTS: Main line, sub-main, lateral lines, drippers (2-4 LPH), filter, fertilizer tank.

SUBSIDY (PMKSY-Per Drop More Crop):
- Small/Marginal farmers (≤2ha): 55% subsidy
- Other farmers: 45% subsidy
- SC/ST farmers: Additional 10% top-up in many states

WATER REQUIREMENT CALCULATION:
Daily crop water need (mm) × Area (sq m) = Liters required per day
Example: Tomato at flowering (4mm/day) × 10000 sq m = 40,000 L/day

FERTIGATION: Dissolve water-soluble fertilizers in irrigation water.
Week 1-2: N:P:K = 19:19:19 complex @ 5g/L
Week 3-6: N:P:K = 12:61:0 (high P for roots) @ 5g/L  
Week 7+: 13:0:45 (high K for fruiting) @ 5g/L

MAINTENANCE: Clean filters weekly, flush laterals monthly, inspect emitters.""",
        "metadata": {"source": "PMKSY Guidelines, Ministry of Jal Shakti", "crop": "all", "category": "irrigation"},
    },
    {
        "id": "soil-health-card",
        "content": """Soil Health Card Scheme - Ministry of Agriculture
OBJECTIVE: Provide every farmer a soil health card with 12 parameter analysis and crop-specific fertilizer recommendations.

12 PARAMETERS TESTED:
Macro-nutrients: N, P, K
Secondary nutrients: S, Ca, Mg  
Micro-nutrients: Zn, Fe, Mn, Cu, B, Mo
Physical: pH, EC (Electrical Conductivity), Organic Carbon

INTERPRETATION:
pH:
- <5.5 Strongly Acidic - apply lime 1-2 t/ha
- 5.5-6.5 Moderately Acidic - slight liming
- 6.5-7.5 Neutral - ideal for most crops
- 7.5-8.5 Slightly Alkaline - add organic matter
- >8.5 Strongly Alkaline - apply gypsum 5-10 t/ha

NITROGEN STATUS:
- Low: <280 kg/ha - apply 120-150 kg N/ha
- Medium: 280-560 kg/ha - apply 80-100 kg N/ha
- High: >560 kg/ha - apply 40-60 kg N/ha

PHOSPHORUS STATUS (Olsen's Method):
- Low: <25 kg/ha - apply 80 kg P2O5/ha
- Medium: 25-55 kg/ha - apply 40-60 kg P2O5/ha
- High: >55 kg/ha - apply 20-30 kg P2O5/ha

ZINC DEFICIENCY: Very common in India (50% soils deficient).
Apply Zinc Sulphate 25 kg/ha soil, or 0.5% foliar spray.

WEBSITE: soilhealth.dac.gov.in
FREQUENCY: Every 2 years per plot.""",
        "metadata": {"source": "Soil Health Card Scheme, Ministry of Agriculture", "crop": "all", "category": "soil"},
    },
    {
        "id": "kharif-crop-calendar",
        "content": """Kharif Season Crop Calendar - India (June-November)
Kharif season depends on monsoon rains (June-September). Major crops:

RICE: Sow May-June (nursery), transplant June-July. Harvest October-November.
States: West Bengal, Odisha, AP, TN, Assam, UP.

MAIZE (CORN): Sow June-July. Harvest September-October (100-110 days).
States: Karnataka, MP, Bihar, AP, Rajasthan.

COTTON: Sow May-June (irrigated) or June-July (rainfed). Harvest October-January.
States: Maharashtra, Gujarat, Telangana, Punjab, Haryana.

SOYBEAN: Sow June-July. Harvest September-October (90-100 days).
States: MP, Maharashtra, Rajasthan.

GROUNDNUT: Sow June-July. Harvest September-October (110-120 days).
States: Gujarat, AP, Rajasthan, TN, Karnataka.

BAJRA (Pearl Millet): Sow June-July. Harvest September-October (75-80 days).
Drought tolerant. States: Rajasthan, UP, Haryana, Gujarat.

JOWAR (Sorghum): Sow June-July. Harvest October (100-110 days).
States: Maharashtra, Karnataka, AP.

SUGARCANE: Plant February-March (spring) or October-November (autumn). Harvest after 12-18 months.
States: UP, Maharashtra, Karnataka, TN.

TURMERIC/GINGER: Plant June-July. Harvest December-January.
States: AP, Odisha, Kerala, Tamil Nadu.""",
        "metadata": {"source": "Ministry of Agriculture, India", "crop": "all", "category": "calendar"},
    },
]

# ── Government Schemes Knowledge ──────────────────────────────────────
SCHEME_KNOWLEDGE = [
    {
        "id": "pm-kisan-details",
        "content": """PM-Kisan Samman Nidhi - Complete Guide
FULL NAME: Pradhan Mantri Kisan Samman Nidhi
LAUNCHED: February 1, 2019
BUDGET: ₹75,000 crore per year
BENEFICIARIES: 11+ crore farmers enrolled

BENEFIT: ₹6,000 per year in 3 equal installments of ₹2,000 each.
Payment dates: April-July, August-November, December-March.

ELIGIBILITY:
✅ Land-holding farmers up to 2 hectares
✅ All categories of farmers (SC/ST/OBC/General)
✅ Both men and women farmers
❌ Institutional land holders
❌ Government employees (above Class IV)
❌ Income tax payers
❌ Professional registered doctors/engineers/lawyers/CAs

DOCUMENTS REQUIRED:
1. Aadhaar card (mandatory)
2. Land ownership documents (Khasra/Khatauni/Patta)
3. Bank account number (linked to Aadhaar)
4. Mobile number

HOW TO APPLY:
Online: Go to pmkisan.gov.in → Farmers Corner → New Farmer Registration
Through: Common Service Centre (CSC), Patwari/Lekhpal, or Bank

TRACK STATUS: pmkisan.gov.in → Beneficiary Status → Enter Aadhaar/Account/Mobile

HELPLINE: 155261 | 011-23381092
Email: pmkisan-ict@gov.in""",
        "metadata": {"source": "PM-Kisan Official Portal", "scheme": "PM-Kisan", "category": "income_support"},
    },
    {
        "id": "pmfby-details",
        "content": """PM Fasal Bima Yojana (PMFBY) - Crop Insurance Guide
FULL NAME: Pradhan Mantri Fasal Bima Yojana
LAUNCHED: April 2016. Replaced NAIS and MNAIS.

PREMIUM RATES (farmer's share):
- Kharif crops: Maximum 2% of Sum Insured
- Rabi crops: Maximum 1.5% of Sum Insured  
- Annual Commercial/Horticultural crops: 5% of Sum Insured
- Government pays remaining premium

WHAT IS COVERED:
✅ Prevented Sowing/Planting Risk
✅ Standing Crop Risk (drought, flood, pest, disease, hailstorm, cyclone)
✅ Post-Harvest Losses (up to 14 days after harvest)
✅ Localized Calamities (hailstorm, landslide, inundation)

WHO MUST ENROLL:
- All loanee farmers: Compulsory enrollment through banks
- Non-loanee: Voluntary enrollment

ENROLLMENT PROCESS:
1. Visit nearest CSC or Bank branch
2. Fill application form with crop details
3. Pay premium amount
4. Receive policy certificate

CLAIMS PROCESS:
- Report crop loss to bank/insurance company within 72 hours
- For individual losses: Register complaint on portal/1800-200-7710
- Assessment by government officials (30-day window)
- Payment directly to bank account

WEBSITE: pmfby.gov.in
APP: Fasal Bima app (Android)
HELPLINE: 1800-200-7710 (Toll Free)""",
        "metadata": {"source": "PMFBY Official", "scheme": "PMFBY", "category": "insurance"},
    },
]

# ── Disease Knowledge ─────────────────────────────────────────────────
DISEASE_KNOWLEDGE = [
    {
        "id": "rice-diseases",
        "content": """Major Rice Diseases in India and Management

1. RICE BLAST (Magnaporthe oryzae)
Symptoms: Diamond/eye-shaped gray-white lesions on leaves, neck, panicle.
Favors: Cool temperature (24-28°C), high humidity (>90%), excessive nitrogen.
Chemical: Tricyclazole 75WP @ 0.6g/L or Isoprothiolane 40EC @ 1.5mL/L (2 sprays, 10 days apart)
Organic: Pseudomonas fluorescens @ 5g/L, Trichoderma @ 5g/L.
Resistant varieties: Sambha Mahsuri, Swarna-Sub1.

2. BROWN PLANT HOPPER / BACTERIAL LEAF BLIGHT (Xanthomonas oryzae)
Symptoms: Water-soaked lesions on leaf margins, yellow-brown with wavy margins, milky ooze.
Favors: High temperature, high humidity, flood conditions.
Chemical: Streptomycin 500ppm + Copper oxychloride 0.3%, or Bactericide.
Cultural: Deep plow after harvest, use resistant varieties.

3. SHEATH BLIGHT (Rhizoctonia solani)
Symptoms: Oval/irregular greenish-gray lesions on sheath, white mycelial growth.
Favors: Dense planting, high N, high temperature.
Chemical: Hexaconazole 5EC @ 1mL/L or Propiconazole 25EC @ 1mL/L.
Cultural: Proper spacing, balanced N application.

4. FALSE SMUT (Ustilaginoidea virens)
Symptoms: Grain transformed into greenish-black spore balls.
Chemical: Propiconazole spray at booting stage.
Precaution: Do not eat infected grains.

INTEGRATED MANAGEMENT:
- Use certified disease-free seeds
- Seed treatment: Carbendazim 2g/kg + Thiram 2g/kg
- Apply silicon @ 200kg/ha for blast resistance
- Monitor regularly, act at first symptom""",
        "metadata": {"source": "ICAR-NRRI", "crop": "rice", "category": "disease"},
    },
    {
        "id": "wheat-diseases",
        "content": """Wheat Disease Management - ICAR Guidelines

1. YELLOW RUST (Puccinia striiformis f.sp. tritici)
Symptoms: Yellow-orange pustules arranged in stripes on leaves, then powdery masses.
Season: Early winter, cool temperature (10-15°C), morning dew.
Chemical: Propiconazole 25EC @ 1mL/L or Tebuconazole 250EC @ 1mL/L (2 sprays, 10 days apart)
Resistant: GW 496, K 0307, HD 2781 varieties.

2. BROWN RUST (Puccinia recondita)
Symptoms: Round-oval orange-brown pustules scattered on leaves.
Season: February-March, warm humid weather.
Chemical: Propiconazole 25EC @ 1mL/L.

3. LOOSE SMUT (Ustilago tritici)
Symptoms: Entire ear transformed into black smut mass.
Seed-borne disease. Apply Vitavax (Carboxin 75WP) @ 2.5g/kg seed.
Hot water treatment: Soak seeds 4hrs, 49°C water for 2 hrs.

4. KARNAL BUNT (Tilletia indica)
Symptoms: Partial bunting of kernels, fishy odor.
Quarantine disease. Seed treatment: Carboxin + Thiram.

5. POWDERY MILDEW (Blumeria graminis)
Symptoms: White powdery growth on leaves and stem.
Chemical: Propiconazole or Sulfur dust 25kg/ha.

GENERAL PREVENTION:
- Timely sowing reduces rust incidence
- Balanced NPK - avoid excess nitrogen
- Remove infected stubble after harvest""",
        "metadata": {"source": "ICAR-IIWBR Karnal", "crop": "wheat", "category": "disease"},
    },
]


async def seed_knowledge_base():
    """Seed ChromaDB with all farming knowledge."""
    logger.info("Seeding RAG knowledge base...")

    # Seed farming knowledge
    farming_docs = [d["content"] for d in FARMING_KNOWLEDGE]
    farming_meta = [d["metadata"] for d in FARMING_KNOWLEDGE]
    farming_ids = [d["id"] for d in FARMING_KNOWLEDGE]

    await chroma_service.add_documents(
        settings.CHROMA_COLLECTION_FARMING,
        farming_docs, farming_meta, farming_ids
    )

    # Seed government schemes
    scheme_docs = [d["content"] for d in SCHEME_KNOWLEDGE]
    scheme_meta = [d["metadata"] for d in SCHEME_KNOWLEDGE]
    scheme_ids = [d["id"] for d in SCHEME_KNOWLEDGE]

    await chroma_service.add_documents(
        settings.CHROMA_COLLECTION_SCHEMES,
        scheme_docs, scheme_meta, scheme_ids
    )

    # Seed disease knowledge
    disease_docs = [d["content"] for d in DISEASE_KNOWLEDGE]
    disease_meta = [d["metadata"] for d in DISEASE_KNOWLEDGE]
    disease_ids = [d["id"] for d in DISEASE_KNOWLEDGE]

    await chroma_service.add_documents(
        settings.CHROMA_COLLECTION_DISEASE,
        disease_docs, disease_meta, disease_ids
    )

    logger.success(f"Seeded {len(FARMING_KNOWLEDGE + SCHEME_KNOWLEDGE + DISEASE_KNOWLEDGE)} documents")


if __name__ == "__main__":
    asyncio.run(seed_knowledge_base())
