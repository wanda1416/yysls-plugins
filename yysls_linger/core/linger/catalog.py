"""清单文件加载：``config/system/yysls_linger/lingering.yaml`` → :class:`LingerCatalog`。

所有地区合在一份文件里（``regions`` 按地区 id 索引），内容随版本下发。用户的
增删改写在 local 层的**同名文件**里（``config/local/yysls_linger/lingering.yaml``，
见 :mod:`.overrides`），合并语义由 ``merge_policy`` 登记。读取不缓存：页面按需
打开，一份文件的解析成本可以忽略。

失败边界：整份文件解析失败时页面提示「清单未安装」并写一条 error 日志，而不是弹
异常——清单是外部内容，坏掉时页面还能打开、能看到提示。
"""
from __future__ import annotations

from loguru import logger

from .....core.config.resolver import ConfigResolver, get_resolver
from .board import LINGER_BOARD
from .models import LingerCatalog, catalog_from_doc

#: 清单文件（相对配置根，system/local 同名合并）
LINGER_FILE = LINGER_BOARD.catalog_file
#: 旧版路径（0.16.4 拆分前落在 yysls/ 下），仅只读检测并提醒，不静默搬移用户 config/local。
LEGACY_LINGER_FILE = "yysls/lingering.yaml"
_warned_legacy_paths: set[str] = set()


def warn_legacy_local_override(resolver: ConfigResolver | None = None) -> bool:
    """检测旧版 ``config/local/yysls/lingering.yaml`` 并记告警日志（不修改磁盘）。"""
    resolver = resolver or get_resolver()
    legacy = resolver.local_dir / LEGACY_LINGER_FILE
    if not legacy.is_file():
        return False
    target = resolver.local_dir / LINGER_FILE
    key = f"{legacy}|{target.exists()}"
    if key not in _warned_legacy_paths:
        _warned_legacy_paths.add(key)
        if target.exists():
            logger.warning(
                f"[yysls_linger] 检测到新旧两份本地覆盖同时存在（当前以 {target} 为准，"
                f"旧文件 {legacy} 不会被自动合并或删除，请按需手动核对清理）"
            )
        else:
            logger.warning(
                f"[yysls_linger] 检测到旧版路径本地覆盖 {legacy}；当前版本读取 {target}，"
                "为避免静默改写本地配置不会自动搬移，如需沿用请手动移至新路径"
            )
    return True


def load_catalog(resolver: ConfigResolver | None = None, *,
                 board=LINGER_BOARD) -> LingerCatalog:
    """读取整份清单；文件缺失或写坏时返回空目录，由页面提示「清单未安装」。"""
    resolver = resolver or get_resolver()
    path = board.catalog_file
    if path == LINGER_FILE:
        warn_legacy_local_override(resolver)
    try:
        doc = resolver.load_merged(path)
    except FileNotFoundError:
        logger.warning(f"{board.title}清单不存在：{path}")
        return LingerCatalog(())
    except Exception as exc:
        logger.error(f"{board.title}清单 {path} 无法读取：{exc}")
        return LingerCatalog(())
    try:
        return catalog_from_doc(doc, source_name=path)
    except Exception as exc:  # 内容写坏了：整份丢弃，页面给提示
        logger.error(f"{board.title}清单 {path} 解析失败：{exc}")
        return LingerCatalog(())
