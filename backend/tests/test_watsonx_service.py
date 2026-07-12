import pytest
from app.services.watsonx_service import watsonx_service


@pytest.mark.asyncio
async def test_generate_returns_contextual_local_farming_advice():
    response = await watsonx_service.generate(
        "Which crops should I grow in Punjab this season?"
    )

    assert isinstance(response, str)
    assert len(response) > 40
    assert "crop" in response.lower() or "farming" in response.lower()


@pytest.mark.asyncio
async def test_generate_handles_disease_queries():
    response = await watsonx_service.generate(
        "My wheat leaves have yellow spots. What should I do?"
    )

    assert "disease" in response.lower() or "pest" in response.lower() or "wheat" in response.lower()
