# Exa-MA audience measurement

Exa-MA uses its GA4 web stream `16448765835` on property `566323845`. The Antora site loads the tag on the public domain with analytics and advertising storage denied. The site records page views and clicks on links to hosted and archived deliverable PDFs and ZIP files.

## Export to BigQuery

The [GA4 export](https://analytics.google.com/analytics/web/#/a39841210p566323845/admin/integrations/big-query/link/qxxX1qFQSKyfC-3ZSeHYFQ) sends events from the Exa-MA website stream to the `exa-ma-audience` project daily, in the EU data location. It excludes `first_visit`, `session_start` and `user_engagement`. The user-data export and advertising identifier export are disabled. The web stream measures page loads and the site sends the separate deliverable click event.

BigQuery creates the `analytics_566323845` dataset when the export starts. The sandbox supports daily exports and expires tables after 60 days. Configure retention with the project administrator before using the report for longer comparisons.

## Report

Run [monthly-report.sql](monthly-report.sql) in BigQuery after the first daily export. It counts events with analytics storage denied and produces separate breakdowns by page, deliverable and country. The country breakdown counts page views. The report pools countries with fewer than ten views in a month and keeps the grouped total when it reaches ten. Deliverable figures count clicks from the website.
