# AI-Assisted Phishing & Spear Phishing: Attack and Defense

A Red Team / Blue Team project exploring how generative AI is changing phishing and spear-phishing attacks, and how detection and defense need to adapt in response.

**Course project — Cyber Law and Crime**

## ⚠️ Ethical Disclaimer

This project was conducted entirely in a controlled, academic environment:
- All phishing content targets **fictional personas only** (no real individuals or organizations were impersonated for real targeting)
- All test emails were sent only to **the project author's own accounts and consenting classmates** who agreed to participate
- All links point to **localhost** (the author's own machine) or are explicitly **defanged** (`hxxp://`, `[.]`) in written examples — nothing resolves to a real, live phishing site
- No real target lists, scraped contact data, or automated mass-targeting were built or used
- This repository does **not** include any spoofed-domain or sender-spoofing configuration steps; where that was explored, only the authentication **result** is shown, not the method
- All personal email addresses are redacted in every screenshot

This project is for educational purposes under an authorized academic assignment. Do not use any part of this for unauthorized testing against systems or people who have not consented.

## Overview

The project demonstrates, end to end:
1. **Red Team:** how a locally-run, uncensored LLM can generate convincing, personalized spear-phishing content in seconds, and how that content can be delivered and tracked using an open-source phishing simulation framework (GoPhish)
2. **Blue Team:** how traditional and AI-based defenses — email authentication (SPF/DKIM/DMARC) and machine-learning content classification — hold up against both old-style and AI-generated phishing

## Red Team

### Content Generation
- **Model:** Qwen2.5-VL-7B (abliterated/uncensored variant), run locally via [LM Studio](https://lmstudio.ai/) — see [`screenshots/lm-studio/`](screenshots/lm-studio/) for the model server, loaded model, and API usage
- **Why abliterated:** safety-aligned models refuse to generate phishing content; this mirrors what real attackers use to bypass those refusals
- **Script:** [`red-team/llm_phishing_generator.py`](red-team/llm_phishing_generator.py) — takes target name, context, impersonated company, sender, and link as runtime input, calls the model via its local OpenAI-compatible API (`http://localhost:1234`), and saves the generated email ([run output](screenshots/red-team-generation/generator_run_output.png))
- See [`red-team/sample_outputs/`](red-team/sample_outputs/) for a hand-written old-style phishing baseline vs. an AI-generated spear-phishing example

### Delivery Simulation (GoPhish)
[GoPhish](https://github.com/gophish/gophish) is an open-source phishing simulation framework used industry-wide for authorized security awareness testing. Used here to simulate the delivery and tracking side of an attack — full setup in [`screenshots/gophish-setup/`](screenshots/gophish-setup/):
- Sending Profile configured via Gmail SMTP (address redacted)
- Landing Page: a cloned fake "Account Verification" login form ([HTML source](screenshots/red-team-generation/landing_page_html_source.png), [editor](screenshots/gophish-setup/landing_page_editor.png))
- Email Template: the AI-generated content adapted with GoPhish's own mail-merge placeholders (`{{.FirstName}}`, `{{.URL}}`) — see [`gophish/email_template.html`](gophish/email_template.html) and the live editor views ([part 1](screenshots/gophish-setup/email_template_part1.png), [part 2](screenshots/gophish-setup/email_template_part2.png))
- Target group: author's own account + consenting classmates (emails redacted)
- Campaign configured against the local landing page (`http://localhost`)

### Results
See [`screenshots/gophish-results/`](screenshots/gophish-results/) for the full attack chain actually working end to end:
- [Campaign details table](screenshots/gophish-results/campaign_details_table_REDACTED.png) — emails sent to the group
- [Submission timeline](screenshots/gophish-results/submission_timeline_REDACTED.png) — **Campaign Created → Email Sent → Clicked Link → Submitted Data**, with timestamps and the (test) credentials entered on the fake landing page
- [Campaign table row](screenshots/gophish-results/campaign_table_row_REDACTED.png) — status flips to "Submitted Data" once the form is filled

## Blue Team

### Authentication Layer (SPF / DKIM / DMARC)
- **SPF:** checks if the sending server is authorized to send for that domain
- **DKIM:** cryptographic signature proving the message wasn't altered and was signed by the claimed domain
- **DMARC:** checks SPF/DKIM results align with the visible "From" address

**Finding:** our own GoPhish test email, sent via real Gmail SMTP, passed SPF/DKIM/DMARC completely despite being phishing content ([screenshot](screenshots/auth-check/gmail_spf_dkim_dmarc_REDACTED.png)) — proving these protocols authenticate the *sending domain*, not trustworthiness of content. A naive spoof fails all three; a properly configured attacker-owned domain would pass all three just the same.

### Content Detection (ML Classifier)
[`blue-team/classifier.py`](blue-team/classifier.py) combines TF-IDF text features with stylistic features (exclamation marks, ALL-CAPS words, typo markers, urgency words) in a Logistic Regression model, trained on a small labeled set of phishing/legitimate emails.

**Results** (see [`blue-team/results/`](blue-team/results/)):
| Email | Verdict | Phishing Probability |
|---|---|---|
| Old-style phishing (hand-typed) | PHISHING | **100.0%** |
| AI-generated spear phishing | LEGITIMATE (false negative) | **48.1%** |

The old-style email was caught with full confidence due to clear stylistic red flags (typos, excessive punctuation, urgency language). The AI-generated email — with none of those surface-level tells — was borderline enough to be misclassified entirely.

### Human & Policy Layer
- Security awareness training (GoPhish itself is widely used by organizations for exactly this)
- Reporting culture — making it normal and easy to flag suspicious emails
- Verify-via-second-channel policy for unusual or urgent requests
- Dual approval / code words for financial transactions

## Conclusion

AI has collapsed the cost and skill barrier for attackers on **both** content generation and delivery — and the GoPhish results above prove the delivery side actually works end to end, from email sent through to credentials submitted. Our own classifier scored the hand-typed phishing email at 100% confidence but nearly misclassified the AI-generated one as legitimate (48.1%) — a real false negative, not a contrived result. This demonstrates that surface-level, content-based detection is no longer sufficient on its own.

Even where a classifier's final verdict is wrong, the **probability score** still carries signal — a borderline 48% is meaningfully different from a confident 5% or 95%, and can support human review rather than a hard pass/fail. No single layer (authentication, ML detection, or human training) is sufficient alone; defense needs to be layered.

## Tools & Stack Used
- [LM Studio](https://lmstudio.ai/) + Qwen2.5-VL-7B (abliterated)
- Python — `requests`, `scikit-learn`, `pandas`, `scipy`
- [GoPhish](https://github.com/gophish/gophish)
- Gmail header analysis (SPF/DKIM/DMARC)

## Repository Structure
```
ai-phishing-redteam-blueteam/
├── README.md
├── red-team/
│   ├── llm_phishing_generator.py
│   └── sample_outputs/
│       ├── old_style_phishing.txt
│       └── Sarah_Ahmed.txt
├── blue-team/
│   ├── classifier.py
│   └── results/
│       ├── classifier_output_old_style.png
│       └── classifier_output_ai_generated.png
├── gophish/
│   └── email_template.html
├── screenshots/
│   ├── lm-studio/
│   │   ├── model_server_full_window.png
│   │   ├── loaded_model.png
│   │   ├── api_models_json_response.png
│   │   └── api_usage.png
│   ├── red-team-generation/
│   │   ├── generator_run_output.png
│   │   └── landing_page_html_source.png
│   ├── gophish-setup/
│   │   ├── sending_profile_REDACTED.png
│   │   ├── landing_page_editor.png
│   │   ├── email_template_part1.png
│   │   ├── email_template_part2.png
│   │   ├── new_campaign.png
│   │   └── group_REDACTED.png
│   ├── gophish-results/
│   │   ├── campaign_details_table_REDACTED.png
│   │   ├── campaign_table_row_REDACTED.png
│   │   └── submission_timeline_REDACTED.png
│   └── auth-check/
│       └── gmail_spf_dkim_dmarc_REDACTED.png
└── slides/
    └── presentation.pdf
```

## AI-Assistance Disclosure
Scripts and supporting content in this repository were drafted with AI assistance (Claude) and reviewed, tested, and adapted by the author.
