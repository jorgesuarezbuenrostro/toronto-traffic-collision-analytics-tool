"""
Reusable layout components for the dashboard.

Modular layout components that can be reused across different dashboard sections.
"""

import streamlit as st
from typing import List, Dict, Any, Callable

from .config import DASHBOARD_CONFIG, ANALYSIS_TYPES
from .constants import CSS_CLASSES, SESSION_KEYS
from .utils import get_session_data


def render_header(title: str = None, subtitle: str = None) -> None:
    """
    Render the main dashboard header.

    Args:
        title: Custom title (uses config default if None)
        subtitle: Optional subtitle text
    """
    if title is None:
        title = DASHBOARD_CONFIG["title"]

    st.markdown(
        f'<h1 class="{CSS_CLASSES["main_header"]}">{DASHBOARD_CONFIG["icon"]} {title}</h1>',
        unsafe_allow_html=True
    )

    if subtitle:
        st.markdown(
            f"""
            <p style="
                text-align: center;
                margin-top: -0.5rem;
                margin-bottom: 1rem;
                color: #c9d1d9;
                font-size: 1rem;
            ">
                {subtitle}
            </p>
            """,
            unsafe_allow_html=True
        )


def render_section_intro(title: str, description: str) -> None:
    """
    Render a lightweight intro for a dashboard section.
    """
    st.markdown(f"### {title}")
    st.caption(description)


def render_insight_callout(message: str, icon: str = "💡") -> None:
    """
    Render a small highlighted insight message.
    """
    st.info(f"{icon} {message}")


def render_sidebar() -> Dict[str, Any]:
    """
    Render the dashboard sidebar with controls.

    Returns:
        Dictionary of sidebar control values
    """
    with st.sidebar:
        st.header("📊 Dashboard Controls")
        controls = {}

        # Data loading section
        st.subheader("Data Loading")
        controls["load_data"] = st.button(
            "Load Collision Data",
            type="primary",
            key="sidebar_load_data_button"
        )

        # Filters section
        st.subheader("Filters")
        data = get_session_data(SESSION_KEYS["collision_data"])

        # Year options
        if data is not None and not data.empty:
            from .components.data_loader import (
                get_available_years,
                get_available_neighbourhoods
            )

            available_years = get_available_years(data)
            if available_years:
                year_options = ["All"] + [str(year) for year in available_years]
                selected_years_display = st.multiselect(
                    "Select Years",
                    year_options,
                    default=["All"],
                    help="Filter collisions by year. Select 'All' or specific years.",
                    key="sidebar_year_filter"
                )
                controls["selected_years"] = (
                    available_years if "All" in selected_years_display
                    else [int(year) for year in selected_years_display]
                )
            else:
                controls["selected_years"] = []
        else:
            st.info("Load data to unlock filters")
            controls["selected_years"] = []

        # Date range filter
        date_range = st.date_input(
            "Date Range",
            value=get_session_data("date_range", ("2014-01-01", "2025-12-31")),
            help="Filter collisions by date range",
            key="sidebar_date_range_filter"
        )
        controls["date_range"] = date_range

        # Advanced filters
        show_advanced = st.checkbox(
            "Advanced Filters",
            help="Refine the current filtered scope with additional conditions.",
            key="show_advanced_filters"
        )
        controls["advanced_filters"] = render_advanced_filters() if show_advanced else {}

        # Export options
        st.subheader("Export")
        export_format = st.selectbox(
            "Export Format",
            ["CSV", "JSON", "Excel"],
            help="Choose export format",
            key="export_format_selector"
        )
        controls["export_format"] = export_format.lower()
        controls["export_data"] = st.button("Export Data", key="export_data_button")

        return controls


def render_advanced_filters() -> Dict[str, Any]:
    """
    Render advanced filtering options.

    Dynamically pulls neighbourhoods from session data
    without requiring external parameters.
    """
    filters: Dict[str, Any] = {}

    data = get_session_data(SESSION_KEYS["collision_data"])

    if data is not None and not data.empty:
        from .components.data_loader import get_available_neighbourhoods
        available_neighbourhoods = get_available_neighbourhoods(data)
    else:
        available_neighbourhoods = []

    severity_options = {
        "Non-Injury": "PROPERTY",
        "Injury": "INJURY",
        "Fatal": "FATAL",
    }

    col1, col2 = st.columns(2)

    with col1:
        neighbourhood_filter = st.multiselect(
            "Neighbourhood",
            available_neighbourhoods if available_neighbourhoods else [],
            help="Narrow down the neighbourhoods.",
            key="advanced_neighbourhood_filter"
        )
        if neighbourhood_filter:
            filters["neighbourhoods"] = neighbourhood_filter

        selected_severity_labels = st.multiselect(
            "Severity Levels",
            list(severity_options.keys()),
            help="Filter by severity",
            key="advanced_severity_filter"
        )

        if selected_severity_labels:
            filters["severity_levels"] = [
                severity_options[label] for label in selected_severity_labels
            ]
            filters["severity_labels"] = selected_severity_labels

    return filters


def render_metric_grid(metrics: List[Dict[str, Any]], columns: int = 4) -> None:
    """
    Render a grid of metric cards.
    """
    if not metrics:
        return

    for i in range(0, len(metrics), columns):
        cols = st.columns(columns)
        row_metrics = metrics[i:i + columns]

        for j, metric in enumerate(row_metrics):
            with cols[j]:
                color = metric.get("color", DASHBOARD_CONFIG["theme"]["primary_color"])

                delta_html = ""
                if metric.get("delta"):
                    delta_html = f'<p style="margin: 0.4rem 0 0 0; font-size: 0.95rem; color: #2E7D32; font-weight: 600;">{metric["delta"]}</p>'

                st.markdown(
                    f"""
                    <div class="{CSS_CLASSES['metric_card']}" style="border-left-color: {color}; min-height: 110px; padding: 0.7rem;">
                        <h4 style="margin: 0; color: {color};">{metric["label"]}</h4>
                        <h2 style="margin: 0.5rem 0 0.15rem 0; font-size: 1.8rem;">{metric["value"]}</h2>
                        {delta_html}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if metric.get("help"):
                    st.caption(metric["help"])


def render_chart_section(title: str, chart_function: Callable, *args, **kwargs) -> None:
    """
    Render a chart section with title and error handling.
    """
    st.subheader(title)

    try:
        with st.container():
            st.markdown(
                f'<div class="{CSS_CLASSES["chart_container"]}">',
                unsafe_allow_html=True
            )
            chart_function(*args, **kwargs)
            st.markdown("</div>", unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Failed to render {title.lower()}: {str(e)}")
        st.info("Please check your data and try again.")


def render_data_preview(data, title: str = None):
    """
    Render a preview of the dataframe.
    """
    if title:
        st.subheader(title)

    if data is None or data.empty:
        st.info("No data available for preview.")
        return

    st.dataframe(data.head(10), use_container_width=True)


def render_success_message(message: str) -> None:
    """
    Render a success message.
    """
    st.success(message)


def render_error_message(message: str) -> None:
    """
    Render an error message.
    """
    st.error(message)


def render_empty_state(
    message: str = "No data available",
    action_text: str = None,
    action_function: Callable = None
) -> None:
    """
    Render an empty state with improved centered landing layout.
    """
    col1, col2, col3 = st.columns([1, 2.5, 1])

    with col2:

        st.markdown(
            "<h2 style='text-align: center;'>Ready to explore Toronto collision patterns?</h2>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<p style='text-align: center;'>Load the dataset to unlock metrics, charts, and safety insights.</p>",
            unsafe_allow_html=True
        )

        st.markdown("<br>", unsafe_allow_html=True)

        st.info(message)

        st.markdown("<br>", unsafe_allow_html=True)

        
        if action_text and action_function:
            if st.button(
                action_text,
                type="primary",
                key=f"empty_state_action_button_{action_text.lower().replace(' ', '_')}"
            ):
                action_function()


def render_story_block(title: str, description: str, insight: str = None) -> None:
    """
    Render a storytelling block with a title, short description, and optional insight callout.
    """
    st.markdown(f"## {title}")
    st.caption(description)

    if insight:
        render_insight_callout(insight, icon="🔍")


def render_story_navigation(current_key: str) -> str:
    st.markdown("""
    <style>
    /* Group spacing */
    div[role="radiogroup"] {
        gap: 12px;
    }

    /* Hide native radio indicator container */
    div[role="radiogroup"] label[data-baseweb="radio"] > div:first-child {
        display: none !important;
    }

    /* Base button */
    div[role="radiogroup"] label[data-baseweb="radio"] {
        border: 1px solid rgba(120, 120, 120, 0.20);
        border-radius: 12px;
        background: rgba(120, 120, 120, 0.06);
        padding: 0 !important;
        min-height: 48px;
        display: flex;
        align-items: center;
        transition: all 0.2s ease-in-out;
    }

    /* Inner label */
    div[role="radiogroup"] label[data-baseweb="radio"] > div:last-child {
        padding: 10px 18px !important;
        font-size: 18px !important;
        font-weight: 600 !important;
        line-height: 1.2;
    }

    /* Hover */
    div[role="radiogroup"] label[data-baseweb="radio"]:hover {
        border-color: rgba(31, 119, 180, 0.35);
        background: rgba(31, 119, 180, 0.08);
    }

    /* Selected */
    div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) {
        background: rgba(31, 119, 180, 0.14) !important;
        border-color: rgba(31, 119, 180, 0.45) !important;
    }
    </style>
    """, unsafe_allow_html=True)

    nav_options = {
        "overview": "📊 Overview",
        "time_patterns": "⏰ Time Patterns",
        "location_analysis": "📍 Location",
        "severity_analysis": "⚠️ Severity",
    }

    reverse_map = {label: key for key, label in nav_options.items()}
    current_label = nav_options.get(current_key, "📊 Overview")

    selected_label = st.radio(
        "Story Navigation",
        options=list(nav_options.values()),
        index=list(nav_options.values()).index(current_label),
        horizontal=True,
        label_visibility="collapsed",
    )

    return reverse_map[selected_label]

def render_chart_insight(message: str, insight_type: str = "info") -> None:
    """
    Render a short analytical insight below a chart.
    """
    if not message:
        return

    if insight_type == "warning":
        st.warning(message)
    elif insight_type == "success":
        st.success(message)
    else:
        st.info(message)