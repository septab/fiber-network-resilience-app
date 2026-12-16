
import streamlit as st
import geopandas as gpd
import folium
import pandas as pd
import plotly.express as px
from streamlit_folium import st_folium
from pathlib import Path

st.set_page_config(
    page_title="GeoBIM | Fiber Network Resilience",
    page_icon="🌐",
    layout="wide"
)

DATA = Path(__file__).resolve().parent / "data"
# Load spatial data
@st.cache_data
def load_data():
    primary = gpd.read_file(
        DATA / "Fiber_Route_Option_A.gpkg",
        layer="Fiber_Route_Option_A"
    ).to_crs(3006)

    files = {
        "original": "Fiber_Route_Option_B",
        "optimized": "Fiber_Route_B_Optimized",
        "shared_original": "Fiber_Routes_AB_Shared",
        "shared_optimized": "Fiber_Routes_AB_Optimized_Shared",
        "crossing": "Fiber_Proposed_Crossing",
        "buildings": "Buildings_Presentation_Area",
        "roads": "Roads_Presentation_Area",
        "start": "Fiber_Route_Start",
        "end": "Fiber_Route_End"
    }

    data = {"primary": primary}

    for key, filename in files.items():
        data[key] = gpd.read_file(
            DATA / f"{filename}.gpkg"
        ).to_crs(3006)

    return data

try:
    data = load_data()
except Exception as e:
    st.error(f"Unable to load spatial data: {e}")
    st.stop()

# Application header
st.title("Fiber Network Resilience")
st.subheader("GeoBIM Decision Support Tool")
st.caption("Kista, Stockholm | Case Study 01")

# Scenario selection
st.sidebar.header("Scenario Selection")

scenario = st.sidebar.radio(
    "Select a routing scenario",
    ["Original alternative", "Optimized alternative"]
)

is_optimized = scenario == "Optimized alternative"
map_view = st.sidebar.radio(
    "Map View",
    ["Full network", "Proposed crossing"],
    disabled=not is_optimized
)
primary = data["primary"]
original = data["original"]
optimized = data["optimized"]
crossing = data["crossing"]

route = optimized if is_optimized else original

shared = (
    data["shared_optimized"]
    if is_optimized
    else data["shared_original"]
)

# Geometry-based calculations
primary_length = primary.geometry.length.sum()
original_length = original.geometry.length.sum()
optimized_length = optimized.geometry.length.sum()
route_length = route.geometry.length.sum()
shared_length = shared.geometry.length.sum()
crossing_length = crossing.geometry.length.sum()

saved_length = original_length - route_length
reduction = saved_length / original_length * 100
overlap = shared_length / route_length * 100

# Key performance indicators
st.divider()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Primary route", f"{primary_length:,.2f} m")
c2.metric("Alternative route", f"{route_length:,.2f} m")
c3.metric("Length reduction", f"{reduction:.1f}%")
c4.metric("Shared route", f"{shared_length:.2f} m")

# Interactive map
st.divider()
st.header("Interactive Network Map")

# Consistent map extent for both scenarios
all_routes = gpd.GeoSeries(
    [
        primary.geometry.union_all(),
        original.geometry.union_all(),
        optimized.geometry.union_all()
    ],
    crs=3006
).to_crs(4326)

bounds = all_routes.total_bounds

m = folium.Map(
    location=[
        (bounds[1] + bounds[3]) / 2,
        (bounds[0] + bounds[2]) / 2
    ],
    zoom_start=14,
    tiles=None,
    control_scale=True
)

# Custom map background
m.get_root().header.add_child(
    folium.Element(
        "<style>.leaflet-container "
        "{background: #F1EDE5 !important;}</style>"
    )
)

# Optional online basemap
folium.TileLayer(
    "OpenStreetMap",
    name="OpenStreetMap",
    overlay=False,
    show=False
).add_to(m)

# Buildings
folium.GeoJson(
    data["buildings"][["geometry"]]
    .to_crs(4326).__geo_interface__,
    name="Buildings",
    style_function=lambda feature: {
        "fillColor": "#D1D1D1",
        "color": "#B8B8B8",
        "weight": 0.3,
        "fillOpacity": 0.8
    }
).add_to(m)

# Roads and network routes
def add_line(gdf, name, color, weight):
    folium.GeoJson(
        gdf[["geometry"]].to_crs(4326).__geo_interface__,
        name=name,
        style_function=lambda feature: {
            "color": color,
            "weight": weight,
            "opacity": 0.95
        },
        tooltip=name
    ).add_to(m)

add_line(data["roads"], "Road network", "#A8A8A8", 1)
add_line(primary, "Primary route", "#D32F2F", 5)
add_line(route, "Alternative route", "#007BB6", 5)
add_line(shared, "Shared segments", "#F59E0B", 7)

# Proposed crossing
if is_optimized:
    add_line(crossing, "Proposed crossing", "#16803C", 8)

    center = crossing.geometry.union_all().centroid

    point = gpd.GeoSeries(
        [center], crs=3006
    ).to_crs(4326).iloc[0]

    folium.CircleMarker(
        location=[point.y, point.x],
        radius=7,
        color="#16803C",
        fill=True,
        fill_opacity=0.8,
        tooltip=f"Proposed crossing: {crossing_length:.2f} m"
    ).add_to(m)

# Start and end nodes
for key, label in [
    ("start", "Node A"),
    ("end", "Node B")
]:
    points = data[key].to_crs(4326)

    for geom in points.geometry:
        point = geom.centroid

        folium.CircleMarker(
            location=[point.y, point.x],
            radius=6,
            color="white",
            weight=2,
            fill=True,
            fill_color="#253544",
            fill_opacity=1,
            tooltip=label
        ).add_to(m)

        folium.Marker(
            location=[point.y, point.x],
            icon=folium.DivIcon(
                icon_size=(100, 25),
                icon_anchor=(-10, 10),
                html=(
                    '<div style="font-size:12px;'
                    'font-weight:bold;color:#253544;">'
                    f'{label}</div>'
                )
            )
        ).add_to(m)

folium.LayerControl(collapsed=True).add_to(m)


if is_optimized and map_view == "Proposed crossing":

    crossing_bounds = (
        crossing.to_crs(3006)
        .buffer(40)
        .to_crs(4326)
        .total_bounds
    )

    m.fit_bounds([
        [crossing_bounds[1], crossing_bounds[0]],
        [crossing_bounds[3], crossing_bounds[2]]
    ], padding=(25, 25))

else:

    m.fit_bounds([
        [bounds[1], bounds[0]],
        [bounds[3], bounds[2]]
    ], padding=(40, 40), max_zoom=15)


st_folium(
    m,
    height=650,
    use_container_width=True,
    returned_objects=[],
    key=f"{scenario}_{map_view}"
)

# Map legend
legend = (
    '<div style="display:flex;flex-wrap:wrap;'
    'gap:20px;font-size:14px;">'
    '<span style="color:#D32F2F;">━ Primary route</span>'
    '<span style="color:#007BB6;">━ Alternative route</span>'
    '<span style="color:#C38316;">━ Shared segments</span>'
)

if is_optimized:
    legend += (
        '<span style="color:#16803C;">'
        '━ Proposed crossing</span>'
    )

legend += "</div>"

st.markdown(legend, unsafe_allow_html=True)
st.caption("Spatial data: © OpenStreetMap contributors")

# Scenario comparison
st.divider()
st.header("Scenario Comparison")

chart_data = pd.DataFrame({
    "Route": [
        "Primary route",
        "Original alternative",
        "Optimized alternative"
    ],
    "Length": [
        primary_length,
        original_length,
        optimized_length
    ]
})

fig = px.bar(
    chart_data,
    x="Length",
    y="Route",
    orientation="h",
    color="Route",
    color_discrete_map={
        "Primary route": "#D32F2F",
        "Original alternative": "#A8A8A8",
        "Optimized alternative": "#007BB6"
    },
    text_auto=",.2f",
    title="Route Length Comparison"
)

fig.update_traces(
    textposition="outside",
    cliponaxis=False,
    texttemplate="%{x:,.2f} m"
)

fig.update_layout(
    showlegend=False,
    height=300,
    xaxis_title="Length (m)",
    yaxis_title=None,
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(color="#253544", size=14),
    margin=dict(l=10, r=80, t=50, b=30)
)

fig.update_yaxes(
    categoryorder="array",
    categoryarray=[
        "Primary route",
        "Original alternative",
        "Optimized alternative"
    ],
    autorange="reversed"
)
fig.update_xaxes(
    range=[0, original_length * 1.2],
    showgrid=True,
    gridcolor="#EEEEEE"
)

st.plotly_chart(fig, use_container_width=True)


comparison = pd.DataFrame({
    "Indicator": [
        "Alternative route length (m)",
        "Shared route length (m)",
        "Shared proportion of alternative route (%)",
        "Length reduction (%)"
    ],
    "Original": [
        original_length,
        data["shared_original"].geometry.length.sum(),
        data["shared_original"].geometry.length.sum()
        / original_length * 100,
        0
    ],
    "Optimized": [
        optimized_length,
        data["shared_optimized"].geometry.length.sum(),
        data["shared_optimized"].geometry.length.sum()
        / optimized_length * 100,
        (original_length - optimized_length)
        / original_length * 100
    ]
})

st.dataframe(
    comparison.style.format({
        "Original": "{:,.2f}",
        "Optimized": "{:,.2f}"
    }),
    hide_index=True,
    use_container_width=True
)

# Engineering assessment
st.divider()
st.header("Engineering Assessment")

if is_optimized:
    st.success(
        f"Improved routing efficiency: "
        f"{saved_length:.2f} meters shorter."
    )

    st.metric(
        "Proposed crossing geometry",
        f"{crossing_length:.2f} m"
    )
else:
    st.info("Baseline scenario for comparison.")

st.warning(
    f"Shared route overlap: {overlap:.2f}% "
    "of the alternative route. "
    "Potential shared exposure remains."
)

# Spatial quality control
with st.expander("Spatial Quality Control"):
    st.write("CRS: EPSG:3006 — SWEREF99 TM")

    a = crossing.geometry.union_all()
    b = optimized.geometry.union_all()

    st.write(
        "Proposed crossing proximity to optimized route:"
    )

    for tolerance in [0.01, 0.02, 0.05, 0.10]:
        coverage = (
            a.intersection(b.buffer(tolerance)).length
            / a.length * 100
        )

        st.write(
            f"{tolerance * 100:.0f} cm tolerance: "
            f"{coverage:.2f}% coverage"
        )

    st.caption(
        "Geometric proximity does not establish "
        "physical feasibility or survey accuracy."
    )

st.markdown("### Key Insight")
st.markdown(
    "**Redundancy does not necessarily mean resilience.**"
)

st.caption(
    "Conceptual routing study based on road network data. "
    "Physical feasibility and actual fiber infrastructure "
    "have not been verified. "
    "Lengths are calculated in EPSG:3006."
)

st.divider()
st.caption(
    "Sepideh Barzegar | "
    "GIS × BIM · Infrastructure · Spatial Analysis"
)
