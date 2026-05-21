"""
Custom CSS styling for the RAG Evaluation Dashboard.

This module provides a premium dark theme with a navy/slate palette and
electric blue-to-purple gradient accents. Features glass-morphism effects,
smooth animations, and a comprehensive design token system.
"""


def get_custom_css() -> str:
    """
    Return complete custom CSS styling for the Streamlit dashboard.

    Features:
    - Premium dark theme with deep navy/slate backgrounds
    - Electric blue → purple gradient accents (#3b82f6 → #8b5cf6)
    - Glass-morphism cards with backdrop-blur
    - Smooth transitions and hover animations
    - 8px grid spacing system
    - Custom scrollbar, badges, and component classes
    - Responsive design with mobile breakpoints

    Returns:
        str: Complete CSS wrapped in <style> tags for st.markdown injection.
    """
    return """
    <style>
    /* ==================== CSS VARIABLES / DESIGN TOKENS ==================== */
    :root {
        /* Backgrounds */
        --bg-primary: #0a0f1a;
        --bg-secondary: #111827;
        --bg-tertiary: #1e293b;
        --bg-elevated: #1e293b;
        --bg-glass: rgba(17, 24, 39, 0.7);
        --bg-glass-hover: rgba(30, 41, 59, 0.8);

        /* Accent / Brand */
        --accent-start: #3b82f6;
        --accent-end: #8b5cf6;
        --accent-gradient: linear-gradient(135deg, var(--accent-start), var(--accent-end));
        --accent-glow: rgba(59, 130, 246, 0.4);
        --accent-glow-strong: rgba(59, 130, 246, 0.6);

        /* Text */
        --text-primary: #f1f5f9;
        --text-secondary: #94a3b8;
        --text-muted: #64748b;
        --text-accent: #60a5fa;

        /* Semantic Colors */
        --success: #10b981;
        --success-bg: rgba(16, 185, 129, 0.1);
        --success-border: rgba(16, 185, 129, 0.3);
        --warning: #f59e0b;
        --warning-bg: rgba(245, 158, 11, 0.1);
        --warning-border: rgba(245, 158, 11, 0.3);
        --error: #ef4444;
        --error-bg: rgba(239, 68, 68, 0.1);
        --error-border: rgba(239, 68, 68, 0.3);
        --info: #3b82f6;
        --info-bg: rgba(59, 130, 246, 0.1);
        --info-border: rgba(59, 130, 246, 0.3);

        /* Borders */
        --border-subtle: rgba(148, 163, 184, 0.1);
        --border-default: rgba(148, 163, 184, 0.15);
        --border-strong: rgba(148, 163, 184, 0.25);
        --border-accent: rgba(59, 130, 246, 0.4);

        /* Spacing (8px grid) */
        --space-1: 0.25rem;   /* 4px */
        --space-2: 0.5rem;    /* 8px */
        --space-3: 0.75rem;   /* 12px */
        --space-4: 1rem;      /* 16px */
        --space-5: 1.25rem;   /* 20px */
        --space-6: 1.5rem;    /* 24px */
        --space-8: 2rem;      /* 32px */
        --space-10: 2.5rem;   /* 40px */
        --space-12: 3rem;     /* 48px */
        --space-16: 4rem;     /* 64px */

        /* Radii */
        --radius-sm: 6px;
        --radius-md: 10px;
        --radius-lg: 14px;
        --radius-xl: 20px;
        --radius-full: 9999px;

        /* Shadows */
        --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.3), 0 1px 3px rgba(0, 0, 0, 0.15);
        --shadow-md: 0 4px 6px rgba(0, 0, 0, 0.3), 0 2px 4px rgba(0, 0, 0, 0.2);
        --shadow-lg: 0 10px 25px rgba(0, 0, 0, 0.4), 0 6px 10px rgba(0, 0, 0, 0.25);
        --shadow-xl: 0 20px 40px rgba(0, 0, 0, 0.5), 0 10px 20px rgba(0, 0, 0, 0.3);
        --shadow-glow: 0 0 20px var(--accent-glow), 0 0 40px rgba(139, 92, 246, 0.15);
        --shadow-glow-strong: 0 0 30px var(--accent-glow-strong), 0 0 60px rgba(139, 92, 246, 0.25);

        /* Transitions */
        --transition-fast: 0.15s ease;
        --transition-base: 0.3s ease;
        --transition-slow: 0.5s ease;

        /* Typography */
        --font-sans: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Roboto, Oxygen, Ubuntu, sans-serif;
        --font-mono: 'JetBrains Mono', 'Fira Code', 'SF Mono', Consolas, monospace;
        --font-size-xs: 0.75rem;
        --font-size-sm: 0.875rem;
        --font-size-base: 1rem;
        --font-size-lg: 1.125rem;
        --font-size-xl: 1.25rem;
        --font-size-2xl: 1.5rem;
        --font-size-3xl: 2rem;
        --font-size-4xl: 2.5rem;
        --line-height-tight: 1.25;
        --line-height-normal: 1.5;
        --line-height-relaxed: 1.75;
    }

    /* ==================== GLOBAL / APP STYLES ==================== */
    .stApp {
        background: var(--bg-primary);
        background-image:
            radial-gradient(ellipse at 20% 50%, rgba(59, 130, 246, 0.03) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 20%, rgba(139, 92, 246, 0.03) 0%, transparent 50%),
            radial-gradient(ellipse at 50% 80%, rgba(59, 130, 246, 0.02) 0%, transparent 50%);
        color: var(--text-primary);
        font-family: var(--font-sans);
    }

    .main .block-container {
        max-width: 1200px;
        padding: var(--space-8) var(--space-6) var(--space-12);
    }

    /* ==================== TYPOGRAPHY ==================== */
    h1, h2, h3, h4, h5, h6 {
        font-family: var(--font-sans);
        color: var(--text-primary);
        font-weight: 700;
        letter-spacing: -0.025em;
        line-height: var(--line-height-tight);
    }

    h1 {
        font-size: var(--font-size-4xl);
        margin-bottom: var(--space-6);
        background: var(--accent-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: -0.03em;
        animation: fadeIn 0.6s ease-out;
    }

    h2 {
        font-size: var(--font-size-3xl);
        margin-top: var(--space-10);
        margin-bottom: var(--space-4);
        padding-bottom: var(--space-3);
        position: relative;
    }

    h2::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        width: 60px;
        height: 3px;
        background: var(--accent-gradient);
        border-radius: var(--radius-full);
    }

    h3 {
        font-size: var(--font-size-xl);
        margin-top: var(--space-8);
        margin-bottom: var(--space-3);
        color: var(--text-accent);
        font-weight: 600;
    }

    p, li, span, label {
        color: var(--text-secondary);
        line-height: var(--line-height-relaxed);
        font-size: var(--font-size-base);
    }

    a {
        color: var(--accent-start);
        text-decoration: none;
        transition: color var(--transition-fast);
    }

    a:hover {
        color: var(--accent-end);
    }

    /* ==================== SIDEBAR ==================== */
    [data-testid="stSidebar"] {
        background: var(--bg-glass);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-right: 1px solid var(--border-subtle);
        box-shadow: 4px 0 24px rgba(0, 0, 0, 0.2);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding: var(--space-6) var(--space-4);
    }

    [data-testid="stSidebar"] .stMarkdown {
        color: var(--text-primary);
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: var(--text-primary);
        font-size: var(--font-size-lg);
    }

    [data-testid="stSidebar"] hr {
        border-color: var(--border-subtle);
        margin: var(--space-4) 0;
    }

    [data-testid="stSidebar"] .stRadio > label {
        color: var(--text-secondary);
        padding: var(--space-2) var(--space-3);
        border-radius: var(--radius-md);
        transition: all var(--transition-fast);
    }

    [data-testid="stSidebar"] .stRadio > label:hover {
        background: var(--bg-glass-hover);
        color: var(--text-primary);
    }

    /* ==================== BUTTONS ==================== */
    .stButton > button {
        background: var(--accent-gradient);
        color: white;
        border: none;
        border-radius: var(--radius-full);
        padding: var(--space-3) var(--space-6);
        font-weight: 600;
        font-size: var(--font-size-sm);
        letter-spacing: 0.01em;
        transition: all var(--transition-base);
        box-shadow: var(--shadow-md), 0 0 20px rgba(59, 130, 246, 0.15);
        cursor: pointer;
        position: relative;
        overflow: hidden;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg), var(--shadow-glow);
        filter: brightness(1.1);
    }

    .stButton > button:active {
        transform: translateY(0);
        box-shadow: var(--shadow-sm);
    }

    .stButton > button:focus {
        outline: none;
        box-shadow: var(--shadow-md), 0 0 0 3px var(--accent-glow);
    }

    /* Secondary button variant (download, etc.) */
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        background: transparent;
        border: 1px solid var(--border-accent);
        color: var(--text-accent);
        border-radius: var(--radius-full);
        padding: var(--space-3) var(--space-6);
        font-weight: 600;
        font-size: var(--font-size-sm);
        transition: all var(--transition-base);
    }

    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        background: var(--accent-gradient);
        color: white;
        border-color: transparent;
        transform: translateY(-2px);
        box-shadow: var(--shadow-glow);
    }

    /* ==================== METRICS ==================== */
    [data-testid="stMetric"] {
        background: var(--bg-glass);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: var(--space-5) var(--space-6);
        transition: all var(--transition-base);
        position: relative;
        overflow: hidden;
    }

    [data-testid="stMetric"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--accent-gradient);
        border-radius: var(--radius-lg) var(--radius-lg) 0 0;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg), var(--shadow-glow);
        border-color: var(--border-accent);
    }

    [data-testid="stMetric"] label {
        color: var(--text-muted) !important;
        font-size: var(--font-size-xs) !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600;
    }

    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: var(--text-primary) !important;
        font-size: var(--font-size-2xl) !important;
        font-weight: 700;
    }

    [data-testid="stMetric"] [data-testid="stMetricDelta"] {
        font-size: var(--font-size-sm);
    }

    /* ==================== EXPANDERS ==================== */
    .streamlit-expanderHeader {
        background: var(--bg-glass);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md) !important;
        padding: var(--space-4) var(--space-5) !important;
        font-weight: 600;
        color: var(--text-primary);
        transition: all var(--transition-base);
    }

    .streamlit-expanderHeader:hover {
        background: var(--bg-glass-hover);
        border-color: var(--border-accent);
        box-shadow: var(--shadow-sm);
    }

    .streamlit-expanderContent {
        background: var(--bg-secondary);
        border: 1px solid var(--border-subtle);
        border-top: none;
        border-radius: 0 0 var(--radius-md) var(--radius-md);
        padding: var(--space-5);
    }

    /* ==================== CONTAINERS / CARDS ==================== */
    [data-testid="stVerticalBlock"] > div:has(> [data-testid="stVerticalBlock"]) {
        background: var(--bg-glass);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: var(--space-5);
        transition: all var(--transition-base);
    }

    /* ==================== INPUT FIELDS ==================== */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stNumberInput > div > div > input {
        background: var(--bg-tertiary) !important;
        border: 1px solid var(--border-default) !important;
        border-radius: var(--radius-md) !important;
        color: var(--text-primary) !important;
        padding: var(--space-3) var(--space-4) !important;
        font-size: var(--font-size-base) !important;
        transition: all var(--transition-base) !important;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stNumberInput > div > div > input:focus {
        border-color: var(--accent-start) !important;
        box-shadow: 0 0 0 3px var(--accent-glow), var(--shadow-sm) !important;
        outline: none !important;
    }

    .stTextInput > div > div > input::placeholder,
    .stTextArea > div > div > textarea::placeholder {
        color: var(--text-muted) !important;
    }

    /* Selectbox */
    .stSelectbox > div > div {
        background: var(--bg-tertiary) !important;
        border: 1px solid var(--border-default) !important;
        border-radius: var(--radius-md) !important;
        transition: all var(--transition-base) !important;
    }

    .stSelectbox > div > div:hover {
        border-color: var(--border-strong) !important;
    }

    .stSelectbox > div > div:focus-within {
        border-color: var(--accent-start) !important;
        box-shadow: 0 0 0 3px var(--accent-glow) !important;
    }

    [data-baseweb="select"] {
        background: var(--bg-tertiary);
    }

    [data-baseweb="popover"] {
        background: var(--bg-tertiary) !important;
        border: 1px solid var(--border-default) !important;
        border-radius: var(--radius-md) !important;
        box-shadow: var(--shadow-xl) !important;
    }

    [data-baseweb="popover"] li {
        background: transparent !important;
        transition: background var(--transition-fast) !important;
    }

    [data-baseweb="popover"] li:hover {
        background: var(--bg-glass-hover) !important;
    }

    /* ==================== DATAFRAMES / TABLES ==================== */
    .stDataFrame {
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        overflow: hidden;
    }

    .stDataFrame [data-testid="stDataFrameResizable"] {
        border-radius: var(--radius-lg);
    }

    [data-testid="stDataFrame"] table {
        border-collapse: separate;
        border-spacing: 0;
    }

    [data-testid="stDataFrame"] thead th {
        background: var(--bg-tertiary) !important;
        color: var(--text-primary) !important;
        font-weight: 600;
        font-size: var(--font-size-sm);
        text-transform: uppercase;
        letter-spacing: 0.03em;
        padding: var(--space-3) var(--space-4) !important;
        border-bottom: 2px solid var(--border-accent) !important;
    }

    [data-testid="stDataFrame"] tbody td {
        background: var(--bg-secondary) !important;
        color: var(--text-secondary) !important;
        padding: var(--space-3) var(--space-4) !important;
        border-bottom: 1px solid var(--border-subtle) !important;
        transition: background var(--transition-fast);
    }

    [data-testid="stDataFrame"] tbody tr:nth-child(even) td {
        background: var(--bg-tertiary) !important;
    }

    [data-testid="stDataFrame"] tbody tr:hover td {
        background: var(--bg-glass-hover) !important;
        color: var(--text-primary) !important;
    }

    /* ==================== SCROLLBAR ==================== */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }

    ::-webkit-scrollbar-track {
        background: var(--bg-primary);
        border-radius: var(--radius-full);
    }

    ::-webkit-scrollbar-thumb {
        background: var(--bg-tertiary);
        border-radius: var(--radius-full);
        border: 2px solid var(--bg-primary);
        transition: background var(--transition-fast);
    }

    ::-webkit-scrollbar-thumb:hover {
        background: var(--text-muted);
    }

    /* ==================== TABS ==================== */
    [data-baseweb="tab-list"] {
        background: transparent;
        border-bottom: 1px solid var(--border-subtle);
        gap: var(--space-1);
        padding: 0;
    }

    [data-baseweb="tab"] {
        background: transparent !important;
        color: var(--text-muted) !important;
        border: none !important;
        border-radius: var(--radius-md) var(--radius-md) 0 0 !important;
        padding: var(--space-3) var(--space-5) !important;
        font-weight: 500;
        font-size: var(--font-size-sm);
        transition: all var(--transition-base) !important;
        position: relative;
    }

    [data-baseweb="tab"]:hover {
        color: var(--text-primary) !important;
        background: var(--bg-glass) !important;
    }

    [data-baseweb="tab"][aria-selected="true"] {
        color: var(--text-primary) !important;
        background: var(--bg-glass) !important;
    }

    [data-baseweb="tab"][aria-selected="true"]::after {
        content: '';
        position: absolute;
        bottom: -1px;
        left: 0;
        right: 0;
        height: 2px;
        background: var(--accent-gradient);
        border-radius: var(--radius-full);
    }

    [data-baseweb="tab-highlight"] {
        background: var(--accent-gradient) !important;
        height: 2px !important;
        bottom: 0 !important;
        border-radius: var(--radius-full);
    }

    [data-baseweb="tab-border"] {
        display: none;
    }

    /* ==================== ALERTS ==================== */
    .stAlert {
        border-radius: var(--radius-md) !important;
        border: none !important;
        padding: var(--space-4) var(--space-5) !important;
        backdrop-filter: blur(8px);
        animation: slideUp 0.3s ease-out;
    }

    .stAlert [data-testid="stNotificationContentInfo"] {
        background: var(--info-bg) !important;
        border-left: 4px solid var(--info) !important;
    }

    .stAlert [data-testid="stNotificationContentSuccess"] {
        background: var(--success-bg) !important;
        border-left: 4px solid var(--success) !important;
    }

    .stAlert [data-testid="stNotificationContentWarning"] {
        background: var(--warning-bg) !important;
        border-left: 4px solid var(--warning) !important;
    }

    .stAlert [data-testid="stNotificationContentError"] {
        background: var(--error-bg) !important;
        border-left: 4px solid var(--error) !important;
    }

    /* Alternative alert selectors for different Streamlit versions */
    [data-testid="stAlert"] {
        border-radius: var(--radius-md) !important;
        border: none !important;
        animation: slideUp 0.3s ease-out;
    }

    div[data-testid="stAlert"] > div[role="alert"] {
        padding: var(--space-4) var(--space-5) !important;
        border-radius: var(--radius-md) !important;
    }

    /* ==================== SPINNER / PROGRESS ==================== */
    .stSpinner > div {
        border-top-color: var(--accent-start) !important;
    }

    .stProgress > div > div {
        background: var(--accent-gradient) !important;
        border-radius: var(--radius-full);
    }

    .stProgress > div {
        background: var(--bg-tertiary) !important;
        border-radius: var(--radius-full);
    }

    /* ==================== BADGE CLASSES ==================== */
    .badge {
        display: inline-flex;
        align-items: center;
        padding: var(--space-1) var(--space-3);
        border-radius: var(--radius-full);
        font-size: var(--font-size-xs);
        font-weight: 600;
        letter-spacing: 0.02em;
        line-height: 1;
        white-space: nowrap;
        transition: all var(--transition-fast);
    }

    .badge-success {
        background: var(--success-bg);
        color: var(--success);
        border: 1px solid var(--success-border);
    }

    .badge-warning {
        background: var(--warning-bg);
        color: var(--warning);
        border: 1px solid var(--warning-border);
    }

    .badge-error {
        background: var(--error-bg);
        color: var(--error);
        border: 1px solid var(--error-border);
    }

    .badge-info {
        background: var(--info-bg);
        color: var(--info);
        border: 1px solid var(--info-border);
    }

    /* ==================== ANIMATIONS ==================== */
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(-8px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes slideUp {
        from {
            opacity: 0;
            transform: translateY(16px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes glow {
        0%, 100% {
            box-shadow: 0 0 20px var(--accent-glow);
        }
        50% {
            box-shadow: 0 0 40px var(--accent-glow-strong), 0 0 60px rgba(139, 92, 246, 0.2);
        }
    }

    @keyframes shimmer {
        0% {
            background-position: -200% center;
        }
        100% {
            background-position: 200% center;
        }
    }

    /* ==================== PLOTLY CHARTS ==================== */
    .js-plotly-plot .plotly .main-svg {
        background: transparent !important;
    }

    .js-plotly-plot .plotly .bg {
        fill: transparent !important;
    }

    [data-testid="stPlotlyChart"] {
        background: var(--bg-glass);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: var(--space-4);
        transition: all var(--transition-base);
    }

    [data-testid="stPlotlyChart"]:hover {
        border-color: var(--border-accent);
        box-shadow: var(--shadow-md);
    }

    /* ==================== CODE BLOCKS ==================== */
    code {
        background: var(--bg-tertiary);
        color: var(--text-accent);
        padding: 2px 6px;
        border-radius: var(--radius-sm);
        font-family: var(--font-mono);
        font-size: var(--font-size-sm);
        border: 1px solid var(--border-subtle);
    }

    pre {
        background: var(--bg-tertiary) !important;
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-md);
        padding: var(--space-5) !important;
        overflow-x: auto;
        font-family: var(--font-mono);
        font-size: var(--font-size-sm);
        line-height: var(--line-height-relaxed);
    }

    .stCodeBlock {
        border-radius: var(--radius-md);
        border: 1px solid var(--border-subtle);
    }

    /* ==================== DIVIDERS ==================== */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(
            to right,
            transparent,
            var(--border-default),
            var(--accent-start),
            var(--border-default),
            transparent
        );
        margin: var(--space-8) 0;
    }

    /* ==================== RESPONSIVE ==================== */
    @media (max-width: 768px) {
        .main .block-container {
            padding: var(--space-4) var(--space-3) var(--space-8);
            max-width: 100%;
        }

        h1 {
            font-size: var(--font-size-3xl);
        }

        h2 {
            font-size: var(--font-size-2xl);
        }

        [data-testid="stMetric"] {
            padding: var(--space-3) var(--space-4);
        }

        .stButton > button {
            padding: var(--space-2) var(--space-4);
            font-size: var(--font-size-xs);
        }

        .chunk-card, .result-card {
            padding: var(--space-4) !important;
        }
    }

    @media (max-width: 480px) {
        h1 {
            font-size: var(--font-size-2xl);
        }

        .main .block-container {
            padding: var(--space-3) var(--space-2) var(--space-6);
        }
    }

    /* ==================== FILE UPLOADER ==================== */
    [data-testid="stFileUploader"] {
        background: var(--bg-glass);
        border: 2px dashed var(--border-default);
        border-radius: var(--radius-lg);
        padding: var(--space-6);
        transition: all var(--transition-base);
    }

    [data-testid="stFileUploader"]:hover {
        border-color: var(--accent-start);
        background: var(--bg-glass-hover);
        box-shadow: 0 0 20px rgba(59, 130, 246, 0.1);
    }

    [data-testid="stFileUploader"] section {
        padding: var(--space-4);
    }

    [data-testid="stFileUploader"] button {
        background: var(--accent-gradient) !important;
        color: white !important;
        border: none !important;
        border-radius: var(--radius-full) !important;
        padding: var(--space-2) var(--space-5) !important;
        font-weight: 600 !important;
        transition: all var(--transition-base) !important;
    }

    [data-testid="stFileUploader"] button:hover {
        transform: translateY(-1px) !important;
        box-shadow: var(--shadow-glow) !important;
    }

    /* ==================== CUSTOM COMPONENT CLASSES ==================== */

    /* Chunk Card — used for displaying document chunks */
    .chunk-card {
        background: var(--bg-glass);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: var(--space-5) var(--space-6);
        margin-bottom: var(--space-4);
        transition: all var(--transition-base);
        position: relative;
        overflow: hidden;
        animation: slideUp 0.4s ease-out;
    }

    .chunk-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: var(--accent-gradient);
        border-radius: var(--radius-full);
        opacity: 0;
        transition: opacity var(--transition-base);
    }

    .chunk-card:hover {
        transform: translateY(-2px);
        border-color: var(--border-accent);
        box-shadow: var(--shadow-lg), 0 0 30px rgba(59, 130, 246, 0.08);
    }

    .chunk-card:hover::before {
        opacity: 1;
    }

    /* Result Card — used for evaluation results */
    .result-card {
        background: var(--bg-glass);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: var(--space-6);
        margin-bottom: var(--space-5);
        transition: all var(--transition-base);
        position: relative;
        animation: fadeIn 0.5s ease-out;
    }

    .result-card::after {
        content: '';
        position: absolute;
        inset: 0;
        border-radius: var(--radius-lg);
        padding: 1px;
        background: linear-gradient(135deg, var(--border-accent), transparent, var(--border-accent));
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        opacity: 0;
        transition: opacity var(--transition-base);
        pointer-events: none;
    }

    .result-card:hover {
        transform: translateY(-3px);
        box-shadow: var(--shadow-xl), var(--shadow-glow);
    }

    .result-card:hover::after {
        opacity: 1;
    }

    /* Score Badge — inline score display */
    .score-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 48px;
        padding: var(--space-1) var(--space-3);
        border-radius: var(--radius-full);
        font-size: var(--font-size-sm);
        font-weight: 700;
        font-family: var(--font-mono);
        letter-spacing: -0.02em;
        transition: all var(--transition-base);
    }

    .score-badge.high {
        background: var(--success-bg);
        color: var(--success);
        border: 1px solid var(--success-border);
        box-shadow: 0 0 12px rgba(16, 185, 129, 0.15);
    }

    .score-badge.medium {
        background: var(--warning-bg);
        color: var(--warning);
        border: 1px solid var(--warning-border);
        box-shadow: 0 0 12px rgba(245, 158, 11, 0.15);
    }

    .score-badge.low {
        background: var(--error-bg);
        color: var(--error);
        border: 1px solid var(--error-border);
        box-shadow: 0 0 12px rgba(239, 68, 68, 0.15);
    }

    /* Answer Box — for displaying generated answers */
    .answer-box {
        background: var(--bg-tertiary);
        border: 1px solid var(--border-default);
        border-radius: var(--radius-md);
        padding: var(--space-5) var(--space-6);
        margin: var(--space-4) 0;
        position: relative;
        font-size: var(--font-size-base);
        line-height: var(--line-height-relaxed);
        color: var(--text-secondary);
    }

    .answer-box::before {
        content: '"';
        position: absolute;
        top: -8px;
        left: var(--space-4);
        font-size: 3rem;
        color: var(--accent-start);
        opacity: 0.4;
        font-family: Georgia, serif;
        line-height: 1;
    }

    /* ==================== MULTISELECT ==================== */
    [data-baseweb="tag"] {
        background: var(--accent-gradient) !important;
        border: none !important;
        border-radius: var(--radius-full) !important;
        color: white !important;
        font-weight: 500;
    }

    /* ==================== TOAST / NOTIFICATIONS ==================== */
    [data-testid="stToast"] {
        background: var(--bg-glass) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: var(--radius-md) !important;
        box-shadow: var(--shadow-xl) !important;
    }

    /* ==================== CHECKBOX / TOGGLE ==================== */
    .stCheckbox > label > span:first-child {
        border-color: var(--border-default);
        border-radius: var(--radius-sm);
        transition: all var(--transition-fast);
    }

    .stCheckbox > label > span:first-child:hover {
        border-color: var(--accent-start);
        box-shadow: 0 0 0 3px var(--accent-glow);
    }

    /* ==================== SLIDER ==================== */
    [data-baseweb="slider"] [role="slider"] {
        background: var(--accent-gradient) !important;
        border: 2px solid white !important;
        box-shadow: var(--shadow-md) !important;
    }

    [data-baseweb="slider"] [data-testid="stTickBar"] > div {
        background: var(--accent-start) !important;
    }

    /* ==================== UTILITY CLASSES ==================== */
    .fade-in {
        animation: fadeIn 0.5s ease-out;
    }

    .slide-up {
        animation: slideUp 0.4s ease-out;
    }

    .glow {
        animation: glow 2s ease-in-out infinite;
    }

    .gradient-text {
        background: var(--accent-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .glass-panel {
        background: var(--bg-glass);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--border-subtle);
        border-radius: var(--radius-lg);
        padding: var(--space-5);
    }
    </style>
    """
