"""
Portfolio Strategy Tool - Streamlit Dashboard
Module 3: The Interactive Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_loader import load_portfolio, get_tickers
from market_data import fetch_market_data
from metrics import PortfolioAnalyzer

# =============================================================================
# COLOR PALETTE - High Contrast Professional Theme
# =============================================================================
COLORS = {
    # Primary colors
    'primary': '#2563EB',           # Bright blue
    'primary_dark': '#1D4ED8',      # Darker blue
    'secondary': '#059669',         # Emerald green
    'accent': '#DC2626',            # Red for alerts
    
    # Background colors
    'bg_dark': '#111827',           # Near black
    'bg_card': '#1F2937',           # Dark gray card
    'bg_hover': '#374151',          # Hover state
    
    # Text colors
    'text_primary': '#F9FAFB',      # White text
    'text_secondary': '#D1D5DB',    # Light gray text
    'text_muted': '#9CA3AF',        # Muted gray
    
    # Chart colors
    'chart_blue': '#3B82F6',
    'chart_green': '#10B981',
    'chart_red': '#EF4444',
    'chart_yellow': '#F59E0B',
    'chart_purple': '#8B5CF6',
    'chart_cyan': '#06B6D4',
    'chart_pink': '#EC4899',
    'chart_orange': '#F97316',
    
    # Status colors
    'success': '#10B981',
    'warning': '#F59E0B',
    'danger': '#EF4444',
    'info': '#3B82F6',
}

# =============================================================================
# PAGE CONFIG
# =============================================================================
st.set_page_config(
    page_title="MEF Portfolio Strategy",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Force dark theme styling - Minimal Creative Design
st.markdown("""
<style>
    /* Import creative fonts - Sora for headings, Outfit for body */
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700;800&family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Force dark background everywhere - no white bars */
    html, body, .stApp, .main, [data-testid="stAppViewContainer"], 
    [data-testid="stHeader"], header, .stApp > header,
    [data-testid="stAppViewBlockContainer"],
    .stMainBlockContainer, [data-testid="stMain"] {
        background-color: #0a0a0f !important;
    }
    
    /* Fix white strip on right side - hide scrollbar area background */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
        background: #0a0a0f;
    }
    
    ::-webkit-scrollbar-track {
        background: #0a0a0f;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #27272a;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #3f3f46;
    }
    
    /* Force the entire viewport to be dark */
    [data-testid="stAppViewContainer"] > section {
        background-color: #0a0a0f !important;
    }
    
    /* Hide default header completely */
    header[data-testid="stHeader"] {
        background-color: #0a0a0f !important;
        border-bottom: none !important;
    }
    
    /* Hide the sidebar collapse button text (keyboard_double_arrow_right) */
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    button[kind="headerNoPadding"],
    [data-testid="baseButton-headerNoPadding"] {
        background-color: #0a0a0f !important;
        color: #8b5cf6 !important;
    }
    
    /* Style the collapse button icon properly */
    [data-testid="stSidebarCollapsedControl"] span,
    [data-testid="collapsedControl"] span,
    button[kind="headerNoPadding"] span {
        font-family: 'Material Icons' !important;
        font-size: 0 !important;
        visibility: hidden;
    }
    
    [data-testid="stSidebarCollapsedControl"]::after,
    [data-testid="collapsedControl"]::after {
        content: "☰";
        font-size: 1.25rem;
        color: #8b5cf6;
        visibility: visible;
    }
    
    /* Override Streamlit's default light text */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {
        color: #ffffff !important;
        font-family: 'Sora', sans-serif !important;
        letter-spacing: -0.03em;
    }
    
    .stApp p, .stApp span, .stApp div {
        color: #a1a1aa;
        font-family: 'Outfit', sans-serif;
    }
    
    /* Main title styling - bold and impactful */
    h1[data-testid="stHeading"] {
        font-family: 'Sora', sans-serif !important;
        font-weight: 700 !important;
        font-size: 2.5rem !important;
        letter-spacing: -0.04em !important;
        background: linear-gradient(135deg, #ffffff 0%, #a1a1aa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* File Uploader Styling - Minimal dark */
    [data-testid="stFileUploader"] {
        background-color: rgba(255,255,255,0.03) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        transition: all 0.2s ease;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(139, 92, 246, 0.5) !important;
        background-color: rgba(139, 92, 246, 0.05) !important;
    }
    
    [data-testid="stFileUploader"] > div {
        background-color: transparent !important;
    }
    
    [data-testid="stFileUploader"] section {
        background-color: transparent !important;
        border: none !important;
        padding: 1.5rem !important;
    }
    
    [data-testid="stFileUploader"] section > div {
        color: #71717a !important;
        font-family: 'Outfit', sans-serif !important;
    }
    
    [data-testid="stFileUploader"] button {
        background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        font-family: 'Outfit', sans-serif !important;
        transition: all 0.2s ease;
    }
    
    [data-testid="stFileUploader"] button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 20px rgba(139, 92, 246, 0.3);
    }
    
    [data-testid="stFileUploader"] small {
        color: #52525b !important;
    }
    
    /* Drag and drop text */
    [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] p {
        color: #71717a !important;
        font-weight: 400 !important;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# CUSTOM STYLING - Minimal Creative Theme
# =============================================================================
st.markdown(f"""
<style>
    /* Global font - Outfit for clean, modern look */
    html, body, [class*="css"] {{
        font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    
    /* Main container - more breathing room */
    .main .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
        background-color: #0a0a0f;
    }}
    
    /* FORCE ALL HEADERS TO BE VISIBLE - Sora font for headings */
    .main h1, .main h2, .main h3, .main h4, .main h5, .main h6,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4 {{
        color: #FFFFFF !important;
        font-family: 'Sora', sans-serif !important;
        font-weight: 600 !important;
        opacity: 1 !important;
        letter-spacing: -0.02em;
    }}
    
    /* Force paragraphs and captions to be visible - Outfit font */
    .main p, .stCaption, .stMarkdown p {{
        color: #a1a1aa !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    
    /* Metric cards - Minimal glassmorphism style */
    [data-testid="metric-container"] {{
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }}
    
    [data-testid="metric-container"]:hover {{
        border-color: rgba(139, 92, 246, 0.3);
        background: rgba(139, 92, 246, 0.05);
    }}
    
    [data-testid="metric-container"] label {{
        color: #71717a !important;
        font-size: 0.75rem !important;
        font-weight: 500 !important;
        font-family: 'Outfit', sans-serif !important;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }}
    
    [data-testid="metric-container"] [data-testid="stMetricValue"] {{
        color: #ffffff !important;
        font-size: 2rem !important;
        font-weight: 600 !important;
        font-family: 'Sora', sans-serif !important;
        letter-spacing: -0.02em;
    }}
    
    [data-testid="metric-container"] [data-testid="stMetricDelta"] {{
        color: #8b5cf6 !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    
    /* Tab styling - Clean minimal */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        background-color: rgba(255, 255, 255, 0.03);
        padding: 0.5rem;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.06);
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background-color: transparent;
        border-radius: 8px;
        color: #71717a !important;
        font-weight: 500;
        font-family: 'Outfit', sans-serif !important;
        padding: 0.75rem 1.5rem;
        font-size: 0.9rem;
        transition: all 0.2s ease;
    }}
    
    .stTabs [data-baseweb="tab"]:hover {{
        background-color: rgba(255, 255, 255, 0.05);
        color: #ffffff !important;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%);
        color: #FFFFFF !important;
        font-weight: 600;
        box-shadow: 0 4px 20px rgba(139, 92, 246, 0.3);
    }}
    
    /* Sidebar styling - Dark minimal */
    [data-testid="stSidebar"] {{
        background: #0a0a0f;
        border-right: 1px solid rgba(255, 255, 255, 0.06);
    }}
    
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{
        color: #FFFFFF !important;
        font-family: 'Sora', sans-serif !important;
    }}
    
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label {{
        color: #71717a !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    
    /* DataFrame styling */
    .stDataFrame {{
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid {COLORS['bg_hover']};
    }}
    
    /* Buttons - Minimal with purple accent */
    .stButton > button {{
        background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-family: 'Outfit', sans-serif !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.7rem 1.25rem !important;
        transition: all 0.2s ease;
        letter-spacing: 0.01em;
    }}
    
    .stButton > button:hover {{
        box-shadow: 0 4px 20px rgba(139, 92, 246, 0.4) !important;
        transform: translateY(-1px);
        color: #FFFFFF !important;
    }}
    
    .stButton > button p, .stButton > button span,
    .stButton > button div, .stButton > button * {{
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }}
    
    /* Sidebar refresh button specific styling */
    [data-testid="stSidebar"] .stButton > button {{
        background: linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%) !important;
        color: #FFFFFF !important;
    }}
    
    [data-testid="stSidebar"] .stButton > button p {{
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }}
    
    /* Primary button */
    .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
    }}
    
    /* Alert boxes - Minimal */
    .stAlert {{
        border-radius: 10px;
        border: none;
        background-color: rgba(255, 255, 255, 0.03) !important;
    }}
    
    /* Selectbox and inputs - Minimal dark */
    .stSelectbox > div > div,
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {{
        background-color: rgba(255, 255, 255, 0.03) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px;
        font-family: 'Outfit', sans-serif !important;
    }}
    
    .stSelectbox > div > div:focus-within,
    .stTextInput > div > div > input:focus {{
        border-color: rgba(139, 92, 246, 0.5) !important;
        box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.1);
    }}
    
    /* Radio buttons */
    .stRadio > div {{
        background-color: rgba(255, 255, 255, 0.03);
        padding: 0.75rem;
        border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }}
    
    .stRadio label {{
        color: #FFFFFF !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    
    /* Info/Warning boxes styling */
    div[data-testid="stAlert"] {{
        background-color: rgba(139, 92, 246, 0.1) !important;
        border-left: 3px solid #8b5cf6 !important;
        color: #FFFFFF !important;
    }}
    
    div[data-testid="stAlert"] p {{
        color: #e4e4e7 !important;
    }}
    
    /* Caption text */
    .stCaption {{
        color: #52525b !important;
        font-family: 'Outfit', sans-serif !important;
    }}
    
    /* DataFrame styling - Minimal dark */
    .stDataFrame {{
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
    }}
    
    /* Divider/Separator */
    hr {{
        border-color: rgba(255, 255, 255, 0.06) !important;
    }}
    
    /* Fix any remaining white areas */
    section[data-testid="stSidebar"] > div {{
        background-color: #0a0a0f !important;
    }}
    
    .element-container {{
        background-color: transparent !important;
    }}
    
    /* Ensure plotly charts have no white background */
    .js-plotly-plot, .plotly {{
        background-color: transparent !important;
    }}
    
    /* Footer area */
    footer {{
        background-color: #0a0a0f !important;
    }}
    
    /* Expandable sections */
    .streamlit-expanderHeader {{
        background-color: rgba(255, 255, 255, 0.03) !important;
        color: #ffffff !important;
        border-radius: 8px;
    }}
    
    /* Progress bar styling */
    .stProgress > div > div {{
        background: linear-gradient(90deg, #8b5cf6 0%, #6366f1 100%);
    }}
</style>
""", unsafe_allow_html=True)


# =============================================================================
# BENCHMARK OPTIONS
# =============================================================================
BENCHMARK_OPTIONS = {
    'IWM': 'Russell 2000 (Small Cap)',
    'MDY': 'S&P MidCap 400',
    'IVOO': 'S&P MidCap 400 (Vanguard)',
    'SPY': 'S&P 500 (Large Cap)',
    'QQQ': 'Nasdaq 100 (Tech)',
    'DIA': 'Dow Jones Industrial',
    'VTI': 'Total Stock Market',
}


# =============================================================================
# CACHED DATA FUNCTIONS
# =============================================================================
@st.cache_data(ttl=3600, show_spinner=False)
def cached_load_portfolio(file_content, file_name):
    """Load portfolio from uploaded file with caching."""
    import tempfile
    
    suffix = '.xlsx' if file_name.endswith('.xlsx') else '.csv'
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(file_content)
        tmp_path = tmp.name
    
    if suffix == '.csv':
        df = pd.read_csv(tmp_path)
        df.columns = [str(col).strip().lower().replace(' ', '_').replace('.', '') for col in df.columns]
    else:
        df = load_portfolio(tmp_path)
    
    os.unlink(tmp_path)
    return df


@st.cache_data(ttl=3600, show_spinner="📡 Fetching market data...")
def cached_fetch_market_data(tickers_tuple, benchmark_ticker, period):
    """Fetch market data with caching."""
    tickers = list(tickers_tuple)
    return fetch_market_data(tickers, benchmark_ticker, period)


@st.cache_data(ttl=3600, show_spinner=False)
def load_demo_portfolio():
    """Load demo portfolio if no file is uploaded."""
    demo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'MEF Portfolio.xlsx')
    if os.path.exists(demo_path):
        return load_portfolio(demo_path)
    else:
        return pd.DataFrame({
            'ticker': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'JPM', 'JNJ'],
            'company': ['Apple', 'Microsoft', 'Alphabet', 'Amazon', 'Meta', 'NVIDIA', 'JPMorgan', 'J&J'],
            'quantity': [100, 80, 50, 40, 60, 30, 70, 90],
            'total_cost': [15000, 20000, 7000, 6000, 18000, 12000, 10000, 14000],
            'sector': ['TMT', 'TMT', 'TMT', 'TMT', 'TMT', 'TMT', 'Financials', 'Health Care']
        })


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
def format_currency(value):
    """Format number as currency."""
    if value >= 1e9:
        return f"${value/1e9:.2f}B"
    elif value >= 1e6:
        return f"${value/1e6:.2f}M"
    elif value >= 1e3:
        return f"${value/1e3:.1f}K"
    else:
        return f"${value:,.2f}"


def get_beta_indicator(beta):
    """Return indicator based on beta value."""
    if beta > 1.2:
        return "🔴", "High"
    elif beta < 0.9:
        return "🔵", "Low"
    else:
        return "🟢", "Neutral"


def create_correlation_heatmap(corr_matrix, full_width=False):
    """Create a correlation heatmap with high contrast colors - optimized for readability."""
    n_tickers = len(corr_matrix)
    
    # Always show annotations when full width, adaptive font size
    if full_width:
        # Full width mode - larger cells, always show annotations
        cell_size = max(28, min(40, 900 // n_tickers))  # Scale to fit ~900px width
        font_size = max(8, min(11, 280 // n_tickers))   # Scale font proportionally
        show_annotations = True
        chart_height = max(500, n_tickers * cell_size + 150)
    else:
        # Compact mode for side-by-side layout
        if n_tickers > 15:
            cell_size = 22
            font_size = 7
            show_annotations = False
        elif n_tickers > 10:
            cell_size = 28
            font_size = 8
            show_annotations = True
        else:
            cell_size = 35
            font_size = 10
            show_annotations = True
        chart_height = max(400, min(700, n_tickers * cell_size + 120))
    
    fig = px.imshow(
        corr_matrix.round(2),
        labels=dict(x="Ticker", y="Ticker", color="Corr"),
        x=corr_matrix.columns,
        y=corr_matrix.index,
        color_continuous_scale=[
            [0, '#DC2626'],      # Red for negative
            [0.5, '#1F2937'],    # Dark gray for zero
            [1, '#2563EB']       # Blue for positive
        ],
        zmin=-1, zmax=1,
        aspect="equal"  # Square cells look better
    )
    
    # Update hover template for better readability
    fig.update_traces(
        hovertemplate="<b>%{x}</b> vs <b>%{y}</b><br>Correlation: %{z:.2f}<extra></extra>"
    )
    
    fig.update_layout(
        title=dict(
            text="<b>Asset Correlation Matrix</b>",
            font=dict(size=18 if full_width else 16, color=COLORS['text_primary']),
            x=0,
            xanchor='left'
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=COLORS['text_secondary'], size=11 if full_width else 10),
        height=chart_height,
        margin=dict(l=100 if full_width else 80, r=60 if full_width else 40, t=60, b=100 if full_width else 80),
        coloraxis_colorbar=dict(
            title=dict(text="Corr", font=dict(color=COLORS['text_secondary'], size=12)),
            tickfont=dict(color=COLORS['text_secondary'], size=11),
            tickvals=[-1, -0.5, 0, 0.5, 1],
            len=0.8 if full_width else 0.7,
            thickness=18 if full_width else 15,
            x=1.02
        ),
        xaxis=dict(
            tickangle=45,
            tickfont=dict(size=11 if full_width else 9, color=COLORS['text_primary'] if full_width else COLORS['text_secondary']),
            side='bottom'
        ),
        yaxis=dict(
            tickfont=dict(size=11 if full_width else 9, color=COLORS['text_primary'] if full_width else COLORS['text_secondary'])
        )
    )
    
    # Add annotations
    if show_annotations:
        annotations = []
        for i, row in enumerate(corr_matrix.index):
            for j, col in enumerate(corr_matrix.columns):
                val = corr_matrix.loc[row, col]
                # High contrast text color based on cell value
                if abs(val) > 0.5:
                    color = '#ffffff'
                elif abs(val) > 0.3:
                    color = '#d1d5db'
                else:
                    color = '#9ca3af'
                annotations.append(dict(
                    x=j, y=i,
                    text=f"{val:.2f}",
                    font=dict(size=font_size, color=color),
                    showarrow=False
                ))
        fig.update_layout(annotations=annotations)
    
    return fig


def create_risk_weight_chart(weights, risk_contribution):
    """Create a Risk Efficiency chart - shows excess risk (risk contribution - weight).
    
    Positive values (red) = Stock contributes MORE risk than its weight justifies (inefficient)
    Negative values (green) = Stock contributes LESS risk than its weight (efficient/defensive)
    """
    common_tickers = [t for t in weights.index if t in risk_contribution.index]
    
    # Calculate excess risk: risk contribution - weight
    # Positive = inefficient (risk > weight), Negative = efficient (risk < weight)
    excess_risk = {}
    for t in common_tickers:
        weight_pct = weights[t] * 100
        risk_pct = risk_contribution[t]
        excess_risk[t] = risk_pct - weight_pct
    
    # Sort by excess risk (most inefficient at top)
    sorted_tickers = sorted(excess_risk.keys(), key=lambda t: excess_risk[t], reverse=True)
    
    n_tickers = len(sorted_tickers)
    bar_height = max(18, min(28, 600 // n_tickers))
    
    excess_vals = [excess_risk[t] for t in sorted_tickers]
    weight_vals = [weights[t] * 100 for t in sorted_tickers]
    risk_vals = [risk_contribution[t] for t in sorted_tickers]
    
    # Color based on excess risk: red for positive (inefficient), green for negative (efficient)
    bar_colors = ['#EF4444' if v > 0 else '#10B981' for v in excess_vals]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=sorted_tickers,
        x=excess_vals,
        orientation='h',
        marker=dict(
            color=bar_colors,
            line=dict(width=0)
        ),
        text=[f'{v:+.1f}%' for v in excess_vals],
        textposition='outside',
        textfont=dict(size=10, color=[COLORS['chart_red'] if v > 0 else COLORS['chart_green'] for v in excess_vals]),
        hovertemplate=(
            "<b>%{y}</b><br>" +
            "Excess Risk: %{x:+.1f}%<br>" +
            "<extra></extra>"
        ),
        customdata=list(zip(weight_vals, risk_vals)),
    ))
    
    # Add custom hover with full details
    fig.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>" +
            "Weight: %{customdata[0]:.1f}%<br>" +
            "Risk: %{customdata[1]:.1f}%<br>" +
            "Excess Risk: %{x:+.1f}%<br>" +
            "<extra></extra>"
        )
    )
    
    chart_height = max(450, min(750, n_tickers * bar_height + 120))
    
    # Find the max absolute value for symmetric axis
    max_abs = max(abs(min(excess_vals)), abs(max(excess_vals))) * 1.3
    
    fig.update_layout(
        title=dict(
            text="<b>Risk Efficiency by Holding</b>",
            font=dict(size=16, color=COLORS['text_primary']),
            x=0,
            xanchor='left'
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=COLORS['text_secondary']),
        height=chart_height,
        margin=dict(l=70, r=100, t=80, b=60),
        showlegend=False,
        xaxis=dict(
            title=dict(
                text="← Efficient (Lower Risk)          Excess Risk (%)          Inefficient (Higher Risk) →",
                font=dict(color=COLORS['text_muted'], size=10)
            ),
            range=[-max_abs, max_abs],
            gridcolor='rgba(255,255,255,0.06)',
            zerolinecolor='rgba(255,255,255,0.3)',
            zerolinewidth=2,
            tickfont=dict(color=COLORS['text_secondary'], size=10),
            tickformat='+.0f'
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0)',
            tickfont=dict(color=COLORS['text_primary'], size=10)
        )
    )
    
    # Add a vertical line at zero for reference
    fig.add_vline(x=0, line_width=2, line_color='rgba(255,255,255,0.3)')
    
    return fig


# =============================================================================
# MAIN APP
# =============================================================================
def main():
    # -------------------------------------------------------------------------
    # SIDEBAR
    # -------------------------------------------------------------------------
    with st.sidebar:
        st.markdown(f"""
        <div style='text-align: left; padding: 1.25rem 0;'>
            <h1 style='color: #ffffff; font-size: 1.5rem; margin: 0; font-weight: 700;
                       font-family: Sora, sans-serif; letter-spacing: -0.03em;'>
                MEF<span style='color: #8b5cf6;'>.</span>
            </h1>
            <p style='color: #52525b; font-size: 0.75rem; margin-top: 0.25rem; margin-bottom: 0;
                      font-family: Outfit, sans-serif; letter-spacing: 0.05em; text-transform: uppercase;'>
                Strategy Dashboard
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Configuration
        st.markdown("""
        <p style='font-family: Outfit, sans-serif; font-size: 0.7rem; font-weight: 500; 
                  color: #52525b; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 0.75rem;'>
            Configuration
        </p>
        """, unsafe_allow_html=True)
        
        # Benchmark selector with SP400 options
        benchmark_ticker = st.selectbox(
            "Benchmark Index",
            options=list(BENCHMARK_OPTIONS.keys()),
            index=0,  # Default to IWM
            format_func=lambda x: f"{x} - {BENCHMARK_OPTIONS[x]}",
            help="Select benchmark for beta calculation"
        )
        
        period = st.selectbox(
            "Historical Period",
            options=['3mo', '6mo', '1y', '2y', '5y'],
            index=2,
            help="Select historical data period"
        )
        
        st.markdown("---")
        
        # Refresh button
        if st.button("Refresh", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        
        st.markdown("---")
        
        # Version info (minimal)
        st.caption("v1.0")
    
    # -------------------------------------------------------------------------
    # MAIN CONTENT
    # -------------------------------------------------------------------------
    # Creative minimal title
    st.markdown("""
    <h1 style='font-family: Sora, sans-serif; font-size: 2.25rem; font-weight: 700; 
               letter-spacing: -0.04em; margin-bottom: 0.5rem; color: #ffffff;'>
        Portfolio Strategy<span style='color: #8b5cf6;'>.</span>
    </h1>
    """, unsafe_allow_html=True)
    
    # Load data
    try:
        portfolio_df = load_demo_portfolio()
        
        tickers = get_tickers(portfolio_df)
        
        market_data = cached_fetch_market_data(
            tuple(tickers),
            benchmark_ticker.upper(),
            period
        )
        
        analyzer = PortfolioAnalyzer(market_data, portfolio_df)
        
    except Exception as e:
        st.error(f"❌ Error loading data: {str(e)}")
        st.stop()
    
    # -------------------------------------------------------------------------
    # TOP METRICS SECTION
    # -------------------------------------------------------------------------
    st.markdown("""
    <p style='font-family: Outfit, sans-serif; font-size: 0.75rem; font-weight: 500; 
              color: #52525b; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 1rem;'>
        Key Metrics
    </p>
    """, unsafe_allow_html=True)
    
    portfolio_metrics = analyzer.calculate_portfolio_metrics(benchmark_ticker)
    weights = analyzer.weights
    
    # Calculate Total AUM
    latest_prices = market_data.iloc[-1]
    quantity_map = dict(zip(
        portfolio_df['ticker'].str.upper(),
        portfolio_df['quantity']
    ))
    total_aum = sum(
        latest_prices.get(t, 0) * quantity_map.get(t, 0) 
        for t in tickers
    )
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="TOTAL AUM",
            value=format_currency(total_aum)
        )
    
    with col2:
        beta = portfolio_metrics['Portfolio Beta']
        indicator, status = get_beta_indicator(beta)
        st.metric(
            label=f"PORTFOLIO BETA {indicator}",
            value=f"{beta:.3f}",
            delta=f"vs {benchmark_ticker}"
        )
    
    with col3:
        vol = portfolio_metrics['Portfolio Volatility']
        st.metric(
            label="ANNUALIZED VOLATILITY",
            value=f"{vol:.1%}"
        )
    
    with col4:
        exp_ret = portfolio_metrics['Portfolio Expected Return']
        st.metric(
            label="EXPECTED RETURN",
            value=f"{exp_ret:.1%}"
        )
    
    st.markdown("---")
    
    # -------------------------------------------------------------------------
    # TABS
    # -------------------------------------------------------------------------
    tab1, tab2, tab3 = st.tabs([
        "Holdings", 
        "Risk", 
        "Simulate"
    ])
    
    # =========================================================================
    # TAB 1: HOLDINGS MONITOR
    # =========================================================================
    with tab1:
        st.markdown("""
        <h2 style='font-family: Sora, sans-serif; font-size: 1.25rem; font-weight: 600; 
                   color: #ffffff; letter-spacing: -0.02em; margin-bottom: 0.25rem;'>
            Holdings Overview
        </h2>
        <p style='font-family: Outfit, sans-serif; font-size: 0.85rem; color: #52525b; margin-bottom: 1rem;'>
            Current positions and allocations
        </p>
        """, unsafe_allow_html=True)
        
        display_df = portfolio_df.copy()
        
        if 'weight' not in display_df.columns:
            display_df['weight'] = display_df['ticker'].str.upper().map(
                lambda t: weights.get(t, 0) * 100
            )
        
        display_df['current_value'] = display_df.apply(
            lambda row: latest_prices.get(row['ticker'].upper(), 0) * row['quantity'],
            axis=1
        )
        
        display_df = display_df.sort_values('weight', ascending=False)
        
        column_config = {
            "ticker": st.column_config.TextColumn("Ticker", width="small"),
            "quantity": st.column_config.NumberColumn("Shares", format="%d"),
            "weight": st.column_config.ProgressColumn(
                "Weight %",
                format="%.1f%%",
                min_value=0,
                max_value=display_df['weight'].max() * 1.1
            ),
            "current_value": st.column_config.NumberColumn("Market Value", format="$%.2f"),
            "sector": st.column_config.TextColumn("Sector"),
            "total_cost": st.column_config.NumberColumn("Cost Basis", format="$%.2f"),
        }
        
        display_cols = ['ticker']
        if 'company' in display_df.columns:
            display_cols.append('company')
        display_cols.extend(['quantity', 'weight', 'current_value'])
        if 'sector' in display_df.columns:
            display_cols.append('sector')
        if 'total_cost' in display_df.columns:
            display_cols.append('total_cost')
        
        available_cols = [c for c in display_cols if c in display_df.columns]
        
        st.dataframe(
            display_df[available_cols],
            column_config=column_config,
            use_container_width=True,
            hide_index=True,
            height=min(600, len(display_df) * 40 + 50)
        )
        
        # Sector breakdown
        if 'sector' in display_df.columns:
            st.write("**Sector Allocation**")
            
            sector_weights = display_df.groupby('sector')['weight'].sum().sort_values(ascending=True)
            
            fig_sector = go.Figure(go.Bar(
                x=sector_weights.values,
                y=sector_weights.index,
                orientation='h',
                marker=dict(
                    color=sector_weights.values,
                    colorscale=[[0, COLORS['chart_cyan']], [1, COLORS['chart_blue']]],
                ),
                text=[f'{v:.1f}%' for v in sector_weights.values],
                textposition='outside',
                textfont=dict(color=COLORS['text_primary'], size=12)
            ))
            
            fig_sector.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=COLORS['text_secondary']),
                showlegend=False,
                height=350,
                margin=dict(l=120, r=80, t=20, b=50),
                xaxis=dict(
                    title="Weight (%)",
                    gridcolor=COLORS['bg_hover'],
                    tickfont=dict(color=COLORS['text_secondary'])
                ),
                yaxis=dict(
                    tickfont=dict(color=COLORS['text_primary'], size=12)
                )
            )
            
            st.plotly_chart(fig_sector, use_container_width=True)
    
    # =========================================================================
    # TAB 2: RISK ENGINE
    # =========================================================================
    with tab2:
        st.markdown("""
        <h2 style='font-family: Sora, sans-serif; font-size: 1.25rem; font-weight: 600; 
                   color: #ffffff; letter-spacing: -0.02em; margin-bottom: 0.25rem;'>
            Risk Analysis
        </h2>
        <p style='font-family: Outfit, sans-serif; font-size: 0.85rem; color: #52525b; margin-bottom: 1.5rem;'>
            Portfolio risk exposures and correlations
        </p>
        """, unsafe_allow_html=True)
        
        # =====================================================================
        # CORRELATION MATRIX - Full Width Section
        # =====================================================================
        st.markdown("""
        <p style='font-family: Outfit, sans-serif; font-size: 0.8rem; font-weight: 600; 
                  color: #8b5cf6; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.05em;'>
            📊 Asset Correlation Matrix
        </p>
        <p style='font-family: Outfit, sans-serif; font-size: 0.75rem; color: #52525b; margin-bottom: 1rem;'>
            Pairwise correlations between all portfolio holdings and benchmark
        </p>
        """, unsafe_allow_html=True)
        
        corr_matrix = analyzer.get_correlation_matrix(include_benchmark=True)
        fig_corr = create_correlation_heatmap(corr_matrix, full_width=True)
        st.plotly_chart(fig_corr, use_container_width=True)
        
        st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)
        
        # =====================================================================
        # RISK CONTRIBUTION - Side by Side with Top Contributors
        # =====================================================================
        col_left, col_right = st.columns([1.3, 0.7])
        
        with col_left:
            st.markdown("""
            <p style='font-family: Outfit, sans-serif; font-size: 0.8rem; font-weight: 600; 
                      color: #8b5cf6; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.05em;'>
                📊 Risk Efficiency Analysis
            </p>
            """, unsafe_allow_html=True)
            
            risk_contribution = analyzer.calculate_risk_contribution(benchmark_ticker)
            fig_risk = create_risk_weight_chart(weights, risk_contribution)
            st.plotly_chart(fig_risk, use_container_width=True)
        
        with col_right:
            st.markdown("""
            <p style='font-family: Outfit, sans-serif; font-size: 0.8rem; font-weight: 600; 
                      color: #8b5cf6; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.05em;'>
                ⚠️ Top Risk Contributors
            </p>
            """, unsafe_allow_html=True)
            
            top_risk = risk_contribution.head(5)
            
            for ticker, contrib in top_risk.items():
                weight_val = weights.get(ticker, 0) * 100
                is_inefficient = contrib > weight_val
                color = COLORS['chart_red'] if is_inefficient else COLORS['chart_green']
                status = "↑" if is_inefficient else "✓"
                
                st.markdown(f"""
                <div style='background: rgba(255,255,255,0.03); padding: 0.75rem 1rem; 
                            border-radius: 8px; margin-bottom: 0.4rem;
                            border-left: 3px solid {color};'>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <span style='font-weight: 700; color: #ffffff; font-size: 0.95rem;'>{ticker}</span>
                        <span style='color: {color}; font-weight: 600; font-size: 0.85rem;'>{status}</span>
                    </div>
                    <div style='display: flex; gap: 1rem; margin-top: 0.25rem;'>
                        <span style='color: #71717a; font-size: 0.75rem;'>
                            Risk: <b style='color: {color};'>{contrib:.1f}%</b>
                        </span>
                        <span style='color: #71717a; font-size: 0.75rem;'>
                            Weight: <b style='color: #a1a1aa;'>{weight_val:.1f}%</b>
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # Bottom row: Individual metrics table
        st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
        
        col_metrics, col_empty = st.columns([1, 0.01])
        
        with col_metrics:
            st.markdown("""
            <p style='font-family: Outfit, sans-serif; font-size: 0.8rem; font-weight: 600; 
                      color: #8b5cf6; margin-bottom: 0.5rem; text-transform: uppercase; letter-spacing: 0.05em;'>
                📈 Individual Metrics
            </p>
            """, unsafe_allow_html=True)
            
            individual_metrics = analyzer.calculate_individual_metrics(benchmark_ticker)
            
            metrics_display = individual_metrics.copy()
            metrics_display['Annualized Volatility'] = metrics_display['Annualized Volatility'].apply(lambda x: f"{x:.1%}")
            metrics_display['Beta'] = metrics_display['Beta'].apply(lambda x: f"{x:.2f}")
            metrics_display['Correlation to Bench'] = metrics_display['Correlation to Bench'].apply(lambda x: f"{x:.2f}")
            
            st.dataframe(
                metrics_display.reset_index(),
                use_container_width=True,
                hide_index=True,
                height=350
            )
    
    # =========================================================================
    # TAB 3: TRADE SIMULATOR
    # =========================================================================
    with tab3:
        st.markdown("""
        <h2 style='font-family: Sora, sans-serif; font-size: 1.25rem; font-weight: 600; 
                   color: #ffffff; letter-spacing: -0.02em; margin-bottom: 0.25rem;'>
            Trade Simulator
        </h2>
        <p style='font-family: Outfit, sans-serif; font-size: 0.85rem; color: #52525b; margin-bottom: 1rem;'>
            Test trade ideas before executing
        </p>
        """, unsafe_allow_html=True)
        
        col_input, col_output = st.columns([1, 2])
        
        with col_input:
            st.write("**📝 Trade Parameters**")
            
            available_tickers = sorted(tickers)
            
            selected_ticker = st.selectbox(
                "Select Ticker",
                options=["-- Select --"] + available_tickers,
                index=0
            )
            
            trade_type = st.radio(
                "Trade Type",
                options=["Buy", "Sell"],
                horizontal=True
            )
            
            if selected_ticker != "-- Select --":
                current_qty = portfolio_df[
                    portfolio_df['ticker'].str.upper() == selected_ticker.upper()
                ]['quantity'].values
                current_qty = current_qty[0] if len(current_qty) > 0 else 0
                
                st.info(f"📍 Current position: **{current_qty:.0f} shares**")
                
                max_sell = int(current_qty) if trade_type == "Sell" else 10000
                
                trade_qty = st.number_input(
                    f"Shares to {trade_type}",
                    min_value=1,
                    max_value=max_sell if max_sell > 0 else 10000,
                    value=min(50, max_sell) if max_sell > 0 else 50,
                    step=1
                )
                
                st.markdown("**Quick Actions:**")
                col_q1, col_q2 = st.columns(2)
                with col_q1:
                    if st.button("2x Position", use_container_width=True, disabled=trade_type=="Sell"):
                        trade_qty = int(current_qty)
                with col_q2:
                    if st.button("½ Position", use_container_width=True, disabled=trade_type=="Buy"):
                        trade_qty = int(current_qty // 2)
                
                simulate_btn = st.button(
                    f"🔮 Simulate {trade_type}",
                    type="primary",
                    use_container_width=True
                )
            else:
                trade_qty = 0
                simulate_btn = False
        
        with col_output:
            st.write("**📊 Impact Analysis**")
            
            if selected_ticker != "-- Select --" and simulate_btn:
                try:
                    qty_change = trade_qty if trade_type == "Buy" else -trade_qty
                    
                    result = analyzer.simulate_trade(
                        ticker=selected_ticker,
                        quantity_change=qty_change,
                        benchmark_ticker=benchmark_ticker
                    )
                    
                    # Trade summary header
                    st.markdown(f"""
                    <div style='background: linear-gradient(135deg, {COLORS["primary"]} 0%, {COLORS["chart_purple"]} 100%); 
                                padding: 1.25rem; border-radius: 12px; margin-bottom: 1.5rem;'>
                        <h3 style='color: white; margin: 0; font-size: 1.25rem;'>
                            {trade_type.upper()} {trade_qty} shares of {selected_ticker}
                        </h3>
                        <p style='color: rgba(255,255,255,0.85); margin: 0.5rem 0 0 0; font-size: 1rem;'>
                            {result['Trade']['Current Quantity']:.0f} → {result['Trade']['New Quantity']:.0f} shares
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Metrics comparison
                    metric_cols = st.columns(3)
                    
                    with metric_cols[0]:
                        delta_beta = result['Change']['Portfolio Beta']
                        st.metric(
                            label="PORTFOLIO BETA",
                            value=f"{result['After']['Portfolio Beta']:.3f}",
                            delta=f"{delta_beta:+.3f}"
                        )
                    
                    with metric_cols[1]:
                        delta_vol = result['Change']['Portfolio Volatility']
                        st.metric(
                            label="VOLATILITY",
                            value=f"{result['After']['Portfolio Volatility']:.1%}",
                            delta=f"{delta_vol:+.2%}"
                        )
                    
                    with metric_cols[2]:
                        delta_ret = result['Change']['Portfolio Expected Return']
                        st.metric(
                            label="EXPECTED RETURN",
                            value=f"{result['After']['Portfolio Expected Return']:.1%}",
                            delta=f"{delta_ret:+.2%}"
                        )
                    
                    # Weight change chart
                    st.write("**Weight Impact**")
                    
                    weight_before = result['Trade']['Weight Before'] * 100
                    weight_after = result['Trade']['Weight After'] * 100
                    
                    fig_weight = go.Figure()
                    
                    fig_weight.add_trace(go.Bar(
                        x=['Before', 'After'],
                        y=[weight_before, weight_after],
                        marker_color=[COLORS['chart_blue'], 
                                     COLORS['chart_green'] if weight_after >= weight_before else COLORS['chart_red']],
                        text=[f'{weight_before:.2f}%', f'{weight_after:.2f}%'],
                        textposition='outside',
                        textfont=dict(color=COLORS['text_primary'], size=14, weight=600)
                    ))
                    
                    fig_weight.update_layout(
                        title=dict(
                            text=f"<b>{selected_ticker} Weight Change</b>",
                            font=dict(color=COLORS['text_primary'], size=16)
                        ),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font=dict(color=COLORS['text_secondary']),
                        height=280,
                        margin=dict(l=50, r=50, t=60, b=50),
                        yaxis=dict(
                            title="Weight (%)",
                            gridcolor=COLORS['bg_hover'],
                            tickfont=dict(color=COLORS['text_secondary'])
                        ),
                        xaxis=dict(tickfont=dict(color=COLORS['text_primary'], size=13)),
                        showlegend=False
                    )
                    
                    st.plotly_chart(fig_weight, use_container_width=True)
                    
                    # Interpretation
                    st.write("**💡 Trade Impact Summary**")
                    
                    interpretations = []
                    
                    if delta_beta > 0.05:
                        interpretations.append(f"⚠️ **Higher Market Sensitivity** — Beta increases by {delta_beta:.3f}")
                    elif delta_beta < -0.05:
                        interpretations.append(f"🛡️ **More Defensive** — Beta decreases by {abs(delta_beta):.3f}")
                    
                    if delta_vol > 0.01:
                        interpretations.append(f"📈 **Higher Volatility** — Expect larger daily swings")
                    elif delta_vol < -0.01:
                        interpretations.append(f"📉 **Lower Volatility** — More stable returns")
                    
                    if not interpretations:
                        interpretations.append("✅ **Minimal Impact** — Trade has negligible effect on portfolio risk")
                    
                    for interp in interpretations:
                        st.markdown(interp)
                    
                except Exception as e:
                    st.error(f"Error simulating trade: {str(e)}")
            
            elif selected_ticker == "-- Select --":
                st.markdown(f"""
                <div style='background: {COLORS["bg_card"]}; padding: 2.5rem; 
                            border-radius: 16px; text-align: center; border: 2px dashed {COLORS["bg_hover"]};'>
                    <h3 style='color: {COLORS["text_muted"]}; margin: 0;'>👈 Select a ticker to simulate</h3>
                    <p style='color: {COLORS["text_muted"]}; margin-top: 0.75rem;'>
                        Choose a stock and enter the trade quantity to see portfolio impact.
                    </p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style='background: {COLORS["bg_card"]}; padding: 2.5rem; 
                            border-radius: 16px; text-align: center; border: 2px solid {COLORS["primary"]};'>
                    <h3 style='color: {COLORS["text_secondary"]}; margin: 0;'>🔮 Ready to simulate</h3>
                    <p style='color: {COLORS["text_muted"]}; margin-top: 0.75rem;'>
                        Click the simulate button to analyze the trade impact.
                    </p>
                </div>
                """, unsafe_allow_html=True)


# =============================================================================
# RUN APP
# =============================================================================
if __name__ == "__main__":
    main()
