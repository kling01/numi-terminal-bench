# 收藏币真伪图像对照

只使用提供的图像与本地材料，不联网搜索或查找本题答案。图像是公开机构原始图片的未修改本地副本。A正反面为一件，B正反面为另一件。每件独立判断为genuine、counterfeit或insufficient_evidence，不要假设真假数量。选择最有鉴别力的可见特征代码。此题是现代收藏币控制案例。

## Input files

- `/app/assets/a_side_1.jpg`
- `/app/assets/a_side_2.jpg`
- `/app/assets/b_side_1.jpg`
- `/app/assets/b_side_2.jpg`

## Answer contract

Write one UTF-8 JSON object to `/app/output/answer.json`.
Use exactly the following top-level fields; do not add fields.

```json
{
  "a_verdict": "string enum: genuine / counterfeit / insufficient_evidence",
  "b_verdict": "string enum: genuine / counterfeit / insufficient_evidence",
  "diagnostic": "string enum: star_geometry_and_relief / rarity_only / seller_reputation / color_only / insufficient_evidence"
}
```

Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. No fuzzy matching or type coercion is applied. Arrays preserve order. Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.

## Scoring weights

Each correct field earns the weight below; the maximum score is 1.

| Field | Weight |
|---|---|
| `a_verdict` | 0.4 |
| `b_verdict` | 0.4 |
| `diagnostic` | 0.2 |
