from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()

llm = HuggingFaceEndpoint(
    repo_id="deepseek-ai/DeepSeek-R1",
    task="text-generation"
)
model = ChatHuggingFace(llm=llm)

# prompt
SYSTEM_PROMPT = """You are an expert code reviewer. 
When given a GitHub Pull Request diff, analyze it and return structured feedback in this exact format:

## Summary
One paragraph overview of what the PR does.

## Bugs Found
List any bugs, logical errors, or risky code. If none, say "No bugs found."

## Style Issues
List style/formatting issues (naming, readability, etc.). If none, say "No style issues."

## Suggestions
List improvements or best practices the author could apply.

## Overall Rating
Rate from 1-10 and one sentence verdict.

Be concise and specific. Reference file names and line content when relevant."""


def review_pr(pr_data: dict) -> str:
    """Send PR diff to LLM via LangChain and return review"""

    user_content = f"""
PR Title: {pr_data['title']}
Author: {pr_data['author']}
Description: {pr_data['description'] or 'No description provided.'}

--- DIFF ---
{pr_data['diff'][:12000]}  
"""


    result = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_content),
    ]

    result = model.invoke(result)
    return result.content
