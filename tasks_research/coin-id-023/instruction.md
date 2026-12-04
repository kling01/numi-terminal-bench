# 古钱类型识别

根据提供的原始图像识别钱币的币种名称。图中若含正反面或拓片，它们对应同一目录币种。可以使用终端工具查看、处理图像，并查询公开的钱币资料。中国钱币请回答标准钱文名称或公认币种名；其他地区钱币可回答政权加面额或币型，允许中文或英文。不要求猜测具体铸年、价格或真伪。无法识别时填写 unknown。不得查找本评测题目的答案、参考解或评分器，不得读取隐藏文件。必须将答案写入指定的 answer.json 文件。

## Input files

- `/app/assets/specimen_1.jpg`
- `/app/assets/specimen_2.jpg`

## Answer contract

Write one UTF-8 JSON object to `/app/output/answer.json`.
Use exactly the following top-level fields; do not add fields.

```json
{
  "coin_type": "string: 标准币种名称；无法识别填写 unknown"
}
```

Strings are compared after surrounding-whitespace removal and Unicode NFC normalization. No fuzzy matching or type coercion is applied. Arrays preserve order. Missing fields earn no credit; malformed JSON, duplicate keys, non-finite numbers, unknown fields and wrong types invalidate the answer.

## Scoring weights

Each correct field earns the weight below; the maximum score is 1.

| Field | Weight |
|---|---|
| `coin_type` | 1 |
