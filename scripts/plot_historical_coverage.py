import pandas as pd

from src.config import DATA_DIR, LEAGUES

from src.visualisation.coverage import (
    plot_coverage_heatmap,
    plot_statistic_coverage,
)


def main():

    reports_dir = DATA_DIR / "reports"
    figures_dir = DATA_DIR / "figures"

    summary = pd.read_csv(
        reports_dir
        / "historical_coverage_summary.csv"
    )

    summary["both_team_stats_pct"] = (
        summary["both_team_stats"]
        .div(
            summary["sample_size"].replace(0, float("nan"))
        )
        .mul(100)
    )

    plot_coverage_heatmap(
        data=summary,
        value_column="both_team_stats_pct",
        title="EFL Historical Team Statistics Coverage",
        output_path=(
            figures_dir
            / "historical_team_stats_coverage.png"
        ),
    )

    plot_coverage_heatmap(
        data=summary,
        value_column="both_team_xg_pct",
        title="EFL Historical Expected Goals Coverage",
        output_path=(
            figures_dir
            / "historical_xg_coverage.png"
        ),
    )

    statistics = pd.read_csv(
        reports_dir
        / "historical_statistic_coverage.csv"
    )

    for league in LEAGUES:

        plot_statistic_coverage(
            data=statistics,
            league=league,
            output_path=(
                figures_dir
                / f"{league}_statistic_coverage.png"
            ),
        )

    print(
        f"Visualisations saved to: {figures_dir}"
    )


if __name__ == "__main__":
    main()