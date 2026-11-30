from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


LEAGUE_LABELS = {
    "championship": "Championship",
    "league_one": "League One",
    "league_two": "League Two",
}

STATISTIC_LABELS = {
    "shots_on_target": "Shots on target",
    "shots_off_target": "Shots off target",
    "total_shots": "Total shots",
    "blocked_shots": "Blocked shots",
    "shots_inside_box": "Shots inside box",
    "shots_outside_box": "Shots outside box",
    "fouls": "Fouls",
    "corners": "Corners",
    "offsides": "Offsides",
    "possession": "Possession",
    "yellow_cards": "Yellow cards",
    "red_cards": "Red cards",
    "goalkeeper_saves": "Goalkeeper saves",
    "total_passes": "Total passes",
    "accurate_passes": "Accurate passes",
    "pass_accuracy": "Pass accuracy",
    "xg": "Expected goals",
    "goals_prevented": "Goals prevented",
}


def format_season(year: int) -> str:
    """Convert a season year to a readable label."""

    return f"{year}/{(year + 1) % 100:02d}"


def plot_coverage_heatmap(
    data: pd.DataFrame,
    value_column: str,
    title: str,
    output_path: Path,
) -> None:
    """Create a league-season coverage heatmap."""

    pivot = data.pivot(
        index="season",
        columns="league",
        values=value_column,
    )

    pivot = pivot.reindex(
        columns=list(LEAGUE_LABELS)
    )

    pivot = pivot.rename(
        columns=LEAGUE_LABELS
    )

    pivot.index = [
        format_season(year)
        for year in pivot.index
    ]

    fig, ax = plt.subplots(
        figsize=(9, 10)
    )

    sns.heatmap(
        pivot,
        annot=True,
        fmt=".0f",
        cmap="RdYlGn",
        vmin=0,
        vmax=100,
        linewidths=0.5,
        cbar_kws={
            "label": "Coverage (%)"
        },
        ax=ax,
    )

    ax.set_title(
        title,
        fontsize=15,
        pad=20,
    )

    ax.set_xlabel("")
    ax.set_ylabel("Season")

    ax.tick_params(
        axis="y",
        rotation=0,
    )

    fig.tight_layout()

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fig.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight",
    )

    plt.close(fig)

def plot_statistic_coverage(
    data: pd.DataFrame,
    league: str,
    output_path: Path,
) -> None:
    """Plot individual statistic coverage for a league."""

    league_data = data[
        data["league"] == league
    ]

    pivot = league_data.pivot(
        index="season",
        columns="statistic",
        values="coverage_pct",
    )

    pivot = pivot.reindex(
        columns=list(STATISTIC_LABELS)
    )

    pivot = pivot.rename(
        columns=STATISTIC_LABELS
    )

    pivot.index = [
        format_season(year)
        for year in pivot.index
    ]

    fig, ax = plt.subplots(
        figsize=(19, 10)
    )

    sns.heatmap(
        pivot,
        annot=True,
        fmt=".0f",
        cmap="RdYlGn",
        vmin=0,
        vmax=100,
        linewidths=0.5,
        annot_kws={"size": 8},
        cbar_kws={
            "label": "Coverage (%)"
        },
        ax=ax,
    )

    ax.set_title(
        f"{LEAGUE_LABELS[league]} — "
        "Historical Statistics Coverage",
        fontsize=16,
        pad=20,
    )

    ax.set_xlabel("Statistic")
    ax.set_ylabel("Season")

    ax.tick_params(
        axis="x",
        rotation=60,
    )

    ax.tick_params(
        axis="y",
        rotation=0,
    )

    plt.setp(
        ax.get_xticklabels(),
        ha="right",
    )

    fig.tight_layout()

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fig.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight",
    )

    plt.close(fig)