"""Fixed ticker lists. Today's large caps: the history is survivor-biased, and every strategy says so."""

# 65 large US stocks, grouped by the SPDR sector ETF they are hedged with
SECTOR = {
    "XLK": "AAPL MSFT NVDA AVGO ORCL CSCO ADBE CRM INTC QCOM TXN IBM AMD GOOGL META".split(),
    "XLY": "AMZN HD MCD NKE LOW SBUX TSLA".split(),
    "XLP": "PG KO PEP WMT COST PM MDLZ".split(),
    "XLV": "JNJ UNH LLY PFE MRK ABBV TMO ABT AMGN".split(),
    "XLF": "JPM BAC WFC GS MS C BRK-B AXP BLK".split(),
    "XLE": "XOM CVX COP SLB EOG".split(),
    "XLI": "CAT GE HON UPS BA LMT RTX DE".split(),
    "XLB": "SHW FCX".split(),
    "XLU": "NEE DUK SO".split(),
}
SP65 = [t for v in SECTOR.values() for t in v]
SECTOR_OF = {t: etf for etf, v in SECTOR.items() for t in v}

# ETF stand-ins for futures markets (equity, bond, commodity, currency)
TREND_ETFS = ["SPY", "EFA", "EEM", "IWM", "TLT", "IEF", "GLD", "SLV", "USO", "UNG", "DBA",
              "FXE", "FXY", "FXB", "FXA", "FXC"]

# A smaller, less liquid stand-in for a small-cap universe: today's survivors, hand-picked for
# continuous yfinance history, not a real index. Median daily dollar volume is roughly 1/35th of
# SP65's (checked 2026-12-31); still exchange-listed large-enough-cap names, nowhere near the
# genuinely illiquid small/micro caps the reversal literature finds the largest effect in.
SMALLCAP = ("AAON ATKR CALM CBZ CROX DORM EXLS FELE FORR ROCK HELE HNI HURN ICFI JJSF KAI "
            "MATX MLI MSM NSSC NWL POWL PRGS SAIA SITE SMPL UFPI UFPT WERN WTS ARCB").split()
