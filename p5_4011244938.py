import os
import ast
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mplsoccer import Pitch


def safe_event_details(value):
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            return {}
    return {}


def extract_minute(event_time):
    if isinstance(event_time, (tuple, list)) and len(event_time) > 0:
        return event_time[0]
    if isinstance(event_time, dict):
        return event_time.get("minute", np.nan)
    if isinstance(event_time, (int, float, np.integer, np.floating)):
        return event_time
    return np.nan


def extract_second(event_time):
    if isinstance(event_time, (tuple, list)) and len(event_time) > 1:
        return event_time[1]
    if isinstance(event_time, dict):
        return event_time.get("second", 0)
    return 0


def handle_invalid_input(message="Invalid input. Please try again."):
    print(f"\n[!] {message}")


def normalize_team_name(team_input, available_teams):
    mapping = {str(team).strip().lower(): team for team in available_teams}
    return mapping.get(team_input.strip().lower())


def get_available_teams(events_df):
    if "team" not in events_df.columns:
        return []
    return sorted(events_df["team"].dropna().unique().tolist())


def get_detail(details, keys, default=None):
    if not isinstance(details, dict):
        return default
    for key in keys:
        if key in details and details[key] is not None:
            return details[key]
    return default


def add_time_columns(events_df):
    df = events_df.copy()
    df["minute"] = df["event_time"].apply(extract_minute)
    df["second"] = df["event_time"].apply(extract_second)
    return df


def get_match_id_column(df):
    for col in ["match_id", "id_match", "matchid", "match"]:
        if col in df.columns:
            return col
    return None


def load_data():
    events_file = "2018_FIFA_WORLD_CUP_EVENTS.pkl"
    matches_file = "2018_FIFA_WORLD_CUP_MATCHES.pkl"

    if not os.path.exists(events_file):
        print(f"[!] File not found: {events_file}")
        return None, None

    if not os.path.exists(matches_file):
        print(f"[!] File not found: {matches_file}")
        return None, None

    try:
        events_df = pd.read_pickle(events_file)
        matches_df = pd.read_pickle(matches_file)

        if "event_details" in events_df.columns:
            events_df["event_details"] = events_df["event_details"].apply(safe_event_details)

        events_df = add_time_columns(events_df)

        print("[OK] Data loaded successfully.")
        print(f"[INFO] Events shape: {events_df.shape}")
        print(f"[INFO] Matches shape: {matches_df.shape}")

        return events_df, matches_df

    except Exception as e:
        print(f"[!] Error while loading data: {e}")
        return None, None


def plot_goals_distribution(events_df):
    goals = events_df[events_df["event_name"].astype(str).str.lower() == "goal"].copy()

    if goals.empty:
        print("[INFO] No goal events found.")
        return

    bins = [0, 15, 30, 45, 60, 75, 90, 120]
    labels = ["0-15", "16-30", "31-45", "46-60", "61-75", "76-90", "90+"]
    goals["interval"] = pd.cut(goals["minute"], bins=bins, labels=labels, include_lowest=True)
    counts = goals["interval"].value_counts().reindex(labels, fill_value=0)

    plt.figure(figsize=(10, 5))
    counts.plot(kind="bar", color="royalblue", edgecolor="black")
    plt.title("Goal Distribution by 15-Minute Intervals")
    plt.xlabel("Time Interval")
    plt.ylabel("Number of Goals")
    plt.xticks(rotation=0)
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()


def plot_stoppage_time(events_df):
    df = events_df.copy()
    df = df[df["minute"].notna()]

    first_half = df[(df["minute"] > 45) & (df["minute"] <= 60)]
    second_half = df[(df["minute"] > 90) & (df["minute"] <= 130)]

    summary = pd.Series({
        "First Half Stoppage": len(first_half),
        "Second Half Stoppage": len(second_half)
    })

    plt.figure(figsize=(8, 5))
    summary.plot(kind="bar", color=["orange", "crimson"], edgecolor="black")
    plt.title("Events During Stoppage Time")
    plt.xlabel("Period")
    plt.ylabel("Number of Events")
    plt.xticks(rotation=0)
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()


def plot_cards_time_series(events_df):
    card_events = events_df[
        events_df["event_name"].astype(str).str.lower().str.contains("card", na=False)
    ].copy()

    if card_events.empty:
        print("[INFO] No card events found.")
        return

    minute_counts = card_events.groupby("minute").size().sort_index()

    plt.figure(figsize=(10, 5))
    plt.plot(minute_counts.index, minute_counts.values, marker="o", color="darkred", linewidth=2)
    plt.title("Cards Time Series")
    plt.xlabel("Match Minute")
    plt.ylabel("Number of Cards")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()


def matches_analysis_menu(events_df):
    while True:
        print("\n=== Matches Analysis Menu ===")
        print("1. Goals in 15-minute intervals")
        print("2. Referee stoppage time")
        print("3. Cards time series")
        print("4. Back to main menu")

        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            plot_goals_distribution(events_df)
        elif choice == "2":
            plot_stoppage_time(events_df)
        elif choice == "3":
            plot_cards_time_series(events_df)
        elif choice == "4":
            break
        else:
            handle_invalid_input("Please enter a number between 1 and 4.")


def plot_tactical_shift(events_df, team_name):
    team_events = events_df[events_df["team"] == team_name].copy()

    if team_events.empty:
        print("[INFO] No events found for this team.")
        return

    rows = []
    for _, row in team_events.iterrows():
        details = row["event_details"]
        loc = get_detail(details, ["start_location", "location", "start"])
        minute = row["minute"]

        if isinstance(loc, (list, tuple)) and len(loc) >= 2 and pd.notna(minute):
            rows.append({"minute": minute, "x": loc[0], "y": loc[1]})

    pos_df = pd.DataFrame(rows)
    if pos_df.empty:
        print("[INFO] No positional data found.")
        return

    bins = [0, 15, 30, 45, 60, 75, 90, 120]
    labels = ["0-15", "16-30", "31-45", "46-60", "61-75", "76-90", "90+"]
    pos_df["interval"] = pd.cut(pos_df["minute"], bins=bins, labels=labels, include_lowest=True)
    grouped = pos_df.groupby("interval")[["x", "y"]].mean().dropna()

    if grouped.empty:
        print("[INFO] Not enough data for tactical shift analysis.")
        return

    pitch = Pitch(pitch_type="statsbomb", pitch_color="#22312b", line_color="white")
    fig, ax = pitch.draw(figsize=(10, 7))
    fig.set_facecolor("#22312b")

    xs = grouped["x"].values
    ys = grouped["y"].values

    pitch.scatter(xs, ys, s=120, color="yellow", edgecolors="black", ax=ax, zorder=3)
    if len(xs) > 1:
        pitch.lines(xs[:-1], ys[:-1], xs[1:], ys[1:], color="cyan", lw=2, ax=ax, zorder=2)

    for x, y, label in zip(xs, ys, grouped.index.tolist()):
        ax.text(x, y + 2, str(label), color="white", fontsize=9, ha="center")

    ax.set_title(f"Tactical Shift - {team_name}", color="white", fontsize=14)
    plt.tight_layout()
    plt.show()


def plot_team_shot_stats(events_df, team_name):
    shots = events_df[
        (events_df["team"] == team_name) &
        (events_df["event_name"].astype(str).str.lower() == "shot")
    ].copy()

    if shots.empty:
        print("[INFO] No shot data found for this team.")
        return

    outcomes = []
    for _, row in shots.iterrows():
        details = row["event_details"]
        outcome = get_detail(details, ["outcome", "shot_outcome", "result"], "Unknown")
        outcomes.append(str(outcome))

    counts = pd.Series(outcomes).value_counts()

    plt.figure(figsize=(7, 7))
    plt.pie(counts.values, labels=counts.index, autopct="%1.1f%%", startangle=140)
    plt.title(f"Shot Outcomes - {team_name}")
    plt.tight_layout()
    plt.show()


def team_analysis_menu(events_df):
    available_teams = get_available_teams(events_df)

    if not available_teams:
        print("[INFO] No teams found in dataset.")
        return

    team_input = input("Enter team name: ").strip()
    team_name = normalize_team_name(team_input, available_teams)

    if team_name is None:
        handle_invalid_input("Team not found.")
        print("Available teams sample:", available_teams[:10])
        return

    while True:
        print(f"\n=== Team Analysis Menu | {team_name} ===")
        print("1. Tactical shift")
        print("2. Team shot statistics")
        print("3. Back to main menu")

        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            plot_tactical_shift(events_df, team_name)
        elif choice == "2":
            plot_team_shot_stats(events_df, team_name)
        elif choice == "3":
            break
        else:
            handle_invalid_input("Please enter a number between 1 and 3.")


def get_match_events(events_df, match_id):
    match_col = get_match_id_column(events_df)
    if match_col is None:
        print("[INFO] Match ID column not found in events data.")
        return pd.DataFrame()

    return events_df[events_df[match_col] == match_id].copy()


def show_top_passing_pairs(match_events):
    passes = match_events[
        match_events["event_name"].astype(str).str.lower() == "pass"
    ].copy()

    if passes.empty:
        print("[INFO] No pass events found in this match.")
        return

    pairs = []
    for _, row in passes.iterrows():
        details = row["event_details"]
        passer = get_detail(details, ["player_name", "player", "passer_name"], "Unknown")
        receiver = get_detail(details, ["recipient_name", "recipient", "receiver_name"], "Unknown")
        if passer != "Unknown" and receiver != "Unknown":
            pairs.append((passer, receiver))

    if not pairs:
        print("[INFO] No valid passing pairs found.")
        return

    pair_df = pd.DataFrame(pairs, columns=["Passer", "Receiver"])
    top_pairs = pair_df.value_counts().reset_index(name="Count").head(10)

    print("\nTop Passing Pairs:")
    print(top_pairs.to_string(index=False))


def plot_match_pass_map(match_events):
    passes = match_events[
        match_events["event_name"].astype(str).str.lower() == "pass"
    ].copy()

    if passes.empty:
        print("[INFO] No pass events found in this match.")
        return

    rows = []
    for _, row in passes.iterrows():
        details = row["event_details"]
        start_loc = get_detail(details, ["start_location", "location", "start"])
        end_loc = get_detail(details, ["end_location", "pass_end_location", "end"])

        if (
            isinstance(start_loc, (list, tuple)) and len(start_loc) >= 2 and
            isinstance(end_loc, (list, tuple)) and len(end_loc) >= 2
        ):
            rows.append({
                "start_x": start_loc[0],
                "start_y": start_loc[1],
                "end_x": end_loc[0],
                "end_y": end_loc[1]
            })

    pass_df = pd.DataFrame(rows)
    if pass_df.empty:
        print("[INFO] No valid pass coordinates found.")
        return

    pitch = Pitch(pitch_type="statsbomb", pitch_color="#22312b", line_color="white")
    fig, ax = pitch.draw(figsize=(10, 7))
    fig.set_facecolor("#22312b")

    pitch.arrows(
        pass_df["start_x"], pass_df["start_y"],
        pass_df["end_x"], pass_df["end_y"],
        color="#3ad5e6", width=1.2, headwidth=4, headlength=4, alpha=0.25, ax=ax
    )
    pitch.scatter(pass_df["start_x"], pass_df["start_y"], color="yellow", s=18, alpha=0.5, ax=ax)

    ax.set_title("Pass Map - Selected Match", color="white", fontsize=14)
    plt.tight_layout()
    plt.show()


def plot_pass_height_pie(match_events):
    passes = match_events[
        match_events["event_name"].astype(str).str.lower() == "pass"
    ].copy()

    if passes.empty:
        print("[INFO] No pass events found in this match.")
        return

    heights = []
    for _, row in passes.iterrows():
        details = row["event_details"]
        height = get_detail(details, ["height", "pass_height"], "Unknown")
        heights.append(str(height))

    counts = pd.Series(heights).value_counts()

    plt.figure(figsize=(7, 7))
    plt.pie(counts.values, labels=counts.index, autopct="%1.1f%%", startangle=120)
    plt.title("Pass Height Distribution - Selected Match")
    plt.tight_layout()
    plt.show()


def show_substitution_pairs(match_events):
    subs = match_events[
        match_events["event_name"].astype(str).str.lower() == "substitution"
    ].copy()

    if subs.empty:
        print("[INFO] No substitution events found in this match.")
        return

    rows = []
    for _, row in subs.sort_values("minute").iterrows():
        details = row["event_details"]
        player_out = get_detail(details, ["player_out", "out_player", "replaced_player"], "Unknown")
        player_in = get_detail(details, ["player_in", "replacement_player", "substitute_in"], "Unknown")
        rows.append({
            "Minute": row["minute"],
            "Player Out": player_out,
            "Player In": player_in
        })

    sub_df = pd.DataFrame(rows)
    print("\nSubstitution Pairs:")
    print(sub_df.to_string(index=False))


def plot_shot_map(match_events):
    shots = match_events[
        match_events["event_name"].astype(str).str.lower() == "shot"
    ].copy()

    if shots.empty:
        print("[INFO] No shot events found in this match.")
        return

    rows = []
    for _, row in shots.iterrows():
        details = row["event_details"]
        loc = get_detail(details, ["start_location", "location", "shot_location"])
        outcome = get_detail(details, ["outcome", "shot_outcome", "result"], "Unknown")

        if isinstance(loc, (list, tuple)) and len(loc) >= 2:
            rows.append({
                "x": loc[0],
                "y": loc[1],
                "outcome": str(outcome)
            })

    shot_df = pd.DataFrame(rows)
    if shot_df.empty:
        print("[INFO] No valid shot coordinates found.")
        return

    goal_mask = shot_df["outcome"].str.lower() == "goal"
    non_goal_mask = ~goal_mask

    pitch = Pitch(pitch_type="statsbomb", pitch_color="#22312b", line_color="white")
    fig, ax = pitch.draw(figsize=(10, 7))
    fig.set_facecolor("#22312b")

    pitch.scatter(
        shot_df.loc[non_goal_mask, "x"],
        shot_df.loc[non_goal_mask, "y"],
        color="orange", s=70, alpha=0.7, ax=ax, label="Non-goal"
    )
    pitch.scatter(
        shot_df.loc[goal_mask, "x"],
        shot_df.loc[goal_mask, "y"],
        color="red", s=100, alpha=0.85, ax=ax, label="Goal"
    )

    ax.legend(loc="upper right")
    ax.set_title("Shot Map - Selected Match", color="white", fontsize=14)
    plt.tight_layout()
    plt.show()


def select_match_id(events_df, matches_df):
    match_col_matches = get_match_id_column(matches_df)
    match_col_events = get_match_id_column(events_df)

    if match_col_matches is None and match_col_events is None:
        print("[INFO] Match ID column not found.")
        return None

    if match_col_matches is not None:
        available_ids = sorted(matches_df[match_col_matches].dropna().unique().tolist())
    else:
        available_ids = sorted(events_df[match_col_events].dropna().unique().tolist())

    if not available_ids:
        print("[INFO] No match IDs found.")
        return None

    print("\nAvailable match IDs sample:", available_ids[:10])

    user_input = input("Enter match ID: ").strip()

    if not user_input:
        handle_invalid_input("Match ID cannot be empty.")
        return None

    try:
        if isinstance(available_ids[0], (int, np.integer)):
            match_id = int(user_input)
        else:
            match_id = user_input
    except ValueError:
        handle_invalid_input("Match ID format is invalid.")
        return None

    if match_id not in available_ids:
        handle_invalid_input("Match ID not found.")
        return None

    return match_id


def match_analysis_menu(events_df, matches_df):
    match_id = select_match_id(events_df, matches_df)
    if match_id is None:
        return

    match_events = get_match_events(events_df, match_id)
    if match_events.empty:
        print("[INFO] No events found for this match.")
        return

    while True:
        print(f"\n=== Match Analysis Menu | Match ID: {match_id} ===")
        print("1. Top passing pairs")
        print("2. Pass map")
        print("3. Pass height pie chart")
        print("4. Substitution pairs")
        print("5. Shot map")
        print("6. Back to main menu")

        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            show_top_passing_pairs(match_events)
        elif choice == "2":
            plot_match_pass_map(match_events)
        elif choice == "3":
            plot_pass_height_pie(match_events)
        elif choice == "4":
            show_substitution_pairs(match_events)
        elif choice == "5":
            plot_shot_map(match_events)
        elif choice == "6":
            break
        else:
            handle_invalid_input("Please enter a number between 1 and 6.")


def main_menu(events_df, matches_df):
    while True:
        print("\n===================================")
        print("2018 FIFA World Cup Analysis CLI")
        print("===================================")
        print("1. General matches analysis")
        print("2. Team analysis")
        print("3. Specific match analysis")
        print("4. Exit")

        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            matches_analysis_menu(events_df)
        elif choice == "2":
            team_analysis_menu(events_df)
        elif choice == "3":
            match_analysis_menu(events_df, matches_df)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            handle_invalid_input("Please enter a number between 1 and 4.")


if __name__ == "__main__":
    events_df, matches_df = load_data()

    if events_df is not None and matches_df is not None:
        main_menu(events_df, matches_df)
    else:
        print("[!] Program stopped because data could not be loaded.")