# Fresh supplier-selection test data

All supplier values are fictional classroom test inputs. This test dataset is separate from the original `suppliers_data.csv`.

- `test_suppliers_data.csv`: fresh decision matrix for the four suppliers.
- `test_ahp_comparisons.csv`: explicit pairwise judgments using whole-number intensities only.
- `criteria_weights.csv`: criterion directions and measurement metadata; no fixed numeric weights.
- `test_expected_results.csv`: expected ranks, scores, and TOPSIS distances.

For criteria ordered Cost, Quality, Delivery_Time, Reliability, enter: Cost vs Quality = Quality/5; Cost vs Delivery_Time = Cost/3; Cost vs Reliability = Reliability/3; Quality vs Delivery_Time = Quality/7; Quality vs Reliability = equal/1; Delivery_Time vs Reliability = Reliability/5.

AHP weights: Cost 12.4%, Quality 45.2%, Delivery_Time 5.8%, Reliability 36.6%. CR = 0.0303.

Weighted Decision Matrix ranks: PrimeWrap Egypt, GreenCarton Works, DeltaPack Supplies, NileFlex Packaging.
TOPSIS ranks: PrimeWrap Egypt, DeltaPack Supplies, GreenCarton Works, NileFlex Packaging. The methods agree on PrimeWrap and swap DeltaPack/GreenCarton in ranks 2 and 3.
