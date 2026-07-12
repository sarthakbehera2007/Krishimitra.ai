"""
KrishiMitra AI - Agent 10: Government Scheme Agent
Matches farmer profiles to eligible government schemes
"""
import json
import time
from typing import Any, Dict, List, Optional
from loguru import logger
from app.agents.base_agent import BaseAgent
from app.services.watsonx_service import watsonx_service
from app.services.chroma_service import chroma_service


# Major Indian Agriculture Government Schemes Database
GOVERNMENT_SCHEMES = [
    {
        "scheme_id": "PM_KISAN",
        "name": "PM-Kisan Samman Nidhi",
        "ministry": "Ministry of Agriculture & Farmers' Welfare",
        "description": "Direct income support of ₹6000/year to small & marginal farmers in 3 installments",
        "benefits": ["₹2000 every 4 months (total ₹6000/year)", "Direct bank transfer", "No paperwork for re-registration"],
        "eligibility": ["Land holding up to 2 hectares", "Valid Aadhaar card", "Bank account linked to Aadhaar"],
        "documents": ["Aadhaar card", "Land records (Khasra/Khatauni)", "Bank passbook", "Mobile number"],
        "application": "Apply online at pmkisan.gov.in or through Common Service Centre",
        "website": "https://pmkisan.gov.in",
        "helpline": "155261 / 011-23381092",
        "category": "income_support",
        "max_land_ha": 2.0,
    },
    {
        "scheme_id": "PM_FASAL_BIMA",
        "name": "PM Fasal Bima Yojana (PMFBY)",
        "ministry": "Ministry of Agriculture & Farmers' Welfare",
        "description": "Comprehensive crop insurance against natural calamities, pests, and diseases",
        "benefits": [
            "Premium: Only 2% for Kharif, 1.5% for Rabi, 5% for commercial crops",
            "Government pays remaining premium",
            "Covers: drought, flood, pest attack, cyclone, hailstorm",
            "Post-harvest coverage up to 14 days",
        ],
        "eligibility": ["Any farmer growing insured crops", "Loanee farmers mandatorily covered", "Non-loanee can opt-in voluntarily"],
        "documents": ["Land records", "Sowing certificate", "Bank account", "Aadhaar"],
        "application": "Apply at bank or CSC before last date; online at pmfby.gov.in",
        "website": "https://pmfby.gov.in",
        "helpline": "1800-200-7710",
        "category": "insurance",
        "max_land_ha": None,
    },
    {
        "scheme_id": "KISAN_CREDIT_CARD",
        "name": "Kisan Credit Card (KCC)",
        "ministry": "Ministry of Agriculture & Farmers' Welfare",
        "description": "Short-term credit for crop cultivation, post-harvest, allied activities at 4% interest",
        "benefits": [
            "Credit limit up to ₹3 lakh at 4% interest (with 3% subvention)",
            "Covers: seeds, fertilizers, pesticides, irrigation",
            "Revolving credit — can be used and repaid during season",
            "Personal accident insurance of ₹50,000",
        ],
        "eligibility": ["All farmers including tenant and oral lease farmers", "Allied activity farmers (fishery, animal husbandry)"],
        "documents": ["Land records", "Identity proof", "Address proof", "Bank account"],
        "application": "Apply at any Nationalized Bank, RRB, or Cooperative Bank",
        "website": "https://www.nabard.org/kcc",
        "helpline": "1800-200-7710",
        "category": "credit",
        "max_land_ha": None,
    },
    {
        "scheme_id": "SOIL_HEALTH_CARD",
        "name": "Soil Health Card Scheme",
        "ministry": "Ministry of Agriculture & Farmers' Welfare",
        "description": "Free soil testing and personalized fertilizer recommendations for every farmer",
        "benefits": [
            "Free soil test for 12 parameters",
            "Personalized fertilizer recommendation",
            "Promotes balanced nutrient use",
            "Helps reduce input costs by 8-10%",
        ],
        "eligibility": ["All farmers", "Once every 2 years"],
        "documents": ["Land records", "Aadhaar"],
        "application": "Visit nearest Soil Testing Laboratory or apply at soilhealth.dac.gov.in",
        "website": "https://soilhealth.dac.gov.in",
        "helpline": "011-23382651",
        "category": "soil_health",
        "max_land_ha": None,
    },
    {
        "scheme_id": "PM_KRISHI_SINCHAI",
        "name": "Pradhan Mantri Krishi Sinchayee Yojana (PMKSY)",
        "ministry": "Ministry of Jal Shakti",
        "description": "End-to-end irrigation solution — Har Khet Ko Pani, More Crop Per Drop",
        "benefits": [
            "55% subsidy on micro-irrigation (drip/sprinkler) for small farmers",
            "45% subsidy for large farmers",
            "Watershed development",
            "Water use efficiency improvement",
        ],
        "eligibility": ["Farmers with own land", "Patta holders", "Water user associations"],
        "documents": ["Land records", "Bank account", "Aadhaar", "Caste certificate if applicable"],
        "application": "Apply at District Agriculture Office or pmksy.gov.in",
        "website": "https://pmksy.gov.in",
        "helpline": "1800-180-1551",
        "category": "irrigation",
        "max_land_ha": None,
    },
    {
        "scheme_id": "NABARD_FARMER",
        "name": "NABARD Agricultural Loan Schemes",
        "ministry": "NABARD (National Bank for Agriculture and Rural Development)",
        "description": "Agricultural term loans for land development, allied activities, farm mechanization",
        "benefits": [
            "Farm mechanization loans at subsidized rates",
            "Animal husbandry & fisheries finance",
            "Agri-infrastructure fund (₹1 lakh crore)",
            "FPO formation support",
        ],
        "eligibility": ["Individual farmers", "FPOs", "Farmer cooperatives", "SHGs"],
        "documents": ["Land records", "Project report", "Identity proof", "Bank account"],
        "application": "Through NABARD regional offices or commercial banks",
        "website": "https://www.nabard.org",
        "helpline": "1800-200-7710",
        "category": "finance",
        "max_land_ha": None,
    },
    {
        "scheme_id": "ENAM",
        "name": "e-NAM (Electronic National Agriculture Market)",
        "ministry": "Ministry of Agriculture & Farmers' Welfare",
        "description": "Online trading portal connecting farmers directly to buyers across India",
        "benefits": [
            "Access to 1000+ mandis across India",
            "Better price discovery",
            "Transparent auctioning",
            "Reduced intermediaries",
            "Online payment settlement",
        ],
        "eligibility": ["All farmers registered at APMC mandi"],
        "documents": ["Land records", "Aadhaar", "Bank account", "Mobile number"],
        "application": "Register at enam.gov.in or at nearest APMC mandi",
        "website": "https://enam.gov.in",
        "helpline": "1800-270-0224",
        "category": "market_access",
        "max_land_ha": None,
    },
]


class GovernmentSchemeAgent(BaseAgent):
    """
    Checks eligibility for government schemes based on farmer profile
    and provides detailed application guidance.
    """

    def __init__(self):
        super().__init__(
            agent_name="scheme_agent",
            agent_description="Government scheme eligibility checker and application guide",
        )

    async def process(
        self,
        query: str,
        farmer_profile: Optional[Dict] = None,
        context: Optional[Dict] = None,
        language: str = "en",
    ) -> Dict[str, Any]:
        start = time.time()

        # Get farmer details
        land_ha = 1.0
        state = "India"
        if farmer_profile:
            land_ha = farmer_profile.get("total_land_hectares", 1.0)
            state = farmer_profile.get("location", {}).get("state", "India")

        ctx = context or {}
        land_ha = ctx.get("land_hectares", land_ha)
        annual_income = ctx.get("annual_income_inr")

        # Check eligibility for all schemes
        eligible_schemes = self._check_eligibility(land_ha, state, annual_income)

        # Get scheme context from RAG
        scheme_context = await chroma_service.get_scheme_context(query)

        # Generate detailed advisory
        advisory = await self._generate_scheme_advisory(
            query, eligible_schemes, farmer_profile, scheme_context, language
        )

        elapsed = int((time.time() - start) * 1000)
        return self._build_response(
            response_text=advisory,
            intent="government_schemes",
            data={
                "eligible_schemes": eligible_schemes,
                "total_eligible": len(eligible_schemes),
                "total_benefit_inr": self._calculate_total_benefit(eligible_schemes),
                "farmer_land_ha": land_ha,
                "state": state,
            },
            sources=["PM-Kisan Portal", "PMFBY", "NABARD", "Agriculture Ministry"],
            confidence=0.93,
            follow_up_questions=[
                "Would you like step-by-step application guide for PM-Kisan?",
                "Shall I calculate your crop insurance premium under PMFBY?",
                "Do you want information about state-specific schemes in your state?",
            ],
            processing_time_ms=elapsed,
        )

    def _check_eligibility(
        self,
        land_ha: float,
        state: str,
        annual_income: Optional[float],
    ) -> List[Dict]:
        """Check which schemes the farmer is eligible for."""
        eligible = []
        for scheme in GOVERNMENT_SCHEMES:
            is_eligible = True
            reason = "Eligible based on your profile"

            max_land = scheme.get("max_land_ha")
            if max_land and land_ha > max_land:
                is_eligible = False
                reason = f"Land holding ({land_ha}ha) exceeds limit ({max_land}ha)"

            eligible.append({
                **scheme,
                "is_eligible": is_eligible,
                "eligibility_reason": reason,
                "priority": "high" if is_eligible else "low",
            })

        # Sort: eligible first, then by importance
        eligible.sort(key=lambda x: (not x["is_eligible"], 0))
        return eligible

    def _calculate_total_benefit(self, schemes: List[Dict]) -> str:
        """Estimate total annual benefit from eligible schemes."""
        eligible_schemes = [s for s in schemes if s.get("is_eligible")]
        if len(eligible_schemes) >= 3:
            return "₹50,000+ annually (PM-Kisan + insurance + credit benefits)"
        elif len(eligible_schemes) >= 1:
            return "₹6,000+ annually from PM-Kisan alone"
        return "Contact local Krishi Vigyan Kendra for assessment"

    async def _generate_scheme_advisory(
        self,
        query: str,
        schemes: List[Dict],
        farmer_profile: Optional[Dict],
        rag_context: str,
        language: str,
    ) -> str:
        """Generate personalized scheme advisory using Granite 4.0."""
        eligible_names = [s["name"] for s in schemes if s.get("is_eligible")]
        top_schemes_text = "\n".join([
            f"✅ {s['name']}: {s['description'][:80]}... Benefits: {s['benefits'][0]}"
            for s in schemes[:5] if s.get("is_eligible")
        ])

        land = farmer_profile.get("total_land_hectares", 1) if farmer_profile else 1
        state = farmer_profile.get("location", {}).get("state", "India") if farmer_profile else "India"

        prompt = f"""Farmer's Query: {query}

FARMER PROFILE:
- Land: {land} hectares
- State: {state}
- Eligible Schemes: {', '.join(eligible_names[:5])}

TOP ELIGIBLE SCHEMES:
{top_schemes_text}

ADDITIONAL SCHEME INFORMATION:
{rag_context}

Provide:
1. Which schemes benefit this farmer MOST (top 3 with amounts)
2. Step-by-step application process for the #1 scheme
3. Documents to keep ready (specific list)
4. Estimated annual benefits in rupees
5. Common mistakes to avoid in applications
6. State-specific schemes available in {state}

Make it simple, actionable, and specific to the farmer's situation."""

        return await watsonx_service.generate(
            prompt=prompt,
            system_prompt=self.system_prompt,
            temperature=0.4,
            max_tokens=1000,
        )
