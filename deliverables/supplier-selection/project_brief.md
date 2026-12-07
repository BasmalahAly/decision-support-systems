# Business Analysis and Data Preparation

## Project concept
**Decision:** Select the best packaging supplier for a fictional Egyptian snack manufacturer.

**Data notice:** This is a classroom scenario. The company, supplier names, quotes, scores, delivery estimates, and service rates below are entirely hypothetical. They are not real vendor offers, market research, or verified performance records.

## Company profile
**Company:** NileBite Foods (fictional)  
**Industry:** Packaged snacks and food manufacturing  
**Location:** Egypt (assumed for the scenario)  
**Business activity:** Produces and sells packaged snack products through grocery stores and distributors.  
**Packaging need:** Purchase printed food-grade packaging in recurring batches. For comparison, suppliers quote a price per 1,000 units.

## Company introduction
NileBite Foods is a fictional small-to-medium Egyptian snack producer that sells packaged products through retail and wholesale channels. Packaging is important because it protects the product, supports the brand, and must arrive in time to keep production running. The company is comparing four hypothetical packaging suppliers using a consistent set of criteria and weights.

## Business problem
NileBite needs to choose one supplier for its next packaging order. Choosing solely by the lowest quote could result in weaker packaging quality, slower delivery, or unreliable service. The decision should balance purchase cost, quality, delivery time, and reliability. The dataset is structured so the project team can apply decision techniques to the same alternatives and criteria.

## Alternatives

| ID | Supplier | Scenario description |
|---|---|---|
| S1 | DeltaPack Supplies | Mid-priced, good quality, relatively prompt delivery |
| S2 | NileFlex Packaging | Lowest quoted cost, but lower quality and slower delivery |
| S3 | PrimeWrap Egypt | Highest quoted cost, strongest quality and reliability, fastest delivery |
| S4 | GreenCarton Works | Balanced cost and quality with moderate delivery performance |

All supplier identities and descriptions are fictional.

## Decision criteria and weights

| Criterion | Weight | Direction | Definition |
|---|---:|---|---|
| Cost | 25% | Cost | Quoted EGP per 1,000 units; lower is better |
| Quality | 30% | Benefit | Hypothetical packaging quality score from 0 to 100; higher is better |
| Delivery time | 20% | Cost | Calendar days to deliver; lower is better |
| Reliability | 25% | Benefit | Hypothetical on-time delivery rate; higher is better |
| **Total** | **100%** |  |  |

Weights reflect the scenario assumption that packaging quality and dependable supply are important, while cost remains a significant purchasing consideration. Delivery speed matters, but is weighted slightly lower. These proposed project weights can be adjusted if the team agrees on different priorities.

## Dataset and field guide
Use `suppliers_data.csv` as the alternatives dataset and `criteria_weights.csv` as the criteria metadata. The supplier file contains one row per supplier:

- `Quoted_Cost_EGP_per_1000_Units`: hypothetical quote; cost criterion.
- `Quality_Score_0_100`: hypothetical score; benefit criterion.
- `Delivery_Time_Days`: hypothetical number of calendar days; cost criterion.
- `On_Time_Delivery_Rate_Percent`: hypothetical percentage; benefit criterion and operational proxy for reliability.

There are no missing values in the prepared dataset. Supplier IDs are unique. Each supplier is evaluated on the same units and scales. The on-time rate should be treated as an estimated scenario input rather than a measured historical statistic.

## Project alignment
Use these same four suppliers, criteria, directions, and weights when applying the team's decision techniques. The full project brief requires two different techniques to solve the same business problem, an explanation of calculations, and a DSS application that allows users to enter or modify inputs and automatically displays results. The values may be changed in the application while keeping the fictional-data notice visible.

## Data source statement
> Source: Entirely hypothetical data prepared for this classroom scenario. No real company, supplier, quotation, or performance data were used.
