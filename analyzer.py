import numpy as np
import pandas as pd
from utils import filter_model_params

class HouseDecisionModel:
    def __init__(self, price, rent_monthly, down_payment_pct, mortgage_rate, risk_free_rate, mortgage_years, phi, inflation_rate=0.0):
        self.P0 = price
        self.rent_monthly = rent_monthly
        self.rent_annual = rent_monthly * 12
        self.theta = down_payment_pct
        self.r = mortgage_rate
        self.rf = risk_free_rate
        self.n = mortgage_years
        self.phi = phi  # Holding period ratio (0.1 to 1.0)
        self.h = int(phi * mortgage_years)  # Actual holding years
        self.inflation = inflation_rate
        
        # Derived parameters
        self.alpha = self.rent_annual / self.P0
        self.loan_principal = self.P0 * (1 - self.theta)
        
        # Real rates (Fisher equation)
        self.rf_real = (1 + self.rf) / (1 + self.inflation) - 1
        self.r_real = (1 + self.r) / (1 + self.inflation) - 1

    def calculate_monthly_payment(self):
        """Calculate monthly mortgage payment (standard formula)."""
        if self.r == 0:
            return self.loan_principal / (self.n * 12)
        
        k = self.r / 12
        T = self.n * 12
        return self.loan_principal * (k * (1 + k)**T) / ((1 + k)**T - 1)

    def calculate_g(self):
        """Calculate the annual mortgage cost ratio (g)."""
        monthly_payment = self.calculate_monthly_payment()
        return (monthly_payment * 12) / self.P0

    def calculate_remaining_loan(self, year):
        """Calculate remaining loan balance after 'year' years."""
        if year >= self.n:
            return 0.0
        
        k = self.r / 12
        T = self.n * 12
        t_paid = year * 12
        
        # Remaining Balance Formula
        # B = L * [(1+k)^T - (1+k)^t] / [(1+k)^T - 1]
        balance = self.loan_principal * ((1 + k)**T - (1 + k)**t_paid) / ((1 + k)**T - 1)
        return balance

    def calculate_beta_star(self):
        """
        Calculate Beta Star using the complete 4-term formula.
        
        Formula:
        Beta* = Term1 (Opportunity Cost of Down Payment) 
              + Term2 (Cash Flow Difference) 
              + Term3 (Remaining Loan)
              + Term4 (Subsequent Rent Cost)
        
        The 4th term represents the rent cost from year H to N after selling the house.
        This is crucial when comparing wealth at year N (mortgage term end).
        """
        # Use Real Rates for discounting if inflation is present
        rf_calc = self.rf_real
        
        # Term 1: Opportunity Cost of Down Payment
        # Future Value of Down Payment at year H
        term1 = self.theta * (1 + rf_calc)**self.h
        
        # Term 2: Accumulated Difference in Cash Flows (Mortgage - Rent)
        # We calculate the Future Value of an Annuity
        g = self.calculate_g()
        
        # Note: g is based on nominal mortgage, alpha is based on initial rent.
        # With inflation:
        # - Mortgage is fixed in nominal terms -> Real burden decreases.
        # - Rent grows with inflation -> Real burden is constant (assuming rent grows at inflation).
        
        # To be precise, we simulate the cash flows year by year for Term 2 if there is inflation
        # For the closed-form formula, we assume:
        # - Real Mortgage Payment decreases
        # - Real Rent is constant (alpha)
        
        if self.inflation == 0:
            # Cash flow accumulated to year H, then compounded to year N
            diff = g - self.alpha
            if rf_calc == 0:
                A_h = self.h
            else:
                A_h = (1 - (1 + rf_calc)**(-self.h)) / rf_calc
            # Compound from year H to year N
            compound_factor = (1 + rf_calc)**(self.n - self.h)
            term2 = diff * A_h * compound_factor
        else:
            # Complex case: Sum of (Real_Mortgage_t - Real_Rent_t) * FV_Factor
            # It's easier to sum it up numerically for the formula approximation
            term2 = 0
            monthly_payment = self.calculate_monthly_payment()
            annual_mortgage_nominal = monthly_payment * 12
            annual_rent_nominal = self.rent_annual # Starts at year 1
            
            for t in range(1, self.h + 1):
                # Real values at year t
                real_mortgage = annual_mortgage_nominal / ((1 + self.inflation)**t)
                real_rent = annual_rent_nominal # Assuming rent grows with inflation, Real Rent is constant? 
                # Actually, let's stick to the definition: alpha is constant ratio.
                # If rent grows with inflation, Real Rent = Initial Rent = alpha * P0.
                
                real_diff = (real_mortgage / self.P0) - self.alpha
                
                # Future value at year H
                fv_factor = (1 + rf_calc)**(self.h - t)
                term2 += real_diff * fv_factor

        # Term 3: Remaining Loan Ratio (Real Value)
        remaining_loan_nominal = self.calculate_remaining_loan(self.h)
        remaining_loan_real = remaining_loan_nominal / ((1 + self.inflation)**self.h)
        term3 = remaining_loan_real / self.P0
        
        # Term 4: Subsequent Rent Cost (after selling at year H)
        # Need to rent from year H+1 to year N
        # This is the PV of rent payments from year H+1 to N, evaluated at year H
        remaining_years = self.n - self.h
        if remaining_years > 0:
            if rf_calc == 0:
                A_remaining = remaining_years
            else:
                # Present Value annuity factor for remaining years
                A_remaining = (1 - (1 + rf_calc)**(-remaining_years)) / rf_calc
            term4 = self.alpha * A_remaining
        else:
            term4 = 0
        
        return term1 + term2 + term3 + term4

    def simulate_cash_flows(self):
        """
        Simulate year-by-year wealth for Buy vs Rent strategies.
        Returns a DataFrame with the simulation results.
        """
        # Initial State
        wealth_rent = self.P0 * self.theta # Initial capital
        wealth_buy = 0 # House equity is not liquid cash yet
        
        data = []
        
        monthly_payment = self.calculate_monthly_payment()
        current_rent_annual = self.rent_annual
        
        # Lists to store history for plotting
        wealth_rent_history = [wealth_rent]
        wealth_buy_history = [self.P0 * self.theta] # At t=0, value is down payment
        
        for t in range(1, self.h + 1):
            # 1. Rent Strategy
            # Investment return on the pot
            wealth_rent = wealth_rent * (1 + self.rf)
            
            # Cash Flow Adjustment:
            # Buyer pays 'monthly_payment * 12'. Renter pays 'current_rent_annual'.
            # The difference (Mortgage - Rent) is added to Renter's wealth (if positive) 
            # or subtracted (if negative).
            # This ensures we compare the same total cash outflow capacity.
            
            cash_flow_diff = (monthly_payment * 12) - current_rent_annual
            wealth_rent += cash_flow_diff
            
            # 2. Buy Strategy
            # Pay mortgage (Principal + Interest)
            # Opportunity cost is implicitly handled because we don't have the capital to invest
            # We just track the cash flows? No, we need to track "Net Worth".
            
            # Let's track "Net Worth" assuming House Price is constant (Beta=1) for now
            # We will solve for Beta* later.
            
            # Update Rent for next year
            current_rent_annual *= (1 + self.inflation)
            
            # Record data
            remaining_loan = self.calculate_remaining_loan(t)
            
            # For the simulation to find Beta*, we need to know the Target Wealth.
            # Wealth_Rent is purely financial.
            # Wealth_Buy = House_Value - Remaining_Loan.
            
            data.append({
                "Year": t,
                "Wealth_Rent": wealth_rent,
                "Remaining_Loan": remaining_loan,
                "Rent_Paid": current_rent_annual / (1 + self.inflation), # Previous year's rent
                "Mortgage_Paid": monthly_payment * 12
            })

        df = pd.DataFrame(data)
        
        # Calculate Beta* from simulation
        # Wealth_Rent_Final = Wealth_Buy_Final
        # Wealth_Rent_Final = (Beta* * P0) - Remaining_Loan_Final
        # Beta* * P0 = Wealth_Rent_Final + Remaining_Loan_Final
        # Beta* = (Wealth_Rent_Final + Remaining_Loan_Final) / P0
        
        final_wealth_rent = df.iloc[-1]["Wealth_Rent"]
        final_loan = df.iloc[-1]["Remaining_Loan"]
        
        beta_star_sim = (final_wealth_rent + final_loan) / self.P0
        
        return beta_star_sim, df

def reverse_calculate(target_beta, fixed_params, solve_for):
    """
    Reverse calculation: given a target β*, find the required value of a parameter.
    
    Args:
        target_beta: Target β* value
        fixed_params: Dictionary of fixed parameters
        solve_for: Parameter to solve for ('phi', 'mortgage_rate', 'risk_free_rate', 'alpha', 'theta', 'inflation_rate')
    
    Returns:
        Required value of the parameter to achieve target_beta
    """
    from scipy.optimize import fsolve, brentq
    
    # Define ranges for different parameters
    param_ranges = {
        'phi': (0.1, 1.0),
        'mortgage_rate': (0.01, 0.10),
        'risk_free_rate': (0.0, 0.10),
        'alpha': (0.001, 0.10),
        'theta': (0.10, 0.70),
        'inflation_rate': (0.0, 0.10)
    }
    
    if solve_for not in param_ranges:
        raise ValueError(f"Cannot solve for parameter: {solve_for}")
    
    def equation(x):
        """Equation to solve: beta_star(x) - target_beta = 0"""
        params = fixed_params.copy()
        
        if solve_for == 'phi':
            params['phi'] = x
        elif solve_for == 'alpha':
            # alpha = annual_rent / price
            params['rent_monthly'] = (x * params['price']) / 12
        elif solve_for == 'theta':
            params['down_payment_pct'] = x
        elif solve_for in ['mortgage_rate', 'risk_free_rate', 'inflation_rate']:
            params[solve_for] = x
        
        try:
            model = HouseDecisionModel(**filter_model_params(params))
            return model.calculate_beta_star() - target_beta
        except Exception as e:
            # Return large value if calculation fails
            return 1e6
    
    # Try to find a solution using Brent's method (more robust)
    try:
        x_min, x_max = param_ranges[solve_for]
        
        # Check if solution exists in range
        y_min = equation(x_min)
        y_max = equation(x_max)
        
        if y_min * y_max > 0:
            # No sign change, solution may not exist in range
            # Try fsolve with initial guess in the middle
            initial_guess = (x_min + x_max) / 2
            result = fsolve(equation, initial_guess)[0]
            
            # Verify solution
            if abs(equation(result)) < 0.01 and x_min <= result <= x_max:
                return result
            else:
                return None  # No valid solution found
        else:
            # Use Brent's method
            result = brentq(equation, x_min, x_max)
            return result
            
    except Exception as e:
        # If numerical solution fails, return None
        print(f"Reverse calculation failed: {e}")
        return None


def scenario_analysis(base_params, vary_param, param_range):
    """
    Perform scenario analysis by varying one parameter across a range.
    
    Args:
        base_params: Dictionary of base parameters
        vary_param: Parameter to vary
        param_range: List or array of values to test
    
    Returns:
        List of (param_value, beta_star) tuples
    """
    results = []
    
    for val in param_range:
        params = base_params.copy()
        
        if vary_param == 'phi':
            params['phi'] = val
        elif vary_param == 'alpha':
            params['rent_monthly'] = (val * params['price']) / 12
        elif vary_param == 'theta':
            params['down_payment_pct'] = val
        elif vary_param in ['mortgage_rate', 'risk_free_rate', 'inflation_rate']:
            params[vary_param] = val
        
        model = HouseDecisionModel(**filter_model_params(params))
        beta = model.calculate_beta_star()
        results.append((val, beta))
    
    return results


def run_analysis(params):
    model = HouseDecisionModel(
        price=params['price'],
        rent_monthly=params['rent_monthly'],
        down_payment_pct=params['down_payment_pct'],
        mortgage_rate=params['mortgage_rate'],
        risk_free_rate=params['risk_free_rate'],
        mortgage_years=params['mortgage_years'],
        phi=params.get('phi', params.get('holding_years', 10) / params['mortgage_years']),
        inflation_rate=params.get('inflation_rate', 0.0)
    )
    
    beta_star_formula = model.calculate_beta_star()
    beta_star_sim, df_sim = model.simulate_cash_flows()
    
    return {
        "beta_star_formula": beta_star_formula,
        "beta_star_sim": beta_star_sim,
        "simulation_data": df_sim,
        "model": model
    }
