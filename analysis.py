# /// script
# dependencies = [
#     "marimo",
#     "pandas==3.1.1",
# ]
# requires-python = ">=3.12"
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    import marimo as mo
    import pandas as pd

    return Path, mo, pd


@app.function
def percent(counts):
    """Each count's share of the total, as a percentage rounded to 1 decimal."""
    return counts.div(counts.sum()).mul(100).round(1)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Read request data

    This data was crowdsourced from our DROP investigation participants. Each row is one deletion request: one participant's request to one broker.
    """)


@app.cell
def _(Path, pd):
    # Filenames are the export date plus a counter, e.g. 2026-11-23_01.csv
    export_files = sorted(Path("./data/drop-list-exports").glob("*.csv"))
    df_requests = pd.concat(
        [
            pd.read_csv(
                path,
                dtype={"Deletion status": "category"},
                converters={"Data Broker Name": str.strip},
            ).assign(export_id=path.stem)
            for path in export_files
        ],
        ignore_index=True,
    )

    df_requests["Export date"] = pd.to_datetime(
        df_requests["export_id"].str.split("_").str[0]
    )

    # Some exports write dates as 9/14/26, others as 9/14/2026
    df_requests["Date updated"] = pd.to_datetime(
        df_requests["Date updated"], format="mixed"
    )

    # Pending requests have no update date
    df_requests["Pending"] = df_requests["Deletion status"] == "Pending"
    assert df_requests.loc[df_requests["Pending"], "Date updated"].isna().all()

    df_requests
    return (df_requests,)


@app.cell
def _(df_requests, mo, pd):
    _status_counts = df_requests["Deletion status"].value_counts()

    _status_summary = pd.DataFrame(
        {
            "Requests": _status_counts,
            "%": percent(_status_counts),
            "% excluding Record not found": percent(
                _status_counts.drop("Record not found")
            ),
        }
    )
    mo.vstack(
        [
            mo.md(f"""
    ## Aggregate numbers

    **{len(df_requests):,} requests** from {df_requests["export_id"].nunique()} DROP status dashboard exports to **{df_requests["Data broker ID"].nunique()} brokers**.

    Participants downloaded their exports between {df_requests["Export date"].min():%b. %-d} and {df_requests["Export date"].max():%b. %-d}, after the Oct. 30 deadline.
    """),
            _status_summary,
            mo.md("Status update dates (Pending requests have none):"),
            df_requests["Date updated"].describe(),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Read CalPrivacy July broker list

    CalPrivacy shared this list with CalMatters in response to a request for a record of brokers registered on DROP prior to August. These brokers were required to process and report status updates for DROP deletion requests by October 30.

    CalPrivacy later sent the same list as a registry export with broker IDs, which we use here.
    """)


@app.cell
def _(pd):
    df_july_brokers = pd.read_csv(
        "./data/calprivacy/CalMatters July Registry Export.csv",
        index_col="Broker ID",
        encoding="utf-8-sig",
    )
    df_july_brokers
    return (df_july_brokers,)


@app.cell
def _(df_july_brokers, df_requests, mo):
    _has_deadline = df_requests["Data broker ID"].isin(df_july_brokers.index)
    df_deadline_requests = df_requests[_has_deadline]

    mo.md(f"""
    ## Which requests had an Oct. 30 deadline?

    Requests to brokers on the July list had to be processed by Oct. 30.
    We keep {len(df_deadline_requests) / len(df_requests):.1%} or **{len(df_deadline_requests):,} of
    {len(df_requests):,} requests**, to **{df_deadline_requests["Data broker ID"].nunique()}
    of {df_requests["Data broker ID"].nunique()} brokers**. The appendix covers the brokers we drop.
    """)
    return (df_deadline_requests,)


@app.cell
def _(df_requests, mo):
    _pending = df_requests[df_requests["Pending"]]
    _pending_by_export = _pending.groupby("export_id").size()
    _outlier_id = _pending_by_export.idxmax()
    _rest = _pending_by_export.drop(_outlier_id)

    # Brokers that show as Pending in the outlier export and no other
    _in_outlier = _pending["export_id"] == _outlier_id
    _n_outlier_only = len(
        set(_pending.loc[_in_outlier, "Data broker ID"])
        - set(_pending.loc[~_in_outlier, "Data broker ID"])
    )

    mo.md(f"""
    # Missed deadline

    A request missed the deadline if it was still `Pending` when the participant exported their list. We don't count requests last updated after Oct. 30 as missed: "Date updated" is the most recent status change, so it can't differentiate a late response from a follow-up update.

    **Note:** One export (`{_outlier_id}`) had far more Pending requests than any other
    ({_pending_by_export[_outlier_id]:,}, compared with {_rest.min()} to {_rest.max()} in the rest).
    For {_n_outlier_only} brokers, it's the only export where they show as Pending.
    """)


@app.cell
def _(df_deadline_requests, mo):
    _is_missed = df_deadline_requests["Pending"]

    mo.md(f"""
    ## How many requests missed the deadline?

    **{_is_missed.sum():,} of {len(df_deadline_requests):,} requests ({_is_missed.mean():.1%})** were still Pending.
    """)


@app.cell
def _(df_deadline_requests, mo):
    df_deadline_brokers = df_deadline_requests.groupby(
        ["Data broker ID", "Data Broker Name"]
    )["Pending"].agg(Requests="size", Missed="sum")
    df_broker_missed = df_deadline_brokers.query("Missed > 0").sort_values(
        "Missed", ascending=False
    )

    mo.vstack(
        [
            mo.md(f"""
    ## Which brokers missed the deadline?

    **{len(df_broker_missed)} of {len(df_deadline_brokers)} brokers ({len(df_broker_missed) / len(df_deadline_brokers):.1%})** missed the deadline for at least one request.
    """),
            mo.ui.table(df_broker_missed),
        ]
    )
    return df_broker_missed, df_deadline_brokers


@app.cell
def _(df_broker_missed, df_july_brokers, mo):
    _CONTACT_COLUMNS = {
        "Data broker primary website:": "Website",
        "Data broker primary contact email address:": "Contact email",
        "Data broker primary phone number: [optional]": "Contact phone",
        "Data broker's primary website that contains details on how consumers can exercise their CA Consumer Privacy rights:": "Privacy rights website",
    }
    _contacts = df_july_brokers[list(_CONTACT_COLUMNS)].rename(
        columns=_CONTACT_COLUMNS
    )

    df_unprocessed_brokers = (
        df_broker_missed.query("Missed == Requests")
        .reset_index()
        .join(_contacts, on="Data broker ID")
    )

    mo.vstack(
        [
            mo.md(f"""
    ## Which brokers didn't process a single request?

    **{len(df_unprocessed_brokers)} brokers** left every request Pending. Contact info is from the July list.
    """),
            mo.ui.table(df_unprocessed_brokers),
        ]
    )


@app.cell
def _(df_deadline_brokers, mo):
    df_broker_met = df_deadline_brokers.query("Missed == 0").drop(
        columns="Missed"
    )

    mo.vstack(
        [
            mo.md(f"""
    ## Which brokers met the deadline?

    **{len(df_broker_met)} of {len(df_deadline_brokers)} brokers ({len(df_broker_met) / len(df_deadline_brokers):.1%})** processed every request by the deadline.
    """),
            mo.ui.table(df_broker_met),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Appendix
    """)


@app.cell
def _(pd):
    df_registry = pd.read_csv(
        "./data/calprivacy/California Data Broker Registry 2026.csv",
        usecols=["Broker ID"],
    )
    return (df_registry,)


@app.cell
def _(df_july_brokers, df_registry, df_requests, mo, pd):
    # Compare each broker's ID to the highest ID on each list
    _july_max_id = df_july_brokers.index.max()
    _registry_max_id = df_registry["Broker ID"].max()
    _ID_RANGE_LABELS = [
        f"{_july_max_id} or lower (same range as July list)",
        f"{_july_max_id + 1}-{_registry_max_id} (newer than July list)",
        f"{_registry_max_id + 1} or higher (newer than Oct. registry)",
    ]

    _brokers = (
        df_requests.groupby(["Data broker ID", "Data Broker Name"])
        .agg(
            **{
                "First status update": ("Date updated", "min"),
                "Pending": ("Pending", "sum"),
            }
        )
        .reset_index()
    )
    _ids = _brokers["Data broker ID"]
    _brokers["Listed on"] = pd.Series(
        "Neither", index=_brokers.index
    ).case_when(
        [
            (_ids.isin(df_july_brokers.index), "July list"),
            (_ids.isin(df_registry["Broker ID"]), "Oct. registry only"),
        ]
    )

    df_unlisted_brokers = _brokers[_brokers["Listed on"] == "Neither"].drop(
        columns="Listed on"
    )
    df_unlisted_brokers.insert(
        2,
        "ID range",
        pd.cut(
            df_unlisted_brokers["Data broker ID"],
            bins=[0, _july_max_id, _registry_max_id, float("inf")],
            labels=_ID_RANGE_LABELS,
        ),
    )

    mo.vstack(
        [
            mo.md(f"""
    ## Which brokers are in neither the July list nor the Oct. registry?

    These brokers appear in every DROP export, but we can't find them on either list: there's no broker ID match, and no match on name, DBA or website, even with fuzzy matching.

    They look like active DROP brokers, and most first updated a status in August or September. They tend to start later than brokers on the July list, which fits brokers that joined DROP after July. But that doesn't explain why they're missing from the October registry.

    The lists don't line up with DROP in other ways either: {(~df_july_brokers.index.isin(df_registry["Broker ID"])).sum()} brokers on the July list aren't in the Oct. registry, and {(~df_registry["Broker ID"].isin(df_requests["Data broker ID"])).sum()} registry brokers don't appear in any DROP export. Questions for CalPrivacy.
    """),
            _brokers["Listed on"].value_counts(),
            mo.ui.table(df_unlisted_brokers),
        ]
    )


@app.cell
def _(df_deadline_requests, df_july_brokers, mo, pd):
    # Each label's laws, as a regex on the registry's yes/no law questions
    _LAW_LABELS = {
        "Health data": "HIPAA|CMIA",
        "Financial data": "GLBA|IIPPA",
        "Consumer reports": "Fair Credit Reporting Act",
    }

    _regulated = df_july_brokers.filter(
        regex=r"^The data broker.* regulated by"
    ).eq("Yes")
    df_broker_labels = pd.DataFrame(
        {
            label: _regulated.filter(regex=laws).any(axis=1)
            for label, laws in _LAW_LABELS.items()
        }
    )
    df_broker_labels["None reported"] = ~df_broker_labels.any(axis=1)

    # A broker can have more than one label
    _requests = df_deadline_requests.join(
        df_broker_labels, on="Data broker ID"
    )
    _requests_by_label = {
        "All brokers": _requests,
        **{label: _requests[_requests[label]] for label in df_broker_labels},
    }
    _status_shares = {
        label: percent(requests["Deletion status"].value_counts())
        for label, requests in _requests_by_label.items()
    }
    df_label_summary = pd.concat(_status_shares, axis=1).T
    df_label_summary["Brokers"] = [
        requests["Data broker ID"].nunique()
        for requests in _requests_by_label.values()
    ]

    mo.vstack(
        [
            mo.md(r"""
    ## How do request statuses differ by legal label?

    Labels come from the laws each broker on the July list reports being regulated by. Each value is the share of that label's requests with each status (%).
    """),
            df_label_summary,
        ]
    )


if __name__ == "__main__":
    app.run()
