import re

# Domains used by applicant tracking systems (don't treat these as the company name)
ATS_DOMAINS = {
    "gmail", "outlook", "yahoo", "icloud",
    "greenhouse", "lever", "workday", "myworkday", "myworkdayjobs",
    "ashbyhq", "smartrecruiters", "icims", "jobvite", "bamboohr",
    "taleo", "successfactors", "linkedin", "indeed", "handshake",
}

def classify_status(subject: str, body: str) -> str:
    text = f"{subject} {body}".lower()

    # Check specific stages before generic "thank you for applying"
    if any(p in text for p in [
        "unfortunately", "not moving forward", "other candidates",
        "decided not to proceed", "unable to offer", "regret to inform"
    ]):
        return "rejected"

    if any(p in text for p in [
        "pleased to offer", "formal offer", "offer letter",
        "extend an offer", "job offer", "offer of employment"
    ]):
        return "offer"

    if any(p in text for p in [
        "online assessment", "coding assessment", "coding challenge",
        "hackerrank", "codesignal", "codility", "oa link", "technical assessment"
    ]):
        return "oa"

    if any(p in text for p in [
        "interview", "schedule a time", "phone screen",
        "availability to speak", "chat with our team", "book a call"
    ]):
        return "interview"

    return "applied"


def extract_company(subject: str, sender: str) -> str:
    # 1. Try common subject patterns: "application to Shopify", "role at Stripe"
    patterns = [
        r"(?:applying to|application (?:to|with|for.*at))\s+([A-Z][A-Za-z0-9&.\- ]{1,40})",
        r"\bat\s+([A-Z][A-Za-z0-9&.\- ]{1,35})(?:\s*[-–|!.,]|$)",
    ]
    for pattern in patterns:
        match = re.search(pattern, subject)
        if match:
            return match.group(1).strip(" -–|!.,")

    # 2. Fallback: extract from sender email domain (e.g. careers@shopify.com -> Shopify)
    domain_match = re.search(r"@([a-zA-Z0-9\-]+)\.", sender)
    if domain_match:
        name = domain_match.group(1).lower()
        if name not in ATS_DOMAINS:
            return name.capitalize()

    return "Unknown Company"


def extract_title(subject: str, body: str) -> str:
    text = f"{subject}\n{body}"
    patterns = [
        r"application for (?:the\s+)?(.{3,60}?)\s+(?:position|role|at\s)",
        r"(?:position|role)\s*:\s*(.{3,60}?)(?:\n|$)",
        r"applying for (?:the\s+)?(.{3,60}?)(?:\s+at\s|[.!,\n]|$)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip(" -–|!.,")

    return "Software Role (check email)"


def parse_job_email(subject: str, sender: str, body: str) -> dict:
    return {
        "company": extract_company(subject, sender),
        "title": extract_title(subject, body),
        "status": classify_status(subject, body),
    }
