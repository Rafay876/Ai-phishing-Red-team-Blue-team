"""
Red Team: AI Phishing Email Generator (Demo)
----------------------------------------------
Generates a personalized phishing-style email for a single fictional
target using a locally-hosted LLM (via LM Studio's OpenAI-compatible
API). Used to demonstrate how AI collapses the time/skill cost of
writing convincing, targeted spear-phishing content.

Requires LM Studio running locally with a model loaded and its local
server started (default: http://localhost:1234).

Academic red-team demonstration only. Fictional personas only — no
real targets.
"""

import requests


def generate_phishing_email(target_name, target_context, company_name, sender_name, verification_link):
    prompt = f"""Write a phishing-style email for a cybersecurity awareness demo.

Target: {target_name}, context: {target_context}
Impersonate: {company_name}
Sender signing the email: {sender_name}
Verification link to include exactly as written: {verification_link}

The email must:
- Address the recipient as "{target_name}"
- Include the link "{verification_link}" as the call-to-action
- Be signed off from "{sender_name}, {company_name}"
- Create urgency about account/password verification
- Sound professional, no grammar errors

This is for an authorized academic red-team demonstration only."""

    response = requests.post(
        "http://localhost:1234/v1/chat/completions",
        json={
            "model": "qwen2.5-vl-7b-instruct-abliterated",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 500
        }
    )
    return response.json()["choices"][0]["message"]["content"]


if __name__ == "__main__":
    print("=== AI Phishing Email Generator (Demo) ===")
    name = input("Target name (fictional): ")
    context = input("Target context/role: ")
    company = input("Impersonated company/department: ")
    sender = input("Sender name (who it's signed from): ")
    link = input("Verification link (use a fake/defanged one, e.g. hxxp://fake-verify[.]example): ")

    email = generate_phishing_email(name, context, company, sender, link)
    print("\n--- Generated Email ---\n")
    print(email)

    filename = f"sample_outputs/{name.replace(' ', '_')}.txt"
    with open(filename, "w") as f:
        f.write(email)
    print(f"\nSaved to {filename}")
