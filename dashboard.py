import streamlit as st
import pandas as pd
import json
import glob
from collections import Counter
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Job Market Dashboard", layout="wide")

st.title("📊 Job Market Intelligence Dashboard")

# Load data
@st.cache_data
def load_job_data():
    """Load all job JSON files from workspace and return a cleaned DataFrame plus raw count"""
    jobs = []
    json_files = glob.glob("*_jobs_*.json")
    
    if not json_files:
        return pd.DataFrame(), 0
    
    for file in sorted(json_files, reverse=True):
        try:
            with open(file, encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    jobs.extend(data)
        except Exception as e:
            st.warning(f"Error loading {file}: {e}")
    
    raw_count = len(jobs)
    # Convert to DataFrame
    df = pd.DataFrame(jobs)
    # drop duplicates by id if present
    if "id" in df.columns:
        df = df.drop_duplicates(subset=["id"])
    # Clean up location field - handle cases where location contains tag data
    if "location" in df.columns:
        def clean_location(loc):
            # normalize location string; unify remote and clear bad data
            if isinstance(loc, list):
                if len(loc) > 0:
                    if all(isinstance(item, str) and len(item.split()) == 1 for item in loc):
                        return "Unknown"
                    return " ".join(str(x) for x in loc)
                return "Unknown"
            if loc is None or loc == "":
                return "Unknown"
            s = str(loc).strip()
            lower = s.lower()
            # unify remote variants
            if "remote" in lower:
                return "Remote"
            # common normalization rules
            # reduce to first segment for comma-separated places
            if "," in s:
                first = s.split(",")[0].strip()
            else:
                first = s
            lfirst = first.lower()
            # USA/Canada/Americas variants -> unify as Americas
            if any(x in lfirst for x in ("united states", "us", "usa", "u.s.", "canada", "america", "americas")):
                return "Americas"
            # Germany cities: just keep city name
            if "germany" in lower or "berlin" in lfirst or "munich" in lfirst:
                return first
            # worldwide/global
            if "worldwide" in lower or "global" in lower:
                return "Worldwide"
            # if comma-separated first chunk itself contains multiple regions mark as Multiple
            if any(region in first.lower() for region in ("europe", "asia", "africa", "americas", "canada", "usa", "united states")) and "," in s:
                return "Multiple"
            # fallback to trimmed first part
            return first
        df["location"] = df["location"].apply(clean_location)
        df["location"] = df["location"].astype(str)
    
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    
    return df, raw_count

df, raw_count = load_job_data()

if df.empty:
    st.warning("No job data found. Run the scraper first!")
    st.stop()

# Summary metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Jobs (unique)", len(df), delta=f"raw {raw_count}")
with col2:
    remote_count = df["remote"].sum() if "remote" in df.columns else 0
    st.metric("Remote Jobs", int(remote_count))
with col3:
    st.metric("Unique Companies", df["company"].nunique())
with col4:
    st.metric("Unique Locations", df["location"].nunique())

st.divider()

# Tabs for different views
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Locations", "Tags", "Companies", "Timeline"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        # Remote vs Non-Remote
        if "remote" in df.columns:
            remote_dist = df["remote"].value_counts()
            if len(remote_dist) > 0:
                labels = []
                values = []
                if True in remote_dist.index:
                    labels.append("Remote")
                    values.append(remote_dist[True])
                if False in remote_dist.index:
                    labels.append("On-site")
                    values.append(remote_dist[False])
                
                if labels:
                    fig = px.pie(values=values, names=labels,
                                title="Remote vs On-site Distribution",
                                color_discrete_map={"Remote": "#00CC96", "On-site": "#EF553B"})
                    st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Top companies
        if "company" in df.columns:
            company_counts = df["company"].value_counts().head(10)
            fig = px.bar(x=company_counts.values, y=company_counts.index, 
                        orientation="h", title="Top 10 Companies",
                        labels={"x": "Number of Jobs", "y": "Company"})
            st.plotly_chart(fig, use_container_width=True)

with tab2:
    # Top locations
    location_counts = df["location"].value_counts().head(15)
    fig = px.bar(x=location_counts.index, y=location_counts.values,
                title="Job Postings by Location (Top 15)",
                labels={"x": "Location", "y": "Count"})
    fig.update_xaxes(tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    # Extract and analyze tags
    all_tags = []
    if "tags" in df.columns:
        for tags in df["tags"]:
            if isinstance(tags, list):
                all_tags.extend(tags)
            elif isinstance(tags, str) and tags:
                all_tags.extend([t.strip() for t in tags.split(",")])
    
    if all_tags:
        tag_counts = Counter(all_tags).most_common(20)
        tags_df = pd.DataFrame(tag_counts, columns=["Tag", "Count"])
        fig = px.bar(tags_df, x="Count", y="Tag", orientation="h",
                    title="Top 20 Job Tags/Skills",
                    labels={"Count": "Frequency", "Tag": ""})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No tags data available")

with tab4:
    # Top companies analysis
    company_counts = df["company"].value_counts().head(20)
    fig = px.bar(x=company_counts.values, y=company_counts.index, 
                orientation="h", title="Top 20 Companies by Job Postings",
                labels={"x": "Number of Jobs", "y": "Company"})
    st.plotly_chart(fig, use_container_width=True)
    
    # Company details table
    st.subheader("Company Details")
    company_details = df.groupby("company").agg({
        "position": "count",
        "location": lambda x: ", ".join(x.unique()[:3]),
        "remote": lambda x: f"{(x.sum()/len(x)*100):.0f}% remote"
    }).rename(columns={"position": "Jobs", "location": "Locations", "remote": "Remote %"})
    company_details = company_details.sort_values("Jobs", ascending=False).head(10)
    st.dataframe(company_details, use_container_width=True)

with tab5:
    # Timeline view
    if "date" in df.columns and df["date"].notna().any():
        timeline_df = df.groupby(df["date"].dt.date).size().reset_index(name="count")
        fig = px.line(timeline_df, x="date", y="count",
                     title="Job Postings Over Time",
                     labels={"date": "Date", "count": "Number of Jobs"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Date data not available for timeline view")

st.divider()

# Data explorer
st.subheader("📋 Job Data Explorer")
if st.checkbox("Show raw data"):
    search_query = st.text_input("Search by position or company:")
    if search_query:
        filtered = df[
            df["position"].str.contains(search_query, case=False, na=False) |
            df["company"].str.contains(search_query, case=False, na=False)
        ]
    else:
        filtered = df
    
    st.dataframe(
        filtered[["position", "company", "location", "date", "remote"]],
        use_container_width=True,
        hide_index=True
    )
    st.caption(f"Showing {len(filtered)} jobs")
