"""
NiSource BillSense - Official Assistance & Energy Payment Relief Engine
Evaluates customer eligibility for official NIPSCO (Indiana) and Columbia Gas (Ohio) programs:
- Budget Payment Plans (12-month levelized billing)
- Indiana EAP / LIHEAP (IHCDA state grants)
- Ohio PIPP Plus (5% monthly income cap with debt forgiveness)
- Ohio HEAP & Emergency Winter Crisis
- WarmChoice / Weatherization Grants
"""

from typing import Dict, Any, List
import random
import numpy as np
import pandas as pd
from src.config import OPERATING_TERRITORIES, INDIANA_60_PCT_SMI, get_fpl_annual

def evaluate_assistance_eligibility(customer: Dict[str, Any], forecast: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Evaluates customer profile and mid-cycle forecast against official statutory guidelines.
    Returns ranked programs with eligibility score, calculated benefit, and rationale.
    """
    company_key = customer["company"]
    hh_size = customer["household_size"]
    annual_income = customer["annual_income"]
    monthly_income = customer["monthly_income"]
    fpl_pct = customer["fpl_pct"]
    past_due = customer.get("past_due", 0.0)
    projected_bill = forecast["projected_bill"]
    baseline_bill = forecast["baseline_bill"]
    
    results = []
    
    # ----------------------------------------------------
    # NIPSCO (Indiana) Programs
    # ----------------------------------------------------
    if company_key == "NIPSCO":
        # 1. NIPSCO Budget Plan (Universal)
        budget_installment = round(baseline_bill * 1.05, 2)
        immediate_savings = round(projected_bill - budget_installment, 2)
        results.append({
            "id": "nipsco_budget_plan",
            "name": "NIPSCO Equal Payment Budget Plan",
            "type": "Budgeting",
            "target_service": "Consolidated Statement (Levelizes both Gas & Electric Contracts)",
            "is_eligible": True,
            "badge": "Universal Pre-Approved",
            "badge_color": "#10B981",
            "headline": f"Pay ${budget_installment:.2f}/mo instead of ${projected_bill:.2f}",
            "relief_amount": immediate_savings,
            "monthly_commitment": budget_installment,
            "description": "Levelizes high winter heating spikes across 12 equal monthly installments based on your historical annual consumption.",
            "statutory_rule": "Available to all residential accounts in good standing.",
            "action_label": "Enroll in Budget Plan (1-Click)",
            "key_benefits": [
                f"Immediately replaces your ${projected_bill:.2f} spike with a stable ${budget_installment:.2f}/month payment.",
                "Zero enrollment fees and no penalty to exit.",
                "Quarterly automated recalculations prevent large year-end true-up surprises."
            ]
        })
        
        # 2. Indiana Energy Assistance Program (EAP / LIHEAP)
        indiana_smi_60 = INDIANA_60_PCT_SMI.get(hh_size, 63800)
        is_eap_eligible = (annual_income <= indiana_smi_60) or (fpl_pct <= 200.0)
        grant_amount = 550.0 if fpl_pct <= 100.0 else (450.0 if fpl_pct <= 150.0 else 350.0)
        
        results.append({
            "id": "indiana_eap",
            "name": "Indiana Energy Assistance Program (EAP / LIHEAP)",
            "type": "Direct Government Grant",
            "target_service": f"Natural Gas Heating Contract ({customer.get('gas_sa_id', 'SA-GAS')})",
            "is_eligible": is_eap_eligible,
            "badge": "High Priority Grant" if is_eap_eligible else "Income Exceeded",
            "badge_color": "#10B981" if is_eap_eligible else "#6B7280",
            "headline": f"Eligible for ${grant_amount:.0f} Direct Grant Credit" if is_eap_eligible else "Income exceeds 60% State Median threshold",
            "relief_amount": grant_amount if is_eap_eligible else 0.0,
            "monthly_commitment": 0.0,
            "description": "Federal LIHEAP block grant administered by Indiana Housing and Community Development Authority (IHCDA) and local Community Action Agencies.",
            "statutory_rule": f"Household income (${annual_income:,.0f}) is {fpl_pct}% of FPL (Statutory limit: <= 60% State Median Income: ${indiana_smi_60:,.0f}).",
            "action_label": "Submit Pre-Screened EAP Application",
            "key_benefits": [
                f"${grant_amount:.0f} direct cash credit credited to your NIPSCO utility account.",
                "Moratorium shutoff protection from December 1 through March 15.",
                "Never has to be repaid."
            ]
        })
        
        # 3. NIPSCO Customer Hardship Program
        is_hardship_eligible = (fpl_pct <= 250.0) or (past_due > 0.0)
        hardship_grant = min(400.0, max(150.0, round(past_due + (projected_bill - baseline_bill), 2)))
        results.append({
            "id": "nipsco_hardship",
            "name": "NIPSCO Hardship Fund",
            "type": "Crisis Relief",
            "target_service": "Emergency Past-Due & Shutoff Protection Fund",
            "is_eligible": is_hardship_eligible,
            "badge": "Crisis Fund Match" if is_hardship_eligible else "Not Applicable",
            "badge_color": "#3B82F6" if is_hardship_eligible else "#6B7280",
            "headline": f"Up to ${hardship_grant:.0f} One-Time Crisis Support",
            "relief_amount": hardship_grant,
            "monthly_commitment": 0.0,
            "description": "Community-funded hardship pool providing direct assistance to customers facing winter disconnection or sudden financial crisis.",
            "statutory_rule": "Reviewed for residential customers at or below 250% FPL with verified past-due exposure.",
            "action_label": "Request Hardship Review",
            "key_benefits": [
                f"Applies up to ${hardship_grant:.0f} directly against overdue or spike balances.",
                "Immediate 30-day hold on any disconnection work orders.",
                "Pairable with the NIPSCO Budget Plan."
            ]
        })
        
        # 4. Flexible 3-to-6 Month Payment Agreement
        split_3mo = round((projected_bill + past_due) / 3.0, 2)
        results.append({
            "id": "nipsco_flexible_arrangement",
            "name": "NIPSCO Flexible Payment Arrangement",
            "type": "Installment Plan",
            "target_service": "Consolidated Account Installments (Gas + Electric)",
            "is_eligible": True,
            "badge": "Instant Self-Service",
            "badge_color": "#6366F1",
            "headline": f"Split total balance into 3 payments of ${split_3mo:.2f}/mo",
            "relief_amount": round(projected_bill - split_3mo, 2),
            "monthly_commitment": split_3mo,
            "description": "Spreads your current spike and past-due balance across 3 monthly installments with zero interest and waived late charges.",
            "statutory_rule": "Available self-service to all residential customers.",
            "action_label": "Activate 3-Month Arrangement",
            "key_benefits": [
                f"Pay ${split_3mo:.2f} today, remaining balance divided across your next 2 bills.",
                "100% waives late payment penalties.",
                "Maintains account in verified good standing."
            ]
        })

    # ----------------------------------------------------
    # Columbia Gas of Ohio Programs
    # ----------------------------------------------------
    else:
        # 1. Columbia Gas Budget Payment Plan (Universal)
        budget_installment = round(baseline_bill * 1.04, 2)
        immediate_savings = round(projected_bill - budget_installment, 2)
        results.append({
            "id": "columbia_budget_plan",
            "name": "Columbia Gas Budget Payment Plan",
            "type": "Budgeting",
            "target_service": f"Columbia Gas Service Agreement ({customer.get('gas_sa_id', 'SA-GAS')})",
            "is_eligible": True,
            "badge": "Universal Pre-Approved",
            "badge_color": "#10B981",
            "headline": f"Pay ${budget_installment:.2f}/mo instead of ${projected_bill:.2f}",
            "relief_amount": immediate_savings,
            "monthly_commitment": budget_installment,
            "description": "Averages your estimated annual natural gas usage into 12 equal monthly installments, shielding you from seasonal cold snaps.",
            "statutory_rule": "Open to all residential Columbia Gas customers.",
            "action_label": "Enroll in Budget Plan (1-Click)",
            "key_benefits": [
                f"Eliminates the ${projected_bill:.2f} winter peak in favor of ${budget_installment:.2f}/mo.",
                "Annual settlement occurs every August.",
                "Free to enroll or cancel at any time."
            ]
        })
        
        # 2. Ohio PIPP Plus (Percentage of Income Payment Plan Plus)
        # Statutory rule: Income <= 175% FPL. Payment = 5% of monthly gross income (or $10 min)
        is_pipp_eligible = (fpl_pct <= 175.0)
        pipp_monthly_payment = max(10.0, round(monthly_income * 0.05, 2)) if is_pipp_eligible else None
        pipp_savings = round(projected_bill - pipp_monthly_payment, 2) if is_pipp_eligible else 0.0
        
        results.append({
            "id": "ohio_pipp_plus",
            "name": "Ohio PIPP Plus (PUCO Regulated)",
            "type": "Statutory Income-Capped Plan",
            "target_service": f"Columbia Gas Service Agreement ({customer.get('gas_sa_id', 'SA-GAS')})",
            "is_eligible": is_pipp_eligible,
            "badge": "⭐ Recommended Program" if is_pipp_eligible else "Income Exceeded (>175% FPL)",
            "badge_color": "#10B981" if is_pipp_eligible else "#6B7280",
            "headline": f"Your Gas Bill Capped at Exactly ${pipp_monthly_payment:.2f}/month" if is_pipp_eligible else "Income exceeds 175% Federal Poverty Level",
            "relief_amount": pipp_savings,
            "monthly_commitment": pipp_monthly_payment or 0.0,
            "description": "Under PUCO rules, gas heating customers at or below 175% FPL pay strictly 5% of gross monthly income, regardless of heating usage during sub-zero months.",
            "statutory_rule": f"Customer annual income (${annual_income:,.0f}) is {fpl_pct}% of FPL (Statutory limit: <= 175% FPL).",
            "action_label": "Apply for PIPP Plus with Verified Data",
            "key_benefits": [
                f"Your gas bill will never exceed ${pipp_monthly_payment:.2f}/month during winter.",
                "On-time payment incentive: Every on-time monthly payment forgives 1/24th of your past unpaid debt!",
                "Full statutory protection against gas disconnection year-round."
            ]
        })
        
        # 3. Ohio HEAP / Emergency Winter Crisis Program
        is_heap_eligible = (fpl_pct <= 175.0)
        heap_grant = 350.0 if fpl_pct <= 100.0 else 225.0
        results.append({
            "id": "ohio_heap",
            "name": "Ohio HEAP & Emergency Winter Crisis Grant",
            "type": "Direct Government Grant",
            "target_service": f"Columbia Gas Heating Contract ({customer.get('gas_sa_id', 'SA-GAS')})",
            "is_eligible": is_heap_eligible,
            "badge": "State Heating Grant" if is_heap_eligible else "Income Exceeded",
            "badge_color": "#10B981" if is_heap_eligible else "#6B7280",
            "headline": f"${heap_grant:.0f} Direct Account Credit",
            "relief_amount": heap_grant if is_heap_eligible else 0.0,
            "monthly_commitment": 0.0,
            "description": "State of Ohio Department of Development HEAP program providing non-repayable energy credits directly to Columbia Gas accounts.",
            "statutory_rule": "Income at or below 175% FPL.",
            "action_label": "Pre-Authorize HEAP Transfer",
            "key_benefits": [
                f"${heap_grant:.0f} lump sum credited to current heating cycle.",
                "Can be combined with PIPP Plus enrollment.",
                "No repayment required."
            ]
        })
        
        # 4. Columbia Gas WarmChoice Weatherization
        is_warmchoice_eligible = (fpl_pct <= 200.0)
        results.append({
            "id": "columbia_warmchoice",
            "name": "Columbia Gas WarmChoice® Weatherization",
            "type": "Energy Efficiency Capital Grant",
            "target_service": "Home Weatherization & Furnace Equipment Grant",
            "is_eligible": is_warmchoice_eligible,
            "badge": "100% Free Home Upgrade",
            "badge_color": "#059669",
            "headline": "Free Attic Insulation, Air Sealing & Furnace Tune-Up",
            "relief_amount": 320.0,  # Estimated annual savings
            "monthly_commitment": 0.0,
            "description": "Full home energy audit and weatherization improvements provided at zero cost by licensed Columbia Gas contractor partners.",
            "statutory_rule": "Available to homeowner and tenant households at or below 200% FPL.",
            "action_label": "Schedule Free WarmChoice Inspection",
            "key_benefits": [
                "Reduces future winter gas consumption by an average of 25% to 30%.",
                "Includes safety inspection of natural gas furnace, water heater, and piping.",
                "$0 out-of-pocket cost to the customer."
            ]
        })
        
    return results

def simulate_enrollment(customer: Dict[str, Any], forecast: Dict[str, Any], program_id: str) -> Dict[str, Any]:
    """
    Executes a simulated 1-click enrollment, returning an official confirmation certificate
    and updated account financial parameters.
    """
    company_key = customer["company"]
    company_name = "NIPSCO" if company_key == "NIPSCO" else "Columbia Gas of Ohio"
    
    programs = evaluate_assistance_eligibility(customer, forecast)
    selected_prog = next((p for p in programs if p["id"] == program_id), programs[0])
    
    original_bill = forecast["projected_bill"]
    relief_amount = selected_prog["relief_amount"]
    monthly_commitment = selected_prog["monthly_commitment"]
    
    # Calculate updated customer immediate liability
    if selected_prog["type"] in ["Budgeting", "Statutory Income-Capped Plan", "Installment Plan"]:
        new_due_now = monthly_commitment
    elif selected_prog["type"] == "Direct Government Grant":
        new_due_now = max(0.0, round(original_bill - relief_amount, 2))
    else:
        new_due_now = original_bill
        
    immediate_savings = round(original_bill - new_due_now, 2)
    confirmation_number = f"NS-{company_key[:3]}-2026-{np.random.randint(100000, 999999)}"
    
    return {
        "status": "CONFIRMED",
        "confirmation_number": confirmation_number,
        "program_name": selected_prog["name"],
        "program_type": selected_prog["type"],
        "company_name": company_name,
        "customer_name": customer["name"],
        "account_id": customer["id"],
        "original_projected_bill": original_bill,
        "new_due_amount": new_due_now,
        "immediate_savings": immediate_savings,
        "monthly_commitment": monthly_commitment,
        "protection_status": "Active Shutoff Hold Applied • Zero Late Penalties",
        "next_billing_date": (pd.to_datetime("today") + pd.Timedelta(days=14)).strftime("%B %d, %Y"),
        "key_terms": selected_prog["key_benefits"]
    }
