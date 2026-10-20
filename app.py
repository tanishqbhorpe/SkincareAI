
import html
from urllib.parse import urlparse

import streamlit as st

from src.recommender import (
    build_recommendations,
    get_available_categories,
    get_price_range,
    load_products,
)


# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="SkinSense | Curated Skincare",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# PREMIUM DESIGN SYSTEM
# ============================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap');

    :root {
        --ivory: #FBF7F2;
        --white: #FFFFFF;
        --blush: #F7E9E9;
        --rose: #C18B91;
        --rose-dark: #98656C;
        --ink: #352D2A;
        --muted: #827570;
        --line: #EAE1DA;
        --sage: #DDE4D8;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: var(--ivory);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: rgba(251, 247, 242, 0.94);
    }

    [data-testid="stSidebar"] {
        background: #F5ECE7;
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] * {
        color: var(--ink);
    }

    h1, h2, h3 {
        color: var(--ink) !important;
        font-family: 'Playfair Display', Georgia, serif !important;
        letter-spacing: -0.5px;
    }

    h1 {
        font-weight: 500 !important;
    }

    p, label, .stMarkdown {
        color: var(--ink);
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    /* Top brand bar */
    .brandbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 18px;
        border-bottom: 1px solid var(--line);
        padding: 4px 0 18px 0;
        margin-bottom: 25px;
    }

    .brandname {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 27px;
        letter-spacing: -0.7px;
        color: var(--ink);
    }

    .brandmark {
        color: var(--rose-dark);
        font-size: 20px;
        margin-right: 8px;
    }

    .brandtag {
        font-size: 10px;
        color: var(--muted);
        text-transform: uppercase;
        letter-spacing: 2px;
    }

    /* Hero */
    .hero {
        position: relative;
        overflow: hidden;
        background: linear-gradient(115deg, #F2E5E1 0%, #F8EFEB 54%, #F5E5E7 100%);
        border: 1px solid #EADAD6;
        border-radius: 5px;
        padding: clamp(28px, 5vw, 66px);
        margin-bottom: 25px;
    }

    .hero-eyebrow {
        text-transform: uppercase;
        letter-spacing: 3px;
        font-size: 10px;
        font-weight: 700;
        color: var(--rose-dark);
        margin-bottom: 19px;
    }

    .hero-title {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: clamp(36px, 5vw, 64px);
        font-weight: 400;
        letter-spacing: -1.6px;
        line-height: 1.06;
        max-width: 690px;
        color: var(--ink);
        margin-bottom: 19px;
    }

    .hero-title em {
        color: var(--rose-dark);
        font-weight: 400;
    }

    .hero-copy {
        max-width: 560px;
        font-size: 14px;
        line-height: 1.9;
        color: #756761;
    }

    .hero-bottom {
        margin-top: 28px;
        padding-top: 18px;
        border-top: 1px solid #E4D4D0;
        display: flex;
        flex-wrap: wrap;
        gap: 25px;
        font-size: 11px;
        letter-spacing: 0.5px;
        color: #796B64;
    }

    /* Section headings */
    .eyebrow {
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 2.5px;
        color: var(--rose-dark);
        font-weight: 700;
        margin-bottom: 7px;
    }

    .section-title {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 31px;
        font-weight: 400;
        color: var(--ink);
        line-height: 1.25;
        margin-bottom: 6px;
    }

    .section-copy {
        color: var(--muted);
        font-size: 12px;
        line-height: 1.8;
        margin-bottom: 18px;
    }

    /* Summary tiles */
    .summary {
        background: rgba(255, 255, 255, 0.72);
        border: 1px solid var(--line);
        padding: 20px 18px;
        min-height: 96px;
    }

    .summary-label {
        color: var(--muted);
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 1.6px;
        margin-bottom: 9px;
    }

    .summary-value {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 26px;
        color: var(--ink);
    }

    /* Product cards */
    .product-card {
        background: var(--white);
        border: 1px solid var(--line);
        border-radius: 3px;
        padding: 22px;
        min-height: 245px;
        margin: 0 0 10px 0;
        transition: border-color 0.2s ease;
    }

    .product-card:hover {
        border-color: #CDA6A5;
    }

    .product-topline {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 17px;
    }

    .product-number {
        font-size: 10px;
        letter-spacing: 1.7px;
        color: var(--muted);
    }

    .product-type {
        font-size: 9px;
        letter-spacing: 1px;
        text-transform: uppercase;
        color: var(--rose-dark);
        background: #F8EEEE;
        padding: 7px 10px;
        border-radius: 2px;
    }

    .product-name {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 22px;
        font-weight: 500;
        line-height: 1.35;
        color: var(--ink);
        margin-bottom: 15px;
        overflow-wrap: anywhere;
    }

    .product-price {
        font-size: 24px;
        font-weight: 600;
        letter-spacing: -0.5px;
        color: var(--rose-dark);
    }

    .product-subprice {
        color: var(--muted);
        font-size: 10px;
        margin-top: 4px;
    }

    .product-divider {
        height: 1px;
        background: var(--line);
        margin: 18px 0 14px 0;
    }

    .product-reason {
        color: #756761;
        font-size: 12px;
        line-height: 1.8;
    }

    .match-pill {
        display: inline-block;
        border: 1px solid #E6D7D2;
        color: #79655E;
        padding: 5px 9px;
        font-size: 10px;
        border-radius: 2px;
        margin: 0 4px 5px 0;
    }

    /* Sidebar controls */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        border-color: #DED0C8;
        border-radius: 3px;
        background: #FFFCF9;
    }

    .stButton > button,
    .stLinkButton > a {
        background: var(--rose) !important;
        color: #FFFFFF !important;
        border: 1px solid var(--rose) !important;
        border-radius: 3px !important;
        min-height: 43px;
        font-size: 12px !important;
        font-weight: 600 !important;
        letter-spacing: 0.3px;
        transition: background 0.2s ease;
    }

    .stButton > button:hover,
    .stLinkButton > a:hover {
        background: var(--rose-dark) !important;
        border-color: var(--rose-dark) !important;
        color: #FFFFFF !important;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 3px;
        padding: 15px;
    }

    div[data-testid="stMetricLabel"] {
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: var(--muted);
    }

    div[data-testid="stMetricValue"] {
        color: var(--ink);
        font-family: 'Playfair Display', Georgia, serif;
    }

    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 3px;
    }

    .notice {
        background: #F5ECE7;
        border-left: 3px solid var(--rose);
        padding: 14px 17px;
        font-size: 11px;
        color: #756761;
        line-height: 1.8;
        margin: 15px 0 20px 0;
    }

    .empty-state {
        background: #FFFFFF;
        border: 1px solid var(--line);
        padding: 36px;
        text-align: center;
        color: var(--muted);
        line-height: 1.8;
    }

    .footer {
        border-top: 1px solid var(--line);
        margin-top: 40px;
        padding-top: 20px;
        text-align: center;
        color: var(--muted);
        font-size: 10px;
        line-height: 1.9;
    }

    .footer-brand {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 21px;
        color: var(--rose-dark);
        margin-bottom: 5px;
    }

    @media (max-width: 700px) {
        .hero {
            padding: 28px 22px;
        }

        .hero-title {
            letter-spacing: -0.8px;
        }

        .product-card {
            padding: 17px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# LOAD CATALOGUE
# ============================================================
@st.cache_data
def cached_products():
    return load_products()


@st.cache_data
def cached_categories():
    return get_available_categories()


@st.cache_data
def cached_price_range():
    return get_price_range()


try:
    products = cached_products()
    categories = cached_categories()
    minimum_price, maximum_price = cached_price_range()
except Exception as error:
    st.error(f"Unable to load the product catalogue: {error}")
    st.info(
        "Confirm that data/skincare_products_clean.csv exists "
        "and src/recommender.py has been saved."
    )
    st.stop()


if products.empty:
    st.error("The product catalogue is empty.")
    st.stop()


# ============================================================
# BRAND BAR
# ============================================================
st.markdown(
    """
    <div class="brandbar">
        <div>
            <span class="brandmark">✳</span>
            <span class="brandname">SkinSense</span>
        </div>
        <div class="brandtag">Thoughtful skincare discovery</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HERO
# ============================================================
st.markdown(
    """
    <div class="hero">
        <div class="hero-eyebrow">A considered approach to skincare</div>
        <div class="hero-title">
            Less guesswork.<br>
            More <em>self-care.</em>
        </div>
        <div class="hero-copy">
            Discover skincare products through ingredient-led matching.
            Explore a curated catalogue, find products within your budget,
            and make more informed choices for your routine.
        </div>
        <div class="hero-bottom">
            <span>✳ Ingredient-led discovery</span>
            <span>✳ Your budget, your choice</span>
            <span>✳ Product-source links</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SIDEBAR FILTERS
# ============================================================
with st.sidebar:
    st.markdown(
        """
        <div style="font-family:'Playfair Display',Georgia,serif;
                    font-size:26px; margin-bottom:4px;">
            Your edit
        </div>
        <div style="font-size:11px; color:#827570; line-height:1.7;
                    margin-bottom:22px;">
            A few thoughtful filters to narrow your search.
        </div>
        """,
        unsafe_allow_html=True,
    )

    concerns = st.multiselect(
        "YOUR SKINCARE CONCERNS",
        options=list(
            [
                "acne",
                "hydration",
                "dryness",
                "uneven tone",
                "dark spots",
                "aging",
                "sensitivity",
                "oiliness",
                "redness",
                "sun protection",
                "barrier support",
            ]
        ),
        default=["acne", "hydration"],
        format_func=lambda value: value.title(),
        help=(
            "Ingredient keywords are approximate matching signals, "
            "not evidence that a product will treat a condition."
        ),
    )

    category_options = ["Any category"] + categories

    selected_category = st.selectbox(
        "PRODUCT CATEGORY",
        options=category_options,
    )

    st.markdown("---")

    st.markdown(
        '<div style="font-size:10px; letter-spacing:1.5px; '
        'font-weight:700; margin-bottom:8px;">YOUR BUDGET</div>',
        unsafe_allow_html=True,
    )

    st.caption("Maximum estimated price in INR")

    if minimum_price < maximum_price:
        budget = st.slider(
            "Budget in rupees",
            min_value=int(minimum_price),
            max_value=int(maximum_price),
            value=int(min(maximum_price, max(minimum_price, 3000))),
            step=50,
            format="₹%d",
            label_visibility="collapsed",
        )
    else:
        budget = int(maximum_price)
        st.write(f"₹{budget:,.0f}")

    st.markdown("---")

    top_n = st.select_slider(
        "NUMBER OF PRODUCTS",
        options=[4, 6, 8, 10],
        value=6,
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    find_products = st.button(
        "Discover products  →",
        type="primary",
        use_container_width=True,
    )

    st.markdown(
        """
        <div style="font-size:10px; line-height:1.8;
                    color:#827570; margin-top:18px;">
            PRICING NOTE<br>
            INR values are conversions of UK-listed prices using a
            fixed rate of ₹126.50 per £1. They are estimates, not
            verified Indian retail prices.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# CATALOGUE SUMMARY
# ============================================================
st.markdown(
    '<div class="eyebrow">The catalogue</div>'
    '<div class="section-title">A little closer to your ideal routine.</div>'
    '<div class="section-copy">Browse real product listings and discover '
    'ingredient matches that align with your selected concerns.</div>',
    unsafe_allow_html=True,
)

summary_columns = st.columns(3)

with summary_columns[0]:
    st.markdown(
        f"""
        <div class="summary">
            <div class="summary-label">Products available</div>
            <div class="summary-value">{len(products):,}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with summary_columns[1]:
    st.markdown(
        f"""
        <div class="summary">
            <div class="summary-label">Product categories</div>
            <div class="summary-value">{len(categories)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with summary_columns[2]:
    st.markdown(
        f"""
        <div class="summary">
            <div class="summary-label">Starting estimate</div>
            <div class="summary-value">₹{minimum_price:,.0f}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# PRODUCT CARD
# ============================================================
def safe_product_url(value):
    """Accept only valid HTTP(S) product links."""
    value = str(value).strip()
    parsed = urlparse(value)

    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return value

    return ""


def show_product(product, rank):
    name = html.escape(str(product.get("product_name", "Product")))
    category_name = html.escape(
        str(product.get("category", "Skincare"))
    )
    ingredients = str(product.get("ingredients", "")).strip()
    price_inr = float(product.get("price_inr", 0))
    price_gbp = float(product.get("price_gbp", 0))
    score = float(product.get("score", 0))
    reason = html.escape(
        str(product.get("match_reason", "Review the product details."))
    )
    matched = str(product.get("matched_concerns", "")).strip()
    url = safe_product_url(product.get("product_url", ""))

    st.markdown(
        f"""
        <div class="product-card">
            <div class="product-topline">
                <div class="product-number">PRODUCT {rank:02d}</div>
                <div class="product-type">{category_name}</div>
            </div>
            <div class="product-name">{name}</div>
            <div class="product-price">₹{price_inr:,.0f}</div>
            <div class="product-subprice">
                Converted estimate · Original listing £{price_gbp:.2f}
            </div>
            <div class="product-divider"></div>
            <div class="product-reason">
                <strong>Why it made the edit</strong><br>
                {reason}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if matched:
        for item in matched.split(","):
            st.markdown(
                f'<span class="match-pill">{html.escape(item.strip().title())}</span>',
                unsafe_allow_html=True,
            )

    with st.expander("Ingredient details"):
        if ingredients:
            st.write(ingredients)
        else:
            st.write("Ingredient information is unavailable.")

        st.caption(
            "Ingredient presence does not guarantee effectiveness or "
            "personal suitability. Review the full product label."
        )

    if url:
        st.link_button(
            "View original product  ↗",
            url,
            use_container_width=True,
        )
    else:
        st.caption("An original product link is unavailable.")


# ============================================================
# RESULTS
# ============================================================
if find_products:
    try:
        with st.spinner("Curating your product matches..."):
            results = build_recommendations(
                concerns=concerns,
                budget=budget,
                category=(
                    "Any"
                    if selected_category == "Any category"
                    else selected_category
                ),
                top_n=top_n,
            )

        st.markdown("<div style='height:25px'></div>", unsafe_allow_html=True)

        st.markdown(
            '<div class="eyebrow">Selected for you</div>'
            '<div class="section-title">Your product edit</div>',
            unsafe_allow_html=True,
        )

        if results.empty:
            st.markdown(
                """
                <div class="empty-state">
                    <div style="font-family:'Playfair Display',Georgia,serif;
                                font-size:24px; color:#493D37;">
                        Nothing in this edit just yet.
                    </div>
                    <div style="margin-top:8px;">
                        Try a higher budget or a different product category.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="section-copy">{len(results)} products ranked '
                'using your selected budget, category, and concern keywords.'
                '</div>',
                unsafe_allow_html=True,
            )

            first_column, second_column = st.columns(2, gap="large")

            for index, (_, product) in enumerate(results.iterrows()):
                target_column = (
                    first_column if index % 2 == 0 else second_column
                )

                with target_column:
                    show_product(product, index + 1)

    except Exception as error:
        st.error(f"Unable to generate recommendations: {error}")

else:
    st.markdown("<div style='height:25px'></div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="eyebrow">A more considered search</div>'
        '<div class="section-title">Your next favourite is out there.</div>'
        '<div class="section-copy">Set your preferences in the sidebar, '
        'then select Discover products to see your personalised edit.</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns(2, gap="large")

    with left:
        st.markdown(
            """
            <div class="product-card">
                <div class="eyebrow">01 · Discover</div>
                <div class="product-name">Find what fits your budget.</div>
                <div class="product-reason">
                    Explore the catalogue by product category and estimated
                    price, with links to the original product listings.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            """
            <div class="product-card">
                <div class="eyebrow">02 · Understand</div>
                <div class="product-name">Look beyond the label.</div>
                <div class="product-reason">
                    Explore ingredient lists and see which selected concern
                    keywords were detected by the recommendation engine.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# DISCLAIMER + FOOTER
# ============================================================
st.markdown(
    """
    <div class="notice">
        <strong>A note on recommendations</strong><br>
        SkinSense uses catalogue text and ingredient keywords to rank
        products. It does not verify skin-type suitability or diagnose
        skin conditions. The dataset's UK-listed prices are converted
        estimates, not verified Indian retail prices. Always review the
        current product label and original listing.
    </div>
    <div class="footer">
        <div class="footer-brand">SkinSense</div>
        A thoughtful skincare discovery experience.<br>
        Student machine-learning project · Educational use only
    </div>
    """,
    unsafe_allow_html=True,
)
