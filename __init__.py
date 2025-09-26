"""
ComfyUI 视频批处理插件

这个插件提供两个核心节点：
- BatchFilename: 批量管理视频文件名
- VideoConcat: 合并多个视频文件
"""

try:
    from .nodes.batch_filename import BatchFilename
    from .nodes.video_concat import VideoConcat
except ImportError:
    # 用于测试环境的绝对导入
    from nodes.batch_filename import BatchFilename
    from nodes.video_concat import VideoConcat

# ComfyUI 节点映射
NODE_CLASS_MAPPINGS = {
    "BatchFilename": BatchFilename,
    "VideoConcat": VideoConcat,
}

# 节点显示名称映射
NODE_DISPLAY_NAME_MAPPINGS = {
    "BatchFilename": "Batch Filename Manager",
    "VideoConcat": "Video Concatenation",
}

# 插件信息
WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]