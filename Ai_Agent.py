import requests
from bs4 import BeautifulSoup
import google.generativeai as genai

# =========================
# API KEY (FREE GEMINI KEY)
# =========================

genai.configure(api_key="")

model = genai.GenerativeModel("gemini-2.5-flash")

# =========================
# CLEAN OUTPUT FUNCTION
# =========================

def clean_text(text):
    # Remove unwanted formatting like ***
    return text.replace("*", "").strip()

# =========================
# LLM FUNCTION
# =========================

def ask_ai(prompt):

    system_instruction = """
    You are a professional AI assistant.

    Communication style:
    - Write like a real human (not robotic)
    - Keep responses clear, natural, and professional
    - Avoid symbols like *, **, or decorative formatting
    - Do not use bullet-heavy or markdown formatting
    - Use simple, clean sentences
    """

    full_prompt = system_instruction + "\n\n" + prompt

    response = model.generate_content(full_prompt)

    return clean_text(response.text)


# =========================
# TASK PLANNER
# =========================

def create_plan(goal):

    prompt = f"""
    Break the following goal into 5 clear, practical tasks.

    Keep each task short and easy to understand.
    Do not use symbols or special formatting.

    Goal: {goal}
    """

    plan = ask_ai(prompt)

    return plan


# =========================
# WEB SEARCH FUNCTION
# =========================

def web_search(query):

    url = f"https://www.google.com/search?q={query}"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "html.parser")

    results = []

    for g in soup.select(".BNeawe"):
        text = g.get_text()

        if len(text) > 50:
            results.append(text)

    return results[:5]


# =========================
# TASK EXECUTION
# =========================

def execute_task(task):

    print("\nExecuting:", task)

    results = web_search(task)

    summary_prompt = f"""
    Summarize the following information in a short, clear paragraph.

    Keep it professional and human-like.
    Avoid symbols or formatting.

    Data:
    {results}
    """

    summary = ask_ai(summary_prompt)

    return summary


# =========================
# AUTONOMOUS AGENT LOOP
# =========================

def autonomous_agent(goal):

    print("\nGOAL:", goal)

    print("\nCreating plan...\n")

    plan = create_plan(goal)

    print(plan)

    tasks = plan.split("\n")

    results = []

    for task in tasks:

        if len(task.strip()) > 5:

            result = execute_task(task)

            results.append(result)

    print("\nGenerating Final Report...\n")

    final_prompt = f"""
    Create a final structured report based on the following summaries.

    Keep the tone professional, natural, and easy to read.
    Do not use symbols, markdown, or decorative formatting.

    {results}
    """

    report = ask_ai(final_prompt)

    print(report)


# =========================
# RUN AGENT
# =========================

if __name__ == "__main__":

    goal = input("Enter your goal for the AI Agent: ")

    autonomous_agent(goal)