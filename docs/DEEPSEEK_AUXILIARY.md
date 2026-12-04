# Auxiliary DeepSeek text check

This is a methodological text suggestion, not a vision trial, ground-truth adjudication or independent scoring audit. The first request reused an unsuitable terminal system prompt and was truncated; it is retained in provider status. A separately recorded follow-up removed tool definitions and used a standalone text prompt. No coin image or model score was supplied.

Provider-reported model: `deepseek-flash`; one follow-up request; reported tokens: 2011. Returned model string matched exactly.

The following suggestions were returned; they are commentary, not new empirical findings. Primary claims still depend on the independent artifact audit.

1. **样本代表性检查**：23个样本、25张原图，其中20个来自国博、3个中亚样本来自其他机构，不能外推为“古钱识别泛化能力”。准确措辞应为：“在限定公开来源样本和本协议条件下的任务表现”，并披露来源构成与样本量限制。

2. **标签效度检查**：标签依据目录、尚未独立专家复核，不能称为“专家鉴定真值”或“真假鉴定能力”。准确措辞：“以目录标签为参考的闭集匹配任务；标签未经独立专家复核，不构成鉴定结论。”

3. **评分口径检查**：73个冻结别名精确匹配不是开放视觉识别；应披露别名表版本/哈希、answer.json格式、隔离评分器及未匹配处理。准确措辞：“冻结别名闭集精确匹配得分”，勿写“开放识别准确率”。

4. **工具与检索混淆检查**：相同Harbor终端agent可shell、看图、公开联网检索，虽禁查benchmark答案，结果仍混合模型、agent、工具和检索能力；建议审计并披露工具/检索日志。准确措辞：“该agent+工具+公开检索配置下的端到端系统表现”，勿归因纯视觉能力或模型通用排名。

5. **运行预算与可复现性检查**：单次运行、每题最多6次API dispatch含重试、2048输出token、20k token停止、180秒，均可能影响得分；发布榜单应披露超时、重试、失败、环境及协议版本。准确措辞：“本协议下的一次性实测榜单/案例研究，不声称广义视觉识别、真假鉴定或模型通用排名。”

## Terminology check by the release reviewer

Items2–3 use the phrase“闭集”. The model actually generates a free-form name and does not receive a list of candidate labels. Only the accepted answer strings used by the scorer form a finite frozen set. We therefore describe the metric as **free-form identification with exact-alias grading**, not a supplied-choice classification task. These auxiliary suggestions were not used to adjudicate labels or change any model score.
