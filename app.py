"""
DFS Kitchen Optimizer
=====================
A Streamlit web app for generating optimized DFS lineups using pydfs-lineup-optimizer.

Requirements:
    pip install streamlit pydfs-lineup-optimizer pandas numpy

Run:
    streamlit run app.py
"""

import io
import traceback
import warnings
import pandas as pd
import numpy as np
import streamlit as st

warnings.filterwarnings("ignore")

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DFS Kitchen Optimizer",
    page_icon="🍳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&display=swap');

  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

  .main-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 3.2rem;
    letter-spacing: 0.12em;
    background: linear-gradient(135deg, #f97316, #ef4444, #dc2626);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0;
    line-height: 1.1;
  }
  .subtitle {
    color: #94a3b8;
    font-size: 0.95rem;
    font-weight: 300;
    margin-top: 4px;
    letter-spacing: 0.05em;
  }
  .stat-card {
    background: linear-gradient(135deg, #1e293b, #0f172a);
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 1.1rem 1.4rem;
    text-align: center;
  }
  .stat-card .label { color: #64748b; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.1em; }
  .stat-card .value { color: #f97316; font-family: 'Bebas Neue', sans-serif; font-size: 2rem; }
  .lineup-header {
    font-family: 'Bebas Neue', sans-serif;
    letter-spacing: 0.08em;
    color: #f97316;
    font-size: 1.4rem;
    border-bottom: 2px solid #f97316;
    padding-bottom: 4px;
    margin-top: 1.5rem;
  }
  .stButton>button {
    background: linear-gradient(135deg, #f97316, #ef4444) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    padding: 0.6rem 2rem !important;
  }
  .stButton>button:hover {
    background: linear-gradient(135deg, #ea6c0a, #dc2626) !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(249,115,22,0.4) !important;
  }
  .stDownloadButton>button {
    background: #1e293b !important;
    color: #f97316 !important;
    border: 1px solid #f97316 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
  }
  .example-csv {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 1rem;
    font-family: monospace;
    font-size: 0.78rem;
    color: #94a3b8;
    overflow-x: auto;
  }
  .warning-box {
    background: #431407;
    border: 1px solid #f97316;
    border-radius: 8px;
    padding: 0.8rem 1rem;
    color: #fed7aa;
    font-size: 0.88rem;
  }
  .success-box {
    background: #052e16;
    border: 1px solid #22c55e;
    border-radius: 8px;
    padding: 0.8rem 1rem;
    color: #bbf7d0;
    font-size: 0.88rem;
  }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🍳 DFS Kitchen")
    st.markdown("---")
    st.markdown("### 📋 Instructions")
    st.markdown("""
**Step 1 — Upload your CSV**
Upload your *DFS Kitchen projections* file with columns:

`player`, `position`, `salary`, `proj_points`, `ownership`, `team`

**Step 2 — Configure settings**
Choose your site, sport, lineup count, and stacking rules.

**Step 3 — Generate**
Hit **Generate Lineups** and watch the optimizer cook!

**Step 4 — Export**
Download all lineups as a ready-to-upload CSV.
""")
    st.markdown("---")
    st.markdown("### 📄 Example CSV Format")
    st.markdown("""<div class='example-csv'>
player,position,salary,proj_points,ownership,team<br>
Mike Trout,OF,5500,42.5,18.2,LAA<br>
Shohei Ohtani,SP,9800,38.1,32.5,LAA<br>
Freddie Freeman,1B,5200,34.7,14.8,LAD<br>
Mookie Betts,OF,5000,31.2,22.1,LAD
</div>""", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("""<div style='color:#64748b;font-size:0.78rem;'>
    Powered by <b>pydfs-lineup-optimizer</b><br>
    v1.0 · DFS Kitchen Optimizer
    </div>""", unsafe_allow_html=True)

# ─── Header ──────────────────────────────────────────────────────────────────────
st.markdown("<div class='main-title'>DFS KITCHEN OPTIMIZER</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Professional lineup optimization · Powered by pydfs-lineup-optimizer</div>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# ─── Check for pydfs ─────────────────────────────────────────────────────────────
try:
    from pydfs_lineup_optimizer import (
        Site, Sport, Player,
        get_optimizer,
        TeamStack, PlayersGroup,
        AfterEachExposureRule,
    )
    PYDFS_AVAILABLE = True
except ImportError:
    PYDFS_AVAILABLE = False

if not PYDFS_AVAILABLE:
    st.markdown("""<div class='warning-box'>
    ⚠️ <b>pydfs-lineup-optimizer not installed.</b><br>
    Run: <code>pip install pydfs-lineup-optimizer</code><br>
    The app is running in <b>demo / preview mode</b> — configure settings and upload a CSV to see the full experience once installed.
    </div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

# ─── Site & Sport Maps ────────────────────────────────────────────────────────────
SITE_MAP = {"DraftKings": "DraftKings"}  # extend as needed
SPORT_MAP = {
    "MLB": "MLB",
    "NBA": "NBA",
    "NHL": "NHL",
}

# pydfs Site/Sport enums (used when library is available)
PYDFS_SITE = {"DraftKings": "DraftKings"}
PYDFS_SPORT = {"MLB": "MLB", "NBA": "NBA", "NHL": "NHL"}

# Default salary caps per sport on DraftKings
DEFAULT_SALARY_CAP = {"MLB": 50000, "NBA": 50000, "NHL": 50000}

# ─── Layout: Two columns ─────────────────────────────────────────────────────────
col_left, col_right = st.columns([1, 2], gap="large")

# ══════════════════════════════════════════════════════
#  LEFT PANEL — Configuration
# ══════════════════════════════════════════════════════
with col_left:
    st.markdown("### ⚙️ Configuration")

    # File uploader
    uploaded_file = st.file_uploader(
        "Upload Projections CSV",
        type=["csv"],
        help="CSV with columns: player, position, salary, proj_points, ownership, team"
    )

    # Site + Sport
    c1, c2 = st.columns(2)
    with c1:
        site = st.selectbox("Site", list(SITE_MAP.keys()))
    with c2:
        sport = st.selectbox("Sport", list(SPORT_MAP.keys()))

    salary_cap = DEFAULT_SALARY_CAP.get(sport, 50000)

    st.markdown("---")
    st.markdown("#### 🎰 Lineup Settings")

    n_lineups = st.slider("Number of Lineups", min_value=1, max_value=200, value=20, step=1)
    max_overlap = st.slider(
        "Max Player Overlap Between Lineups",
        min_value=1, max_value=8, value=6, step=1,
        help="Maximum number of players that can appear in two different lineups."
    )
    salary_buffer = st.slider(
        "Salary Cap Buffer ($)",
        min_value=0, max_value=5000, value=500, step=100,
        help="Reduce effective salary cap by this amount to avoid going over."
    )

    st.markdown("---")
    st.markdown("#### 🏟️ Stacking Options")

    enable_stacking = st.checkbox("Enable Team Stacking", value=True)
    if enable_stacking:
        cs1, cs2 = st.columns(2)
        with cs1:
            stack_min = st.number_input("Min Players / Team", min_value=2, max_value=5, value=2)
        with cs2:
            stack_max = st.number_input("Max Players / Team", min_value=2, max_value=6, value=4)

    st.markdown("---")
    st.markdown("#### 👁️ Ownership Controls")

    max_player_own = st.slider(
        "Max Player Ownership %",
        min_value=10, max_value=100, value=60, step=5,
        help="Exclude players above this ownership threshold."
    )
    max_lineup_own = st.slider(
        "Max Total Lineup Ownership %",
        min_value=50, max_value=500, value=200, step=10,
        help="Cap the sum of individual ownership percentages in a lineup."
    )

    st.markdown("---")
    generate_btn = st.button("🍳 Generate Lineups", use_container_width=True)


# ══════════════════════════════════════════════════════
#  RIGHT PANEL — Results
# ══════════════════════════════════════════════════════
with col_right:
    st.markdown("### 📊 Results")

    if not uploaded_file:
        st.markdown("""<div style='background:#1e293b;border:1px dashed #334155;
            border-radius:12px;padding:3rem;text-align:center;color:#475569;'>
            <div style='font-size:3rem;margin-bottom:0.5rem;'>📂</div>
            <div style='font-family:"Bebas Neue",sans-serif;font-size:1.5rem;
            letter-spacing:0.1em;color:#64748b;'>UPLOAD A CSV TO BEGIN</div>
            <div style='font-size:0.85rem;margin-top:0.4rem;'>
            Your DFS Kitchen projections file goes here</div>
            </div>""", unsafe_allow_html=True)
    else:
        # ── Load & Validate CSV ───────────────────────────────────────────────
        try:
            df = pd.read_csv(uploaded_file)
            df.columns = df.columns.str.strip().str.lower()

            required_cols = {"player", "position", "salary", "proj_points", "ownership", "team"}
            missing = required_cols - set(df.columns)

            if missing:
                st.error(f"❌ Missing columns: **{', '.join(missing)}**\n\nPlease add them to your CSV.")
            else:
                # Clean data
                df["salary"] = pd.to_numeric(df["salary"], errors="coerce").fillna(0).astype(int)
                df["proj_points"] = pd.to_numeric(df["proj_points"], errors="coerce").fillna(0)
                df["ownership"] = pd.to_numeric(df["ownership"], errors="coerce").fillna(0)
                df["player"] = df["player"].astype(str).str.strip()
                df["position"] = df["position"].astype(str).str.strip().str.upper()
                df["team"] = df["team"].astype(str).str.strip().str.upper()

                # Filter by ownership cap
                df_filtered = df[df["ownership"] <= max_player_own].copy()

                # Stats bar
                sc1, sc2, sc3, sc4 = st.columns(4)
                for col, label, val in [
                    (sc1, "Players Loaded", len(df_filtered)),
                    (sc2, "Avg Projection", f"{df_filtered['proj_points'].mean():.1f}"),
                    (sc3, "Avg Salary", f"${df_filtered['salary'].mean():,.0f}"),
                    (sc4, "Teams", df_filtered["team"].nunique()),
                ]:
                    col.markdown(f"""<div class='stat-card'>
                        <div class='label'>{label}</div>
                        <div class='value'>{val}</div></div>""", unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # Preview table
                with st.expander("🔍 Preview Loaded Players", expanded=False):
                    st.dataframe(
                        df_filtered[["player", "position", "team", "salary", "proj_points", "ownership"]]
                        .sort_values("proj_points", ascending=False)
                        .reset_index(drop=True),
                        use_container_width=True,
                        height=240,
                    )

                # ── Generate Button Logic ─────────────────────────────────────
                if generate_btn:
                    if not PYDFS_AVAILABLE:
                        # ── DEMO MODE: Simulate lineups without pydfs ─────────
                        st.markdown("""<div class='warning-box'>
                        ⚠️ Running in <b>Demo Mode</b> — pydfs-lineup-optimizer not installed.<br>
                        Lineups below are simulated via a greedy algorithm for preview purposes.
                        </div><br>""", unsafe_allow_html=True)

                        all_lineups_rows = []
                        all_lineups_display = []

                        # Determine roster slots by sport
                        ROSTER = {
                            "MLB": ["SP", "SP", "C", "1B", "2B", "3B", "SS", "OF", "OF", "OF"],
                            "NBA": ["PG", "SG", "SF", "PF", "C", "G", "F", "UTIL"],
                            "NHL": ["C", "C", "W", "W", "W", "D", "D", "G", "UTIL"],
                        }
                        slots = ROSTER.get(sport, ROSTER["MLB"])
                        effective_cap = salary_cap - salary_buffer

                        for lineup_num in range(1, n_lineups + 1):
                            # Shuffle for variety
                            pool = df_filtered.sample(frac=1, random_state=lineup_num).copy()
                            selected = []
                            used_salary = 0
                            used_players = set()
                            team_counts: dict = {}

                            for slot in slots:
                                # Find eligible players for slot
                                if slot in ("UTIL", "G"):
                                    eligible = pool[~pool["player"].isin(used_players)]
                                else:
                                    eligible = pool[
                                        (pool["position"] == slot) &
                                        (~pool["player"].isin(used_players))
                                    ]

                                if eligible.empty:
                                    eligible = pool[~pool["player"].isin(used_players)]
                                if eligible.empty:
                                    break

                                # Sort by proj_points desc, pick best that fits salary
                                eligible = eligible.sort_values("proj_points", ascending=False)
                                for _, row in eligible.iterrows():
                                    if used_salary + row["salary"] <= effective_cap:
                                        # Stacking cap
                                        tc = team_counts.get(row["team"], 0)
                                        if enable_stacking and tc >= stack_max:
                                            continue
                                        selected.append(row)
                                        used_players.add(row["player"])
                                        used_salary += row["salary"]
                                        team_counts[row["team"]] = tc + 1
                                        break

                            if not selected:
                                continue

                            lineup_df = pd.DataFrame(selected)[
                                ["player", "position", "team", "salary", "proj_points", "ownership"]
                            ]
                            total_proj = lineup_df["proj_points"].sum()
                            total_sal = lineup_df["salary"].sum()
                            total_own = lineup_df["ownership"].sum()

                            # Ownership cap filter
                            if total_own > max_lineup_own:
                                continue

                            all_lineups_display.append((lineup_num, lineup_df, total_proj, total_sal, total_own))

                            # For export: flatten to one row
                            flat = {"Lineup": lineup_num}
                            for i, r in enumerate(selected, 1):
                                flat[f"P{i}"] = r["player"]
                            flat["TotalProj"] = round(total_proj, 2)
                            flat["TotalSalary"] = total_sal
                            flat["TotalOwnership"] = round(total_own, 1)
                            all_lineups_rows.append(flat)

                        # Display lineups
                        if not all_lineups_display:
                            st.error("No valid lineups generated. Try relaxing constraints.")
                        else:
                            st.markdown(f"""<div class='success-box'>
                            ✅ Generated <b>{len(all_lineups_display)}</b> lineups successfully (Demo Mode).
                            </div><br>""", unsafe_allow_html=True)

                            for ln, ldf, tp, ts, tow in all_lineups_display[:50]:  # show max 50
                                st.markdown(f"<div class='lineup-header'>LINEUP #{ln} &nbsp;·&nbsp; "
                                            f"Proj: {tp:.1f} pts &nbsp;·&nbsp; "
                                            f"Salary: ${ts:,} &nbsp;·&nbsp; "
                                            f"Own: {tow:.1f}%</div>", unsafe_allow_html=True)
                                st.dataframe(
                                    ldf.reset_index(drop=True),
                                    use_container_width=True,
                                    height=min(38 * len(ldf) + 40, 320),
                                )

                            # Export
                            if all_lineups_rows:
                                export_df = pd.DataFrame(all_lineups_rows)
                                csv_bytes = export_df.to_csv(index=False).encode()
                                st.download_button(
                                    label="⬇️ Export All Lineups as CSV",
                                    data=csv_bytes,
                                    file_name=f"dfs_kitchen_{sport.lower()}_{site.lower()}_lineups.csv",
                                    mime="text/csv",
                                    use_container_width=True,
                                )

                    else:
                        # ── REAL MODE: pydfs-lineup-optimizer ─────────────────
                        try:
                            from pydfs_lineup_optimizer import Site as PySite, Sport as PySport

                            # Map strings to pydfs enums
                            site_enum = getattr(PySite, site.upper().replace(" ", "_"), None)
                            sport_enum = getattr(PySport, sport.upper(), None)

                            if site_enum is None or sport_enum is None:
                                st.error(f"Site '{site}' or Sport '{sport}' not supported by pydfs.")
                                st.stop()

                            optimizer = get_optimizer(site_enum, sport_enum)

                            # Build player list
                            players_list = []
                            for _, row in df_filtered.iterrows():
                                try:
                                    p = Player(
                                        id=row["player"],
                                        first_name=row["player"].split()[0] if " " in row["player"] else row["player"],
                                        last_name=" ".join(row["player"].split()[1:]) if " " in row["player"] else "",
                                        positions=[row["position"]],
                                        team=row["team"],
                                        salary=int(row["salary"]),
                                        fppg=float(row["proj_points"]),
                                    )
                                    players_list.append(p)
                                except Exception:
                                    pass  # skip bad rows

                            optimizer.load_players(players_list)

                            # Salary cap
                            optimizer.settings.budget = salary_cap - salary_buffer

                            # Ownership cap per player — lock out high-ownership players
                            # (already filtered above via df_filtered)

                            # Team stacking
                            if enable_stacking:
                                teams = df_filtered["team"].unique().tolist()
                                for team_name in teams:
                                    team_players = df_filtered[df_filtered["team"] == team_name]["player"].tolist()
                                    if len(team_players) >= stack_min:
                                        optimizer.set_players_with_same_team(
                                            team_name,
                                            min_from_team=int(stack_min),
                                        )

                            # Generate lineups
                            all_lineups_rows = []
                            all_lineups_display = []
                            generated = 0

                            lineup_gen = optimizer.optimize(
                                n=n_lineups,
                                randomness=True,
                            )

                            progress = st.progress(0, text="Optimizing lineups...")
                            for i, lineup in enumerate(lineup_gen):
                                players_in_lineup = list(lineup.players)
                                total_own = sum(
                                    df_filtered.loc[
                                        df_filtered["player"] == f"{p.first_name} {p.last_name}".strip(),
                                        "ownership"
                                    ].values[0] if len(df_filtered.loc[
                                        df_filtered["player"] == f"{p.first_name} {p.last_name}".strip()
                                    ]) > 0 else 0
                                    for p in players_in_lineup
                                )
                                if total_own > max_lineup_own:
                                    continue

                                rows = []
                                for p in players_in_lineup:
                                    rows.append({
                                        "Player": f"{p.first_name} {p.last_name}".strip(),
                                        "Position": "/".join(p.positions),
                                        "Team": p.team,
                                        "Salary": p.salary,
                                        "Proj Pts": round(p.fppg, 2),
                                    })
                                lineup_df = pd.DataFrame(rows)
                                total_proj = lineup_df["Proj Pts"].sum()
                                total_sal = lineup_df["Salary"].sum()

                                all_lineups_display.append((i + 1, lineup_df, total_proj, total_sal, total_own))

                                flat = {"Lineup": i + 1}
                                for j, r in enumerate(rows, 1):
                                    flat[f"P{j}"] = r["Player"]
                                flat["TotalProj"] = round(total_proj, 2)
                                flat["TotalSalary"] = total_sal
                                flat["TotalOwnership"] = round(total_own, 1)
                                all_lineups_rows.append(flat)
                                generated += 1
                                progress.progress(min(generated / n_lineups, 1.0), text=f"Optimizing... {generated}/{n_lineups}")

                            progress.empty()

                            if not all_lineups_display:
                                st.error("No lineups met all constraints. Try relaxing ownership/salary limits.")
                            else:
                                st.markdown(f"""<div class='success-box'>
                                ✅ Generated <b>{len(all_lineups_display)}</b> optimized lineups.
                                </div><br>""", unsafe_allow_html=True)

                                for ln, ldf, tp, ts, tow in all_lineups_display[:50]:
                                    st.markdown(f"<div class='lineup-header'>LINEUP #{ln} &nbsp;·&nbsp; "
                                                f"Proj: {tp:.1f} pts &nbsp;·&nbsp; "
                                                f"Salary: ${ts:,} &nbsp;·&nbsp; "
                                                f"Own: {tow:.1f}%</div>", unsafe_allow_html=True)
                                    st.dataframe(ldf.reset_index(drop=True), use_container_width=True,
                                                 height=min(38 * len(ldf) + 40, 320))

                                if all_lineups_rows:
                                    export_df = pd.DataFrame(all_lineups_rows)
                                    csv_bytes = export_df.to_csv(index=False).encode()
                                    st.download_button(
                                        label="⬇️ Export All Lineups as CSV",
                                        data=csv_bytes,
                                        file_name=f"dfs_kitchen_{sport.lower()}_{site.lower()}_lineups.csv",
                                        mime="text/csv",
                                        use_container_width=True,
                                    )

                        except Exception as e:
                            st.error(f"❌ Optimization error: {e}")
                            with st.expander("Show traceback"):
                                st.code(traceback.format_exc())

        except Exception as e:
            st.error(f"❌ Error reading CSV: {e}")
            with st.expander("Show traceback"):
                st.code(traceback.format_exc())

    # ── Bottom tip ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<div style='color:#334155;font-size:0.78rem;border-top:1px solid #1e293b;
        padding-top:0.8rem;'>
        💡 <b>Tip:</b> Upload your <em>DFS Kitchen projections export</em> for best results.
        Ownership data improves lineup diversity and prevents chalk stacking.
    </div>""", unsafe_allow_html=True)
