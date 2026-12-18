"""
Corporate Payroll Tax Estimator - Web Version
Brainware University | B.Tech CSE (AI) | Lab Project

Run:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000
"""

from flask import Flask, render_template, request

app = Flask(__name__)

# Tax rules are kept in one place so they are easy to update.
STANDARD_DEDUCTION = 75000
REBATE_LIMIT = 1200000
CESS_RATE = 0.04

SLAB_1 = 400000
SLAB_2 = 800000
SLAB_3 = 1200000
SLAB_4 = 1600000
SLAB_5 = 2000000
SLAB_6 = 2400000


def format_inr(amount):
    """Format a number using the Indian numbering system."""
    number = int(round(amount))
    sign = "-" if number < 0 else ""
    digits = str(abs(number))
    if len(digits) <= 3:
        return f"₹{sign}{digits}"
    last_three, rest = digits[-3:], digits[:-3]
    groups = []
    while len(rest) > 2:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.insert(0, rest)
    return f"₹{sign}{','.join(groups)},{last_three}"


def calculate_slab_tax(taxable_income):
    """Calculate progressive tax using the configured tax brackets."""
    if taxable_income <= SLAB_1:
        return 0
    if taxable_income <= SLAB_2:
        return (taxable_income - SLAB_1) * 0.05
    if taxable_income <= SLAB_3:
        return 20000 + (taxable_income - SLAB_2) * 0.10
    if taxable_income <= SLAB_4:
        return 60000 + (taxable_income - SLAB_3) * 0.15
    if taxable_income <= SLAB_5:
        return 120000 + (taxable_income - SLAB_4) * 0.20
    if taxable_income <= SLAB_6:
        return 200000 + (taxable_income - SLAB_5) * 0.25
    return 300000 + (taxable_income - SLAB_6) * 0.30


def estimate_tax(gross_annual_salary):
    """Return each stage of the payroll tax estimate."""
    deduction = min(STANDARD_DEDUCTION, gross_annual_salary)
    taxable_income = gross_annual_salary - deduction
    slab_tax = calculate_slab_tax(taxable_income)

    relief = 0
    if taxable_income <= REBATE_LIMIT:
        relief = slab_tax
    else:
        extra_income = taxable_income - REBATE_LIMIT
        if slab_tax > extra_income:
            relief = slab_tax - extra_income

    tax_after_relief = slab_tax - relief
    cess = tax_after_relief * CESS_RATE
    total_tax = round(tax_after_relief + cess)
    net_annual = gross_annual_salary - total_tax

    return {
        "gross": gross_annual_salary,
        "deduction": deduction,
        "taxable": taxable_income,
        "slab_tax": slab_tax,
        "relief": relief,
        "cess": cess,
        "total_tax": total_tax,
        "net_annual": net_annual,
        "net_monthly": net_annual / 12,
        "effective_rate": (total_tax / gross_annual_salary * 100)
            if gross_annual_salary > 0 else 0,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    employee_name = ""
    salary_input = ""
    salary_type = "annual"
    error = None

    if request.method == "POST":
        employee_name = request.form.get("employee_name", "").strip() or "Employee"
        salary_input = request.form.get("salary", "").strip()
        salary_type = request.form.get("salary_type", "annual")

        try:
            amount = float(salary_input.replace(",", "").replace("₹", "").strip())
            if amount <= 0:
                raise ValueError
            annual_salary = amount * 12 if salary_type == "monthly" else amount
            result = estimate_tax(annual_salary)
        except (ValueError, TypeError):
            error = "Enter a valid salary amount greater than zero."

    return render_template(
        "index.html",
        result=result,
        employee_name=employee_name,
        salary_input=salary_input,
        salary_type=salary_type,
        error=error,
        format_inr=format_inr,
    )


if __name__ == "__main__":
    app.run(debug=True)
