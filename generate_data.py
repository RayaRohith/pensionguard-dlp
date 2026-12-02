"""
PensionGuard synthetic data generator.
SYNTHETIC TEST DATA ONLY. No real persons. Built for DLP testing in a lab tenant.
"""
import csv
import random
from datetime import date
from pathlib import Path

from docx import Document
from faker import Faker

fake = Faker("en_GB")
Faker.seed(42)
random.seed(42)

OUT = Path("synthetic-data")
BANNER = "SYNTHETIC TEST DATA - NOT REAL PERSONS - PensionGuard DLP lab"

# Published payment-industry test card numbers (Luhn-valid, not real cards)
TEST_CARDS = ["4111 1111 1111 1111", "5555 5555 5555 4444", "4012 8888 8888 1881",
              "5105 1051 0510 5100", "4000 0566 5566 5556"]

# HMRC format rules: first letter not D,F,I,Q,U,V; second not D,F,I,O,Q,U,V
FIRST = [c for c in "ABCEGHJKLMNOPRSTWXYZ"]
SECOND = [c for c in "ABCEGHJKLMNPRSTWXYZ"]
BANNED_PREFIXES = {"BG", "GB", "KN", "NK", "NT", "TN", "ZZ"}


def nino() -> str:
    while True:
        prefix = random.choice(FIRST) + random.choice(SECOND)
        if prefix not in BANNED_PREFIXES:
            break
    digits = f"{random.randint(0, 999999):06d}"
    return f"{prefix} {digits[:2]} {digits[2:4]} {digits[4:]} {random.choice('ABCD')}"


def sort_code() -> str:
    return f"{random.randint(10, 99)}-{random.randint(10, 99)}-{random.randint(10, 99)}"


def account_number() -> str:
    return f"{random.randint(10000000, 99999999)}"


def member() -> dict:
    return {
        "member_id": f"PG-{random.randint(100000, 999999)}",
        "name": fake.name(),
        "dob": fake.date_of_birth(minimum_age=55, maximum_age=80).isoformat(),
        "nino": nino(),
        "address": fake.address().replace("\n", ", "),
        "sort_code": sort_code(),
        "account_number": account_number(),
        "pot_value_gbp": random.randint(15000, 450000),
    }


def new_doc(title: str) -> Document:
    doc = Document()
    doc.add_paragraph(BANNER)
    doc.add_heading(title, level=1)
    return doc


def member_extract(members):
    """Bulk extract of 25 members: should trigger R2 (10+ NINOs)."""
    path = OUT / "finance" / "member_bank_details_extract.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        f.write(f"# {BANNER}\n")
        writer = csv.DictWriter(f, fieldnames=members[0].keys())
        writer.writeheader()
        writer.writerows(members)


def annual_statement(m):
    """One member statement: should trigger R1 (low volume)."""
    doc = new_doc("PensionGuard Annual Member Statement")
    doc.add_paragraph(f"Member: {m['name']}   Member ID: {m['member_id']}")
    doc.add_paragraph(f"Date of birth: {m['dob']}   National Insurance number: {m['nino']}")
    doc.add_paragraph(f"Address: {m['address']}")
    doc.add_paragraph(f"Pot value at {date.today():%d %B %Y}: £{m['pot_value_gbp']:,}")
    doc.add_paragraph(f"Payments will be made to bank details on file: sort code {m['sort_code']}, "
                      f"account number {m['account_number']}.")
    doc.save(OUT / "member-services" / f"statement_{m['member_id']}.docx")


def transfer_request(m):
    """Transfer with pension scam red flags: for the L1 runbook fraud scenario."""
    doc = new_doc("Pension Transfer Request")
    doc.add_paragraph(f"Member: {m['name']}   NI number: {m['nino']}   Member ID: {m['member_id']}")
    doc.add_paragraph("Receiving scheme: Sunrise Overseas Retirement Plan (not on FCA register)")
    doc.add_paragraph("Reason: introducer offered early release of 25% cash at age 49 and a 'loan' option.")
    doc.add_paragraph("Introducer contact: cold call received 3 weeks ago, pressured to sign quickly.")
    doc.add_paragraph(f"Pay balance of £{m['pot_value_gbp']:,} to sort code {sort_code()}, "
                      f"account number {account_number()}.")
    doc.save(OUT / "pension-transfers" / f"transfer_request_{m['member_id']}.docx")


def expression_of_wish(m):
    """Beneficiary nomination: holds third-party personal data."""
    doc = new_doc("Expression of Wish (Beneficiary Nomination)")
    doc.add_paragraph(f"Member: {m['name']}   NI number: {m['nino']}")
    for rel in ("Spouse", "Child"):
        doc.add_paragraph(f"{rel}: {fake.name()}, DOB {fake.date_of_birth(maximum_age=60).isoformat()}, "
                          f"{fake.address().replace(chr(10), ', ')}, share 50%")
    doc.save(OUT / "member-services" / f"expression_of_wish_{m['member_id']}.docx")


def ill_health_form(m):
    """Special category (health) data: label Highly Confidential - Special Category to test R3."""
    doc = new_doc("Ill-Health Early Retirement Application")
    doc.add_paragraph(f"Member: {m['name']}   NI number: {m['nino']}   DOB: {m['dob']}")
    doc.add_paragraph("Medical condition: fictional chronic condition preventing continued employment.")
    doc.add_paragraph("GP report attached: Dr " + fake.last_name() + ", " + fake.city() + " Medical Practice.")
    doc.save(OUT / "pension-transfers" / f"ill_health_application_{m['member_id']}.docx")


def decoys():
    """Lookalikes that should NOT match: used to measure false positives."""
    doc = new_doc("Team Meeting Notes")
    doc.add_paragraph("Meeting dated 01-02-26. Room booking reference 12-34-56.")
    doc.add_paragraph("Project codes: AB-12-34, release 10-11-12. Printer ID 44556677.")
    doc.add_paragraph("Phone extension list: 0131 496 0000, 0131 496 0123.")
    doc.save(OUT / "decoys" / "meeting_notes.docx")


def main():
    for folder in ("finance", "member-services", "pension-transfers", "decoys"):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
    members = [member() for _ in range(25)]
    member_extract(members)
    for m in members[:5]:
        annual_statement(m)
    transfer_request(members[5])
    expression_of_wish(members[6])
    ill_health_form(members[7])
    decoys()
    print(f"Created synthetic files in {OUT.resolve()}")
    for p in sorted(OUT.rglob("*.*")):
        print(" -", p)


if __name__ == "__main__":
    main()