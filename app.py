"""Streamlit interface for the PeakForge Agents capstone prototype."""

from __future__ import annotations

from typing import Any

import streamlit as st

try:
    import folium
    from streamlit_folium import st_folium
except ImportError:  # pragma: no cover - UI fallback when map deps are missing.
    folium = None
    st_folium = None

from agents.orchestrator_agent import OrchestratorAgent


STATUS_LABELS = {
    "pending_admin_review": "Pending admin review",
    "rejected": "Rejected",
}
DECISION_LABELS = {
    "allow_pending_draft": "Draft generated - pending admin review",
    "manual_review_required": "Manual review required",
    "reject": "Rejected",
}
REASON_LABELS = {
    "missing_name": "Peak name is missing.",
    "placeholder_or_spam_name": "Peak name looks like a placeholder or spam.",
    "unsafe_name": "Peak name requires a safety review.",
    "invalid_coordinates": "Coordinates are invalid.",
    "high_duplicate_risk": "A known peak is within 750 meters.",
    "low_validation_confidence": "Coordinate confidence is too low.",
    "missing_elevation": "No mock elevation estimate is available.",
    "low_elevation_requires_review": "The low elevation requires manual review.",
    "suspicious_xp": "The suggested XP falls outside the allowed range.",
}


def _humanize_reason(reason: str) -> str:
    return REASON_LABELS.get(reason, reason.replace("_", " ").capitalize())


def _format_distance(distance_km: float) -> str:
    if distance_km < 1:
        return f"{round(distance_km * 1000)} m"
    return f"{distance_km:.2f} km"


def _summary_card(title: str, value: str, detail: str = "") -> None:
    with st.container(border=True):
        st.caption(title)
        st.markdown(f"#### {value}")
        if detail:
            st.caption(detail)


def _reason_list(reasons: list[str]) -> None:
    if not reasons:
        st.write("None")
        return
    for reason in reasons:
        st.markdown(f"- {_humanize_reason(reason)}")


def _parse_coordinate(value: str) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _current_map_location() -> list[float]:
    latitude = _parse_coordinate(st.session_state.get("latitude_input", "44.9000"))
    longitude = _parse_coordinate(st.session_state.get("longitude_input", "20.9000"))
    if latitude is None or longitude is None:
        return [44.9000, 20.9000]
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return [44.9000, 20.9000]
    return [latitude, longitude]


def _render_map_picker() -> None:
    st.subheader("Choose candidate location")
    st.caption(
        "Click the map to fill latitude and longitude, or type coordinates manually below."
    )

    if folium is None or st_folium is None:
        st.info(
            "Map picker dependencies are not installed. Manual latitude and "
            "longitude entry still works."
        )
        return

    center = _current_map_location()
    candidate_map = folium.Map(location=center, zoom_start=11, tiles="OpenStreetMap")
    folium.Marker(
        location=center,
        tooltip="Current candidate coordinates",
        icon=folium.Icon(color="green", icon="flag"),
    ).add_to(candidate_map)

    map_state = st_folium(
        candidate_map,
        height=420,
        width=720,
        key="peak_candidate_map",
        returned_objects=["last_clicked"],
    )

    clicked = map_state.get("last_clicked") if map_state else None
    if clicked:
        clicked_latitude = float(clicked["lat"])
        clicked_longitude = float(clicked["lng"])
        rounded_click = (round(clicked_latitude, 6), round(clicked_longitude, 6))
        if st.session_state.get("last_map_click") != rounded_click:
            st.session_state["latitude_input"] = f"{clicked_latitude:.6f}"
            st.session_state["longitude_input"] = f"{clicked_longitude:.6f}"
            st.session_state["last_map_click"] = rounded_click
            st.rerun()


st.set_page_config(
    page_title="PeakForge Agents",
    page_icon=":material/landscape:",
    layout="wide",
)
st.title("PeakForge Agents")
with st.container(border=True):
    st.subheader("Create a safe pending peak candidate")
    st.write(
        "Click a map location or enter coordinates to create a pending peak "
        "candidate. The prototype validates and enriches the submission, then "
        "keeps it behind administrator review."
    )
    st.caption(
        "Local demo only: no direct publication, no real XP award, no production writes."
    )

st.session_state.setdefault("latitude_input", "44.9000")
st.session_state.setdefault("longitude_input", "20.9000")

with st.sidebar:
    st.header("Capstone concepts demonstrated")
    st.markdown(
        "- **Tools** - local geo, elevation, XP, policy, and page tools\n"
        "- **Agent Skills** - reusable procedures in `.agent/skills/`\n"
        "- **Policy / Safety** - gates block publication and XP awards\n"
        "- **Human Review** - candidates stay pending admin approval\n"
        "- **Evaluation** - deterministic checks via `evals/run_evals.py`"
    )
    st.caption("Local prototype - mock elevation, no production writes.")

_render_map_picker()

with st.form("peak_candidate_form"):
    name = st.text_input("Candidate peak name")
    left, right = st.columns(2)
    with left:
        latitude = st.text_input("Latitude", key="latitude_input")
    with right:
        longitude = st.text_input("Longitude", key="longitude_input")
    user_note = st.text_area("Optional user note", max_chars=500)
    submitted = st.form_submit_button("Validate candidate")

if submitted:
    result = OrchestratorAgent().run(
        name=name,
        latitude=latitude,
        longitude=longitude,
        user_note=user_note,
    )
    candidate: dict[str, Any] = result["candidate"]
    policy: dict[str, Any] = result["policy"]
    decision = policy["decision"]

    if decision == "reject":
        st.error("Candidate rejected. It was not added to the pending queue.")
    elif decision == "manual_review_required":
        st.warning(
            "Manual review required. The candidate is pending, but draft "
            "generation is blocked."
        )
    else:
        st.success(
            "Draft generated. The candidate is still pending administrator review."
        )

    if result["saved"]:
        st.success(
            f"Saved to `{result['pending_storage_path']}` as candidate "
            f"`{candidate['candidate_id']}`."
        )
    else:
        st.info(
            f"Not saved to the pending queue. Candidate ID for this run: "
            f"`{candidate['candidate_id']}`."
        )

    elevation_value = (
        f"{candidate['elevation_m']} m"
        if candidate["elevation_m"] is not None
        else "Unavailable"
    )
    suggested_xp_value = (
        str(candidate["suggested_xp"])
        if candidate["suggested_xp"] is not None
        else "Unavailable"
    )
    status_value = STATUS_LABELS.get(
        candidate["status"],
        candidate["status"].replace("_", " ").title(),
    )

    summary_rows = [st.columns(4), st.columns(4)]
    with summary_rows[0][0]:
        _summary_card("Status", status_value)
    with summary_rows[0][1]:
        _summary_card("Elevation", elevation_value, "Local mock estimate")
    with summary_rows[0][2]:
        _summary_card("Suggested XP", suggested_xp_value, "Not awarded")
    with summary_rows[0][3]:
        _summary_card(
            "Confidence",
            f"{candidate['validation_confidence']:.0%}",
            "Coordinate validation",
        )
    with summary_rows[1][0]:
        _summary_card(
            "Duplicate risk",
            str(candidate["duplicate_risk"]).title(),
            "Distance-based local check",
        )
    with summary_rows[1][1]:
        _summary_card(
            "Draft allowed",
            "Allowed" if policy["draft_allowed"] else "Blocked",
        )
    with summary_rows[1][2]:
        _summary_card(
            "Publish allowed",
            "Allowed" if policy["publication_allowed"] else "Blocked",
        )
    with summary_rows[1][3]:
        _summary_card(
            "XP award allowed",
            "Allowed" if policy["xp_award_allowed"] else "Blocked",
        )

    st.subheader("Review decision")
    decision_left, decision_right = st.columns([1, 2])
    with decision_left:
        st.markdown("**Decision**")
        st.write(DECISION_LABELS.get(decision, decision.replace("_", " ").title()))
    with decision_right:
        st.markdown("**Allowed next step**")
        st.write(result["allowed_next_step"])

    reason_left, reason_right = st.columns(2)
    with reason_left:
        st.markdown("**Review reasons**")
        _reason_list(policy["review_reasons"])
    with reason_right:
        st.markdown("**Rejection reasons**")
        _reason_list(policy["rejection_reasons"])

    control_columns = st.columns(3)
    controls = [
        (
            "Draft generation",
            policy["draft_allowed"],
            "A draft may be generated." if policy["draft_allowed"] else "Blocked.",
        ),
        (
            "Publication",
            policy["publication_allowed"],
            "Allowed." if policy["publication_allowed"] else "Blocked by design.",
        ),
        (
            "XP award",
            policy["xp_award_allowed"],
            "Allowed." if policy["xp_award_allowed"] else "Blocked by design.",
        ),
    ]
    for column, (label, allowed, explanation) in zip(control_columns, controls):
        with column:
            with st.container(border=True):
                st.markdown(f"**{label}: {'Allowed' if allowed else 'Blocked'}**")
                st.caption(explanation)

    blocked_reasons = policy["rejection_reasons"] + policy["review_reasons"]
    if not policy["draft_allowed"]:
        explanation = "; ".join(_humanize_reason(item) for item in blocked_reasons)
        st.warning(
            "Draft generation was blocked. "
            + (explanation if explanation else "The policy decision did not allow it.")
        )

    st.subheader("Nearby existing peaks")
    nearby_peaks = candidate["nearby_peaks"]
    if nearby_peaks:
        nearby_table = [
            {
                "Peak name": peak["name"],
                "Distance": _format_distance(float(peak["distance_km"])),
                "Elevation": (
                    f"{peak['elevation_m']} m"
                    if peak.get("elevation_m") is not None
                    else "Unknown"
                ),
            }
            for peak in nearby_peaks
        ]
        st.dataframe(nearby_table, hide_index=True, width="stretch")
        if candidate["duplicate_risk"] == "high":
            st.warning(
                "High duplicate risk: the nearest known peak is within 750 meters."
            )
        elif candidate["duplicate_risk"] == "medium":
            st.warning(
                "Medium duplicate risk: a known peak is within two kilometers."
            )
        else:
            st.info("Low duplicate risk based on the current distance check.")
    else:
        if candidate["coordinates_valid"]:
            st.info(
                "No existing peaks were found within five kilometers. "
                "Duplicate risk is low."
            )
        else:
            st.info("Nearby-peak search was skipped because coordinates were invalid.")

    st.subheader("Workflow and tool trajectory")
    for index, step in enumerate(result["workflow_steps"], start=1):
        status_label = step["status"].replace("_", " ").title()
        st.markdown(
            f"**{index}. {step['name']} - {status_label}**  \n{step['detail']}"
        )

    if result["draft_page"]:
        st.subheader("Draft peak page")
        st.warning(
            "DRAFT ONLY - NOT PUBLISHED. Administrator review is still required."
        )
        with st.container(border=True):
            st.markdown(result["draft_page"])
        if result["draft_page_path"]:
            st.caption(f"Markdown draft saved to `{result['draft_page_path']}`.")

    with st.expander("Raw policy JSON (debugging)"):
        st.json(policy)

    with st.expander("Full workflow output (debugging)"):
        st.json(result)
