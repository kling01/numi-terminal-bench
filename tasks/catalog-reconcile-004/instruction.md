# 处理馆藏年代字段与说明差异

你在整理数字馆藏。读取同一页面不同位置的两条摘记。保留来源原值，判断是否需要复核；不能把王朝起讫年直接当作单件铸造年份。只用本地材料。

## Input files

- `/app/materials/source_notes.json`

## Answer contract

Write one UTF-8 JSON object to `/app/output/answer.json`.
Use exactly the following top-level fields; do not add fields.

```json
{
  "period_raw": "string: 馆方结构化年代原值",
  "issuer_from_description": "string: 正文归属主体",
  "needs_expert_review": "boolean: 是否保留字段差异并请专家处理",
  "exact_mint_year": "integer or null: 无单件年份证据写null"
}
```

Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. No fuzzy matching or type coercion is applied. Arrays preserve order. Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.

## Scoring weights

Each correct field earns the weight below; the maximum score is 1.

| Field | Weight |
|---|---|
| `period_raw` | 0.2 |
| `issuer_from_description` | 0.3 |
| `needs_expert_review` | 0.3 |
| `exact_mint_year` | 0.2 |
