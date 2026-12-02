import streamlit as st


def show_dashboard_button():
    """
    Display a Minimal Lavender Back to Dashboard button.
    """

    st.markdown(
        """
        <style>

        /* Minimal Lavender Dashboard Button */

        .st-key-dashboard_nav_container button,
        .st-key-dashboard_nav_container button[data-testid="stBaseButton-primary"] {

            background: linear-gradient(
                120deg,
                #8D88C9 0%,
                #A29ACF 55%,
                #B9ADD9 100%
            ) !important;

            background-color: #A29ACF !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255,255,255,0.8) !important;
            border-radius: 12px !important;
            font-weight: 700 !important;
            min-height: 46px !important;

            box-shadow:
                0 4px 12px rgba(110, 100, 160, 0.14) !important;

            transition: all 0.2s ease !important;
        }

        .st-key-dashboard_nav_container button:hover {

            background: linear-gradient(
                120deg,
                #7772B8 0%,
                #9188C5 55%,
                #A99BCF 100%
            ) !important;

            color: #FFFFFF !important;
            border: 1px solid #FFFFFF !important;
            transform: translateY(-2px);

            box-shadow:
                0 6px 16px rgba(110, 100, 160, 0.22) !important;
        }

        .st-key-dashboard_nav_container button p {
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    with st.container(key="dashboard_nav_container"):

        if st.button(
            "← Back to Dashboard",
            use_container_width=True,
            type="primary",
            key="dashboard_back_button"
        ):
            st.switch_page("pages/1_Dashboard.py")