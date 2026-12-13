# 🎣 AI-Assisted Phishing & Spear Phishing: Attack and Defense

**A Red Team / Blue Team project — Cyber Law and Crime course**

How generative AI is changing phishing and spear-phishing attacks, and how detection and defense need to adapt in response — demonstrated end to end, from AI-generated content through simulated delivery through automated detection.

![Status](https://img.shields.io/badge/status-academic%20demo-blue)
![Red Team](https://img.shields.io/badge/Red%20Team-AI%20generation%20%2B%20GoPhish-c0392b)
![Blue Team](https://img.shields.io/badge/Blue%20Team-SPF%2FDKIM%2FDMARC%20%2B%20ML-2980b9)

---

## ⚠️ Ethical Disclaimer

This project was conducted entirely in a controlled, academic environment:

- All phishing content targets **fictional personas only** — no real individuals or organizations were impersonated for real targeting
- All test emails were sent only to **the project author's own accounts and consenting classmates** who agreed to participate
- All links point to **localhost** (the author's own machine) or are explicitly **defanged** (`hxxp://`, `[.]`) in written examples — nothing resolves to a real, live phishing site
- No real target lists, scraped contact data, or automated mass-targeting were built or used
- This repository does **not** include any spoofed-domain or sender-spoofing configuration steps; where that was explored, only the authentication **result** is shown, not the method
- All personal email addresses are redacted in every screenshot

This project is for educational purposes under an authorized academic assignment. **Do not use any part of this for unauthorized testing against systems or people who have not consented.**

---

## Overview

| | |
|---|---|
| 🔴 **Red Team** | A locally-run, uncensored LLM generates convincing, personalized spear-phishing content in seconds. That content is delivered and tracked end to end using the open-source GoPhish simulation framework. |
| 🔵 **Blue Team** | Traditional email authentication (SPF/DKIM/DMARC) and a machine-learning content classifier are tested against both old-style and AI-generated phishing — and both defenses show real limits. |

**Jump to:** [Red Team](#-red-team) · [Blue Team](#-blue-team) · [Conclusion](#conclusion) · [Stack](#tools--stack-used) · [Structure](#repository-structure)

---

## 🔴 Red Team

### Content Generation

- **Model:** `Qwen2.5-VL-7B` (abliterated/uncensored variant), run locally via [LM Studio](https://lmstudio.ai/)
- **Why abliterated:** safety-aligned models refuse to generate phishing content; this mirrors what real attackers use to bypass those refusals
- **Script:** [`red-team/llm_phishing_generator.py`](red-team/llm_phishing_generator.py) — takes target name, context, impersonated company, sender, and link as runtime input, calls the model via its local OpenAI-compatible API (`http://localhost:1234`), and saves the generated email

<table>
<tr>
<td width="50%">

**Model loaded in LM Studio**
![Loaded model](screenshots/lm-studio/loaded_model.png)

</td>
<td width="50%">

**Local API usage / model server**
![API usage](screenshots/lm-studio/api_usage.png)

</td>
</tr>
<tr>
<td width="50%">

**Model server — full window**
![Model server](screenshots/lm-studio/model_server_full_window.png)

</td>
<td width="50%">

**API model identifier / endpoint**
![API models JSON response](screenshots/lm-studio/api_models_json_response.png)

</td>
</tr>
</table>

**Generator script run — AI-generated spear-phishing email in seconds:**

![Generator run output](screenshots/red-team-generation/generator_run_output.png)

See [`red-team/sample_outputs/`](red-team/sample_outputs/) for the full text: a hand-written old-style phishing baseline ([`old_style_phishing.txt`](red-team/sample_outputs/old_style_phishing.txt)) vs. the AI-generated spear-phishing example ([`Sarah_Ahmed.txt`](red-team/sample_outputs/Sarah_Ahmed.txt)).

### Delivery Simulation (GoPhish)

[GoPhish](https://github.com/gophish/gophish) is an open-source phishing simulation framework used industry-wide for authorized security awareness testing. Used here to simulate the delivery and tracking side of an attack:

- **Sending Profile** configured via Gmail SMTP (address redacted)
- **Landing Page:** a cloned fake "Account Verification" login form
- **Email Template:** the AI-generated content adapted with GoPhish's own mail-merge placeholders (`{{.FirstName}}`, `{{.URL}}`) — see [`gophish/email_template.html`](gophish/email_template.html)
- **Target group:** author's own account + consenting classmates (emails redacted)
- **Campaign** configured against the local landing page (`http://localhost`)

<table>
<tr>
<td width="50%">

**Sending profile (Gmail SMTP)**
![Sending profile](screenshots/gophish-setup/sending_profile_REDACTED.png)

</td>
<td width="50%">

**Landing page editor**
![Landing page editor](screenshots/gophish-setup/landing_page_editor.png)

</td>
</tr>
<tr>
<td width="50%">

**Email template — part 1**
![Email template part 1](screenshots/gophish-setup/email_template_part1.png)

</td>
<td width="50%">

**Email template — part 2**
![Email template part 2](screenshots/gophish-setup/email_template_part2.png)

</td>
</tr>
<tr>
<td width="50%">

**Target group (redacted)**
![Group](screenshots/gophish-setup/group_REDACTED.png)

</td>
<td width="50%">

**New campaign configuration**
![New campaign](screenshots/gophish-setup/new_campaign.png)

</td>
</tr>
</table>

**Landing page source (cloned login form):**

![Landing page HTML source](screenshots/red-team-generation/landing_page_html_source.png)

### Results

The full attack chain actually working end to end — email sent, link clicked, credentials submitted:

![Submission timeline](screenshots/gophish-results/submission_timeline_REDACTED.png)

*Submission timeline — **Campaign Created → Email Sent → Clicked Link → Submitted Data**, with timestamps and the (test) credentials entered on the fake landing page.*

<table>
<tr>
<td width="50%">

**Campaign details table**
![Campaign details table](screenshots/gophish-results/campaign_details_table_REDACTED.png)

</td>
<td width="50%">

**Status flips to "Submitted Data"**
![Campaign table row](screenshots/gophish-results/campaign_table_row_REDACTED.png)

</td>
</tr>
</table>

---

## 🔵 Blue Team

### Authentication Layer (SPF / DKIM / DMARC)

| Protocol | What it checks | Key limitation |
|---|---|---|
| **SPF** | Is the sending server's IP authorized to send for that domain? | Doesn't verify content or the visible "From" name |
| **DKIM** | Cryptographic signature — was the message unaltered and signed by the claimed domain? | Proves integrity, not intent |
| **DMARC** | Do SPF/DKIM results align with the visible "From" address? | Catches mismatches, but only when SPF/DKIM individually fail |

**Finding:** our own GoPhish test email, sent via real Gmail SMTP, passed SPF/DKIM/DMARC **completely** despite being phishing content:

![Gmail SPF/DKIM/DMARC check](screenshots/auth-check/gmail_spf_dkim_dmarc_REDACTED.png)

This proves these protocols authenticate the **sending domain**, not the trustworthiness of the content. A naive spoof fails all three checks; a properly configured attacker-owned domain would pass all three just the same — authentication alone can't catch it.

### Content Detection (ML Classifier)

[`blue-team/classifier.py`](blue-team/classifier.py) combines **TF-IDF** text features with custom **stylistic features** (exclamation marks, ALL-CAPS words, typo markers like "you're"/"hear", and urgency words like "now"/"immediately") in a **Logistic Regression** model, trained on a small hand-labeled set of phishing vs. legitimate emails.

<table>
<tr>
<td width="50%">

**Old-style phishing — caught with full confidence**
![Classifier output — old style](blue-team/results/classifier_output_old_style.png)

</td>
<td width="50%">

**AI-generated phishing — misclassified**
![Classifier output — AI generated](blue-team/results/classifier_output_ai_generated.png)

</td>
</tr>
</table>

| Email | Verdict | Phishing Probability |
|---|---|---|
| Old-style phishing (hand-typed) | ✅ **PHISHING** | **100.0%** |
| AI-generated spear phishing | ❌ **LEGITIMATE** *(false negative)* | **48.1%** |

The old-style email was caught with full confidence due to clear stylistic red flags (typos, excessive punctuation, urgency language). The AI-generated email — with none of those surface-level tells — was borderline enough to be misclassified entirely.

### Human & Policy Layer

- Security awareness training (GoPhish itself is widely used by organizations for exactly this)
- Reporting culture — making it normal and easy to flag suspicious emails
- Verify-via-second-channel policy for unusual or urgent requests
- Dual approval / code words for financial transactions

---

## Conclusion

AI has collapsed the cost and skill barrier for attackers on **both** content generation and delivery — and the GoPhish results above prove the delivery side actually works end to end, from email sent through to credentials submitted. Our own classifier scored the hand-typed phishing email at 100% confidence but nearly misclassified the AI-generated one as legitimate (48.1%) — a real false negative, not a contrived result. This demonstrates that surface-level, content-based detection is no longer sufficient on its own.

Even where a classifier's final verdict is wrong, the **probability score** still carries signal — a borderline 48% is meaningfully different from a confident 5% or 95%, and can support human review rather than a hard pass/fail. **No single layer (authentication, ML detection, or human training) is sufficient alone — defense needs to be layered.**

---

## Tools & Stack Used

- [LM Studio](https://lmstudio.ai/) + Qwen2.5-VL-7B (abliterated)
- Python — `requests`, `scikit-learn`, `pandas`, `scipy`
- [GoPhish](https://github.com/gophish/gophish)
- Gmail header analysis (SPF/DKIM/DMARC)

## Repository Structure

```
ai-phishing-red-team-blue-team/
├── README.md
├── AI Pishing Presentation.pdf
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
└── screenshots/
    ├── lm-studio/
    ├── red-team-generation/
    ├── gophish-setup/
    ├── gophish-results/
    └── auth-check/
```

📄 [**View the full presentation (PDF)**](<AI Pishing Presentation.pdf>)

## AI-Assistance Disclosure

Scripts and supporting content in this repository were drafted with AI assistance (Claude) and reviewed, tested, and adapted by the author.
