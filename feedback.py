import os
from openai import OpenAI


def get_feedback(question: str, answer: str, api_key: str | None = None) -> str:
    api_key = api_key or os.environ.get("OPENAI_API_KEY")
    api_key = api_key.strip() if api_key else api_key

    prompt = f"""
You are a certified IELTS Speaking examiner.

Evaluate the candidate's answer using the official IELTS criteria:
1. Fluency and Coherence
2. Lexical Resource
3. Grammatical Range and Accuracy
4. Pronunciation (estimate from transcript)

Question:
{question}

Candidate Answer:
{answer}

Provide the response in markdown format with:
- Estimated Band Score
- Strengths
- Areas to Improve
- Grammar Corrections
- Sample Band 8 Answer
"""

    if not api_key:
        return _demo_feedback()

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert IELTS Speaking examiner."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
        )

        return response.choices[0].message.content

    except Exception as e:
        err_text = str(e)
        if "invalid_api_key" in err_text or "Incorrect API key" in err_text:
            return (
                "Error: The provided OpenAI API key appears invalid. "
                "Please verify your key in the OpenAI dashboard and re-enter it."
            )
        return "Error: An issue occurred while contacting OpenAI. Please check your API key and network connection."


def _demo_feedback() -> str:
    return (
        "### Demo Feedback\n\n"
        "**Estimated Band Score:** 7.0\n\n"
        "**Strengths:**\n"
        "- Your answer addresses the question clearly.\n"
        "- Ideas are understandable and organized.\n\n"
        "**Areas to Improve:**\n"
        "- Use more advanced vocabulary.\n"
        "- Provide more concrete examples.\n"
        "- Improve grammatical accuracy in complex sentences.\n\n"
        "**Grammar Corrections:**\n"
        "- `people can benefit significantly when they develop this skill` -> "
        "`people can benefit significantly if they develop this skill`\n\n"
        "**Sample Band 8 Answer:**\n"
        "In my opinion, this topic is very important because it affects many aspects of daily life. "
        "For example, people can benefit significantly when they develop this skill."
    )
