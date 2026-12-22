import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Jakeb's Bachelor Trip | Thomasville NC Showdown",
    page_icon="🏕️",
    layout="wide",
)

# --- VAN RENTAL PRESETS (Near Thomasville / High Point / Greensboro) ---
VAN_OPTIONS = {
    "8-Seat Minivan — GSO Airport / Greensboro (Enterprise, Avis, Dollar)": {
        "daily_rate": 65,
        "mpg": 24,
        "notes": "Lowest base rate (~$50-$80/day) ~25 mins from Thomasville. Tight trunk space for 8 guys' camping gear—plan on a roof bag or second gear truck.",
    },
    "12-Passenger Ford Transit — High Point / Greensboro (Hertz, Budget)": {
        "daily_rate": 96,
        "mpg": 16,
        "notes": "Best single-vehicle move (~$53-$140/day; ~$96 avg). Fits all 8 guys comfortably plus coolers, tents, and firewood in the back.",
    },
    "8-Seat Minivan — Local Thomasville Pickup (Enterprise, 618 Randolph St)": {
        "daily_rate": 85,
        "mpg": 24,
        "notes": "Zero detour right in Thomasville, though local fleet inventory is smaller—call ahead to confirm an 8-seat configuration vs. 7-seat.",
    },
    "Turo 8-to-12 Seat Van — Triad Local Host (High Point / Winston-Salem)": {
        "daily_rate": 78,
        "mpg": 18,
        "notes": "Peer-to-peer pickup (~$59-$95/day) often avoids airport concession fees; check mileage caps before booking.",
    },
}

# --- CAMPSITE DATA (6 Sites Around Thomasville, NC — fits 8 guys) ---
# Note: Nightly costs reflect group sites or 2 sites/cabins needed to sleep 8 guys.
CAMPSITES = [
    {
        "name": "1. Badin Lake Group Camp (Uwharrie NF)",
        "location": "Troy, NC",
        "cost_per_night": 75,
        "drive_hours": 0.8,
        "round_trip_miles": 76,
        "vibe": "Rowdy Lakefront & Off-Road",
        "camping_style": "Dedicated Group Tent Loop",
        "water_access": True,
        "brewery_nearby": False,
        "fire_pits": True,
        "cell_service": "Spotty",
        "scenery_score": 8,
        "party_friendly_score": 9,
        "comfort_score": 6,
        "activities": "Swimming & fishing right off the bank on 5,000-acre Badin Lake, pontoon rentals nearby, Uwharrie OHV/4x4 trails, hiking.",
        "pros": "$75 flat rate covers a massive group site (up to 50 people) with flush toilets, showers, grills, and buffer from family campers.",
        "cons": "No electric hookups at the group loop; ~25 mins to town for beer runs.",
        "lat": 35.4514,
        "lon": -80.0728,
        "link": "https://www.recreation.gov/",
    },
    {
        "name": "2. High Rock Lake Marina & Campground",
        "location": "Lexington, NC",
        "cost_per_night": 110,
        "drive_hours": 0.4,
        "round_trip_miles": 34,
        "vibe": "Chill Cove, Cabins & BBQ",
        "camping_style": "2 Rustic Cabins or 2 Lake Sites",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Good",
        "scenery_score": 7,
        "party_friendly_score": 8,
        "comfort_score": 9,
        "activities": "Fishing & boating on High Rock Lake, famous Lexington BBQ & Bull City Ciderworks / Goose & The Monkey Brewhouse 15 mins away.",
        "pros": "Shortest van drive from Thomasville (~25 mins), beds + mini-fridges if renting two 4–6 person cabins, privately owned.",
        "cons": "Neighboring seasonal RVs nearby so late-night noise still needs some respect.",
        "lat": 35.6836,
        "lon": -80.2515,
        "link": "https://thedyrt.com/camping/north-carolina/high-rock-lake-marina",
    },
    {
        "name": "3. Hanging Rock State Park (Group Camp)",
        "location": "Danbury, NC",
        "cost_per_night": 60,
        "drive_hours": 1.0,
        "round_trip_miles": 96,
        "vibe": "Mountain Cliffs & Waterfalls",
        "camping_style": "Primitive Group Site (or Vacation Cabin)",
        "water_access": True,
        "brewery_nearby": False,
        "fire_pits": True,
        "cell_service": "Spotty",
        "scenery_score": 10,
        "party_friendly_score": 5,
        "comfort_score": 6,
        "activities": "Iconic Hanging Rock summit hike, 5 waterfalls, Dan River tubing & kayaking, 12-acre mountain swim lake with canoe rentals.",
        "pros": "Best mountain views within an hour of Thomasville; group sites ($50–$60) keep your crew separate from standard family loops.",
        "cons": "NC State Parks strictly prohibit alcohol in campgrounds and enforce 10 PM quiet hours.",
        "lat": 36.4119,
        "lon": -80.2541,
        "link": "https://www.ncparks.gov/state-parks/hanging-rock-state-park",
    },
    {
        "name": "4. Arrowhead Campground (Badin Lake)",
        "location": "Troy, NC",
        "cost_per_night": 54,
        "drive_hours": 0.8,
        "round_trip_miles": 78,
        "vibe": "Electric Woods & Water Sports",
        "camping_style": "Double Site w/ Electric Hookup",
        "water_access": True,
        "brewery_nearby": False,
        "fire_pits": True,
        "cell_service": "Spotty",
        "scenery_score": 8,
        "party_friendly_score": 7,
        "comfort_score": 8,
        "activities": "Jet skiing & boating access, swim beach nearby, 40 miles of mountain biking & hiking trails in Uwharrie National Forest.",
        "pros": "$54/night double site includes 30/50-amp power for speakers, fans, and phone chargers, plus hot showers.",
        "cons": "Campground host on-site; less isolated than Badin Lake Group Camp.",
        "lat": 35.4385,
        "lon": -80.0958,
        "link": "https://www.recreation.gov/camping/campgrounds/233910",
    },
    {
        "name": "5. Morrow Mountain State Park",
        "location": "Albemarle, NC",
        "cost_per_night": 75,
        "drive_hours": 0.9,
        "round_trip_miles": 84,
        "vibe": "Peaks & Lake Tillery Paddling",
        "camping_style": "Improved Group Site (or Camper Cabins)",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Moderate",
        "scenery_score": 9,
        "party_friendly_score": 5,
        "comfort_score": 8,
        "activities": "Panoramic summit overlook, canoe/rowboat rentals on Lake Tillery, 37 miles of trails, Uwharrie Brewing 15 mins away in Albemarle.",
        "pros": "Improved group site ($75) or $78 camper cabins with AC/heat; super clean bathhouses and easy paved van access.",
        "cons": "NC State Park rules apply (no open alcohol, 10 PM quiet hours); books out early in spring/fall.",
        "lat": 35.3737,
        "lon": -80.0735,
        "link": "https://www.ncparks.gov/state-parks/morrow-mountain-state-park",
    },
    {
        "name": "6. Bandits Roost (W. Kerr Scott Reservoir)",
        "location": "Wilkesboro, NC",
        "cost_per_night": 85,
        "drive_hours": 1.3,
        "round_trip_miles": 144,
        "vibe": "Blue Ridge Foothills & MTB",
        "camping_style": "Group Shelter + 7 Tent Pads",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Good",
        "scenery_score": 9,
        "party_friendly_score": 6,
        "comfort_score": 9,
        "activities": "World-class Warrior Creek mountain bike trails, reservoir swim beach, kayaking, Two Borrows / Wilkesboro spots 15 mins away.",
        "pros": "$85 group tent area includes its own private covered pavilion with water, electricity, large grill, 6 tables, and 7 tent pads.",
        "cons": "Longest drive from Thomasville (~1 hr 20 mins); Army Corps rules prohibit alcohol and enforce 10 PM quiet hours.",
        "lat": 36.1220,
        "lon": -81.2507,
        "link": "https://www.recreation.gov/camping/campgrounds/233421",
    },
]

df = pd.DataFrame(CAMPSITES)

# --- HEADER ---
st.title("🏕️ Jakeb's Bachelor Trip: Thomasville, NC Campsite Showdown")
st.markdown(
    "Comparing **6 campsites around Thomasville, NC** for an **8-man crew**, complete with "
    "**8+ passenger van rental & fuel math** built right into the per-person totals."
)

# --- SIDEBAR: VAN RENTAL, FILTERS & WEIGHTS ---
st.sidebar.header("🚐 8-Man Van Rental Setup")
selected_van_name = st.sidebar.selectbox(
    "Choose Rental Strategy:",
    options=list(VAN_OPTIONS.keys()),
    index=0,
)
van_preset = VAN_OPTIONS[selected_van_name]
st.sidebar.caption(f"💡 {van_preset['notes']}")

van_daily_rate = st.sidebar.number_input(
    "Est. Van Daily Rate ($/day + taxes/fees)",
    min_value=30,
    max_value=300,
    value=int(van_preset["daily_rate"] * 1.18),  # ~18% buffer for NC rental taxes/fees
    step=5,
)
gas_price = st.sidebar.number_input("Est. Gas Price ($/gal)", min_value=2.0, max_value=6.0, value=3.15, step=0.05)

st.sidebar.divider()
st.sidebar.header("🔎 Trip Size & Filters")
group_size = st.sidebar.number_input("👥 Number of Guys Going", min_value=2, max_value=15, value=8)
nights = st.sidebar.number_input("🌙 Number of Nights", min_value=1, max_value=7, value=3)
rental_days = nights + 1  # Pickup Day 1 morning, return final afternoon

max_drive = st.sidebar.slider(
    "Max Drive from Thomasville (Hours)",
    min_value=0.3,
    max_value=2.0,
    value=float(df["drive_hours"].max()),
    step=0.1,
)
max_cost = st.sidebar.slider(
    "Max Total Site Cost / Night ($)",
    min_value=0,
    max_value=int(df["cost_per_night"].max()) + 40,
    value=int(df["cost_per_night"].max()),
    step=5,
)
must_have_water = st.sidebar.checkbox("Must have lake/river access", value=False)
must_have_brewery = st.sidebar.checkbox("Must have brewery/town within ~20 mins", value=False)

st.sidebar.divider()
st.sidebar.header("⚖️ Crew Priority Weights")
w_party = st.sidebar.slider("🍻 Party / Noise Freedom", 1, 10, 8)
w_scenery = st.sidebar.slider("🏔️ Epic Scenery & Outdoors", 1, 10, 7)
w_comfort = st.sidebar.slider("🚿 Comfort & Amenities", 1, 10, 6)

# --- FILTERING & COST / MATCH CALCULATIONS ---
filtered_df = df[
    (df["drive_hours"] <= max_drive) & (df["cost_per_night"] <= max_cost)
].copy()

if must_have_water:
    filtered_df = filtered_df[filtered_df["water_access"]]
if must_have_brewery:
    filtered_df = filtered_df[filtered_df["brewery_nearby"]]

if filtered_df.empty:
    st.warning("No campsites match your current sidebar filters! Loosen the sliders to see options.")
    st.stop()

# Van + Fuel + Site Math
van_base_total = van_daily_rate * rental_days
extra_local_miles = 45  # Buffer for grocery/ice/brewery runs + airport pickup detour
filtered_df["est_fuel_cost"] = (
    ((filtered_df["round_trip_miles"] + extra_local_miles) / van_preset["mpg"]) * gas_price
).round(2)
filtered_df["total_van_and_gas"] = (van_base_total + filtered_df["est_fuel_cost"]).round(2)
filtered_df["camp_only_per_guy"] = ((filtered_df["cost_per_night"] * nights) / group_size).round(2)
filtered_df["van_gas_per_guy"] = (filtered_df["total_van_and_gas"] / group_size).round(2)
filtered_df["all_in_per_guy"] = (
    filtered_df["camp_only_per_guy"] + filtered_df["van_gas_per_guy"]
).round(2)

# Weighted Match Score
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

filtered_df = filtered_df.sort_values(by="match_score", ascending=False)

# --- TOP WINNER BANNER ---
top_site = filtered_df.iloc[0]
col1, col2, col3, col4 = st.columns(4)
col1.metric("🏆 Current #1 Pick", top_site["name"].split(". ")[-1])
col2.metric("🎯 Crew Match Score", f"{top_site['match_score']}%")
col3.metric(
    f"🚐 Van + Gas / Guy ({rental_days}d)",
    f"${top_site['van_gas_per_guy']:.2f}",
    help=f"Based on ${van_daily_rate}/day x {rental_days} rental days + ~${top_site['est_fuel_cost']:.0f} gas split {group_size} ways.",
)
col4.metric(
    f"💵 All-In / Guy ({nights}N + Van)",
    f"${top_site['all_in_per_guy']:.2f}",
    help=f"Campsite (${top_site['camp_only_per_guy']:.2f}) + Van & Fuel (${top_site['van_gas_per_guy']:.2f})",
)

st.divider()

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(
    ["📋 Side-by-Side Table", "🃏 Detailed Site Cards", "📊 Visual Breakdown & Radar", "🗺️ Map"]
)

# TAB 1: COMPARISON TABLE
with tab1:
    st.subheader("Quick Comparison Matrix (Campsite + 8-Seat Van Split)")
    display_df = filtered_df[
        [
            "name",
            "match_score",
            "location",
            "vibe",
            "drive_hours",
            "cost_per_night",
            "camp_only_per_guy",
            "van_gas_per_guy",
            "all_in_per_guy",
            "party_friendly_score",
            "scenery_score",
            "comfort_score",
        ]
    ]
    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
        column_config={
            "name": "Campsite",
            "match_score": st.column_config.ProgressColumn(
                "Match %", format="%.1f%%", min_value=0, max_value=100
            ),
            "location": "Town",
            "vibe": "Vibe",
            "drive_hours": st.column_config.NumberColumn("Drive", format="%.1f h"),
            "cost_per_night": st.column_config.NumberColumn("Site/Night", format="$%d"),
            "camp_only_per_guy": st.column_config.NumberColumn("Camp/Guy", format="$%.2f"),
            "van_gas_per_guy": st.column_config.NumberColumn("Van+Gas/Guy", format="$%.2f"),
            "all_in_per_guy": st.column_config.NumberColumn("All-In/Guy", format="$%.2f"),
            "party_friendly_score": "🍻 Party",
            "scenery_score": "🏔️ Scenery",
            "comfort_score": "🚿 Comfort",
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
                st.caption(
                    f"📍 **{row['location']}**  |  🏷️ *{row['vibe']}*  |  🎯 **Match: {row['match_score']}%**"
                )

                m1, m2, m3 = st.columns(3)
                m1.markdown(f"**🚗 Drive:** {row['drive_hours']} hrs ({row['round_trip_miles']} mi RT)")
                m2.markdown(f"**💵 All-In / Guy:** ${row['all_in_per_guy']:.2f}")
                m3.markdown(f"**⛺ Setup:** {row['camping_style']}")

                st.caption(
                    f"Breakdown per guy ({nights} nights): **${row['camp_only_per_guy']:.2f}** camp fee + "
                    f"**${row['van_gas_per_guy']:.2f}** van & gas"
                )

                badges = []
                if row["water_access"]:
                    badges.append("🌊 Water Access")
                if row["brewery_nearby"]:
                    badges.append("🍺 Brewery/Town Nearby")
                if row["fire_pits"]:
                    badges.append("🔥 Fire Pits")
                badges.append(f"📱 Cell: {row['cell_service']}")
                st.markdown(" • ".join(badges))

                st.markdown(f"**🛶 Activities:** {row['activities']}")
                st.markdown(f"✅ **Pros:** {row['pros']}")
                st.markdown(f"⚠️ **Cons:** {row['cons']}")
                st.link_button("🔗 View Official Site / Reservations", row["link"])

# TAB 3: CHARTS & RADAR
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("All-In Cost per Guy (Camp + Van + Fuel)")
        fig_bar = px.bar(
            filtered_df.sort_values("all_in_per_guy", ascending=False),
            x=["camp_only_per_guy", "van_gas_per_guy"],
            y="name",
            orientation="h",
            labels={"value": f"Cost per Person ($) for {nights} Nights", "name": "", "variable": "Expense"},
        )
        new_names = {"camp_only_per_guy": "Campsite Share", "van_gas_per_guy": "Van + Fuel Share"}
        fig_bar.for_each_trace(lambda t: t.update(name=new_names.get(t.name, t.name)))
        fig_bar.update_layout(barmode="stack", height=420, legend_title_text="")
        st.plotly_chart(fig_bar, width="stretch")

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
                drive_score = max(1, 10 - (s["drive_hours"] * 3))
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
            st.plotly_chart(fig_radar, width="stretch")

# TAB 4: MAP (Plotly 7+ MapLibre compatible)
with tab4:
    st.subheader("Campsite Locations Around Thomasville, NC")
    fig_map = px.scatter_map(
        filtered_df,
        lat="lat",
        lon="lon",
        hover_name="name",
        hover_data={
            "location": True,
            "drive_hours": True,
            "all_in_per_guy": True,
            "vibe": True,
            "lat": False,
            "lon": False,
        },
        color="match_score",
        size=[16] * len(filtered_df),
        color_continuous_scale="Turbo",
        map_style="open-street-map",
        center={
            "lat": float(filtered_df["lat"].mean()),
            "lon": float(filtered_df["lon"].mean()),
        },
        zoom=7.5,
        height=520,
    )
    fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
    st.plotly_chart(fig_map, width="stretch")
