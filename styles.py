
def apply_dark_theme():
    import streamlit as st

    st.markdown("""
    <style>
    /* Main application */
    .stApp {
        background-color: #0B1120;
        color: #E5E7EB;
    }

    /* Main content area */
    .main .block-container {
        padding: 2rem 2.5rem;
        max-width: 1450px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263244;
    }

    /* Headings */
    h1, h2, h3 {
        color: #F9FAFB !important;
    }

    p, label, span {
        color: #D1D5DB;
    }

    /* Dashboard cards */
    .dashboard-card {
        background: linear-gradient(145deg, #172033, #111827);
        border: 1px solid #293548;
        border-radius: 14px;
        padding: 22px;
        margin-bottom: 15px;
    }

    .card-title {
        color: #9CA3AF;
        font-size: 14px;
        margin-bottom: 8px;
    }

    .card-value {
        color: #F9FAFB;
        font-size: 28px;
        font-weight: 700;
    }

    .card-subtitle {
        color: #34D399;
        font-size: 13px;
        margin-top: 5px;
    }

    /* Buttons */
    .stButton > button {
        background: #6366F1;
        color: white;
        border: none;
        border-radius: 9px;
        padding: 0.55rem 1.2rem;
        font-weight: 600;
    }

    .stButton > button:hover {
        background: #4F46E5;
        color: white;
        border: none;
    }

    /* Inputs */
    .stTextInput input, .stTextArea textarea {
        background-color: #172033;
        color: #F9FAFB;
        border: 1px solid #374151;
        border-radius: 8px;
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        background-color: #172033;
        border: 1px dashed #4B5563;
        border-radius: 12px;
        padding: 15px;
    }

    /* Dividers */
    hr {
        border-color: #293548;
    }

      
/* Gradient accent headings */
.gradient-heading {
    background: linear-gradient(90deg, #A78BFA, #38BDF8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800;
}

/* Colourful metric cards */
.metric-purple {
    border-left: 4px solid #A78BFA;
}

.metric-blue {
    border-left: 4px solid #38BDF8;
}

.metric-green {
    border-left: 4px solid #34D399;
}

.metric-orange {
    border-left: 4px solid #FBBF24;
}

/* Progress bars */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #6366F1, #22D3EE);
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    color: #D1D5DB;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #A78BFA !important;
}

/* Success messages */
[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Section spacing */
h2 {
    padding-top: 12px;
}


    </style>
    """, unsafe_allow_html=True)
