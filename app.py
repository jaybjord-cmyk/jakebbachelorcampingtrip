import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Jakeb's Bachelor Trip | Campsite Showdown",
    page_icon="🏕️",
    layout="wide",
)

# --- CAMPSITE DATA (Edit your 6 sites here!) ---
CAMPSITES = [
    {
        "name": "1. Nordhouse Dunes Wilderness",
        "location": "Free Soil, MI",
        "cost_per_night": 25,
        "drive_hours": 2.0,
        "vibe": "Backcountry Beach",
        "camping_style": "Dispersed Tent",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Spotty",
        "scenery_score": 9,
        "party_friendly_score": 8,
        "comfort_score": 4,
        "activities": "Lake Michigan beach camping, dune hiking, sunset bonfires, Ludington breweries 25 mins away.",
        "pros": "No direct neighbors, camp right near the water, super cheap.",
        "cons": "1.5-mile hike in with gear, no flush toilets.",
        "lat": 44.0886,
        "lon": -86.4334,
        "link": "https://www.fs.usda.gov/recarea/hmnf/recarea/?recid=18770",
    },
    {
        "name": "2. Sleeping Bear Dunes (Platte River)",
        "location": "Honor, MI",
        "cost_per_night": 70,
        "drive_hours": 2.5,
        "vibe": "Classic & Scenic",
        "camping_style": "Group Drive-Up",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Moderate",
        "scenery_score": 10,
        "party_friendly_score": 5,
        "comfort_score": 9,
        "activities": "River tubing/kayaking, Dune Climb, Traverse City beer trail.",
        "pros": "Hot showers, flush toilets, incredible tubing run right into Lake Michigan.",
        "cons": "Strict quiet hours (10 PM), rangers patrol regularly.",
        "lat": 44.6961,
        "lon": -86.0853,
        "link": "https://www.nps.gov/slbe/planyourvisit/platterivercamp.htm",
    },
    {
        "name": "3. Manistee River Trail Loop",
        "location": "Mesick, MI",
        "cost_per_night": 0,
        "drive_hours": 1.8,
        "vibe": "Rugged Woods & River",
        "camping_style": "Backcountry / Car-Camp Hybrid",
        "water_access": True,
        "brewery_nearby": False,
        "fire_pits": True,
        "cell_service": "None",
        "scenery_score": 9,
        "party_friendly_score": 9,
        "comfort_score": 3,
        "activities": "Cliff overlooks, fishing, suspension bridge hike, whiskey around the fire.",
        "pros": "Free permits, secluded river bluff sites, nobody around to complain about noise.",
        "cons": "Zero amenities, pack-in/pack-out.",
        "lat": 44.3414,
        "lon": -85.8292,
        "link": "https://www.fs.usda.gov/recarea/hmnf/recarea/?recid=18548",
    },
    {
        "name": "4. Pictured Rocks (Twelvemile Beach)",
        "location": "Grand Marais, MI (U.P.)",
        "cost_per_night": 50,
        "drive_hours": 5.5,
        "vibe": "Bucket-List Adventure",
        "camping_style": "Drive-Up Tent",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "None",
        "scenery_score": 10,
        "party_friendly_score": 6,
        "comfort_score": 6,
        "activities": "Sea kayaking sandstone cliffs, cliff jumping, waterfalls, pasties & U.P. pubs.",
        "pros": "Unbeatable Lake Superior views, unforgettable bachelor trip backdrop.",
        "cons": "Long drive, chilly water even in summer, bugs in June.",
        "lat": 46.6331,
        "lon": -86.2089,
        "link": "https://www.nps.gov/piro/planyourvisit/camping.htm",
    },
    {
        "name": "5. Huron-Manistee Rustic Cabins",
        "location": "Baldwin, MI",
        "cost_per_night": 140,
        "drive_hours": 1.4,
        "vibe": "Rowdy Basecamp",
        "camping_style": "Private Cabin + Tent Lawn",
        "water_access": True,
        "brewery_nearby": False,
        "fire_pits": True,
        "cell_service": "Good",
        "scenery_score": 7,
        "party_friendly_score": 10,
        "comfort_score": 9,
        "activities": "Canoe trip on the Pere Marquette, cornhole tournament, grilling, ATV rentals.",
        "pros": "Private land, beds + roof if it rains, full grill & fridge, loud music friendly.",
        "cons": "Highest cost per night, less dramatic scenery.",
        "lat": 43.8906,
        "lon": -85.8517,
        "link": "https://www.recreation.gov/",
    },
    {
        "name": "6. Hocking Hills Group Camp",
        "location": "Logan, OH",
        "cost_per_night": 95,
        "drive_hours": 4.8,
        "vibe": "Gorges, Caves & Zip-Lines",
        "camping_style": "Group Camp / Yurts",
        "water_access": False,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Moderate",
        "scenery_score": 9,
        "party_friendly_score": 7,
        "comfort_score": 8,
        "activities": "Old Man's Cave hike, canopy zip-lines, local moonshine distillery & brewery.",
        "pros": "Awesome rock formations, great nearby brewery/distillery scene.",
        "cons": "Longer drive south, no big swimming beach.",
        "lat": 39.4264,
        "lon": -82.5357,
        "link": "https://ohiodnr.gov/go-and-do/plan-a-visit/find-a-property/hocking-hills-state-park",
    },
]

df = pd.DataFrame(CAMPSITES)

# --- HEADER ---
st.title("🏕️ Jakeb's Bachelor Trip: Campsite Showdown")
st.markdown(
    "Compare all **6 contender campsites** side-by-side. Filter by drive time and budget in the sidebar, "
    "adjust group priorities to see which spot wins, and scope out the details."
)

# --- SIDEBAR FILTERS & WEIGHTS ---
st.sidebar.header("🔎 Filter Contenders")
max_drive = st.sidebar.slider(
    "Max Drive Time (Hours)",
    min_value=1.0,
    max_value=float(df["drive_hours"].max()) + 1.0,
    value=float(df["drive_hours"].max()),
    step=0.5,
)
max_cost = st.sidebar.slider(
    "Max Total Site Cost / Night ($)",
    min_value=0,
    max_value=int(df["cost_per_night"].max()) + 50,
    value=int(df["cost_per_night"].max()),
    step=10,
)
must_have_water = st.sidebar.checkbox("Must have water/swimming access", value=False)
must_have_brewery = st.sidebar.checkbox("Must have brewery/town nearby", value=False)

st.sidebar.divider()
st.sidebar.header("⚖️ Group Priority Weights")
st.sidebar.caption("Slide these based on what Jakeb & the crew care about most:")
w_party = st.sidebar.slider("🍻 Party / Noise Freedom", 1, 10, 8)
w_scenery = st.sidebar.slider("🏔️ Epic Scenery & Outdoors", 1, 10, 7)
w_comfort = st.sidebar.slider("🚿 Comfort & Amenities", 1, 10, 5)
w_grup_size = st.sidebar.number_input("👥 Number of Guys Going", min_value=2, max_value=25, value=8)
nights = st.sidebar.number_input("🌙 Number of Nights", min_value=1, max_value=7, value=3)

# --- FILTERING & SCORING ---
filtered_df = df[
    (df["drive_hours"] <= max_drive) & (df["cost_per_night"] <= max_cost)
].copy()

if must_have_water:
    filtered_df = filtered_df[filtered_df["water_access"]]
if must_have_brewery:
    filtered_df = filtered_df[filtered_df["brewery_nearby"]]

total_weight = w_party + w_scenery + w_comfort
filtered_df["match_score"] = (
    (
        filtered_df["party_friendly_score"] * w_party
        + filtered_df["scenery_score"] * w_scenery
        + filtered_df["comfort_score"] * w_comfort
    )
    / (total_weight * 10)
    * 100
).round(1)

filtered_df["cost_per_person_total"] = (
    (filtered_df["cost_per_night"] * nights) / w_grup_size
).round(2)

filtered_df = filtered_df.sort_values(by="match_score", ascending=False)

if filtered_df.empty:
    st.warning("No campsites match your current sidebar filters! Loosen the sliders to see options.")
    st.stop()

# --- TOP WINNER BANNER ---
top_site = filtered_df.iloc[0]
col1, col2, col3, col4 = st.columns(4)
col1.metric("🏆 Current #1 Pick", top_site["name"].split(". ")[-1])
col2.metric("🎯 Crew Match Score", f"{top_site['match_score']}%")
col3.metric("🚗 Drive Time", f"{top_site['drive_hours']} hrs")
col4.metric(
    f"💵 Est. Cost / Guy ({nights} nights)",
    f"${top_site['cost_per_person_total']:.2f}",
)

st.divider()

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(
    ["📋 Side-by-Side Table", "🃏 Detailed Site Cards", "📊 Visual Breakdown & Radar", "🗺️ Map"]
)

# TAB 1: COMPARISON TABLE
with tab1:
    st.subheader("Quick Comparison Matrix")
    display_df = filtered_df[
        [
            "name",
            "match_score",
            "location",
            "vibe",
            "camping_style",
            "drive_hours",
            "cost_per_night",
            "cost_per_person_total",
            "party_friendly_score",
            "scenery_score",
            "comfort_score",
            "cell_service",
        ]
    ]
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "name": "Campsite",
            "match_score": st.column_config.ProgressColumn(
                "Match %", format="%.1f%%", min_value=0, max_value=100
            ),
            "location": "Location",
            "vibe": "Vibe",
            "camping_style": "Setup",
            "drive_hours": st.column_config.NumberColumn("Drive (Hrs)", format="%.1f h"),
            "cost_per_night": st.column_config.NumberColumn("Site $/Night", format="$%d"),
            "cost_per_person_total": st.column_config.NumberColumn(
                f"$/Guy ({nights}N)", format="$%.2f"
            ),
            "party_friendly_score": "🍻 Party (1-10)",
            "scenery_score": "🏔️ Scenery (1-10)",
            "comfort_score": "🚿 Comfort (1-10)",
            "cell_service": "📱 Cell",
        },
    )

# TAB 2: DETAILED CARDS
with tab2:
    st.subheader("Deep Dive on Each Contender")
    cols = st.columns(2)
    for idx, (_, row) in enumerate(filtered_df.iterrows()):
        with cols[idx % 2]:
            with st.container(border=True):
                st.markdown(f"### {row['name']}")
                st.caption(f"📍 **{row['location']}**  |  🏷️ *{row['vibe']}*  |  🎯 **Match: {row['match_score']}%**")
                
                m1, m2, m3 = st.columns(3)
                m1.markdown(f"**🚗 Drive:** {row['drive_hours']} hrs")
                m2.markdown(f"**💵 Per Guy:** ${row['cost_per_person_total']:.2f}")
                m3.markdown(f"**⛺ Style:** {row['camping_style']}")

                badges = []
                if row["water_access"]:
                    badges.append("🌊 Water Access")
                if row["brewery_nearby"]:
                    badges.append("🍺 Brewery Nearby")
                if row["fire_pits"]:
                    badges.append("🔥 Fire Pits")
                badges.append(f"📱 Cell: {row['cell_service']}")
                st.markdown(" • ".join(badges))

                st.markdown(f"**🛶 Activities:** {row['activities']}")
                st.markdown(f"✅ **Pros:** {row['pros']}")
                st.markdown(f"⚠️ **Cons:** {row['cons']}")
                st.link_button("🔗 View Official Site / Booking", row["link"])

# TAB 3: CHARTS & RADAR
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Overall Match Score Ranking")
        fig_bar = px.bar(
            filtered_df.sort_values("match_score", ascending=True),
            x="match_score",
            y="name",
            orientation="h",
            color="match_score",
            color_continuous_scale="Viridis",
            labels={"match_score": "Weighted Match (%)", "name": ""},
            text="match_score",
        )
        fig_bar.update_layout(coloraxis_showscale=False, height=420)
        st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        st.subheader("Head-to-Head Radar Comparison")
        selected_sites = st.multiselect(
            "Select 2–4 sites to compare:",
            options=filtered_df["name"].tolist(),
            default=filtered_df["name"].head(3).tolist(),
        )
        if selected_sites:
            categories = ["Party Friendly", "Scenery", "Comfort", "Affordability", "Short Drive"]
            fig_radar = go.Figure()
            for site_name in selected_sites:
                s = filtered_df[filtered_df["name"] == site_name].iloc[0]
                afford_score = max(1, 10 - (s["cost_per_night"] / 20))
                drive_score = max(1, 10 - s["drive_hours"])
                fig_radar.add_trace(
                    go.Scatterpolar(
                        r=[
                            s["party_friendly_score"],
                            s["scenery_score"],
                            s["comfort_score"],
                            afford_score,
                            drive_score,
                        ],
                        theta=categories,
                        fill="toself",
                        name=s["name"],
                    )
                )
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                height=380,
                margin=dict(t=20, b=20),
            )
            st.plotly_chart(fig_radar, use_container_width=True)

# TAB 4: MAP
with tab4:
    st.subheader("Campsite Locations")
    fig_map = px.scatter_map(
        filtered_df,
        lat="lat",
        lon="lon",
        hover_name="name",
        hover_data={
            "location": True,
            "drive_hours": True,
            "cost_per_night": True,
            "vibe": True,
            "lat": False,
            "lon": False,
        },
        color="match_score",
        size=[15] * len(filtered_df),
        color_continuous_scale="Turbo",
        map_style="open-street-map",
        center={
            "lat": float(filtered_df["lat"].mean()),
            "lon": float(filtered_df["lon"].mean()),
        },
        zoom=5,
        height=520,
    )
    fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
    st.plotly_chart(fig_map, width="stretch")
