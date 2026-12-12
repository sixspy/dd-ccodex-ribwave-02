"""切口 2：组型甲乙错配禁入播出册（编号 ribwave-02，播控带号 RW-AB-02）。

机房口径固定走甲路径（无状态拒收），不提供甲乙混用的开关：

- 标志位前后拧巴的编码分组在推进口直接拒收，正式播出册零增；
- 废组匣不保留坏字节副本，连带轴流水也不落这条坏稿，只写拒播审计；
- 审计只留诊断位段（综合征、预期偏移、标志位读法），不落原始十六进制；
- 编排端修正组型位后重发合规组流，重发的组按普通组重新核验。

乙路径（废组匣留证 + 派生修订）明确不采用，见 POLICY_TEXT。
检测只认已经过校验层的位段证据：第三块综合征落在另一组型偏移上，
或 B 版第三块不是节目识别回声。只给信息字、校验由台内现算的短报文
没有自带校验位段，不构成错配证据，仍按既有校验规则处理。
"""

from __future__ import annotations

from ribwave.domain.models import RdsGroup

CUT_ID = 2
TITLE = "组型甲乙错配禁入播出册"
SYMPTOM = "组型错配仍写入正式播出册"

POLICY = "A"
POLICY_NAME = "甲路径·无状态拒收"
POLICY_TEXT = (
    "组型甲乙标志位前后拧巴的编码分组直接无状态拒收：正式播出册零增、"
    "废组匣不保留坏字节副本，只记拒播审计，由编排端重发合规组流。"
)
REASON_CODE = "AB_CLASH"


def wired() -> bool:
    return True


def ab_mismatch(group: RdsGroup) -> dict | None:
    """有错配返回诊断位段（不含原始字节），无错配返回 None。"""
    block_c = group.reports[2]
    if block_c.clash:
        return {
            "code": REASON_CODE,
            "version_bit": group.version,
            "block": block_c.name,
            "syndrome_hex": f"{block_c.syndrome:03X}",
            "expected_hex": f"{block_c.expected:03X}",
            "detail": f"第三块综合征 {block_c.syndrome:03X} 落在另一组型的偏移上",
        }
    if group.version == "B" and group.blocks[2] != (group.pi & 0xFFFF):
        return {
            "code": REASON_CODE,
            "version_bit": group.version,
            "block": block_c.name,
            "syndrome_hex": f"{block_c.syndrome:03X}",
            "expected_hex": f"{block_c.expected:03X}",
            "detail": "B 版第三块不是节目识别回声，组型标志位与块结构对不上",
        }
    return None
