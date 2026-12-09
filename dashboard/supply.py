import pandas as pd
import plotly.express as px
import streamlit as st

from listing_analysis import room_mix, verified_host_share

from .charts import draw_chart


BOROUGHS = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]
ROOM_COLORS = {
    "Entire home/apt": "#1d7969",
    "Private room": "#6562b0",
    "Shared room": "#a95527",
    "Hotel room": "#687784",
    "Unknown": "#83735d",
}
ALL_BOROUGHS = "All boroughs"
ALL_ROOM_TYPES = "All room types"


def _format_metric(value, spec: str) -> str:
    return format(value, spec) if pd.notna(value) else "—"


def _show_room_mix(mix: pd.DataFrame, borough_order: list[str], room_order: list[str]) -> None:
    plot_data = mix.assign(label=mix["share"].map(lambda share: f"{share:.0%}" if share >= 0.11 else ""))
    fig = px.bar(
        plot_data,
        x="share",
        y="borough",
        color="room_type",
        orientation="h",
        text="label",
        category_orders={"borough": borough_order, "room_type": room_order},
        color_discrete_map=ROOM_COLORS,
        labels={"share": "Share of borough listings", "borough": "Borough", "room_type": "Room type"},
        hover_data={"share": ":.1%", "listings": ":,", "label": False},
    )
    fig.update_traces(textposition="inside", insidetextanchor="middle", textfont_color="white")
    fig.update_xaxes(range=[0, 1], tickformat=".0%", tickvals=[0, 0.25, 0.5, 0.75, 1], fixedrange=True)
    fig.update_yaxes(
        title=None,
        categoryorder="array",
        categoryarray=borough_order,
        autorange="reversed",
        fixedrange=True,
        automargin=True,
    )
    fig.update_layout(
        barmode="stack",
        bargap=0.35,
        legend=dict(
            orientation="h", x=0, y=1.04, yanchor="bottom", title=None,
            itemclick=False, itemdoubleclick=False,
        ),
    )
    draw_chart(fig, "Room-type shares by borough. Exact counts and shares are in the table below.", height=330)
    with st.expander("View counts and percentages"):
        st.dataframe(
            mix.rename(columns={"borough": "Borough", "room_type": "Room type", "listings": "Listings", "share": "Share"}),
            hide_index=True,
            column_config={"Share": st.column_config.NumberColumn(format="percent")},
        )
    st.caption("Shares use all listings in each borough as the denominator.")


def show_supply(listings: pd.DataFrame) -> None:
    mix = room_mix(listings)
    borough_order = [*BOROUGHS, *sorted(set(mix["borough"]) - set(BOROUGHS))]
    listing_rooms = listings["room_type"].fillna("Unknown")
    present_rooms = set(listing_rooms)
    room_order = [
        *(room_type for room_type in ROOM_COLORS if room_type in present_rooms),
        *sorted(present_rooms - ROOM_COLORS.keys()),
    ]
    borough_control, room_control = st.columns(2)
    with borough_control:
        borough = st.selectbox("Borough", [ALL_BOROUGHS, *borough_order])
    with room_control:
        room = st.selectbox("Room type", [ALL_ROOM_TYPES, *room_order])

    filtered = listings
    borough_mix = mix
    if borough != ALL_BOROUGHS:
        filtered = filtered.loc[filtered["neighbourhood_group"].eq(borough)]
        borough_mix = mix.loc[mix["borough"].eq(borough)]

    shown_mix = borough_mix
    if room != ALL_ROOM_TYPES:
        filtered = filtered.loc[listing_rooms.loc[filtered.index].eq(room)]
        shown_mix = (
            borough_mix.loc[borough_mix["room_type"].eq(room), ["borough", "listings", "share"]]
            .set_index("borough")
            .reindex(borough_mix["borough"].unique(), fill_value=0)
            .reset_index()
            .assign(room_type=room)
            .loc[:, borough_mix.columns]
        )

    st.html(f"""
        <dl class="supply-metrics" aria-label="Listing summary">
            <div><dt>Listings</dt><dd>{filtered['id'].nunique():,}</dd></div>
            <div><dt>Distinct hosts</dt><dd>{filtered['host_id'].nunique():,}</dd></div>
            <div><dt>Verified hosts</dt><dd>{_format_metric(verified_host_share(filtered), '.1%')}</dd></div>
        </dl>
    """)

    chart, insight = st.columns([2.6, 1], gap="large")
    with chart:
        st.subheader("Room mix by borough")
        if filtered.empty:
            st.info("No listings match these filters. Change the borough or room type.")
        elif shown_mix.empty:
            st.info("The selected listings have no recorded borough.")
        else:
            _show_room_mix(shown_mix, borough_order, room_order)
            unknown_count = filtered["neighbourhood_group"].isna().sum()
            if unknown_count:
                st.caption(f"The listing total includes {unknown_count:,} listings with an unknown borough.")

    with insight, st.container(border=True, key="supply_insight"):
        st.markdown("#### Manhattan and Queens")
        st.caption("Room shares in the full dataset")
        highlights = mix.set_index(["borough", "room_type"])["share"]
        for area, category, label in (
            ("Manhattan", "Entire home/apt", "Entire homes or apartments"),
            ("Queens", "Private room", "Private rooms"),
        ):
            share = highlights.loc[area].get(category, 0) if area in highlights.index else None
            st.metric(f"{area} · {label}", _format_metric(share, ".0%"))

    with st.expander("Construction year by listing"):
        years = filtered.groupby("construction_year", as_index=False).size()
        if years.empty:
            st.info("No construction years are recorded in this selection.")
        else:
            fig = px.bar(
                years, x="construction_year", y="size",
                labels={"construction_year": "Year", "size": "Listings"},
            )
            fig.update_xaxes(tickformat="d")
            draw_chart(fig, "Number of selected listings by recorded construction year.")
