"""
Generate a synthetic financial news sentiment dataset.
In a real-world scenario, you'd use datasets like Financial PhraseBank,
Reuters News, or scrape financial news APIs.
"""

import csv
import random
import os

# Financial news templates categorized by sentiment
POSITIVE_TEMPLATES = [
    "{company} reports record quarterly earnings, beating analyst expectations by {pct}%",
    "{company} stock surges {pct}% after strong revenue growth announcement",
    "{company} announces landmark acquisition of {target} for ${amount}B",
    "Investors cheer as {company} raises annual dividend by {pct}%",
    "{company} shares rally on better-than-expected job creation data",
    "Market optimism grows as {company} posts {pct}% profit increase",
    "{company} secures major government contract worth ${amount}B",
    "Bull run continues as {company} achieves all-time high valuation",
    "{company} expands operations into emerging markets, boosting growth outlook",
    "Strong consumer spending lifts {company} shares to new highs",
    "{company} announces breakthrough technology partnership with {target}",
    "Quarterly GDP growth exceeds expectations, {company} benefits from economic upturn",
    "{company} raises full-year guidance after exceptional Q{quarter} performance",
    "Institutional investors increase {company} holdings amid bullish sentiment",
    "{company} debuts innovative product line, driving {pct}% pre-order surge",
    "Credit rating upgrade boosts {company} bond prices and investor confidence",
    "{company} reports {pct}% year-over-year growth in subscription revenue",
    "Merger between {company} and {target} creates industry-leading powerhouse",
    "{company} wins prestigious innovation award, stock climbs {pct}%",
    "{company} beats consensus estimates with strong free cash flow generation",
    "Federal Reserve signals dovish stance, lifting {company} and broader markets",
    "{company} announces $${amount}B share buyback program, signaling confidence",
    "Tech giant {company} sees {pct}% increase in cloud computing revenue",
    "{company} achieves carbon neutrality targets ahead of schedule",
    "Analyst upgrades {company} to Strong Buy with ${amount} price target",
    "{company} reports record-breaking holiday season sales figures",
    "IPO of {company} sees shares jump {pct}% on first day of trading",
    "{company} profit margins expand on improved operational efficiency",
    "Export demand drives {company} revenue growth in international markets",
    "{company} partners with {target} to revolutionize supply chain logistics",
]

NEGATIVE_TEMPLATES = [
    "{company} shares plummet {pct}% after disappointing earnings report",
    "{company} announces massive layoffs affecting {amount},000 employees",
    "Market crash: {company} loses ${amount}B in market capitalization",
    "{company} faces regulatory investigation over accounting irregularities",
    "Recession fears mount as {company} warns of declining consumer demand",
    "{company} stock tumbles on profit warning and lowered guidance",
    "Trade tensions escalate, {company} supply chain severely disrupted",
    "{company} reports {pct}% decline in quarterly revenue amid market downturn",
    "Investors flee as {company} debt downgraded to junk status",
    "{company} CEO resigns amid fraud allegations, shares crater {pct}%",
    "Global inflation concerns weigh on {company} and broader market sentiment",
    "{company} factory shutdown leads to production losses and supply shortage",
    "Bankruptcy fears grow as {company} struggles with mounting debt obligations",
    "{company} recalls defective products, facing potential ${amount}B in liabilities",
    "Interest rate hike crushes {company} growth stocks and tech valuations",
    "{company} loses major client contract, revenue outlook slashed by {pct}%",
    "Cybersecurity breach at {company} exposes millions of customer records",
    "{company} misses revenue targets for third consecutive quarter",
    "Sell-off intensifies as {company} cuts workforce and freezes hiring",
    "{company} faces class-action lawsuit over misleading investor disclosures",
    "Oil prices spike, {company} transportation costs soar by {pct}%",
    "{company} quarterly loss widens to ${amount}B, far worse than expected",
    "Market volatility spikes as {company} geopolitical risks escalate",
    "Analyst downgrades {company} to Sell with {pct}% downside risk",
    "{company} dividend cut shocks investors, stock drops {pct}%",
    "Supply chain crisis forces {company} to halt production indefinitely",
    "{company} reports significant goodwill impairment charge of ${amount}B",
    "Consumer boycott impacts {company} brand value and quarterly sales",
    "{company} pension fund deficit grows to ${amount}B amid market turmoil",
    "Regulatory crackdown on {company} sector threatens industry profitability",
]

NEUTRAL_TEMPLATES = [
    "{company} holds annual shareholder meeting to discuss strategic initiatives",
    "{company} board of directors appoints new chief financial officer",
    "Analysts maintain Hold rating on {company} with mixed outlook",
    "{company} completes previously announced restructuring of operations",
    "Market opens flat as investors digest {company} quarterly results",
    "{company} announces regular quarterly dividend payment of ${amount} per share",
    "Trading volume in {company} shares remains average amid sideways movement",
    "{company} files routine regulatory documents with securities commission",
    "Industry report shows {company} market share stable at {pct}%",
    "{company} plans to release next earnings report on schedule in Q{quarter}",
    "{company} refinances existing debt at comparable interest rates",
    "Sector rotation shifts capital but {company} valuation holds steady",
    "{company} participates in annual industry conference and exhibition",
    "Board meeting scheduled to review {company} long-term strategic plan",
    "{company} stock trades sideways as investors await upcoming data releases",
    "Regulatory filing reveals no material changes in {company} operations",
    "{company} maintains current production levels at existing facilities",
    "Benchmark index performance in line with {company} sector averages",
    "{company} updates investor presentation with current operational metrics",
    "{company} subsidiary enters routine licensing agreement with {target}",
    "Annual report shows {company} employee count unchanged year-over-year",
    "{company} confirms participation in upcoming investor day presentation",
    "Market consensus on {company} reflects balanced risk-reward profile",
    "{company} extends existing partnership agreement with {target} for {amount} years",
    "Quarterly filing shows {company} cash position remains broadly stable",
    "{company} completes standard audit process with no material findings",
    "Management reaffirms previously stated {company} guidance for fiscal year",
    "{company} transfers listing to alternative exchange venue as planned",
    "Industry peers and {company} announce joint standards committee formation",
    "{company} releases annual sustainability report with updated ESG metrics",
]

COMPANIES = [
    "Apple", "Microsoft", "Amazon", "Google", "Tesla", "Meta", "NVIDIA",
    "JPMorgan", "Goldman Sachs", "Bank of America", "Walmart", "Johnson & Johnson",
    "Pfizer", "ExxonMobil", "Chevron", "Intel", "AMD", "Netflix", "Disney",
    "Berkshire Hathaway", "Visa", "Mastercard", "Procter & Gamble", "Coca-Cola",
    "PepsiCo", "Nike", "Boeing", "Lockheed Martin", "Salesforce", "Adobe",
    "PayPal", "Uber", "Airbnb", "Spotify", "Square", "Palantir", "Snowflake",
    "CrowdStrike", "Datadog", "Shopify", "Zoom", "Moderna", "Rivian",
]

TARGETS = [
    "DataVault Inc", "CloudCore Systems", "NexGen Analytics", "Quantum Leap Technologies",
    "DeepMind Solutions", "CyberShield Corp", "GreenTech Innovations", "BlockTrust Labs",
    "HealthBridge AI", "FinFlow Partners", "NeuralPath Systems", "EdgeCompute Corp",
]


def generate_sample(templates, sentiment):
    template = random.choice(templates)
    company = random.choice(COMPANIES)
    target = random.choice(TARGETS)
    pct = random.randint(2, 45)
    amount = round(random.uniform(0.5, 85), 1)
    quarter = random.randint(1, 4)

    text = template.format(
        company=company, target=target, pct=pct, amount=amount, quarter=quarter
    )
    return text, sentiment


def generate_dataset(n_samples=4500, output_path="financial_news.csv"):
    """Generate a balanced dataset of financial news headlines with sentiments."""
    samples_per_class = n_samples // 3
    data = []

    for _ in range(samples_per_class):
        data.append(generate_sample(POSITIVE_TEMPLATES, "positive"))
    for _ in range(samples_per_class):
        data.append(generate_sample(NEGATIVE_TEMPLATES, "negative"))
    for _ in range(samples_per_class):
        data.append(generate_sample(NEUTRAL_TEMPLATES, "neutral"))

    random.shuffle(data)

    filepath = os.path.join(os.path.dirname(__file__), output_path)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "sentiment"])
        for text, sentiment in data:
            writer.writerow([text, sentiment])

    print(f"✅ Generated {len(data)} samples → {filepath}")
    return filepath


if __name__ == "__main__":
    generate_dataset()
