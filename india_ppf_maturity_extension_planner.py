"""India PPF Maturity & Extension Planner (estimate, not financial advice)."""
from dataclasses import dataclass

PPF_RATE = 0.071          # 7.1% p.a. (recent rate; government revises quarterly)
MAX_YEARLY_DEPOSIT = 150000
MIN_YEARLY_DEPOSIT = 500
MATURITY_YEARS = 15
EXTENSION_BLOCK = 5

@dataclass
class PPFResult:
    years: int
    deposits: float
    interest: float
    balance: float

def validate_deposit(yearly):
    if yearly < MIN_YEARLY_DEPOSIT:
        return "Below Rs 500 minimum - account may become inactive."
    if yearly > MAX_YEARLY_DEPOSIT:
        return "Above Rs 1.5 lakh cap - excess earns no interest."
    return "Within PPF limits."

def project(yearly_deposit, years, rate=PPF_RATE, opening=0.0):
    """Deposit assumed at start of each year (April) for max interest."""
    balance, deposits = opening, 0.0
    rows = []
    for year in range(1, years + 1):
        deposit = min(yearly_deposit, MAX_YEARLY_DEPOSIT)
        balance += deposit
        deposits += deposit
        interest = balance * rate
        balance += interest
        rows.append((year, deposit, interest, balance))
    return rows, PPFResult(years, deposits, balance - deposits - opening, balance)

def extension(balance_at_maturity, yearly_deposit, blocks=2, rate=PPF_RATE):
    """Each extension block is 5 years; deposit may be zero."""
    results = []
    balance = balance_at_maturity
    for block in range(1, blocks + 1):
        _, res = project(yearly_deposit, EXTENSION_BLOCK, rate, opening=balance)
        balance = res.balance
        results.append((block, res))
    return results

def max_withdrawal_during_extension(balance_at_block_start):
    """With deposits: up to 60% of balance at start of the block over 5 years."""
    return balance_at_block_start * 0.60

def tax_note():
    return "PPF is EEE: deposits (80C), interest and maturity are tax-exempt."

def compare_deposit_months(yearly_deposit, rate=PPF_RATE):
    """April deposit earns a full year; monthly deposits earn less."""
    april_balance = yearly_deposit * (1 + rate)
    monthly = yearly_deposit / 12
    balance = 0.0
    for _ in range(12):
        balance = (balance + monthly) * (1 + rate / 12)
    return april_balance, balance

def main():
    print("=== India PPF Maturity & Extension Planner (estimate) ===")
    yearly = 150000
    print(f"Yearly deposit Rs {yearly:,} at {PPF_RATE*100:.1f}% - {validate_deposit(yearly)}")
    rows, maturity = project(yearly, MATURITY_YEARS)
    print("\nYear  Deposit      Interest     Balance")
    for year, dep, interest, bal in rows:
        if year in (1, 5, 10, 15):
            print(f"{year:4d}  Rs {dep:>9,.0f}  Rs {interest:>10,.0f}  Rs {bal:>12,.0f}")
    print(f"\nAt 15-year maturity: deposits Rs {maturity.deposits:,.0f}, "
          f"interest Rs {maturity.interest:,.0f}, balance Rs {maturity.balance:,.0f}")
    print("\nExtension options (5-year blocks):")
    for label, dep in [("Extend WITH Rs 1.5L/yr", 150000), ("Extend WITHOUT deposits", 0)]:
        for block, res in extension(maturity.balance, dep, blocks=2):
            print(f"  {label}, block {block} (year {15 + block*5}): Rs {res.balance:,.0f}")
    print(f"\nMax withdrawal in first extension block (with deposits): "
          f"Rs {max_withdrawal_during_extension(maturity.balance):,.0f} over 5 years")
    april, monthly = compare_deposit_months(yearly)
    print(f"One year of Rs {yearly:,}: April lump sum -> Rs {april:,.0f}, "
          f"monthly deposits -> Rs {monthly:,.0f} (April wins by Rs {april-monthly:,.0f})")
    for amount in (500, 50000, 100000, 150000):
        _, res = project(amount, MATURITY_YEARS)
        print(f"  Rs {amount:>7,}/yr for 15 yrs -> Rs {res.balance:>12,.0f}")
    print(tax_note())
    print("Note: estimate only; PPF rate is revised by the government.")

if __name__ == "__main__":
    main()

def loan_against_ppf(balance, year):
    """Loan available roughly between year 3 and 6, up to 25% of balance."""
    if 3 <= year <= 6:
        return balance * 0.25
    return 0.0

def partial_withdrawal(balance_two_years_ago):
    """From year 7, one withdrawal a year up to 50% of older balance."""
    return balance_two_years_ago * 0.50

def extra_demo():
    rows, maturity = project(150000, MATURITY_YEARS)
    print("\nExtra checks:")
    print(f"  Loan eligibility at year 5 balance: Rs {loan_against_ppf(rows[4][3], 5):,.0f}")
    print(f"  Partial withdrawal cap (year 10 vs year 8 balance): Rs {partial_withdrawal(rows[7][3]):,.0f}")
    print(f"  Interest share of maturity: {maturity.interest / maturity.balance * 100:.1f}%")

if __name__ == "__main__":
    extra_demo()
