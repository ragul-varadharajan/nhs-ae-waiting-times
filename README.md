# NHS A&E waiting times (England)
SQL, Python and Power BI. National data January 2011 to November 2026; trust data April to September 2026.

![Trend](images/trend.png)

## Dashboard
![Power BI dashboard, national trend page](images/dashboard.png)

## Findings
- Patients seen within 4 hours fell from 93.0% (2015 average) to 74.8% (2026, January to November). The standard is 95%.
- 12 hour waits after a decision to admit rose from 8,272 in 2019 to 583,574 in January to November 2026.
- December is the weakest month on average since 2022 (69.9%).
- At major A&Es the South West is lowest (56.7%). University Hospitals Plymouth is at 36.2%, Sheffield Children's at 92.1%.

**Possible action:** start winter capacity planning early and look first at why admitted patients wait for beds. This data does not prove the cause.

**Limitations:** trust results cover six months with no winter, and trusts differ in case mix (children's hospitals especially).

## Run
`python scripts/run.py`, then open `powerbi/NHSWaits.pbip` in Power BI Desktop and click Refresh.

## Data
NHS England A&E statistics (Open Government Licence v3.0), via [datasets/nhs-ae-waiting-times](https://github.com/datasets/nhs-ae-waiting-times) and [andrewgordon69-sudo/nhs-ae-dashboard](https://github.com/andrewgordon69-sudo/nhs-ae-dashboard).

