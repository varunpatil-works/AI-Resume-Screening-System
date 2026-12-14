from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b")

with open("src/simple_agent/resume1.txt", "r", encoding="utf-8") as f:
    resume = f.read()

response = llm.invoke(
    f"""
    Extract:
    - Name
    - Email
    - Skills
    - Education
    - Experience
    
    Resume:
    
    {resume}
    """
)

print(response.content)