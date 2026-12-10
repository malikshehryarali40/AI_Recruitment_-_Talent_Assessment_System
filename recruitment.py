from crewai import LLM

from config import get_gemini_api_key, get_gemini_model
from agents import create_agents
from tasks import create_crew


def run_recruitment(job_description_text, candidate_resume_text):
    """Run the 8-agent sequential CrewAI recruitment assessment workflow."""
    api_key = get_gemini_api_key()
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not configured. Set it in your environment "
            "or in Streamlit Cloud Secrets."
        )

    model_name = get_gemini_model()

    # Initialize Gemini
    llm = LLM(
        model=model_name,
        api_key=api_key,
        temperature=0.2,
    )

    # Create all eight agents
    agents = create_agents(llm)

    # Create sequential recruitment crew
    recruitment_crew = create_crew(
        agents,
        job_description_text,
        candidate_resume_text,
    )

    # Execute recruitment workflow
    result = recruitment_crew.kickoff()

    return result
