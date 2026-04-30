"""
RouteOpt AI — Enhanced Streamlit App
Paris | Bangkok | Karachi | 100 landmarks each | Multi-day | 3-tier costing | PDF export
"""

import sys, os, tempfile, time
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd

from data.cities import CITY_REGISTRY, CITY_TIERS, CATEGORY_COLORS
from algorithms.astar import a_star
from algorithms.genetic import genetic_algorithm
from algorithms.hill_climbing import hill_climbing
from utils.multi_day_planner import plan_multi_day
from utils.cost_calculator import calculate_trip_cost
from utils.pdf_export import export_itinerary_pdf

st.set_page_config(
    page_title="RouteOpt AI",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ────────────────────────────────────────────────────────────────────
st.sidebar.title("🗺️ RouteOpt AI")
st.sidebar.markdown("*AI-powered travel route optimisation*")
st.sidebar.divider()

city_name = st.sidebar.selectbox(
    "🌍 City",
    list(CITY_REGISTRY.keys()),
    format_func=lambda c: f"{CITY_REGISTRY[c]['flag']} {c}",
)
city = CITY_REGISTRY[city_name]
all_locations = city["locations"]

st.sidebar.divider()
st.sidebar.subheader("Filter by Category")
all_cats = sorted(set(l.category for l in all_locations))
selected_cats = st.sidebar.multiselect(
    "Categories", all_cats, default=all_cats,
    format_func=lambda c: c.capitalize(),
)
filtered_locs = [l for l in all_locations if l.category in selected_cats]

st.sidebar.divider()
st.sidebar.subheader("Trip Settings")

num_days = st.sidebar.slider("Number of Days", 1, 7, 3)
daily_budget = st.sidebar.slider("Daily Time Budget (hours)", 6.0, 16.0, 10.0, 0.5)

algorithm = st.sidebar.selectbox(
    "Optimisation Algorithm",
    ["Genetic Algorithm", "Hill Climbing", "A* (≤15 locations only)"],
)

st.sidebar.divider()
st.sidebar.subheader("💰 Budget Tier")

tier_labels = {
    1: "🟢 Tier 1 — Budget",
    2: "🟡 Tier 2 — Mid-range",
    3: "🔴 Tier 3 — Luxury",
}
tier_num = st.sidebar.radio(
    "Select tier",
    [1, 2, 3],
    format_func=lambda t: tier_labels[t],
    index=1,
)
tier = CITY_TIERS[city_name][tier_num]

# Show tier details as a small info box
st.sidebar.info(
    f"**Transport:** {tier['transport_label']}  \n"
    f"**Meals:** {tier['meal_label']}  \n"
    f"**Hotel:** {tier['hotel_label']}"
)

st.sidebar.divider()
run_btn = st.sidebar.button("🚀 Generate Itinerary", use_container_width=True)

# ── Header ─────────────────────────────────────────────────────────────────────
st.title(f"{city['flag']} RouteOpt AI — {city_name}")
st.caption(
    f"{len(all_locations)} landmarks | "
    f"{len(filtered_locs)} after filter | "
    f"{num_days} days @ {daily_budget:.0f}h/day | "
    f"{tier_labels[tier_num]}"
)

tab_map, tab_itinerary, tab_costs, tab_compare, tab_export = st.tabs(
    ["🗺️ Map", "📅 Itinerary", "💰 Cost Breakdown", "📊 Comparison", "📄 Export PDF"]
)

# ── Helper: run optimisation ───────────────────────────────────────────────────
def run_optimisation(locs, n_days, budget, algo):
    if algo == "A* (≤15 locations only)":
        if len(locs) > 15:
            st.warning("Too many locations for A*. Falling back to Genetic Algorithm.")
            algo = "Genetic Algorithm"

    if algo == "A* (≤15 locations only)" and n_days == 1:
        route, _ = a_star(locs)
        return [route]

    actual = "genetic" if algo in ("Genetic Algorithm", "A* (≤15 locations only)") else "hill_climbing"
    return plan_multi_day(locs, n_days, budget, algorithm=actual)


# ── Map Tab ────────────────────────────────────────────────────────────────────
with tab_map:
    m = folium.Map(location=city["center"], zoom_start=city["zoom"], tiles="CartoDB positron")

    # Legend
    legend = (
        "<div style='position:fixed;bottom:30px;right:10px;z-index:9999;"
        "background:white;padding:10px;border-radius:8px;border:1px solid #ccc;font-size:12px'>"
    )
    for cat in all_cats:
        col = CATEGORY_COLORS.get(cat, "#888")
        legend += f"<div><span style='color:{col};font-size:16px'>●</span> {cat.capitalize()}</div>"
    legend += "</div>"
    m.get_root().html.add_child(folium.Element(legend))

    for loc in filtered_locs:
        color = CATEGORY_COLORS.get(loc.category, "#888")
        popup_html = (
            f"<b>{loc.name}</b><br>"
            f"Category: {loc.category}<br>"
            f"Priority: {'⭐' * loc.priority}<br>"
            f"Duration: {loc.duration_hours}h<br>"
            f"Admission: ${loc.cost_usd:.0f}<br>"
            f"Best time: {loc.time_window or 'any'}"
        )
        folium.CircleMarker(
            location=[loc.lat, loc.lng],
            radius=5 + loc.priority,
            color=color, fill=True, fill_color=color, fill_opacity=0.8,
            popup=folium.Popup(popup_html, max_width=220),
            tooltip=loc.name,
        ).add_to(m)

    if st.session_state.get("routes"):
        day_colors = ["#E74C3C","#3498DB","#27AE60","#F39C12","#9B59B6","#1ABC9C","#E67E22"]
        for d_idx, route in enumerate(st.session_state.routes):
            col = day_colors[d_idx % len(day_colors)]
            coords = [[l.lat, l.lng] for l in route.sequence]
            if len(coords) > 1:
                folium.PolyLine(coords, color=col, weight=3, opacity=0.85,
                                tooltip=f"Day {d_idx+1}").add_to(m)
            for s_idx, loc in enumerate(route.sequence):
                folium.Marker(
                    location=[loc.lat, loc.lng],
                    icon=folium.DivIcon(
                        html=(
                            f"<div style='background:{col};color:white;border-radius:50%;"
                            f"width:22px;height:22px;display:flex;align-items:center;"
                            f"justify-content:center;font-weight:bold;font-size:11px;"
                            f"border:2px solid white'>{s_idx+1}</div>"
                        ),
                        icon_size=(22, 22), icon_anchor=(11, 11),
                    ),
                    tooltip=f"Day {d_idx+1} #{s_idx+1}: {loc.name}",
                ).add_to(m)

    st_folium(m, width="100%", height=560, returned_objects=[])

# ── Itinerary Tab ──────────────────────────────────────────────────────────────
with tab_itinerary:
    if run_btn:
        if len(filtered_locs) < 2:
            st.error("Select at least 2 location categories.")
            st.stop()
        with st.spinner("Optimising routes..."):
            t0 = time.perf_counter()
            routes = run_optimisation(filtered_locs, num_days, daily_budget, algorithm)
            elapsed_ms = (time.perf_counter() - t0) * 1000
        st.session_state.routes = routes
        st.session_state.elapsed_ms = elapsed_ms
        st.session_state.cost_breakdown = calculate_trip_cost(routes, tier, num_days)
        st.session_state.tier_snapshot = dict(tier)
        st.session_state.tier_num_snapshot = tier_num
        st.session_state.city_snapshot = city_name

    if st.session_state.get("routes"):
        routes = st.session_state.routes
        breakdown = st.session_state.get("cost_breakdown", {})

        st.success(
            f"Itinerary ready in {st.session_state.elapsed_ms:.0f}ms — "
            f"{sum(r.num_locations for r in routes)} stops across {len(routes)} days"
        )

        # Top metrics
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Days", len(routes))
        c2.metric("Stops", sum(r.num_locations for r in routes))
        c3.metric("Total Time", f"{sum(r.total_time for r in routes):.1f}h")
        c4.metric("Admission", f"${breakdown.get('admission', 0):.0f}")
        c5.metric("Est. Total Cost", f"${breakdown.get('total', 0):.0f}")
        st.divider()

        day_colors = ["#E74C3C","#3498DB","#27AE60","#F39C12","#9B59B6","#1ABC9C","#E67E22"]
        for i, route in enumerate(routes):
            with st.expander(
                f"Day {i+1} — {route.num_locations} stops | "
                f"{route.total_time:.1f}h | Admission: ${route.total_cost:.0f}",
                expanded=(i == 0),
            ):
                rows = []
                for j, loc in enumerate(route.sequence):
                    rows.append({
                        "Stop": j + 1,
                        "Location": loc.name,
                        "Category": loc.category.capitalize(),
                        "Duration": f"{loc.duration_hours:.1f}h",
                        "Best Time": (loc.time_window or "any").capitalize(),
                        "Admission": f"${loc.cost_usd:.0f}",
                        "Priority": "⭐" * loc.priority,
                    })
                st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
                ca, cb, cc = st.columns(3)
                ca.metric("Travel time", f"{route.total_travel_time:.2f}h")
                cb.metric("Visit time", f"{route.total_visit_time:.1f}h")
                cc.metric("Day admission", f"${route.total_cost:.0f}")
    else:
        st.info("Configure your trip in the sidebar and click **Generate Itinerary**.")

# ── Cost Breakdown Tab ─────────────────────────────────────────────────────────
with tab_costs:
    st.subheader("💰 Full Trip Cost Breakdown")

    if not st.session_state.get("routes"):
        st.info("Generate an itinerary first, then view the full cost breakdown here.")
    else:
        breakdown = st.session_state.get("cost_breakdown", {})
        t_snap = st.session_state.get("tier_snapshot", tier)
        t_num  = st.session_state.get("tier_num_snapshot", tier_num)
        city_snap = st.session_state.get("city_snapshot", city_name)

        st.markdown(
            f"**City:** {CITY_REGISTRY[city_snap]['flag']} {city_snap} &nbsp;|&nbsp; "
            f"**Tier:** {tier_labels[t_num]} &nbsp;|&nbsp; "
            f"**Nights:** {breakdown.get('num_nights', 0)} &nbsp;|&nbsp; "
            f"**Legs:** {breakdown.get('num_legs', 0)} transfers"
        )
        st.divider()

        # Big total
        st.metric("Grand Total (USD)", f"${breakdown.get('total', 0):,.2f}",
                  delta=f"${breakdown.get('per_day_avg', 0):.0f} / day avg")
        st.divider()

        # Breakdown table
        rows = [
            {
                "Component": "🎟️ Admission Fees",
                "Detail": "Entry fees for all visited attractions",
                "Cost (USD)": f"${breakdown.get('admission', 0):.2f}",
            },
            {
                "Component": f"🚌 Transport ({t_snap.get('transport_label','')})",
                "Detail": (
                    f"{breakdown.get('num_legs', 0)} trips × "
                    f"${t_snap.get('transport_cost_per_leg', 0):.2f}/trip"
                ),
                "Cost (USD)": f"${breakdown.get('transport', 0):.2f}",
            },
            {
                "Component": f"🍽️ Meals ({t_snap.get('meal_label','')})",
                "Detail": (
                    f"{num_days} days × {t_snap.get('meals_per_day', 3)} meals × "
                    f"${t_snap.get('meal_cost_per_day', 0) / t_snap.get('meals_per_day', 3):.2f}/meal"
                ),
                "Cost (USD)": f"${breakdown.get('meals', 0):.2f}",
            },
            {
                "Component": f"🏨 Hotel ({t_snap.get('hotel_label','')})",
                "Detail": (
                    f"{breakdown.get('num_nights', 0)} nights × "
                    f"${t_snap.get('hotel_cost_per_night', 0):.2f}/night"
                ),
                "Cost (USD)": f"${breakdown.get('hotel', 0):.2f}",
            },
            {
                "Component": "💳 TOTAL",
                "Detail": f"${breakdown.get('per_day_avg', 0):.2f} per day average",
                "Cost (USD)": f"${breakdown.get('total', 0):.2f}",
            },
        ]
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Visual bar chart
        st.subheader("Cost Distribution")
        chart_data = pd.DataFrame({
            "Component": ["Admission", "Transport", "Meals", "Hotel"],
            "USD": [
                breakdown.get("admission", 0),
                breakdown.get("transport", 0),
                breakdown.get("meals", 0),
                breakdown.get("hotel", 0),
            ],
        }).set_index("Component")
        st.bar_chart(chart_data)

        # Tier comparison
        st.subheader("Compare Across Tiers")
        city_tiers = CITY_TIERS[city_snap]
        routes_snap = st.session_state.routes
        compare_rows = []
        for t_n in [1, 2, 3]:
            t_data = city_tiers[t_n]
            b = calculate_trip_cost(routes_snap, t_data, num_days)
            compare_rows.append({
                "Tier": tier_labels[t_n],
                "Transport": t_data["transport_label"],
                "Meals": t_data["meal_label"],
                "Hotel": t_data["hotel_label"],
                "Admission": f"${b['admission']:.0f}",
                "Transport Cost": f"${b['transport']:.0f}",
                "Meals Cost": f"${b['meals']:.0f}",
                "Hotel Cost": f"${b['hotel']:.0f}",
                "TOTAL": f"${b['total']:.0f}",
            })
        st.dataframe(pd.DataFrame(compare_rows), use_container_width=True, hide_index=True)

# ── Comparison Tab ─────────────────────────────────────────────────────────────
with tab_compare:
    st.subheader("Algorithm Comparison")
    sample_size = st.slider("Sample size", 5, min(20, len(filtered_locs)), 10)
    sample = sorted(filtered_locs, key=lambda l: l.priority, reverse=True)[:sample_size]

    if st.button("Run Comparison"):
        results = {}
        with st.spinner("Running all algorithms..."):
            for name, fn in [("Hill Climbing", hill_climbing), ("Genetic Algorithm", genetic_algorithm)]:
                route, stats = fn(sample)
                results[name] = {"route": route, "stats": stats}
            if sample_size <= 12:
                try:
                    route, stats = a_star(sample)
                    results["A*"] = {"route": route, "stats": stats}
                except Exception as e:
                    results["A*"] = {"error": str(e)}

        opt_cost = results.get("A*", {}).get("route")
        opt_cost = opt_cost.total_travel_time if opt_cost else None
        rows = []
        for algo, data in results.items():
            if "error" in data:
                rows.append({"Algorithm": algo, "Travel (h)": "N/A", "Time (ms)": "N/A",
                             "Optimal?": "N/A", "Gap %": "error"})
                continue
            r = data["route"]
            gap = f"{((r.total_travel_time - opt_cost) / opt_cost * 100):.1f}%" if opt_cost and algo != "A*" else ("0% (optimal)" if algo == "A*" else "")
            rows.append({
                "Algorithm": algo,
                "Travel (h)": f"{r.total_travel_time:.4f}",
                "Time (ms)": f"{r.execution_time_ms:.1f}",
                "Optimal?": str(data["stats"].get("is_optimal", False)),
                "Gap %": gap,
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        if "Genetic Algorithm" in results and "route" in results["Genetic Algorithm"]:
            history = results["Genetic Algorithm"]["stats"].get("convergence_history", [])
            if history:
                st.subheader("GA Convergence")
                st.line_chart(pd.DataFrame(history).set_index("generation")["best_cost"])

        st.subheader("Route Sequences")
        for algo, data in results.items():
            if "route" in data:
                st.markdown(f"**{algo}:** " + " → ".join(l.name for l in data["route"].sequence))

# ── Export Tab ─────────────────────────────────────────────────────────────────
with tab_export:
    st.subheader("Export Itinerary as PDF")
    if not st.session_state.get("routes"):
        st.info("Generate an itinerary first, then export it here.")
    else:
        breakdown = st.session_state.get("cost_breakdown", {})
        st.write(
            f"Ready to export **{city_name}** — {len(st.session_state.routes)}-day itinerary | "
            f"Est. total: **${breakdown.get('total', 0):.0f}**"
        )
        if st.button("Generate PDF"):
            with st.spinner("Building PDF..."):
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                        path = export_itinerary_pdf(
                            st.session_state.routes, city_name, tmp.name,
                            num_days=len(st.session_state.routes),
                            daily_budget=daily_budget,
                        )
                    with open(path, "rb") as f:
                        pdf_bytes = f.read()
                    os.unlink(path)
                    st.download_button(
                        label="⬇️ Download PDF",
                        data=pdf_bytes,
                        file_name=f"routeopt_{city_name.lower()}_{num_days}days_tier{tier_num}.pdf",
                        mime="application/pdf",
                    )
                    st.success("PDF ready!")
                except Exception as e:
                    st.error(f"PDF generation failed: {e}")
