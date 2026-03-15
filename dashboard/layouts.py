"""
Reusable layout components for the dashboard.

Modular layout components that can be reused across different dashboard sections.
"""

import streamlit as st
from typing import List, Dict, Any, Optional, Callable
from .config import DASHBOARD_CONFIG, ANALYSIS_TYPES
from .constants import CSS_CLASSES, SESSION_KEYS
from .utils import get_session_data, set_session_data


def render_header(title: str = None, subtitle: str = None) -> None:
    """
    Render the main dashboard header.

    Args:
        title: Custom title (uses config default if None)
        subtitle: Optional subtitle text
    """
    if title is None:
        title = DASHBOARD_CONFIG["title"]

    st.markdown(f'<h1 class="{CSS_CLASSES["main_header"]}">{DASHBOARD_CONFIG["icon"]} {title}</h1>',
                unsafe_allow_html=True)

    if subtitle:
        st.markdown(f"*{subtitle}*")


def render_sidebar() -> Dict[str, Any]:
    """
    Render the dashboard sidebar with controls.

    Returns:
        Dictionary of sidebar control values
    """
    with st.sidebar:
        st.header("📊 Dashboard Controls")

        # Data loading section
        controls = {}

        st.subheader("Data Loading")
        if st.button("Load Collision Data", type="primary", key="sidebar_load_data_button"):
            controls["load_data"] = True
        else:
            controls["load_data"] = False

        # Analysis options
        st.subheader("Analysis Options")
        analysis_options = [config["name"] for config in ANALYSIS_TYPES.values()]
        selected_analysis = st.selectbox(
            "Select Analysis",
            analysis_options,
            help="Choose the type of analysis to display",
            key="sidebar_analysis_selector"
        )
        controls["analysis_type"] = selected_analysis

        # Get the key for the selected analysis type
        for key, config in ANALYSIS_TYPES.items():
            if config["name"] == selected_analysis:
                controls["analysis_key"] = key
                break

        # Date range filter
        st.subheader("Filters")
        date_range = st.date_input(
            "Date Range",
            value=get_session_data("date_range", ("2020-01-01", "2024-12-31")),
            help="Select date range for analysis",
            key="sidebar_date_range_filter"
        )
        controls["date_range"] = date_range

        # Additional filters
        show_advanced = st.checkbox("Advanced Filters", key="show_advanced_filters")
        if show_advanced:
            controls["advanced_filters"] = render_advanced_filters()

        # Export options
        st.subheader("Export")
        export_format = st.selectbox(
            "Export Format",
            ["CSV", "JSON", "Excel"],
            help="Choose export format",
            key="export_format_selector"
        )
        controls["export_format"] = export_format.lower()

        if st.button("Export Data", key="export_data_button"):
            controls["export_data"] = True
        else:
            controls["export_data"] = False

        return controls


def render_advanced_filters() -> Dict[str, Any]:
    """
    Render advanced filtering options.

    Returns:
        Dictionary of advanced filter values
    """
    filters = {}

    col1, col2 = st.columns(2)

    with col1:
        # Neighbourhood filter
        neighbourhood_filter = st.multiselect(
            "Neighbourhoods",
            ["Waterfront Communities-The Island", "Bay Street Corridor",
             "Church-Yonge Corridor", "Kensington-Chinatown"],
            help="Filter by neighbourhood",
            key="neighbourhood_filter"
        )
        if neighbourhood_filter:
            filters["neighbourhoods"] = neighbourhood_filter

        # Collision type filter
        collision_types = st.multiselect(
            "Collision Types",
            ["REAR END", "ANGLE", "SIDESWIPE", "TURNING MOVEMENT", "PEDESTRIAN"],
            help="Filter by collision type",
            key="collision_type_filter"
        )
        if collision_types:
            filters["collision_types"] = collision_types

    with col2:
        # Vehicle type filter
        vehicle_types = st.multiselect(
            "Vehicle Types",
            ["Automobile", "Truck", "Motorcycle", "Bicycle", "Pedestrian"],
            help="Filter by vehicle type",
            key="vehicle_type_filter"
        )
        if vehicle_types:
            filters["vehicle_types"] = vehicle_types

        # Severity filter
        severity_levels = st.multiselect(
            "Severity Levels",
            ["Non-Injury", "Injury", "Fatal"],
            help="Filter by severity",
            key="severity_level_filter"
        )
        if severity_levels:
            filters["severity_levels"] = severity_levels

    return filters


def render_metric_grid(metrics: List[Dict[str, Any]], columns: int = 4) -> None:
    """
    Render a grid of metric cards.

    Args:
        metrics: List of metric dictionaries with keys: 'label', 'value', 'help', 'color'
        columns: Number of columns in the grid
    """
    if not metrics:
        return

    # Create rows of metrics
    for i in range(0, len(metrics), columns):
        cols = st.columns(columns)
        row_metrics = metrics[i:i + columns]

        for j, metric in enumerate(row_metrics):
            with cols[j]:
                color = metric.get('color', DASHBOARD_CONFIG["theme"]["primary_color"])
                st.markdown(f'''
                <div class="{CSS_CLASSES["metric_card"]}" style="border-left-color: {color};">
                    <h4 style="margin: 0; color: {color};">{metric["label"]}</h4>
                    <h2 style="margin: 0.5rem 0;">{metric["value"]}</h2>
                </div>
                ''', unsafe_allow_html=True)

                if 'help' in metric and metric['help']:
                    st.caption(metric['help'])


def render_chart_section(title: str, chart_function: Callable, *args, **kwargs) -> None:
    """
    Render a chart section with error handling.

    Args:
        title: Section title
        chart_function: Function to render the chart
        *args: Arguments for the chart function
        **kwargs: Keyword arguments for the chart function
    """
    st.subheader(title)

    try:
        with st.container():
            st.markdown(f'<div class="{CSS_CLASSES["chart_container"]}>', unsafe_allow_html=True)
            chart_function(*args, **kwargs)
            st.markdown('</div>', unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Failed to render {title.lower()}: {str(e)}")
        st.info("Please check your data and try again.")


def render_data_preview(data: Any, max_rows: int = 100, title: str = "Data Preview") -> None:
    """
    Render a data preview section.

    Args:
        data: Data to preview (DataFrame, dict, etc.)
        max_rows: Maximum rows to display
        title: Section title
    """
    with st.expander(f"🔍 {title}"):
        if hasattr(data, 'head'):  # DataFrame
            st.dataframe(data.head(max_rows), use_container_width=True)
            if len(data) > max_rows:
                st.info(f"Showing first {max_rows} of {len(data)} rows")
        elif isinstance(data, dict):
            st.json(data)
        else:
            st.write(data)


def render_loading_spinner(message: str = "Loading...") -> None:
    """
    Render a loading spinner.

    Args:
        message: Loading message
    """
    with st.spinner(message):
        import time
        time.sleep(0.1)  # Small delay for visual feedback


def render_success_message(message: str) -> None:
    """
    Render a success message.

    Args:
        message: Success message
    """
    st.success(message)


def render_error_message(message: str) -> None:
    """
    Render an error message.

    Args:
        message: Error message
    """
    st.error(message)


def render_info_message(message: str) -> None:
    """
    Render an info message.

    Args:
        message: Info message
    """
    st.info(message)


def render_warning_message(message: str) -> None:
    """
    Render a warning message.

    Args:
        message: Warning message
    """
    st.warning(message)


def render_empty_state(message: str = "No data available",
                      action_text: str = None,
                      action_function: Callable = None) -> None:
    """
    Render an empty state with optional action.

    Args:
        message: Empty state message
        action_text: Text for action button
        action_function: Function to call when action button is clicked
    """
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.info(message)

        if action_text and action_function:
            if st.button(action_text, type="primary", key=f"empty_state_action_button_{action_text.lower().replace(' ', '_')}"):
                action_function()


def render_analysis_selector(current_analysis: str = None) -> str:
    """
    Render an analysis type selector.

    Args:
        current_analysis: Currently selected analysis type

    Returns:
        Selected analysis type key
    """
    analysis_options = []
    default_index = 0

    for i, (key, config) in enumerate(ANALYSIS_TYPES.items()):
        option_text = f"{config['icon']} {config['name']}"
        analysis_options.append(option_text)

        if current_analysis and key == current_analysis:
            default_index = i

    selected_option = st.selectbox(
        "Select Analysis Type",
        analysis_options,
        index=default_index,
        help="Choose the type of analysis to perform",
        key="analysis_type_selector"
    )

    # Extract the key from the selected option
    for key, config in ANALYSIS_TYPES.items():
        if f"{config['icon']} {config['name']}" == selected_option:
            return key

    return list(ANALYSIS_TYPES.keys())[0]


def render_navigation_tabs(tabs: List[str], default_tab: str = None) -> str:
    """
    Render navigation tabs.

    Args:
        tabs: List of tab names
        default_tab: Default selected tab

    Returns:
        Selected tab name
    """
    if default_tab and default_tab in tabs:
        default_index = tabs.index(default_tab)
    else:
        default_index = 0

    selected_tab = st.radio(
        "Navigation",
        tabs,
        index=default_index,
        horizontal=True,
        label_visibility="collapsed"
    )

    return selected_tab