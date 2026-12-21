import uuid

from django.conf import settings
from django.db import models


class SavedCalculation(models.Model):
    class CalculatorType(models.TextChoices):
        COMPOUND_INTEREST = "compound-interest", "Compound Interest"
        LOAN = "loan", "Loan Amortization"
        INVESTMENT_RETURN = "investment-return", "Investment Return (ROI & CAGR)"
        INFLATION = "inflation", "Inflation & Purchasing Power"
        DIVIDEND = "dividend", "Dividend Projection"
        DCA = "dca", "Dollar-Cost Averaging (DCA)"
        MORTGAGE = "mortgage", "Mortgage"
        RETIREMENT = "retirement", "Retirement / FIRE"
        SAVINGS_GOAL = "savings-goal", "Savings Goal"
        EMERGENCY_FUND = "emergency-fund", "Emergency Fund"
        CURRENCY_CONVERSION = "currency-conversion", "Currency Conversion"
        BREAK_EVEN = "break-even", "Break-Even Analysis"
        POSITION_SIZE = "position-size", "Position Size & Risk/Reward"
        REAL_RETURN = "real-return", "Real Return (Fisher)"
        RULE_OF_72 = "rule-of-72", "Rule of 72 & Doubling Time"
        CD_FIXED_DEPOSIT = "cd-fixed-deposit", "CD / Fixed Deposit (CDT)"
        PORTFOLIO_REBALANCE = "portfolio-rebalance", "Portfolio Rebalancing"
        CREDIT_CARD_PAYOFF = "credit-card-payoff", "Credit Card Payoff"
        AUTO_LOAN = "auto-loan", "Auto Loan"
        DEBT_PAYOFF = "debt-payoff", "Debt Payoff (Avalanche vs. Snowball)"
        EAR_APR_CONVERTER = "ear-apr-converter", "Effective Annual Rate (EAR / APR)"
        LOAN_COMPARISON = "loan-comparison", "Loan Comparison"
        RENTAL_YIELD = "rental-yield", "Rental Property Yield & Cap Rate"
        RENT_VS_BUY = "rent-vs-buy", "Rent vs. Buy Home"
        MORTGAGE_REFINANCE = "mortgage-refinance", "Mortgage Refinance Break-Even"
        BUDGET_50_30_20 = "budget-50-30-20", "50/30/20 Budget"
        NET_WORTH = "net-worth", "Net Worth"
        FIRE_NUMBER = "fire-number", "FIRE Number & Years to Freedom"
        CRYPTO_PROFIT = "crypto-profit", "Crypto Profit & Fee"
        STOCK_AVERAGE_PRICE = "stock-average-price", "Stock Average Cost"
        RISK_OF_RUIN = "risk-of-ruin", "Trading Expectancy & Kelly Criterion"
        PROFIT_MARGIN = "profit-margin", "Profit Margin & Markup"
        VAT_TAX = "vat-tax", "VAT / Sales Tax"
        CAPITAL_GAINS_TAX = "capital-gains-tax", "Capital Gains Tax"
        HOURLY_SALARY = "hourly-salary", "Salary & Hourly Rate Converter"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_calculations",
    )
    calculator_type = models.CharField(
        max_length=32,
        choices=CalculatorType.choices,
    )
    title = models.CharField(max_length=160)
    input_parameters = models.JSONField()
    result = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "-created_at"], name="saved_calc_user_created_idx"),
            models.Index(fields=["user", "calculator_type"], name="saved_calc_user_type_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.calculator_type}: {self.title} ({self.user_id})"
