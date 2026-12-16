# Investigating California's Delete Request and Opt-out Platform

This repo includes the data and code for the CalMatters / The Markup story on
whether data brokers met the deadlines for processing deletion requests from
the Delete Request and Opt-out Platform (DROP).

## Published projects

1. [California's DROP tool makes it easy to remove your information from all data brokers at once. But many brokers missed the response deadline.](https://calmatters.org/economy/technology/2026/12/dozens-of-data-brokers-broke-californias-privacy-law/)
2. [Show Your Work methodology](https://calmatters.org/show-your-work/2026/12/how-we-tested-the-states-data-deletion-request-tool-to-see-how-data-brokers-responded/)

## Data

| File                                                           | Source                                                                                                | Description                                                                                                           |
| -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `data/calprivacy/California Data Broker Registry 2026.csv`     | [California Data Broker Registry](https://cppa.ca.gov/data_broker_registry/), last updated 10/30/2026 | Data brokers operating in California and registered with CalPrivacy                                                   |
| `data/calprivacy/CalMatters July Registry Export.csv`          | Provided by CalPrivacy to CalMatters / The Markup                                                     | CalPrivacy: "csv of the data brokers who had registered by 7/29/26 and showed up on the registry for the 7/29 update" |
| `data/calprivacy/6 - DBR Update_7.29.2026.csv`                 | Provided by CalPrivacy to CalMatters / The Markup                                                     | Earlier version of the July Registry Export without broker identifiers                                                |
| `data/drop-list-exports/*.csv` (59 files, `YYYY-MM-DD_NN.csv`) | Exported from the DROP status dashboard by volunteers assisting with coverage of the platform         | The status of DROP requests sent to data brokers operating in California                                              |

## Quick start

The analysis is written in a [marimo](https://marimo.io) notebook,
`analysis.py`. You only need to install one tool,
[uv](https://docs.astral.sh/uv/). It installs Python and the notebook's other
dependencies for you.

1. Install uv by following the
   [installation instructions](https://docs.astral.sh/uv/getting-started/installation/)
   for your operating system.
2. Open a terminal in the repository folder and run:

   ```sh
   uvx marimo edit --sandbox analysis.py
   ```

The notebook opens in your web browser. The first run may take a minute while
uv downloads what it needs.

To view the notebook without editing it, run
`uvx marimo run --sandbox analysis.py` instead.

## Contact and issues

For bugs, unclear documentation, or questions, use [GitHub Issues](https://github.com/CalMatters/data-drop-compliance/issues) or send
us an [email](mailto:data@calmatters.org).

## Note on AI-assisted work

We used AI coding tools to assist with the analysis. All results were manually
reviewed by a member of our team.

## License

Code in this repository is licensed under the Apache License, Version 2.0; see
[LICENSE](LICENSE). Third-party dependencies are covered by their own licenses;
see [NOTICE](NOTICE).

Data in `data/` comes from the sources listed under [Data](#data). TK on terms
for reusing it.
