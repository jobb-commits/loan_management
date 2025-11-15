# Simple rule-based loan approval expert system with forward chaining

def ask_int(prompt, min_val=None, max_val=None):
    while True:
        try:
            v = int(input(prompt).strip())
            if min_val is not None and v < min_val:
                print(f"Enter a value >= {min_val}.")
                continue
            if max_val is not None and v > max_val:
                print(f"Enter a value <= {max_val}.")
                continue
            return v
        except ValueError:
            print("Please enter an integer.")

def ask_choice(prompt, choices):
    choices_str = "/".join(choices)
    while True:
        v = input(f"{prompt} ({choices_str}): ").strip().lower()
        if v in choices:
            return v
        print(f"Choose one of: {choices_str}")

# Knowledge representation
def collect_facts():
    facts = {}
    print(" Applicant Information")
    facts['income'] = ask_int("Monthly income (KES): ", min_val=0)
    facts['credit_score'] = ask_int("Credit score (300-850): ", min_val=300, max_val=850)
    facts['existing_debt'] = ask_int("Existing monthly debt obligations (KES): ", min_val=0)
    facts['employment_years'] = ask_int("Years at current job: ", min_val=0)
    facts['collateral'] = ask_choice("Has collateral? yes/no", ['yes','no']) == 'yes'
    facts['loan_amount'] = ask_int("Requested loan amount (KES): ", min_val=0)
    return facts

# Rule format

def rule_high_income_good_credit(facts, conclusions, trace):
    # Rule: if high income and excellent credit -> approve
    if facts['income'] >= 100000 and facts['credit_score'] >= 750:
        conclusions['decision'] = 'Approved'
        conclusions.setdefault('reasons', []).append("High income and excellent credit score")
        trace.append("Rule 'high_income_good_credit' fired.")

def rule_moderate_income_fair_credit_conditions(facts, conclusions, trace):
    # If moderate income and fair credit and low debt -> approved with conditions
    debt_ratio = (facts['existing_debt'] / max(1, facts['income']))
    if facts['income'] >= 50000 and facts['credit_score'] >= 650 and debt_ratio < 0.4:
        if conclusions.get('decision') is None:
            conclusions['decision'] = 'Approved with conditions'
            conclusions.setdefault('reasons', []).append("Moderate income, fair credit, and manageable debt ratio")
            trace.append("Rule 'moderate_income_fair_credit_conditions' fired.")

def rule_low_credit_but_collateral(facts, conclusions, trace):
    # If low credit but has collateral and stable employment -> approved with collateral condition
    if facts['credit_score'] < 600 and facts['collateral'] and facts['employment_years'] >= 2:
        if conclusions.get('decision') is None:
            conclusions['decision'] = 'Approved with collateral'
            conclusions.setdefault('reasons', []).append("Low credit but acceptable collateral and stable employment")
            trace.append("Rule 'low_credit_but_collateral' fired.")

def rule_high_loan_too_high(facts, conclusions, trace):
    # If requested loan is more than 10x monthly income -> reject
    if facts['loan_amount'] > 10 * facts['income']:
        conclusions['decision'] = 'Rejected'
        conclusions.setdefault('reasons', []).append("Requested loan exceeds 10x monthly income (too risky)")
        trace.append("Rule 'high_loan_too_high' fired.")

def rule_high_debt_reject(facts, conclusions, trace):
    # If debt-to-income > 0.6 -> reject
    debt_ratio = (facts['existing_debt'] / max(1, facts['income']))
    if debt_ratio > 0.6:
        conclusions['decision'] = 'Rejected'
        conclusions.setdefault('reasons', []).append("High existing debt relative to income")
        trace.append("Rule 'high_debt_reject' fired.")

def rule_excellent_credit_small_loan(facts, conclusions, trace):
    # If excellent credit and loan small (<= 2x income) -> fast approval
    if facts['credit_score'] >= 700 and facts['loan_amount'] <= 2 * facts['income']:
        if conclusions.get('decision') is None:
            conclusions['decision'] = 'Approved - Fast Track'
            conclusions.setdefault('reasons', []).append("Excellent credit and small loan relative to income")
            trace.append("Rule 'excellent_credit_small_loan' fired.")

# Put rules in an ordered list (forward chaining will iterate repeatedly until no new info)
RULES = [
    ('high_income_good_credit', rule_high_income_good_credit),
    ('moderate_income_fair_credit', rule_moderate_income_fair_credit_conditions),
    ('low_credit_but_collateral', rule_low_credit_but_collateral),
    ('high_loan_too_high', rule_high_loan_too_high),
    ('high_debt_reject', rule_high_debt_reject),
    ('excellent_credit_small_loan', rule_excellent_credit_small_loan),
]

def forward_chain(facts):
    conclusions = {}        # holds decision and reasons
    trace = []              # explanation trace: which rules fired in what order
    changed = True
    # Simple forward chaining: repeatedly try all rules until no change in conclusions
    while changed:
        changed = False
        before = conclusions.copy()
        for name, rule_fn in RULES:
            # Each rule can set conclusions and append explanation to trace
            rule_fn(facts, conclusions, trace)
        if conclusions != before:
            changed = True
    return conclusions, trace

def explain(conclusions, trace):
    print("\n---- Explanation Trace ----")
    if not trace:
        print("No rules fired.")
    else:
        for i, t in enumerate(trace, 1):
            print(f"{i}. {t}")
    print("\n---- Final Decision & Reasons ----")
    if 'decision' in conclusions:
        print(f"Decision: {conclusions['decision']}")
        for r in conclusions.get('reasons', []):
            print(f" - {r}")
    else:
        print("Decision: Unable to decide. Needs human review.")

def main():
    facts = collect_facts()
    conclusions, trace = forward_chain(facts)
    explain(conclusions, trace)

if __name__ == "__main__":
    main()
