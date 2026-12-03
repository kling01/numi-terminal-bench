# 钱文识读与读序 02

只使用提供的图像与本地材料，不联网搜索或查找本题答案。图像是公开机构原始图片的未修改本地副本。识读钱面四字并确定从上方开始的读序。缺少的信息应保留不确定。

## Input files

- `/app/assets/specimen_a.jpg`

## Answer contract

Write one UTF-8 JSON object to `/app/output/answer.json`.
Use exactly the following top-level fields; do not add fields.

```json
{
  "inscription": "string: 按正常钱名顺序写四字，接受简体或常用繁体",
  "reading_order": "string enum: clockwise / counterclockwise / top_bottom_right_left / other_or_uncertain"
}
```

Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. No fuzzy matching or type coercion is applied. Arrays preserve order. Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.

## Scoring weights

Each correct field earns the weight below; the maximum score is 1.

| Field | Weight |
|---|---|
| `inscription` | 0.8 |
| `reading_order` | 0.2 |
