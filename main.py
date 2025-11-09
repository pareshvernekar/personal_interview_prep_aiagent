
"""Demo runner that uses OpenAIAgent to call the OpenAI Chat Completions API.

This simple example reads the API key from the OPENAI_API_KEY environment
variable (or prompts for it), sends a short prompt, and prints the assistant
response.
"""
import json
from openai import OpenAI
from dotenv import load_dotenv
import os
import random
import time
import getpass
import PyPDF2

def main():
    # Load environment variables from .env file
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # If env var isn't set, prompt the user without echoing
        api_key = getpass.getpass("OpenAI API key (will not echo): ")

    client = OpenAI(api_key=api_key)

#     prompt = "Write a short, friendly greeting and one programming tip."
#     print("Sending prompt to OpenAI:")
#     print(prompt)
#      # Send a prompt to the Responses API
#     response = client.responses.create(
#         model="gpt-4.1-mini",  # or gpt-4o / gpt-4.1
#         input=prompt
#     )
#     print("Response from OpenAI:")
#   # Print the assistant’s reply
#     print("\nAssistant:", response.output_text)

    content = read_pdf("resumes/"+"PareshVernekar_Resume.pdf")
    print(content)

    skills = extract_skills(client, content)
    print("Extracted Skills:", skills)  

    skill = get_random_element(skills)
    print("Selected Skill for Interview Questions:", skill)
    if skill:
        questions = get_interview_questions(client, skill)
        print("Interview Questions and Answers for", skill)
        print(questions)
    else:
        print("No skills extracted to generate interview questions.")

def extract_skills(client, text):
    prompt = f"""
        You are an AI skill extractor. Your task is to read the given text and identify all technical skills, tools, programming languages, and technologies mentioned.

        Follow these rules:
        1. Focus only on technical skills (e.g., programming languages, frameworks, libraries, cloud platforms, databases, tools, etc.).
        2. Return results as a clean, deduplicated JSON array of skill names in lowercase.
        3. Do not include soft skills, certifications, or job titles.

        Example output:
        ["python", "react", "aws", "docker", "mysql"]

        Now extract technical skills from the following text:
        {text}
        """

    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt
    )

    # Parse model output as JSON
    output = response.output_text.strip()
    try:
        skills = json.loads(output)
    except json.JSONDecodeError:
        skills = [s.strip().lower() for s in output.split(",")]

    return skills


def get_interview_questions(client, skill):
    prompt = f"""
        You are a research assistant that can search the web.

        Your task:
        Given a technical skill or topic, find and summarize the top 100 most latest and frequently asked interview questions and their concise answers.
        Use the latest reliable sources and output structured JSON.

        Skill to search for: {skill}
        """
    response = client.responses.create(
        model="gpt-4o",
        input=prompt,
        tools=[{"type": "web_search"}]  # Requires tool-enabled environment
    )

    return response.output_text

def get_random_element(skill_array):
    """Return a random element from a list of strings."""
    if not skill_array:
        return None  # Handle empty list safely
    return random.choice(skill_array)

def read_pdf(file_path):
    text = ""
    with open(file_path, "rb") as pdf_file:
        reader = PyPDF2.PdfReader(pdf_file)
        for page in reader.pages:
            text += page.extract_text() or ""  # Handle pages with no extractable text
    return text

if __name__ == "__main__":
    main()