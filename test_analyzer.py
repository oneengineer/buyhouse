from analyzer import run_analysis

def test_shanghai_baseline():
    params = {
        'price': 5000000,
        'rent_monthly': 7000,
        'down_payment_pct': 0.30,
        'mortgage_rate': 0.0441,
        'risk_free_rate': 0.03,
        'mortgage_years': 30,
        'holding_years': 10,
        'inflation_rate': 0.0
    }
    
    results = run_analysis(params)
    beta_formula = results['beta_star_formula']
    beta_sim = results['beta_star_sim']
    
    print(f"Formula Beta*: {beta_formula:.4f}")
    print(f"Simulation Beta*: {beta_sim:.4f}")
    
    diff = abs(beta_formula - beta_sim)
    print(f"Difference: {diff:.6f}")
    
    if diff < 0.001:
        print("✅ TEST PASSED: Formula matches Simulation.")
    else:
        print("❌ TEST FAILED: Significant mismatch.")

if __name__ == "__main__":
    test_shanghai_baseline()
