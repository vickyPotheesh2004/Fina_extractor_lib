"""
extract_lib/synonyms.py
Canonical metric synonyms with anti-patterns for scored cell extraction.

2026-06-05 v2: Extended from 3 to 30+ metrics covering the bulk of
              FinanceBench question types. Each entry:
                positive   — row-header substrings that BOOST score
                anti       — row-header substrings that ZERO-out score
                value_min  — minimum absolute numeric value to accept
                value_max  — (optional) maximum value (rejects % ratios from $ rows)
                preferred_units — (optional) hint for downstream formatters

Pattern: ordered by "most common in 10-K / 10-Q" so the most likely
matches resolve fastest.
"""

METRIC_SYNONYMS = {
    # ═════════════════════════════════════════════════════════════════════
    # INCOME STATEMENT
    # ═════════════════════════════════════════════════════════════════════
    "revenue": {
        "positive": [
            "total revenue",
            "total revenues",
            "net sales",
            "total net sales",
            "net revenue",
            "net revenues",
            "revenue, net",
            "sales, net",
            "total sales",
        ],
        "anti": [
            "revenue-generating",
            "revenue generating",
            "deferred revenue",
            "revenue recognition",
            "unearned revenue",
            "by segment",
            "by geography",
            "by product",
            "disaggregation",
            "activities",
            "growth",
            "yoy",
        ],
        "value_min": 1.0,
    },
    "cogs": {
        "positive": [
            "cost of sales",
            "cost of goods sold",
            "cost of products sold",
            "cost of revenue",
            "cost of revenues",
            "cost of services",
        ],
        "anti": [
            "percentage",
            "% of",
            "ratio",
            "as a % of",
        ],
        "value_min": 1.0,
    },
    "gross_profit": {
        "positive": [
            "gross profit",
            "gross margin",          # only when row LOOKS like a $ row
        ],
        "anti": [
            "gross margin %",
            "gross margin percentage",
            "as a %",
            "ratio",
        ],
        "value_min": 1.0,
    },
    "operating_income": {
        "positive": [
            "operating income",
            "income from operations",
            "operating profit",
            "operating earnings",
        ],
        "anti": [
            "non-operating",
            "nonoperating",
            "operating margin",
            "%",
            "ratio",
        ],
        "value_min": 0.0,
    },
    "operating_expenses": {
        "positive": [
            "total operating expenses",
            "operating expenses",
            "total operating costs",
        ],
        "anti": [
            "non-operating",
            "as a %",
            "ratio",
        ],
        "value_min": 1.0,
    },
    "sg_and_a": {
        "positive": [
            "selling, general and administrative",
            "selling general and administrative",
            "sg&a",
            "sga",
            "selling and marketing",
            "general and administrative",
        ],
        "anti": ["% of", "ratio", "as a %"],
        "value_min": 1.0,
    },
    "r_and_d": {
        "positive": [
            "research and development",
            "r&d",
            "research & development",
            "r and d expense",
        ],
        "anti": ["% of revenue", "ratio", "as a %"],
        "value_min": 0.0,
    },
    "interest_expense": {
        "positive": [
            "interest expense",
            "interest expense, net",
            "interest paid",
            "interest charge",
        ],
        "anti": [
            "interest income",
            "interest and other",
            "net interest income",
        ],
        "value_min": 0.0,
    },
    "interest_income": {
        "positive": [
            "interest income",
            "investment income",
        ],
        "anti": ["expense", "paid"],
        "value_min": 0.0,
    },
    "income_before_tax": {
        "positive": [
            "income before income taxes",
            "income before taxes",
            "income before provision",
            "pretax income",
            "pre-tax income",
            "earnings before tax",
        ],
        "anti": ["per share", "margin", "%"],
        "value_min": 0.0,
    },
    "income_tax": {
        "positive": [
            "provision for income taxes",
            "income tax expense",
            "income tax provision",
            "tax provision",
            "income taxes",
        ],
        "anti": [
            "deferred",
            "rate",
            "effective tax rate",
            "%",
        ],
        "value_min": 0.0,
    },
    "net_income": {
        "positive": [
            "net income",
            "net earnings",
            "net income attributable to",
            "net earnings attributable to",
            "profit for the year",
            "net income (loss)",
        ],
        "anti": [
            "per share",
            "margin",
            "%",
            "comprehensive",
            "noncontrolling",
            "before tax",
            "operating",
        ],
        "value_min": 0.0,
    },
    "eps_basic": {
        "positive": [
            "basic earnings per share",
            "basic eps",
            "earnings per share - basic",
            "earnings per share, basic",
            "net income per share - basic",
        ],
        "anti": ["diluted", "weighted average shares"],
        "value_min": 0.0,
        "value_max": 1000.0,  # EPS is rarely above 1000
    },
    "eps_diluted": {
        "positive": [
            "diluted earnings per share",
            "diluted eps",
            "earnings per share - diluted",
            "earnings per share, diluted",
            "net income per share - diluted",
        ],
        "anti": ["basic", "weighted average shares"],
        "value_min": 0.0,
        "value_max": 1000.0,
    },
    "ebitda": {
        "positive": [
            "ebitda",
            "earnings before interest taxes depreciation",
            "adjusted ebitda",
        ],
        "anti": ["margin", "% of"],
        "value_min": 0.0,
    },

    # ═════════════════════════════════════════════════════════════════════
    # BALANCE SHEET
    # ═════════════════════════════════════════════════════════════════════
    "cash": {
        "positive": [
            "cash and cash equivalents",
            "cash, cash equivalents and",
            "cash and equivalents",
            "cash equivalents",
        ],
        "anti": [
            "restricted cash",
            "cash flow",
            "non-cash",
            "noncash",
        ],
        "value_min": 0.0,
    },
    "accounts_receivable": {
        "positive": [
            "accounts receivable",
            "accounts receivable, net",
            "trade receivables",
            "trade and other receivables",
        ],
        "anti": ["allowance", "days"],
        "value_min": 0.0,
    },
    "inventory": {
        "positive": [
            "inventories",
            "inventory",
            "total inventory",
            "finished goods",
        ],
        "anti": ["turnover", "days", "obsolete"],
        "value_min": 0.0,
    },
    "current_assets": {
        "positive": [
            "total current assets",
            "current assets",
        ],
        "anti": ["non-current", "noncurrent"],
        "value_min": 1.0,
    },
    "ppe": {
        "positive": [
            "property, plant and equipment, net",
            "property plant and equipment net",
            "net property, plant and equipment",
            "property, plant and equipment",
            "net ppe",
            "ppe, net",
            "net ppne",
        ],
        "anti": [
            "gross property",
            "accumulated depreciation",
            "ratio",
        ],
        "value_min": 0.0,
    },
    "goodwill": {
        "positive": [
            "goodwill",
            "goodwill, net",
        ],
        "anti": ["impairment", "amortization"],
        "value_min": 0.0,
    },
    "intangible_assets": {
        "positive": [
            "intangible assets",
            "intangible assets, net",
            "other intangibles",
        ],
        "anti": ["goodwill", "amortization expense"],
        "value_min": 0.0,
    },
    "total_assets": {
        "positive": ["total assets"],
        "anti": [
            "total current assets",
            "total non-current assets",
            "intangible",
            "tangible",
            "operating",
            "deferred",
        ],
        "value_min": 1.0,
    },
    "accounts_payable": {
        "positive": [
            "accounts payable",
            "trade payables",
            "accounts payable and accrued",
        ],
        "anti": ["days", "turnover"],
        "value_min": 0.0,
    },
    "current_liabilities": {
        "positive": [
            "total current liabilities",
            "current liabilities",
        ],
        "anti": ["non-current", "noncurrent", "long-term"],
        "value_min": 1.0,
    },
    "long_term_debt": {
        "positive": [
            "long-term debt",
            "long term debt",
            "long-term borrowings",
            "long term borrowings",
            "non-current debt",
            "senior notes",
            "long-term debt, net of current",
        ],
        "anti": [
            "current portion",
            "short-term",
            "short term",
            "total debt",
        ],
        "value_min": 0.0,
    },
    "total_liabilities": {
        "positive": ["total liabilities"],
        "anti": [
            "total current liabilities",
            "stockholders",
            "shareholders",
            "equity",
        ],
        "value_min": 1.0,
    },
    "shareholders_equity": {
        "positive": [
            "total stockholders' equity",
            "total shareholders' equity",
            "total stockholders equity",
            "total shareholders equity",
            "stockholders' equity",
            "shareholders' equity",
            "total equity",
        ],
        "anti": [
            "noncontrolling",
            "non-controlling",
            "minority interest",
        ],
        "value_min": 0.0,
    },

    # ═════════════════════════════════════════════════════════════════════
    # CASH FLOW STATEMENT
    # ═════════════════════════════════════════════════════════════════════
    "operating_cash_flow": {
        "positive": [
            "net cash provided by operating activities",
            "cash provided by operating activities",
            "net cash from operating activities",
            "cash flow from operations",
            "cash flow from operating activities",
        ],
        "anti": ["investing", "financing"],
        "value_min": 0.0,
    },
    "investing_cash_flow": {
        "positive": [
            "net cash used in investing activities",
            "net cash provided by investing activities",
            "cash flow from investing activities",
        ],
        "anti": ["operating", "financing"],
        "value_min": 0.0,
    },
    "financing_cash_flow": {
        "positive": [
            "net cash used in financing activities",
            "net cash provided by financing activities",
            "cash flow from financing activities",
        ],
        "anti": ["operating", "investing"],
        "value_min": 0.0,
    },
    "capex": {
        "positive": [
            "purchases of property, plant and equipment",
            "purchases of property and equipment",
            "purchase of property, plant and equipment",
            "capital expenditures",
            "capital expenditure",
            "additions to property",
            "payments for property, plant and equipment",
            "acquisition of property, plant and equipment",
        ],
        "anti": [
            "proceeds",
            "disposal",
            "divestiture",
            "ratio",
        ],
        "value_min": 0.0,
    },
    "depreciation_amortization": {
        "positive": [
            "depreciation and amortization",
            "depreciation, amortization and accretion",
            "depreciation and amortisation",
            "d&a",
        ],
        "anti": ["accumulated"],
        "value_min": 0.0,
    },
    "dividends_paid": {
        "positive": [
            "dividends paid",
            "cash dividends paid",
            "dividends declared",
            "payments of dividends",
        ],
        "anti": ["per share", "received"],
        "value_min": 0.0,
    },
    "share_repurchases": {
        "positive": [
            "repurchases of common stock",
            "purchases of treasury stock",
            "share repurchases",
            "stock buybacks",
            "purchase of common stock",
        ],
        "anti": ["proceeds", "issuance"],
        "value_min": 0.0,
    },
    "free_cash_flow": {
        "positive": [
            "free cash flow",
            "fcf",
        ],
        "anti": ["yield", "per share", "margin"],
        "value_min": 0.0,
    },

    # ═════════════════════════════════════════════════════════════════════
    # SEGMENT / OTHER
    # ═════════════════════════════════════════════════════════════════════
    "weighted_avg_shares_basic": {
        "positive": [
            "weighted average shares outstanding - basic",
            "weighted average shares - basic",
            "weighted-average shares basic",
            "basic weighted average shares",
        ],
        "anti": ["diluted"],
        "value_min": 1.0,
    },
    "weighted_avg_shares_diluted": {
        "positive": [
            "weighted average shares outstanding - diluted",
            "weighted average shares - diluted",
            "weighted-average shares diluted",
            "diluted weighted average shares",
        ],
        "anti": ["basic"],
        "value_min": 1.0,
    },
    "effective_tax_rate": {
        "positive": [
            "effective tax rate",
            "effective income tax rate",
        ],
        "anti": ["statutory", "deferred"],
        "value_min": 0.0,
        "value_max": 100.0,  # tax rate is a % — reject big dollar values
    },
}
