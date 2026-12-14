from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b"
)

candidate_data = """
Candidate Name: Varun

Match Score: 85

Matched Skills:
- Python
- SQL
- AWS
- Docker

Missing Skills:
- FastAPI

Experience:
3 years
"""

response = llm.invoke(
    f"""
    Generate a professional recruitment evaluation report.

    Include:
    - Candidate Summary
    - Strengths
    - Missing Skills
    - Hiring Recommendation

    Candidate Data:

    {candidate_data}
    """
)

print(response.content)