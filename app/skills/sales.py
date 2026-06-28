"""Reusable sales skills (playbooks) for EU medical device sales."""

from __future__ import annotations

from typing import Any


class SalesSkill:
    @staticmethod
    def cold_call_script(name: str = "Unknown Hospital", contact: str = "Unknown", **_: Any) -> str:
        return f"""
[Cold Outreach Script – EU Medical Device Sales]
Target: {name}
Decision-maker: {contact}

Opening: "Good morning {contact}, I'm calling from [Company] regarding your surgical robotics roadmap..."
Value proposition: "Our CE-marked platform improves OR throughput by up to 30% with MDR-compliant documentation."
Objection handling: "For CapEx constraints we offer EU leasing and phased deployment."
Next step: "Could we schedule a 15-minute virtual demo this Thursday at 14:00 CET?"
Compliance note: Mention GDPR data processing only if discussing patient analytics features.
"""

    @staticmethod
    def demo_checklist(**_: Any) -> str:
        return """
[Product Demo Checklist – EU Hospitals]
✅ Pre-demo: verify VPN/firewall, CE/MDR dossier ready, case studies localized (EN/DE/FR)
✅ During demo: lead with clinical outcomes, then technical specs and service SLA
✅ Post-demo: send summary + UDI/IFU links, book follow-up within 3 business days
✅ CRM: log attendees, budget signals, and next action in Salesforce
"""

    @staticmethod
    def competitor_analysis(competitor: str = "Competitor X", **_: Any) -> str:
        return f"""
[Competitive Positioning]
Competitor: {competitor}
Their strengths: brand recognition, installed base in US
Their weaknesses: higher TCO, slower EU service response
Our differentiation: higher AI-assisted precision, modular EU service network, flexible leasing
Talk track: focus on TCO over 5 years and MDR audit readiness – never disparage directly.
"""

    @staticmethod
    def follow_up_email(
        contact: str = "Dr. Smith",
        hospital: str = "EU Hospital",
        last_touch: str = "product demo",
        **_: Any,
    ) -> str:
        return f"""
[Follow-up Email Draft]
To: {contact} @ {hospital}
Subject: Follow-up on {last_touch} – next steps for surgical robotics evaluation

Dear {contact},

Thank you for your time during our {last_touch}. As discussed, I'm attaching:
- CE/MDR technical summary
- Reference site list (EU)
- Proposed pilot timeline

I'd welcome 20 minutes next week to align on your procurement committee timeline.

Best regards,
[Your Name] | EU Sales
"""

    @staticmethod
    def gdpr_compliance_notice(**_: Any) -> str:
        return """
[GDPR Compliance Notice for Sales Outreach]
- Only process business contact data with legitimate interest or consent
- Provide privacy notice link in first email
- Honor opt-out requests within 72 hours
- Do not store patient health data in CRM
- Use EU-hosted systems where contractually required
"""
