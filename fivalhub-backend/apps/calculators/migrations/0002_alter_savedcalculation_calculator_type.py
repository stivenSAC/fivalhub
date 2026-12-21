from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("calculators", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="savedcalculation",
            name="calculator_type",
            field=models.CharField(
                choices=[
                    ("compound-interest", "Compound Interest"),
                    ("loan", "Loan Amortization"),
                    ("investment-return", "Investment Return (ROI & CAGR)"),
                    ("inflation", "Inflation & Purchasing Power"),
                    ("dividend", "Dividend Projection"),
                    ("dca", "Dollar-Cost Averaging (DCA)"),
                    ("mortgage", "Mortgage"),
                    ("retirement", "Retirement / FIRE"),
                    ("savings-goal", "Savings Goal"),
                    ("emergency-fund", "Emergency Fund"),
                    ("currency-conversion", "Currency Conversion"),
                    ("break-even", "Break-Even Analysis"),
                    ("position-size", "Position Size & Risk/Reward"),
                    ("real-return", "Real Return (Fisher)"),
                    ("rule-of-72", "Rule of 72 & Doubling Time"),
                    ("cd-fixed-deposit", "CD / Fixed Deposit (CDT)"),
                    ("portfolio-rebalance", "Portfolio Rebalancing"),
                    ("credit-card-payoff", "Credit Card Payoff"),
                    ("auto-loan", "Auto Loan"),
                    ("debt-payoff", "Debt Payoff (Avalanche vs. Snowball)"),
                    ("ear-apr-converter", "Effective Annual Rate (EAR / APR)"),
                    ("loan-comparison", "Loan Comparison"),
                    ("rental-yield", "Rental Property Yield & Cap Rate"),
                    ("rent-vs-buy", "Rent vs. Buy Home"),
                    ("mortgage-refinance", "Mortgage Refinance Break-Even"),
                    ("budget-50-30-20", "50/30/20 Budget"),
                    ("net-worth", "Net Worth"),
                    ("fire-number", "FIRE Number & Years to Freedom"),
                    ("crypto-profit", "Crypto Profit & Fee"),
                    ("stock-average-price", "Stock Average Cost"),
                    ("risk-of-ruin", "Trading Expectancy & Kelly Criterion"),
                    ("profit-margin", "Profit Margin & Markup"),
                    ("vat-tax", "VAT / Sales Tax"),
                    ("capital-gains-tax", "Capital Gains Tax"),
                    ("hourly-salary", "Salary & Hourly Rate Converter"),
                ],
                max_length=32,
            ),
        ),
    ]
