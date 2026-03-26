import streamlit as st
import pandas as pd
import json
import glob
<<<<<<< HEAD
import re
=======
>>>>>>> 4c444ff5f81f4804e3241a86c94fb379bab26116
from collections import Counter
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Job Market Dashboard", layout="wide")

st.title("📊 Job Market Intelligence Dashboard")

<<<<<<< HEAD
def strip_html_tags(text):
    """Remove HTML tags from text"""
    if not text:
        return ""
    clean = re.compile('<.*?>')
    return re.sub(clean, '', text)

=======
>>>>>>> 4c444ff5f81f4804e3241a86c94fb379bab26116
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
<<<<<<< HEAD
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Tags", "Companies", "Timeline", "Browse & Filter"])
=======
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Locations", "Tags", "Companies", "Timeline"])
>>>>>>> 4c444ff5f81f4804e3241a86c94fb379bab26116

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
<<<<<<< HEAD
                    st.plotly_chart(fig, use_container_width=True, key="remote_distribution")
=======
                    st.plotly_chart(fig, use_container_width=True)
>>>>>>> 4c444ff5f81f4804e3241a86c94fb379bab26116
    
    with col2:
        # Top companies
        if "company" in df.columns:
            company_counts = df["company"].value_counts().head(10)
            fig = px.bar(x=company_counts.values, y=company_counts.index, 
                        orientation="h", title="Top 10 Companies",
                        labels={"x": "Number of Jobs", "y": "Company"})
<<<<<<< HEAD
            st.plotly_chart(fig, use_container_width=True, key="top_companies_overview")

with tab2:
=======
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
>>>>>>> 4c444ff5f81f4804e3241a86c94fb379bab26116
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
<<<<<<< HEAD
        st.plotly_chart(fig, use_container_width=True, key="top_tags")
    else:
        st.info("No tags data available")

with tab3:
=======
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No tags data available")

with tab4:
>>>>>>> 4c444ff5f81f4804e3241a86c94fb379bab26116
    # Top companies analysis
    company_counts = df["company"].value_counts().head(20)
    fig = px.bar(x=company_counts.values, y=company_counts.index, 
                orientation="h", title="Top 20 Companies by Job Postings",
                labels={"x": "Number of Jobs", "y": "Company"})
<<<<<<< HEAD
    st.plotly_chart(fig, use_container_width=True, key="top_companies_detailed")
    
    # Company details table
    st.subheader("Company Details")
    try:
        company_details = df.groupby("company").agg({
            "position": "count",
            "location": lambda x: ", ".join(str(loc) for loc in x.unique()[:3]),
            "remote": lambda x: f"{(x.sum()/len(x)*100):.0f}% remote" if "remote" in df.columns else "N/A"
        }).rename(columns={"position": "Jobs", "location": "Locations", "remote": "Remote %"})
        company_details = company_details.sort_values("Jobs", ascending=False).head(10)
        st.dataframe(company_details, use_container_width=True)
    except Exception as e:
        st.warning(f"Could not load company details: {e}")

with tab4:
=======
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
>>>>>>> 4c444ff5f81f4804e3241a86c94fb379bab26116
    # Timeline view
    if "date" in df.columns and df["date"].notna().any():
        timeline_df = df.groupby(df["date"].dt.date).size().reset_index(name="count")
        fig = px.line(timeline_df, x="date", y="count",
                     title="Job Postings Over Time",
                     labels={"date": "Date", "count": "Number of Jobs"})
<<<<<<< HEAD
        st.plotly_chart(fig, use_container_width=True, key="timeline")
    else:
        st.info("Date data not available for timeline view")

with tab5:
    st.subheader("🔍 Browse & Filter Jobs")
    
    # Filters in columns
    col1, col2 = st.columns(2)
    
    with col1:
        search_term = st.text_input("Search position or company:", placeholder="e.g., Python, DevOps")
    
    with col2:
        remote_only = st.checkbox("Remote jobs only")
    
    # Apply filters
    filtered_jobs = df.copy()
    
    if search_term:
        filtered_jobs = filtered_jobs[
            (filtered_jobs["position"].str.contains(search_term, case=False, na=False)) |
            (filtered_jobs["company"].str.contains(search_term, case=False, na=False)) |
            (filtered_jobs["tags"].astype(str).str.contains(search_term, case=False, na=False))
        ]
    
    if remote_only and "remote" in filtered_jobs.columns:
        filtered_jobs = filtered_jobs[filtered_jobs["remote"] == True]
    
    st.caption(f"Found {len(filtered_jobs)} jobs")
    
    if len(filtered_jobs) > 0:
        # Display jobs in an expandable card format
        for idx, job in filtered_jobs.iterrows():
            with st.container(border=True):
                # Header with position and company
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.markdown(f"**{job['position']}**")
                    st.markdown(f"*{job['company']}*")
                with col2:
                    if pd.notna(job['date']):
                        st.caption(f"📅 {job['date']}")
                
                # Location and remote badge
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.caption(f"📍 {job['location']}")
                with col2:
                    remote_val = job.get('remote', False) if isinstance(job, dict) else job['remote']
                    if pd.notna(remote_val) and bool(remote_val):
                        st.caption("🌐 Remote")
                
                # Description (if available)
                desc = job.get('description') if isinstance(job, dict) else job['description']
                try:
                    if desc is not None and len(str(desc)) > 0:
                        with st.expander("View description"):
                            desc_str = strip_html_tags(str(desc))
                            st.text(desc_str[:500] + "..." if len(desc_str) > 500 else desc_str)
                except:
                    pass
                
                # Tags/skills (if available)
                tags_val = job.get('tags') if isinstance(job, dict) else job['tags']
                try:
                    if tags_val is not None and len(tags_val) > 0:
                        if isinstance(tags_val, list):
                            tags = tags_val
                        else:
                            tags = str(tags_val).split(',') if isinstance(tags_val, str) else []
                        
                        if len(tags) > 0:
                            tag_str = " • ".join([f"`{t.strip()}`" for t in tags[:5]])
                            st.caption(f"Skills: {tag_str}")
                except:
                    pass
                
                # Apply button
                url_val = job.get('url') if isinstance(job, dict) else job['url']
                if pd.notna(url_val) and str(url_val).strip():
                    col1, col2, col3 = st.columns([1, 1, 2])
                    with col1:
                        st.markdown(f"[🚀 Apply Now]({url_val})")
                    with col2:
                        st.caption(f"ID: {job['id']}")
    else:
        st.info("No jobs found matching your filters. Try adjusting your search!")
5
=======
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Date data not available for timeline view")

>>>>>>> 4c444ff5f81f4804e3241a86c94fb379bab26116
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
