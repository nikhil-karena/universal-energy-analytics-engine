CREATE TABLE IF NOT EXISTS energy_analytics (
    timestamp DATETIME NOT NULL,
    primary_volume REAL NOT NULL,
    market_price_or_base_variable REAL NOT NULL,
    computed_financial_impact REAL NOT NULL,
    business_mode TEXT NOT NULL,
    region TEXT NOT NULL,
    asset_type TEXT NOT NULL,
    PRIMARY KEY (timestamp, business_mode, region, asset_type)
);