# Contributing to Olist commerce

## Trace a change

Start with a question in an issue. Reference its number in the commit or pull request. Prefer one analytical change per commit. When changing a metric, update its definition, SQL, tests and report together.

For a data refresh, record the source URL, retrieval date, release identifier or checksum, coverage and reuse terms. Keep credentials, unlicensed extracts and caches local. Preserve a small synthetic regression case when fixing a bug.

## Review checklist

These are review targets. Mark untested cases explicitly in the pull request.

- Test an order with two items and two payments. Reconcile the totals independently to the two source tables before joining them.
- Use customer_unique_id for repeat purchasing. Specify order eligibility, cohort entry and the observation cutoff.
- Document BRL amounts, freight treatment and whether cancelled orders are excluded. Distinguish payment value from merchandise value.
- Check that an unrated order does not count as a positive review.

## Release evidence

Reproduce the documented workflow from a clean checkout. Record commands, versions, row counts and failed checks. Reconcile one dashboard value with a direct calculation using the same filters. Label fixture outputs in the preview itself.

Tag a reviewed version with a short release note listing the data vintage, metric changes, limitations and any migration steps. For a breaking definition change, retain the old release for comparison.
