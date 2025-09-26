"""
ComfyUI 视频批处理插件节点模块
"""

try:
    from .batch_filename import BatchFilename
    from .video_concat import VideoConcat
except ImportError:
    # 用于测试环境的绝对导入
    from batch_filename import BatchFilename
    from video_concat import VideoConcat

__all__ = ["BatchFilename", "VideoConcat"]