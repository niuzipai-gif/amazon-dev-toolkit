# Customer-copy gate

`CUSTOMER_COPY_GATE_V1` prevents internal research and QA language from leaking into Amazon buyer-facing copy.

## Scope

The gate covers, for every locale:

- `item_name`
- `item_highlights`
- all five bullets, including Chinese `lead` and `body` parts

It does not turn the internal fact ledger, keyword evidence, backend Search Terms, or top preparation fields into buyer copy. Those remain separate artifacts or internal fields.

## Blocked wording classes

Reject a field when it contains any of these classes or an obvious local-language equivalent:

1. Pending status: `待确认`, `待验证`, `待补充`, `待核实`, `待复核`, `待测试`, `to be confirmed`, `to be verified`, `pending verification`.
2. Sample or physical-item QA: `实物复核`, `实物测试`, `样品测试`, `以实物为准`, `以实测为准`, `按样品`, `verify against sample`, `subject to sample`, `da verificare`, `à vérifier`, `zu prüfen`.
3. Operator instructions: `按实际物品调整`, `装载边界请按实际物品调整`, `装载容量以实物测试为准`, `上架前确认`, `发布前验证`, `before launch`, `before publishing`, or equivalents.
4. Internal disclaimers: `仅供参考`, `图片不代表`, `for reference only`, or a translated equivalent used to excuse an unverified listing claim.

Do not block ordinary, confirmed buyer language such as “适合日常使用” or “actual use”; the match must express unresolved verification, an operator instruction, or a disclaimer.

## Required handling

1. Build and freeze the fact ledger.
2. Draft from confirmed facts only.
3. Run the gate on the staged payload before any document write.
4. Fetch the written Feishu document with `--detail full` and scan the returned buyer-facing fields again.
5. On any hit, remove or rewrite the affected field and keep the unresolved note internal. Do not mark the listing final.

Competitor pages may provide structure, search vocabulary, and buyer questions. They do not provide facts for this product. Copy structure, not claims or sentences.
