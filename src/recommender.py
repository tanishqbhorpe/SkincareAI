
from pathlib import Path
import ast
import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "skincare_products_clean.csv"

# Fixed conversion for this educational prototype.
# These are converted UK prices, not verified Indian retail prices.
GBP_TO_INR = 126.50


CONCERN_KEYWORDS = {
    "acne": [
        "salicylic acid", "benzoyl peroxide", "azelaic acid",
        "sulfur", "tea tree", "niacinamide"
    ],
    "hydration": [
        "glycerin", "hyaluronic acid", "sodium hyaluronate",
        "panthenol", "urea", "sodium pca", "sodium lactate"
    ],
    "dryness": [
        "glycerin", "ceramide", "shea butter", "squalane",
        "petrolatum", "urea", "sodium hyaluronate"
    ],
    "uneven tone": [
        "niacinamide", "ascorbic acid", "azelaic acid",
        "licorice", "alpha arbutin", "kojic acid"
    ],
    "aging": [
        "retinol", "retinal", "peptide", "tocopherol",
        "ascorbic acid", "sodium hyaluronate"
    ],
    "sensitivity": [
        "allantoin", "panthenol", "ceramide", "glycerin",
        "colloidal oatmeal", "bisabolol"
    ],
    "oiliness": [
        "niacinamide", "salicylic acid", "zinc pca", "silica"
    ],
    "redness": [
        "allantoin", "panthenol", "colloidal oatmeal",
        "centella asiatica", "bisabolol"
    ],
    "dark spots": [
        "niacinamide", "ascorbic acid", "azelaic acid",
        "alpha arbutin", "kojic acid", "licorice"
    ],
    "sun protection": [
        "zinc oxide", "titanium dioxide", "avobenzone",
        "octocrylene", "homosalate", "octinoxate"
    ],
    "barrier support": [
        "ceramide", "cholesterol", "fatty acid", "panthenol",
        "glycerin", "squalane"
    ],
}


def parse_ingredients(value):
    """Parse ingredient-list strings from the source CSV."""
    if pd.isna(value):
        return []

    value = str(value).strip()

    try:
        parsed = ast.literal_eval(value)

        if isinstance(parsed, (list, tuple, set)):
            return [
                str(item).strip().lower()
                for item in parsed
                if str(item).strip()
            ]
    except (ValueError, SyntaxError):
        pass

    return [
        item.strip().lower()
        for item in value.split(",")
        if item.strip()
    ]


def parse_price(value):
    """Read GBP prices such as £5.20."""
    if pd.isna(value):
        return float("nan")

    cleaned = re.sub(r"[^\d.]", "", str(value))

    try:
        return float(cleaned)
    except ValueError:
        return float("nan")


def load_products():
    """Load and validate the original skincare dataset."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}\n"
            "Place skincare_products_clean.csv inside the data folder."
        )

    df = pd.read_csv(DATA_PATH)
    df.columns = df.columns.str.strip()

    required = {
        "product_name",
        "product_url",
        "product_type",
        "clean_ingreds",
        "price",
    }

    missing = required - set(df.columns)
    if missing:
        raise ValueError(
            f"Missing required dataset columns: {sorted(missing)}"
        )

    df = df.copy()

    for column in ["product_name", "product_url", "product_type"]:
        df[column] = df[column].fillna("").astype(str).str.strip()

    df["price_gbp"] = df["price"].apply(parse_price)
    df["price_inr"] = (df["price_gbp"] * GBP_TO_INR).round(2)

    df["ingredients_list"] = df["clean_ingreds"].apply(
        parse_ingredients
    )

    df["ingredients"] = df["ingredients_list"].apply(
        lambda items: ", ".join(items)
    )

    df = df[
        df["product_name"].ne("")
        & df["price_gbp"].notna()
        & df["price_gbp"].ge(0)
    ].copy()

    df["category"] = df["product_type"]

    df = df.drop_duplicates(
        subset=["product_name", "product_url"]
    ).reset_index(drop=True)

    return df


def get_available_categories():
    """Return product categories available in the catalogue."""
    df = load_products()

    return sorted(
        value
        for value in df["category"].dropna().unique()
        if str(value).strip()
    )


def get_price_range():
    """Return minimum and maximum converted INR prices."""
    df = load_products()

    return (
        float(df["price_inr"].min()),
        float(df["price_inr"].max()),
    )


def _contains_term(text, term):
    """Match a complete ingredient phrase, not a random substring."""
    text = str(text).lower()
    term = str(term).lower().strip()

    if not term:
        return False

    pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"
    return bool(re.search(pattern, text))


def build_recommendations(
    skin_type="Any",
    concerns=None,
    budget=3000,
    category="Any",
    fragrance_free_only=False,
    top_n=6,
):
    """
    Rank products using ingredient keywords and TF-IDF similarity.

    `budget` and `price_inr` use estimated INR.
    Scores are relevance indicators, not probabilities or medical advice.
    """
    df = load_products()
    concerns = [
        str(item).strip().lower()
        for item in (concerns or [])
        if str(item).strip()
    ]

    if fragrance_free_only:
        raise ValueError(
            "The dataset does not provide verified fragrance-free status. "
            "Turn off this filter to continue."
        )

    # Apply budget and category filters.
    eligible = df[df["price_inr"] <= float(budget)].copy()

    if category and str(category).casefold() != "any":
        eligible = eligible[
            eligible["category"].str.casefold()
            == str(category).casefold()
        ]

    if eligible.empty:
        return eligible.assign(
            score=pd.Series(dtype=float),
            match_reason=pd.Series(dtype=str),
            matched_concerns=pd.Series(dtype=str),
        )

    # Match the selected concerns against known ingredient keywords.
    def find_matches(ingredients):
        text = " ".join(ingredients).lower()
        matches = []

        for concern in concerns:
            keywords = CONCERN_KEYWORDS.get(concern, [concern])

            if any(_contains_term(text, keyword) for keyword in keywords):
                matches.append(concern)

        return matches

    eligible["_matched_concerns"] = eligible[
        "ingredients_list"
    ].apply(find_matches)

    # Text similarity supplements, but does not replace, keyword matching.
    documents = (
        eligible["product_name"].fillna("")
        + " "
        + eligible["category"].fillna("")
        + " "
        + eligible["ingredients"].fillna("")
    ).tolist()

    query_terms = []

    for concern in concerns:
        query_terms.extend(
            CONCERN_KEYWORDS.get(concern, [concern])
        )

    user_profile = " ".join(query_terms)

    if user_profile.strip():
        vectorizer = TfidfVectorizer(
            lowercase=True,
            token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z_]+\b",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )

        try:
            product_matrix = vectorizer.fit_transform(documents)
            user_vector = vectorizer.transform([user_profile])

            similarities = cosine_similarity(
                user_vector, product_matrix
            ).flatten()
        except ValueError:
            similarities = [0.0] * len(eligible)
    else:
        similarities = [0.0] * len(eligible)

    eligible["_similarity"] = similarities

    if concerns:
        eligible["_concern_score"] = (
            eligible["_matched_concerns"].apply(len) / len(concerns)
        )
    else:
        eligible["_concern_score"] = 0.0

    # Do not include skin type in the score because the dataset
    # does not provide product skin-type suitability labels.
    eligible["score"] = (
        0.80 * eligible["_concern_score"]
        + 0.20 * eligible["_similarity"]
    )

    def explain(row):
        matched = row["_matched_concerns"]

        if matched:
            return (
                "Ingredient keywords found for: "
                + ", ".join(matched)
                + ". Check the full ingredient list before use."
            )

        if concerns:
            return (
                "No selected concern keyword was detected. "
                "This result has limited text similarity."
            )

        return (
            "Matches your selected budget and category. "
            "No concern-specific ranking was requested."
        )

    eligible["match_reason"] = eligible.apply(explain, axis=1)
    eligible["matched_concerns"] = eligible[
        "_matched_concerns"
    ].apply(lambda values: ", ".join(values))

    eligible["price_inr_display"] = eligible["price_inr"].apply(
        lambda value: f"₹{value:,.0f}"
    )

    eligible = eligible.sort_values(
        ["score", "_similarity", "price_inr"],
        ascending=[False, False, True],
    )

    return (
        eligible.head(max(1, int(top_n)))
        .drop(
            columns=[
                "_matched_concerns",
                "_similarity",
                "_concern_score",
            ],
            errors="ignore",
        )
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    recommendations = build_recommendations(
        concerns=["acne", "hydration"],
        budget=3000,
        category="Any",
        top_n=5,
    )

    if recommendations.empty:
        print("No products match these filters.")
    else:
        print(
            recommendations[
                [
                    "product_name",
                    "category",
                    "price_inr_display",
                    "score",
                    "match_reason",
                    "product_url",
                ]
            ].to_string(index=False)
        )

    print(
        f"\nFixed conversion used: £1 = ₹{GBP_TO_INR:.2f}"
    )
