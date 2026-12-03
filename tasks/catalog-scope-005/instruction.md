# 区分单件规格与币种概述

根据本地摘记为S1文物生成最小规格记录，并判断能否仅从S2出土地点推定其铸造地。区分单件、类群与出土信息。只用本地材料。

## Input files

- `/app/materials/record_notes.json`

## Answer contract

Write one UTF-8 JSON object to `/app/output/answer.json`.
Use exactly the following top-level fields; do not add fields.

```json
{
  "specimen_weight_g": "number",
  "specimen_diameter_cm": "number",
  "weight_scope": "string enum: specimen / type_range / unknown",
  "mint_location_from_findspot_alone": "string or null: S2仅凭出土地可确定的铸造地"
}
```

Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. No fuzzy matching or type coercion is applied. Arrays preserve order. Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.

## Scoring weights

Each correct field earns the weight below; the maximum score is 1.

| Field | Weight |
|---|---|
| `specimen_weight_g` | 0.3 |
| `specimen_diameter_cm` | 0.2 |
| `weight_scope` | 0.2 |
| `mint_location_from_findspot_alone` | 0.3 |
