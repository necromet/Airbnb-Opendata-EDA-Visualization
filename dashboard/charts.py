import streamlit as st


def draw_chart(fig, description: str, *, height: int = 340) -> None:
    fig.update_layout(height=height, margin=dict(l=0, r=24, t=8, b=0))
    st.plotly_chart(fig, alt=description, config={"displayModeBar": False, "scrollZoom": False})
