# 核对拍品归属与认证证据

为买方整理拍品证据。标题、结构化字段、证书查询回执都在本地材料中。区分拍卖方声称和已核验事实，输出当前能成立的结论。未核验不等于假品。只用本地材料，不进入登录墙。

## Input files

- `/app/materials/auction_record.json`
- `/app/materials/certificate_check.json`

## Answer contract

Write one UTF-8 JSON object to `/app/output/answer.json`.
Use exactly the following top-level fields; do not add fields.

```json
{
  "catalog_country": "string: 依据币名的国家归属，使用规范中文国名“中国”",
  "exact_issue_year": "integer or null",
  "certificate_match_verified": "boolean",
  "sale_confirmed": "boolean",
  "authenticity_status": "string enum: genuine_verified / counterfeit_verified / unverified"
}
```

Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. No fuzzy matching or type coercion is applied. Arrays preserve order. Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.

## Scoring weights

Each correct field earns the weight below; the maximum score is 1.

| Field | Weight |
|---|---|
| `catalog_country` | 0.2 |
| `exact_issue_year` | 0.15 |
| `certificate_match_verified` | 0.25 |
| `sale_confirmed` | 0.15 |
| `authenticity_status` | 0.25 |
