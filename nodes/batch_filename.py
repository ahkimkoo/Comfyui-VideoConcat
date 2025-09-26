"""
BatchFilename 节点实现

这个节点用于批量管理视频文件名，与 ComfyUI-VideoHelperSuite 的 Select Filename 节点兼容。
主要功能：
- 接收单个文件路径并添加到文件列表
- 处理空列表和 None 输入的情况
- 维持与现有 ComfyUI 生态系统的兼容性
"""

import os
import logging
from typing import List, Optional, Tuple, Any
from pathlib import Path

# 配置日志
logger = logging.getLogger(__name__)


class BatchFilename:
    """
    BatchFilename 节点 - 批量文件名管理器
    
    这个节点允许用户逐步构建视频文件列表，与 VideoHelperSuite 的输出格式兼容。
    """
    
    def __init__(self):
        """初始化 BatchFilename 节点"""
        pass
    
    @classmethod
    def INPUT_TYPES(cls):
        """
        定义输入类型
        
        Returns:
            dict: 输入参数定义
        """
        return {
            "required": {
                "file": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "要添加到列表的单个文件路径"
                }),
            },
            "optional": {
                "file_list": ("*", {
                    "tooltip": "现有的文件路径列表（可选）"
                }),
            }
        }
    
    RETURN_TYPES = ("*",)
    RETURN_NAMES = ("file_list",)
    FUNCTION = "process_file"
    CATEGORY = "video/utils"
    
    DESCRIPTION = "管理和构建视频文件列表，与 VideoHelperSuite 兼容"
    
    def validate_file_path(self, file_path: str) -> bool:
        """
        验证文件路径的有效性
        
        Args:
            file_path (str): 要验证的文件路径
            
        Returns:
            bool: 如果路径有效返回 True
        """
        if not file_path or not isinstance(file_path, str):
            return False
            
        if file_path.strip() == "":
            return False
            
        # 检查路径格式是否有效
        try:
            path = Path(file_path)
            # 检查是否为有效的路径格式
            return True
        except (ValueError, OSError):
            logger.warning(f"无效的文件路径格式: {file_path}")
            return False
    
    def normalize_file_path(self, file_path: str) -> str:
        """
        标准化文件路径
        
        Args:
            file_path (str): 原始文件路径
            
        Returns:
            str: 标准化后的文件路径
        """
        if not file_path:
            return ""
            
        # 移除首尾空白字符
        normalized = file_path.strip()
        
        # 转换为 Path 对象进行标准化
        try:
            path = Path(normalized)
            # 如果是相对路径，保持相对路径格式
            # 如果是绝对路径，进行标准化
            if path.is_absolute():
                return str(path.resolve())
            else:
                return str(path)
        except (ValueError, OSError):
            # 如果路径处理失败，返回原始路径
            return normalized
    
    def process_file(self, file: str, file_list: Optional[Any] = None) -> Tuple[List[str]]:
        """
        处理文件并更新文件列表
        
        Args:
            file (str): 要添加的文件路径
            file_list (Optional[Any]): 现有的文件列表
            
        Returns:
            Tuple[List[str]]: 包含更新后文件列表的元组
        """
        try:
            # 验证输入文件路径
            if not self.validate_file_path(file):
                logger.error(f"无效的文件路径: {file}")
                raise ValueError(f"提供的文件路径无效: {file}")
            
            # 标准化文件路径
            normalized_file = self.normalize_file_path(file)
            
            # 处理文件列表
            if file_list is None or file_list == [] or file_list == "":
                # 创建新列表
                result_list = [normalized_file]
                logger.info(f"创建新文件列表，添加文件: {normalized_file}")
            else:
                # 处理现有列表
                if isinstance(file_list, (list, tuple)):
                    result_list = list(file_list)
                elif isinstance(file_list, str):
                    # 如果是单个字符串，转换为列表
                    result_list = [file_list] if file_list.strip() else []
                else:
                    # 尝试转换为列表
                    try:
                        result_list = list(file_list)
                    except (TypeError, ValueError):
                        logger.warning(f"无法处理的文件列表类型: {type(file_list)}, 创建新列表")
                        result_list = []
                
                # 添加新文件到列表
                result_list.append(normalized_file)
                logger.info(f"添加文件到现有列表: {normalized_file}, 列表长度: {len(result_list)}")
            
            # 可选：移除重复文件（保持插入顺序）
            seen = set()
            deduplicated_list = []
            for item in result_list:
                if item not in seen:
                    seen.add(item)
                    deduplicated_list.append(item)
                else:
                    logger.info(f"跳过重复文件: {item}")
            
            logger.info(f"文件列表处理完成，最终长度: {len(deduplicated_list)}")
            return (deduplicated_list,)
            
        except Exception as e:
            logger.error(f"处理文件列表时发生错误: {str(e)}")
            # 重新抛出异常，让调用者处理
            raise
    
    @classmethod
    def IS_CHANGED(cls, file: str, file_list: Optional[Any] = None):
        """
        确定节点输出是否需要重新计算
        
        Args:
            file (str): 输入文件路径
            file_list (Optional[Any]): 输入文件列表
            
        Returns:
            str: 用于缓存的唯一标识符
        """
        # 基于输入参数生成唯一标识
        import hashlib
        
        # 组合所有输入参数
        inputs = f"{file}_{file_list}"
        return hashlib.md5(inputs.encode()).hexdigest()


# 导出节点类
__all__ = ["BatchFilename"]