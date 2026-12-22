import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Jakeb's Bachelor Trip | Grand Rapids -> Thomasville NC",
    page_icon="🏕️",
    layout="wide",
)

# --- GRAND RAPIDS, MI VAN RENTAL PRESETS ---
VAN_OPTIONS = {
    "12-Passenger Ford Transit — GRR Airport / Alpine Ave (Budget, Avis, Enterprise)": {
        "daily_rate": 115,
        "mpg": 15,
        "notes": "Recommended for a 12-hr haul from Grand Rapids (~$67-$140/day). Seats 8 guys comfortably with full room in the back for tents & coolers. Verify unlimited out-of-state miles.",
    },
    "8-Seat Minivan — GRR Airport Deals (Hertz, Alamo, Enterprise, Dollar)": {
        "daily_rate": 78,
        "mpg": 25,
        "notes": "Most affordable base rate out of GRR (~$48-$97/day) and great highway MPG, but 8 guys + camping gear will require a rooftop cargo bag or hitch carrier.",
    },
    "8-Seat Minivan — Off-Airport Grand Rapids (28th St SE / Plainfield / Alpine)": {
        "daily_rate": 96,
        "mpg": 25,
        "notes": "Convenient neighborhood pickup in GR (~$90-$115/day), though off-airport branches average ~24% more than GRR airport counters. Call ahead to confirm true 8-seat layout.",
    },
}

# --- CAMPSITE DATA (Around Thomasville, NC — Measured from Grand Rapids, MI) ---
CAMPSITES = [
    {
        "name": "1. Badin Lake Group Camp (Uwharrie NF)",
        "google_Place_query": "Badin Lake Group Camp Uwharrie National Forest Troy NC",
        "location": "Troy, NC (~48 mins from Thomasville)",
        "cost_per_night": 75,
        "gr_drive_hours": 12.2,
        "thomasville_mins": 48,
        "gr_round_trip_miles": 1430,
        "vibe": " secluded Woods, Lake & Off-Road",
        "camping_style": "Dedicated 50-Person Group Loop",
        "unique_feature": "Massive 50-person group loop for one flat $75 fee right next to Uwharrie's famous 4x4 OHV trails and a connector path to the 5.6-mile Badin Lake shoreline trail.",
        "water_access": True,
        "brewery_nearby": False,
        "fire_pits": True,
        "cell_service": "Spotty",
        "scenery_score": 8,
        "party_friendly_score": 8,
        "comfort_score": 6,
        "activities": "Swimming, boating & jet skiing on 5,000-acre Badin Lake, Uwharrie 4x4 off-road trail riding, shoreline hiking, fishing.",
        "pros": "$75 total/night covers a huge private group loop with its own bathhouse (flush toilets + showers), grills, and tables separated from family sites.",
        "cons": "No electrical outlets at the tent pads; alcohol & fireworks officially prohibited by USFS rules.",
        "lat": 35.4514,
        "lon": -80.0728,
        "photo_url": "https://commons.wikimedia.org/wiki/Special:FilePath/Badin_Lake_viewed_from_Uwharrie_National_Forest.JPG?width=900",
        "photo_credit": "Badin Lake from Uwharrie National Forest (Wikimedia Commons / CC BY-SA 4.0)",
        "google_reviews_url": "https://www.google.com/maps/search/?api=1&query=Badin+Lake+Group+Camp+Troy+NC",
        "link": "https://www.recreation.gov/camping/campgrounds/233912",
    },
    {
        "name": "2. High Rock Lake Marina & Campground",
        "google_Place_query": "High Rock Lake Marina and Campground Lexington NC",
        "location": "Lexington, NC (~25 mins from Thomasville)",
        "cost_per_night": 190,
        "gr_drive_hours": 11.6,
        "thomasville_mins": 25,
        "gr_round_trip_miles": 1380,
        "vibe": "Lake Cabins, Pontoons & Lexington BBQ",
        "camping_style": "2 Lake Cabins ($85-$105/ea) or 2 RV/Tent Sites",
        "unique_feature": "On-site pontoon boat rentals ($350 half-day / $450 full-day) with a private marina ramp on NC's second-largest lake, 15 minutes from world-famous Lexington barbecue.",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Good (Wi-Fi Included)",
        "scenery_score": 7,
        "party_friendly_score": 7,
        "comfort_score": 9,
        "activities": "Full-day pontoon cruising & bass fishing on 365 miles of High Rock Lake shoreline, Lexington BBQ crawl, Goose & The Monkey Brewhouse / Bull City Ciderworks.",
        "pros": "Closest camp to Thomasville after the 11.5-hr drive from GR; cabins include real beds, mini-fridges, AC, Wi-Fi, fire pits, and charcoal grills.",
        "cons": "Higher nightly rate for 2 cabins (~$190/night total for 8 guys), and management strictly enforces family-campground conduct rules.",
        "lat": 35.6836,
        "lon": -80.2515,
        "photo_url": "https://commons.wikimedia.org/wiki/Special:FilePath/High_rock_dam.jpg?width=900",
        "photo_credit": "High Rock Lake & Dam on the Yadkin River (Wikimedia Commons)",
        "google_reviews_url": "https://www.google.com/maps/search/?api=1&query=High+Rock+Lake+Marina+and+Campground+Lexington+NC",
        "link": "https://www.highrocklakecampground.com/rates",
    },
    {
        "name": "3. Hanging Rock State Park (Group Camp)",
        "google_Place_query": "Hanging Rock State Park Campground Danbury NC",
        "location": "Danbury, NC (~55 mins from Thomasville)",
        "cost_per_night": 40,
        "gr_drive_hours": 11.1,
        "thomasville_mins": 55,
        "gr_round_trip_miles": 1320,
        "vibe": "Dramatic Quartzite Cliffs & Waterfalls",
        "camping_style": "Primitive Group Site (Max 16) or 2 Cabins",
        "unique_feature": "Sheer 2,500-foot Sauratown Mountain quartzite cliffs towering over the Piedmont, with 5 waterfalls, a historic 1930s CCC mountain swim lake, and Dan River paddling in one park.",
        "water_access": True,
        "brewery_nearby": False,
        "fire_pits": True,
        "cell_service": "Spotty",
        "scenery_score": 10,
        "party_friendly_score": 5,
        "comfort_score": 5,
        "activities": "Hanging Rock & Moore's Knob cliff hikes, 5 waterfall trails, Dan River kayaking/tubing, swimming & canoe rentals on the 12-acre mountain lake.",
        "pros": "Shortest drive down from Grand Rapids (~11.1 hrs via I-77) and lowest cost ($40/night primitive group site fits up to 16 people).",
        "cons": "10–100 yard gear walk from gravel lot, pit toilets only at Group Camp (no shower access), and strict NC State Park alcohol ban.",
        "lat": 36.4119,
        "lon": -80.2541,
        "photo_url": "https://commons.wikimedia.org/wiki/Special:FilePath/Hanging_Rock_State_Park.jpg?width=900",
        "photo_credit": "Hanging Rock State Park Cliffs (Wikimedia Commons / CC BY-SA 2.0)",
        "google_reviews_url": "https://www.google.com/maps/search/?api=1&query=Hanging+Rock+State+Park+Campground+Danbury+NC",
        "link": "https://www.ncparks.gov/state-parks/hanging-rock-state-park/camping-hanging-rock",
    },
    {
        "name": "4. Arrowhead Campground (Badin Lake)",
        "google_Place_query": "Arrowhead Campground Uwharrie National Forest Troy NC",
        "location": "Troy, NC (~50 mins from Thomasville)",
        "cost_per_night": 54,
        "gr_drive_hours": 12.2,
        "thomasville_mins": 50,
        "gr_round_trip_miles": 1435,
        "vibe": "Powered Woods Camp by the Boat Ramp",
        "camping_style": "Double Site w/ 30/50-Amp Electric",
        "unique_feature": "Shaded double campsites equipped with full 30/50-amp & 110V electricity right beside Cove Boat Ramp—ideal for running fans, speakers, and phone/camera chargers lakeside.",
        "water_access": True,
        "brewery_nearby": False,
        "fire_pits": True,
        "cell_service": "Spotty",
        "scenery_score": 8,
        "party_friendly_score": 6,
        "comfort_score": 8,
        "activities": "Wakeboarding, jet skiing & swimming on Badin Lake, 40 miles of mountain biking & hiking trails, 17 miles of motorized OHV trails nearby.",
        "pros": "$54 double site gives you electric hookups, hot showers, flush toilets, lantern posts, and direct boat ramp proximity.",
        "cons": "On-site camp host, closer neighbors than Badin Group Camp, and USFS alcohol prohibition applies.",
        "lat": 35.4385,
        "lon": -80.0958,
        "photo_url": "",  # Intentionally blank unless Google API key is provided -> triggers "No available photos" if unconfigured
        "photo_credit": "",
        "google_reviews_url": "https://www.google.com/maps/search/?api=1&query=Arrowhead+Campground+Troy+NC",
        "link": "https://www.recreation.gov/camping/campgrounds/233910",
    },
    {
        "name": "5. Morrow Mountain State Park",
        "google_Place_query": "Morrow Mountain State Park Campground Albemarle NC",
        "location": "Albemarle, NC (~55 mins from Thomasville)",
        "cost_per_night": 75,
        "gr_drive_hours": 12.3,
        "thomasville_mins": 55,
        "gr_round_trip_miles": 1445,
        "vibe": "Ancient Peaks & Lake Tillery Paddling",
        "camping_style": "Improved Group Site ($75) or 2 Camper Cabins ($156)",
        "unique_feature": "Sits atop one of the oldest mountain ranges in eastern North America where the Yadkin and Uwharrie rivers form Lake Tillery, with drive-up summit views and boat rentals.",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Moderate",
        "scenery_score": 9,
        "party_friendly_score": 5,
        "comfort_score": 8,
        "activities": "Summit overlook & Sugarloaf Mountain hike, canoe/rowboat rentals & fishing on Lake Tillery, Uwharrie Brewing 15 mins away in downtown Albemarle.",
        "pros": "Improved group site ($75 for up to 35 people) has easy paved van access and clean bathhouses; option to upgrade to AC camper cabins.",
        "cons": "Front park gate locks nightly at posted closing hours (no late-night re-entry) and NC State Park alcohol rules apply.",
        "lat": 35.3737,
        "lon": -80.0735,
        "photo_url": "https://commons.wikimedia.org/wiki/Special:FilePath/Morrow_Mountain_State_Park_overlook_(27421684513).jpg?width=900",
        "photo_credit": "Morrow Mountain State Park Overlook (Wikimedia Commons / CC BY-SA 2.0)",
        "google_reviews_url": "https://www.google.com/maps/search/?api=1&query=Morrow+Mountain+State+Park+Albemarle+NC",
        "link": "https://www.ncparks.gov/state-parks/morrow-mountain-state-park",
    },
    {
        "name": "6. Bandits Roost (W. Kerr Scott Reservoir)",
        "google_Place_query": "Bandits Roost Campground Wilkesboro NC",
        "location": "Wilkesboro, NC (~75 mins from Thomasville)",
        "cost_per_night": 85,
        "gr_drive_hours": 11.3,
        "thomasville_mins": 75,
        "gr_round_trip_miles": 1315,
        "vibe": "Blue Ridge Foothills & Elite MTB Trails",
        "camping_style": "Private Covered Group Shelter + 7 Tent Pads",
        "unique_feature": "Includes your own private covered group pavilion wired with electricity, running water, a large cook grill, 6 picnic tables, and 7 dedicated tent pads near 25+ miles of nationally renowned singletrack.",
        "water_access": True,
        "brewery_nearby": True,
        "fire_pits": True,
        "cell_service": "Good",
        "scenery_score": 9,
        "party_friendly_score": 6,
        "comfort_score": 9,
        "activities": "Warrior Creek & Dark Mountain MTB/hiking trails, reservoir swim beach, kayaking, striped bass fishing, Wilkesboro breweries & Copper Barrel Distillery nearby.",
        "pros": "Shortest round-trip mileage from Grand Rapids (~1,315 mi RT) and an unbeatable rain-proof private group pavilion setup.",
        "cons": "75 mins west of Thomasville; Army Corps enforces 10 PM quiet hours (music off) and prohibits alcohol on-site.",
        "lat": 36.1220,
        "lon": -81.2507,
        "photo_url": "https://commons.wikimedia.org/wiki/Special:FilePath/Kerr_Scott_Dam-27527.jpg?width=900",
        "photo_credit": "W. Kerr Scott Reservoir in Wilkes County (Wikimedia Commons)",
        "google_reviews_url": "https://www.google.com/maps/search/?api=1&query=Bandits+Roost+Campground+Wilkesboro+NC",
        "link": "https://www.recreation.gov/camping/campgrounds/233421",
    },
]


# --- PHOTO LOADER (Google Places Review Photo -> Public Photo -> "No available photos") ---
@st.cache_data(ttl=86400, show_spinner=False)
def get_campsite_photo(place_query: str, fallback_url: str, fallback_credit: str, google_api_key: str):
    headers = {"User-Agent": "JakebBachelorTripPlanner/1.0 (Streamlit)"}

    # 1. Try Google Places API (User Review Photos) if an API key is configured
    if google_api_key:
        try:
            resp = requests.post(
                "https://places.googleapis.com/v1/places:searchText",
                headers={
                    "Content-Type": "application/json",
                    "X-Goog-Api-Key": google_api_key,
                    "X-Goog-FieldMask": "places.photos",
                },
                json={"textQuery": place_query},
                timeout=6,
            )
            if resp.status_code == 200:
                places = resp.json().get("places", [])
                if places and places[0].get("photos"):
                    photo_info = places[0]["photos"][0]
                    photo_name = photo_info["name"]
                    attributions = photo_info.get("authorAttributions", [])
                    author = attributions[0].get("displayName", "Reviewer") if attributions else "Reviewer"
                    media_url = (
                        f"https://places.googleapis.com/v1/{photo_name}/media"
                        f"?maxWidthPx=900&key={google_api_key}"
                    )
                    img_resp = requests.get(media_url, headers=headers, timeout=6)
                    if img_resp.status_code == 200 and img_resp.headers.get("Content-Type", "").startswith("image"):
                        return img_resp.content, f"Google Reviews Photo (by {author})"
        except requests.RequestException:
            pass

    # 2. Fall back to verified public location photo URL
    if fallback_url:
        try:
            img_resp = requests.get(fallback_url, headers=headers, timeout=6)
            if img_resp.status_code == 200 and img_resp.headers.get("Content-Type", "").startswith("image"):
                return img_resp.content, fallback_credit
        except requests.RequestException:
            pass

    # 3. Nothing available
    return None, None


df = pd.DataFrame(CAMPSITES)

# --- HEADER ---
st.title("🏕️ Jakeb's Bachelor Trip: Grand Rapids, MI ➔ Thomasville, NC")
st.markdown(
    "Comparing **6 campsites around Thomasville, NC** for an **8-man road trip starting in Grand Rapids, MI**. "
    "Includes **GRR van rental + round-trip highway fuel math**, **location photos**, and each spot's **Unique Feature**."
)

# --- SIDEBAR: GRAND RAPIDS VAN RENTAL, FILTERS & WEIGHTS ---
st.sidebar.header("🚐 Grand Rapids Van Rental")
selected_van_name = st.sidebar.selectbox(
    "Choose Grand Rapids Rental Setup:",
    options=list(VAN_OPTIONS.keys()),
    index=0,
)
van_preset = VAN_OPTIONS[selected_van_name]
st.sidebar.caption(f"💡 {van_preset['notes']}")

van_daily_rate = st.sidebar.number_input(
    "Est. Van Daily Rate ($/day incl. taxes/fees)",
    min_value=40,
    max_value=350,
    value=int(van_preset["daily_rate"] * 1.17),  # ~17% buffer for MI airport/rental taxes
    step=5,
)
gas_price = st.sidebar.number_input(
    "Est. Highway Gas Price ($/gal)", min_value=2.0, max_value=6.0, value=3.25, step=0.05
)

st.sidebar.divider()
st.sidebar.header("🔎 Trip Length & Filters")
group_size = st.sidebar.number_input("👥 Number of Guys Going", min_value=2, max_value=15, value=8)
nights = st.sidebar.number_input("🌙 Camp Nights in NC", min_value=1, max_value=7, value=3)
travel_days = st.sidebar.number_input(
    "🛣️ Total Van Rental Days (Camp + GR Drive Days)",
    min_value=nights + 1,
    max_value=12,
    value=nights + 2,
    help="Driving ~11-12.5 hrs each way from Grand Rapids usually requires picking up the van the morning before or adding a return travel day.",
)

max_gr_drive = st.sidebar.slider(
    "Max One-Way Drive from Grand Rapids (Hrs)",
    min_value=10.5,
    max_value=14.0,
    value=float(df["gr_drive_hours"].max()) + 0.5,
    step=0.2,
)
max_cost = st.sidebar.slider(
    "Max Total Site Cost / Night ($)",
    min_value=0,
    max_value=int(df["cost_per_night"].max()) + 30,
    value=int(df["cost_per_night"].max()),
    step=10,
)
must_have_water = st.sidebar.checkbox("Must have lake/river access", value=False)
must_have_brewery = st.sidebar.checkbox("Must have brewery/town within ~20 mins", value=False)

st.sidebar.divider()
st.sidebar.header("⚖️ Crew Priority Weights")
w_party = st.sidebar.slider("🍻 Group / Vibe Freedom", 1, 10, 8)
w_scenery = st.sidebar.slider("🏔️ Epic Scenery & Outdoors", 1, 10, 8)
w_comfort = st.sidebar.slider("🚿 Comfort & Amenities", 1, 10, 6)

with st.sidebar.expander("📸 Optional: Google Reviews Photo API Key"):
    default_key = ""
    try:
        default_key = st.secrets.get("GOOGLE_MAPS_API_KEY", "")
    except Exception:
        default_key = ""
    google_api_key = st.text_input(
        "Google Places API Key (optional)",
        value=default_key,
        type="password",
        help="Paste a Google Maps Places API (New) key to pull live user-uploaded Google Review photos. Leave blank to use public Wikimedia photos + 'No available photos' fallback.",
    )

# --- FILTERING & GRAND RAPIDS ROAD-TRIP MATH ---
filtered_df = df[
    (df["gr_drive_hours"] <= max_gr_drive) & (df["cost_per_night"] <= max_cost)
].copy()

if must_have_water:
    filtered_df = filtered_df[filtered_df["water_access"]]
if must_have_brewery:
    filtered_df = filtered_df[filtered_df["brewery_nearby"]]

if filtered_df.empty:
    st.warning("No campsites match your current sidebar filters! Loosen the sliders to see options.")
    st.stop()

van_base_total = van_daily_rate * travel_days
local_nc_miles = 80  # Buffer for Thomasville visits, ice/grocery runs, and trailheads
filtered_df["total_miles"] = filtered_df["gr_round_trip_miles"] + local_nc_miles
filtered_df["est_fuel_cost"] = (
    (filtered_df["total_miles"] / van_preset["mpg"]) * gas_price
).round(2)
filtered_df["total_van_and_gas"] = (van_base_total + filtered_df["est_fuel_cost"]).round(2)

filtered_df["camp_only_per_guy"] = ((filtered_df["cost_per_night"] * nights) / group_size).round(2)
filtered_df["van_gas_per_guy"] = (filtered_df["total_van_and_gas"] / group_size).round(2)
filtered_df["all_in_per_guy"] = (
    filtered_df["camp_only_per_guy"] + filtered_df["van_gas_per_guy"]
).round(2)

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
    "🛣️ Drive from Grand Rapids",
    f"{top_site['gr_drive_hours']} hrs each way",
    help=f"~{top_site['gr_round_trip_miles']} miles round-trip from Grand Rapids + ~{top_site['thomasville_mins']} mins from Thomasville, NC.",
)
col4.metric(
    f"💵 Est. All-In / Guy ({group_size} Guys)",
    f"${top_site['all_in_per_guy']:.2f}",
    help=(
        f"Camp share (${top_site['camp_only_per_guy']:.2f}) + "
        f"{travel_days}-day GR van & ~${top_site['est_fuel_cost']:.0f} round-trip fuel share (${top_site['van_gas_per_guy']:.2f})"
    ),
)

st.divider()

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(
    ["🃏 Photo Cards & Unique Features", "📋 Side-by-Side Table", "📊 Cost & Radar Charts", "🗺️ Map"]
)

# TAB 1: DETAILED CARDS WITH PHOTOS & UNIQUE FEATURE
with tab1:
    st.subheader("Contender Breakdown (With Photos & Unique Features)")
    cols = st.columns(2)
    for idx, (_, row) in enumerate(filtered_df.iterrows()):
        with cols[idx % 2]:
            with st.container(border=True):
                st.markdown(f"### {row['name']}")
                st.caption(
                    f"📍 **{row['location']}**  |  🏷️ *{row['vibe']}*  |  🎯 **Match: {row['match_score']}%**"
                )

                # --- PHOTO OR "No available photos" ---
                img_bytes, img_credit = get_campsite_photo(
                    row["google_Place_query"],
                    row["photo_url"],
                    row["photo_credit"],
                    google_api_key,
                )
                if img_bytes:
                    st.image(img_bytes, caption=img_credit, use_container_width=True)
                else:
                    st.markdown(
                        """
                        <div style="
                            height: 220px;
                            background-color: rgba(128, 128, 128, 0.12);
                            border: 1px dashed rgba(128, 128, 128, 0.45);
                            border-radius: 8px;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            margin-bottom: 12px;
                            font-weight: 600;
                            color: #888888;
                        ">
                            📷 No available photos
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                # --- UNIQUE FEATURE SECTION ---
                st.info(f"🌟 **Unique Feature:** {row['unique_feature']}")

                m1, m2, m3 = st.columns(3)
                m1.markdown(f"**🛣️ From GR:** {row['gr_drive_hours']}h ({row['gr_round_trip_miles']} mi RT)")
                m2.markdown(f"**💵 All-In / Guy:** ${row['all_in_per_guy']:.2f}")
                m3.markdown(f"**⛺ Setup:** {row['camping_style']}")

                st.caption(
                    f"Per-guy split: **${row['camp_only_per_guy']:.2f}** camp ({nights}N) + "
                    f"**${row['van_gas_per_guy']:.2f}** GR van ({travel_days}d) & ~${row['est_fuel_cost']:.0f} gas"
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

                b1, b2 = st.columns(2)
                b1.link_button("🔗 Official Booking / Rates", row["link"], use_container_width=True)
                b2.link_button("📸 Google Reviews & Photos", row["google_reviews_url"], use_container_width=True)

# TAB 2: COMPARISON TABLE
with tab2:
    st.subheader("Quick Comparison Matrix (Grand Rapids Departure)")
    display_df = filtered_df[
        [
            "name",
            "match_score",
            "thomasville_mins",
            "gr_drive_hours",
            "cost_per_night",
            "camp_only_per_guy",
            "van_gas_per_guy",
            "all_in_per_guy",
            "unique_feature",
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
            "thomasville_mins": st.column_config.NumberColumn("From Thomasville", format="%d min"),
            "gr_drive_hours": st.column_config.NumberColumn("From Grand Rapids", format="%.1f hrs"),
            "cost_per_night": st.column_config.NumberColumn("Site/Night", format="$%d"),
            "camp_only_per_guy": st.column_config.NumberColumn("Camp/Guy", format="$%.2f"),
            "van_gas_per_guy": st.column_config.NumberColumn("Van+Gas/Guy", format="$%.2f"),
            "all_in_per_guy": st.column_config.NumberColumn("All-In/Guy", format="$%.2f"),
            "unique_feature": "🌟 Unique Feature",
        },
    )

# TAB 3: CHARTS & RADAR
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Estimated All-In Cost per Guy (GR Van + Fuel + Camp)")
        fig_bar = px.bar(
            filtered_df.sort_values("all_in_per_guy", ascending=False),
            x=["camp_only_per_guy", "van_gas_per_guy"],
            y="name",
            orientation="h",
            labels={"value": "Estimated Cost per Guy ($)", "name": "", "variable": "Category"},
        )
        new_names = {
            "camp_only_per_guy": f"Campsite Share ({nights}N)",
            "van_gas_per_guy": f"GR Van ({travel_days}d) + Round-Trip Fuel",
        }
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
            categories = ["Group Vibe", "Scenery", "Comfort", "Site Affordability", "Closer to GR"]
            fig_radar = go.Figure()
            for site_name in selected_sites:
                s = filtered_df[filtered_df["name"] == site_name].iloc[0]
                afford_score = max(1, 10 - (s["cost_per_night"] / 25))
                # Scale 10.5h - 13.5h drive from Grand Rapids onto a 1-10 score
                drive_score = max(1, min(10, 10 - ((s["gr_drive_hours"] - 10.5) * 3)))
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
    st.subheader("NC Campsite Map (With Thomasville Reference Pin)")
    map_df = filtered_df[
        ["name", "location", "gr_drive_hours", "all_in_per_guy", "unique_feature", "match_score", "lat", "lon"]
    ].copy()

    fig_map = px.scatter_map(
        map_df,
        lat="lat",
        lon="lon",
        hover_name="name",
        hover_data={
            "location": True,
            "gr_drive_hours": True,
            "all_in_per_guy": True,
            "unique_feature": True,
            "lat": False,
            "lon": False,
        },
        color="match_score",
        size=[16] * len(map_df),
        color_continuous_scale="Turbo",
        map_style="open-street-map",
        center={
            "lat": float(map_df["lat"].mean()),
            "lon": float(map_df["lon"].mean()),
        },
        zoom=7.4,
        height=520,
    )
    fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
    st.plotly_chart(fig_map, width="stretch")
