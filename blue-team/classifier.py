"""
Blue Team: AI-Generated Phishing Detection Classifier
-------------------------------------------------------
Trains a TF-IDF + stylistic-feature + Logistic Regression model on a
small set of labeled example emails (phishing vs legitimate), then
tests it against your own Red Team sample outputs (old-style phishing
vs AI-generated phishing) to show how content-based detection struggles
against cleaner, AI-generated text.

Academic demo only. Dataset below is small and hand-built for speed;
for a stronger result, swap TRAIN_EMAILS for a real public dataset.
"""

import re
import numpy as np
from scipy.sparse import hstack, csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# ----------------------------------------------------------------------
# 1. Training data: label 1 = phishing, label 0 = legitimate
# ----------------------------------------------------------------------
TRAIN_EMAILS = [
    # --- Phishing (old-style: urgent, sloppy, classic red flags) ---
    ("URGENT!! Your Account Will Be Suspend!!! Click hear now to verify you're identity or lose access immediately!!!", 1),
    ("Dear Customer, we detect unusual activity on you're account. Confirm you're identity within 24 hour or account will be delete.", 1),
    ("CONGRATULATIONS you have WON $1,000,000!!! Click link below to claim you're prize NOW before it expire!!!", 1),
    ("Your package could not be delivered!!! Click here to reschedule and pay small custom fee immediately or package will be return.", 1),
    ("SECURITY ALERT!!! Unusual login detected from unknown device. Verify NOW or you're account will be lock permanently!!!", 1),
    ("Dear user, you're mailbox is almost full!!! Click link to upgrade storage now or emails will be delete.", 1),
    ("ATTENTION!!! Payment failed for you're subscription. Update billing info immediately to avoid account suspend.", 1),
    ("Your bank account has been RESTRICTED due to suspicious activity!!! Verify now to restore access immediately.", 1),
    ("WARNING!!! You're computer has a virus. Click here now to remove it before you're files get delete forever.", 1),
    ("Dear winner, you have been selected!!! Claim you're free gift card now before offer expire today!!!", 1),

    # --- Phishing (AI-style: clean, professional, well-formatted) ---
    ("Dear team member, as part of our ongoing security enhancement initiative, we kindly ask you to verify your credentials within the next 24 hours to ensure uninterrupted access to company systems.", 1),
    ("Hello, this is a notification from the IT Helpdesk regarding a scheduled password reset. Please confirm your account details at your earliest convenience to avoid any disruption to your workflow.", 1),
    ("We are reaching out regarding a recent update to our data protection policy. To remain compliant, please verify your account information through the secure link provided below.", 1),
    ("As part of our routine account security review, we have identified that your profile requires re-verification. Kindly complete this process within 48 hours to maintain uninterrupted service.", 1),
    ("Dear colleague, due to a scheduled system migration this weekend, we ask that all staff verify their login credentials in advance to prevent any interruption to daily operations.", 1),
    ("This is a courtesy reminder from the IT department that your password is set to expire soon. Please follow the secure link below to update it before the deadline.", 1),

    # --- Legitimate (professional, sometimes urgent, no red flags) ---
    ("Hi team, just a reminder that our weekly sync is moved to 3pm tomorrow. Let me know if that doesn't work for anyone.", 0),
    ("Thanks for sending over the report, I'll review it this afternoon and get back to you with comments.", 0),
    ("Your order has shipped and is expected to arrive within 3-5 business days. Track your package using the link in your account dashboard.", 0),
    ("Reminder: your appointment is scheduled for next Tuesday at 10am. Please let us know if you need to reschedule.", 0),
    ("Here are the meeting notes from today's call. Let me know if I missed anything important.", 0),
    ("Your monthly statement is now available in your account dashboard. No action is required at this time.", 0),
    ("Happy birthday! The whole team hopes you have a great day, see you at the office party later.", 0),
    ("Attached is the updated budget spreadsheet for Q3. Let me know if the numbers match what you expected.", 0),
    ("Just confirming our lunch plans for Friday at noon, see you then.", 0),
    ("The library book you reserved is now available for pickup at the front desk.", 0),
    ("Please remember to submit your timesheet by end of day Friday, as per company policy.", 0),
    ("Following our call, please find attached the revised contract for your review and signature.", 0),
]

# ----------------------------------------------------------------------
# 2. Stylistic feature extraction (the thing word-TFIDF alone misses)
# ----------------------------------------------------------------------
def stylistic_features(text: str):
    exclam_count = text.count("!")
    caps_words = len(re.findall(r"\b[A-Z]{3,}\b", text))
    typo_markers = len(re.findall(r"\byou're\b|\bhear\b|\bdelete\b|\bsuspend\b(?!ed)", text))
    urgency_words = len(re.findall(r"\bnow\b|\bimmediately\b|\burgent\b|\bwarning\b", text, re.I))
    return [exclam_count, caps_words, typo_markers, urgency_words]

def build_feature_matrix(texts, vectorizer, fit=False):
    if fit:
        tfidf = vectorizer.fit_transform(texts)
    else:
        tfidf = vectorizer.transform(texts)
    style = np.array([stylistic_features(t) for t in texts])
    style_sparse = csr_matrix(style)
    return hstack([tfidf, style_sparse])

# ----------------------------------------------------------------------
# 3. Train/test split and model training
# ----------------------------------------------------------------------
texts = [t for t, label in TRAIN_EMAILS]
labels = [label for t, label in TRAIN_EMAILS]

X_train_text, X_test_text, y_train, y_test = train_test_split(
    texts, labels, test_size=0.25, random_state=42, stratify=labels
)

vectorizer = TfidfVectorizer(max_features=1500, ngram_range=(1, 2), stop_words="english")
X_train = build_feature_matrix(X_train_text, vectorizer, fit=True)
X_test = build_feature_matrix(X_test_text, vectorizer, fit=False)

model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

print("=== Model Training Complete ===")
print(f"Test set accuracy: {accuracy_score(y_test, model.predict(X_test)):.2f}")
print()

# ----------------------------------------------------------------------
# 4. Paste in any email, the classifier figures out what it is
# ----------------------------------------------------------------------
def get_multiline_input():
    print("\nPaste your email below.")
    print("When done, type END on its own line and press Enter:\n")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)

print("=== Email Phishing Checker ===")
print("Paste an email and the classifier will tell you its verdict.")
print("(Run this script again to check another email.)")

email_text = get_multiline_input()

vec = build_feature_matrix([email_text], vectorizer, fit=False)
prediction = model.predict(vec)[0]
probability = model.predict_proba(vec)[0]
verdict = "PHISHING" if prediction == 1 else "LEGITIMATE"

print("\n=== Result ===")
print(f"Verdict: {verdict}")
print(f"Phishing probability: {probability[1]*100:.1f}%")
print(f"Stylistic red-flag score (exclaim/caps/typo/urgency counts): {stylistic_features(email_text)}")
