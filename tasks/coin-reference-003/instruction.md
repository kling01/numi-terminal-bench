# 图像与钱币类型卡匹配

只使用提供的图像与本地材料，不联网搜索或查找本题答案。图像是公开机构原始图片的未修改本地副本。左侧是器物照片，右侧是拓片；不是两枚独立钱币。结合三张参考卡，选择最符合的类型，只报告图中可核的孔洞和图案。

## Input files

- `/app/materials/reference_cards.json`
- `/app/assets/specimen_a.jpg`

## Answer contract

Write one UTF-8 JSON object to `/app/output/answer.json`.
Use exactly the following top-level fields; do not add fields.

```json
{
  "reference_id": "string enum: R1 / R2 / R3 / uncertain",
  "has_square_hole": "boolean",
  "animal_motif": "string enum: horse / dragon / none_or_uncertain"
}
```

Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. No fuzzy matching or type coercion is applied. Arrays preserve order. Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.

## Scoring weights

Each correct field earns the weight below; the maximum score is 1.

| Field | Weight |
|---|---|
| `reference_id` | 0.6 |
| `has_square_hole` | 0.2 |
| `animal_motif` | 0.2 |
