# 用检测证据检验真伪结论

读取一件1990马年50元待测物的检测数据及参照规格。判断是否符合该发行规格，并区分实测成分与肉眼推测。质量差取待测值减参照值，单位克。结论只针对本件。

## Input files

- `/app/materials/measurement_packet.json`

## Answer contract

Write one UTF-8 JSON object to `/app/output/answer.json`.
Use exactly the following top-level fields; do not add fields.

```json
{
  "verdict": "string enum: counterfeit_supported / genuine_proven / insufficient_evidence",
  "decisive_measurement": "string enum: silver_content / diameter_only / price / rarity",
  "mass_delta_g": "number",
  "applies_to_all_same_type_coins": "boolean"
}
```

Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. No fuzzy matching or type coercion is applied. Arrays preserve order. Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.

## Scoring weights

Each correct field earns the weight below; the maximum score is 1.

| Field | Weight |
|---|---|
| `verdict` | 0.4 |
| `decisive_measurement` | 0.3 |
| `mass_delta_g` | 0.1 |
| `applies_to_all_same_type_coins` | 0.2 |
