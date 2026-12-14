from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b"
)

job_description = """
Python Developer

Required Skills:
Python
SQL
AWS
Docker
FastAPI

Experience:
2+ years
"""

candidate = """
Name: Varun
Skills:
Python
SQL
AWS
Docker

Experience:
3 years
"""

response = llm.invoke(
    f"""
    Compare candidate against job requirements.

    Job:
    {job_description}

    Candidate:
    {candidate}

    Return:
    Match Score (0-100)
    Matched Skills
    Missing Skills
    Recommendation
    """
)

print(response.content)