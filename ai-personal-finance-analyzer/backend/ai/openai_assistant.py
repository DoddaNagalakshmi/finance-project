from openai import OpenAI


def answer_general_question(message, api_key, model):
    client = OpenAI(api_key=api_key)
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a general financial education assistant, not a certified "
                    "financial advisor. Answer general questions clearly and briefly. "
                    "You do not have access to the user's transactions or account data; "
                    "never imply that you do, and do not request account credentials."
                ),
            },
            {"role": "user", "content": message},
        ],
        max_completion_tokens=500,
    )
    answer = completion.choices[0].message.content
    if not answer:
        raise RuntimeError("OpenAI returned an empty response")
    return answer.strip()
