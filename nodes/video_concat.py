"""
VideoConcat 节点实现

这个节点负责合并多个视频文件，提供丰富的配置选项和错误处理机制。
主要功能：
- 接收文件列表并合并为单个视频
- 支持音视频同步处理
- 提供多种编码和质量选项
- 与 ComfyUI-VideoHelperSuite 的 Video Combine 节点输出格式兼容
"""

import os
import tempfile
import logging
from typing import List, Dict, Any, Tuple, Optional
from pathlib import Path
import hashlib
import time

try:
    from .video_processor import FFmpegProcessor, ConcatConfig
except ImportError:
    # 用于测试环境的绝对导入
    from video_processor import FFmpegProcessor, ConcatConfig

logger = logging.getLogger(__name__)


class VideoConcat:
    """
    VideoConcat 节点 - 视频合并处理器
    
    这个节点接收视频文件列表并将它们合并为单个视频文件，
    支持音视频同步、格式转换和视频预览。
    """
    
    def __init__(self):
        """初始化 VideoConcat 节点"""
        self.processor = FFmpegProcessor()
        self.output_dir = os.path.join(os.getcwd(), "output", "video_concat")
        os.makedirs(self.output_dir, exist_ok=True)
    
    @classmethod
    def INPUT_TYPES(cls):
        """
        定义输入类型
        
        Returns:
            dict: 输入参数定义
        """
        return {
            "required": {
                "file_list": ("*", {
                    "tooltip": "要合并的视频文件列表"
                }),
            },
            "optional": {
                "frame_rate": ("FLOAT", {
                    "default": 30.0,
                    "min": 1.0,
                    "max": 120.0,
                    "step": 0.1,
                    "tooltip": "输出视频帧率"
                }),
                "output_format": (["mp4", "avi", "mov", "mkv", "webm"], {
                    "default": "mp4",
                    "tooltip": "输出视频格式"
                }),
                "video_codec": (["libx264", "libx265", "libvpx-vp9", "libaom-av1"], {
                    "default": "libx264", 
                    "tooltip": "视频编码器"
                }),
                "audio_codec": (["aac", "mp3", "opus", "vorbis"], {
                    "default": "aac",
                    "tooltip": "音频编码器"
                }),
                "video_quality": (["low", "medium", "high", "lossless"], {
                    "default": "medium",
                    "tooltip": "视频质量预设"
                }),
                "audio_bitrate": (["64k", "128k", "192k", "256k", "320k"], {
                    "default": "128k",
                    "tooltip": "音频比特率"
                }),
                "output_filename": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "tooltip": "自定义输出文件名（可选）"
                }),
            }
        }
    
    RETURN_TYPES = ("VHS_FILENAMES", "STRING",)
    RETURN_NAMES = ("Filenames", "video_info",)
    FUNCTION = "concat_videos"
    CATEGORY = "video/processing"
    
    DESCRIPTION = "合并多个视频文件为单个视频，支持音视频同步和格式转换"
    
    def validate_inputs(self, file_list: Any) -> List[str]:
        """
        验证输入参数
        
        Args:
            file_list (Any): 输入的文件列表
            
        Returns:
            List[str]: 验证后的文件路径列表
            
        Raises:
            ValueError: 输入验证失败
        """
        if file_list is None:
            raise ValueError("文件列表不能为空")
        
        # 处理不同类型的输入
        if isinstance(file_list, str):
            # 单个文件字符串
            if not file_list.strip():
                raise ValueError("文件路径不能为空字符串")
            validated_list = [file_list.strip()]
        elif isinstance(file_list, (list, tuple)):
            # 文件列表
            if not file_list:
                raise ValueError("文件列表不能为空")
            validated_list = [str(f).strip() for f in file_list if str(f).strip()]
        else:
            # 尝试转换为列表
            try:
                validated_list = list(file_list)
                validated_list = [str(f).strip() for f in validated_list if str(f).strip()]
            except (TypeError, ValueError):
                raise ValueError(f"无法处理的文件列表类型: {type(file_list)}")
        
        if not validated_list:
            raise ValueError("处理后的文件列表为空")
        
        # 检查文件是否存在
        missing_files = []
        for file_path in validated_list:
            if not os.path.exists(file_path):
                missing_files.append(file_path)
        
        if missing_files:
            logger.warning(f"以下文件不存在: {missing_files}")
            # 移除不存在的文件
            validated_list = [f for f in validated_list if os.path.exists(f)]
            
            if not validated_list:
                raise ValueError("所有文件都不存在")
        
        logger.info(f"验证了 {len(validated_list)} 个文件")
        return validated_list
    
    def generate_output_path(self, output_format: str, output_filename: str = "") -> str:
        """
        生成输出文件路径
        
        Args:
            output_format (str): 输出格式
            output_filename (str): 自定义文件名
            
        Returns:
            str: 输出文件路径
        """
        if output_filename and output_filename.strip():
            # 使用自定义文件名
            filename = output_filename.strip()
            if not filename.endswith(f".{output_format}"):
                filename += f".{output_format}"
        else:
            # 生成基于时间戳的文件名
            timestamp = int(time.time())
            filename = f"concatenated_video_{timestamp}.{output_format}"
        
        # 使用临时目录或当前工作目录
        try:
            # 尝试使用 ComfyUI 的输出目录（如果可用）
            output_dir = os.path.join(os.getcwd(), "output", "video_concat")
            os.makedirs(output_dir, exist_ok=True)
        except:
            # 回退到临时目录
            output_dir = tempfile.gettempdir()
        
        output_path = os.path.join(output_dir, filename)
        
        # 如果文件已存在，添加数字后缀
        counter = 1
        base_path, ext = os.path.splitext(output_path)
        while os.path.exists(output_path):
            output_path = f"{base_path}_{counter}{ext}"
            counter += 1
        
        logger.info(f"生成输出路径: {output_path}")
        return output_path
    
    def create_config(self, **kwargs) -> ConcatConfig:
        """
        创建合并配置对象
        
        Args:
            **kwargs: 配置参数
            
        Returns:
            ConcatConfig: 配置对象
        """
        config = ConcatConfig()
        
        # 更新配置参数
        config.frame_rate = kwargs.get('frame_rate', 30.0)
        config.video_codec = kwargs.get('video_codec', 'libx264')
        config.audio_codec = kwargs.get('audio_codec', 'aac')
        config.video_quality = kwargs.get('video_quality', 'medium')
        config.audio_bitrate = kwargs.get('audio_bitrate', '128k')
        config.output_format = kwargs.get('output_format', 'mp4')
        
        return config
    
    def format_video_info(self, result: Dict[str, Any]) -> str:
        """
        格式化视频信息为字符串
        
        Args:
            result (Dict[str, Any]): 合并结果
            
        Returns:
            str: 格式化的视频信息
        """
        if not result.get('success', False):
            return "合并失败"
        
        output_info = result.get('output_info', {})
        compatibility = result.get('compatibility_analysis', {})
        
        info_lines = [
            f"✅ 视频合并完成",
            f"📁 输出路径: {result.get('output_path', 'Unknown')}",
            f"📐 分辨率: {output_info.get('width', 0)}x{output_info.get('height', 0)}",
            f"🎬 帧率: {output_info.get('frame_rate', 0):.2f} fps",
            f"⏱️ 时长: {output_info.get('duration', 0):.2f} 秒",
            f"🎵 音频: {'是' if output_info.get('has_audio', False) else '否'}",
            f"💾 文件大小: {output_info.get('file_size', 0) / (1024*1024):.2f} MB",
            f"🔧 合并方式: {result.get('method', 'unknown')}",
            f"📊 转码: {'是' if result.get('transcoding', False) else '否'}",
        ]
        
        if compatibility.get('reasons'):
            info_lines.append(f"ℹ️ 处理原因: {', '.join(compatibility['reasons'])}")
        
        return '\n'.join(info_lines)
    
    def concat_videos(
        self,
        file_list: Any,
        frame_rate: float = 30.0,
        output_format: str = "mp4",
        video_codec: str = "libx264",
        audio_codec: str = "aac", 
        video_quality: str = "medium",
        audio_bitrate: str = "128k",
        output_filename: str = ""
    ) -> Tuple[Tuple[bool, List[str]], str]:
        """
        合并视频文件
        
        Args:
            file_list (Any): 视频文件列表
            frame_rate (float): 输出帧率
            output_format (str): 输出格式
            video_codec (str): 视频编码器
            audio_codec (str): 音频编码器
            video_quality (str): 视频质量
            audio_bitrate (str): 音频比特率
            output_filename (str): 自定义输出文件名
            
        Returns:
            Tuple[Tuple[bool, List[str]], str]: (VHS_FILENAMES 格式的文件名列表, 视频信息)
        """
        try:
            # 验证输入
            validated_files = self.validate_inputs(file_list)
            logger.info(f"开始合并 {len(validated_files)} 个视频文件")
            
            # 生成输出路径
            output_path = self.generate_output_path(output_format, output_filename)
            
            # 创建配置
            config = self.create_config(
                frame_rate=frame_rate,
                output_format=output_format,
                video_codec=video_codec,
                audio_codec=audio_codec,
                video_quality=video_quality,
                audio_bitrate=audio_bitrate
            )
            
            # 执行合并
            logger.info(f"使用配置合并视频: 帧率={frame_rate}, 编码器={video_codec}")
            result = self.processor.concat_videos(validated_files, output_path, config)
            
            if not result.get('success', False):
                raise RuntimeError("视频合并失败")
            
            # 格式化输出信息
            video_info = self.format_video_info(result)
            
            # 创建 VHS_FILENAMES 格式的输出
            # 第一个元素是布尔值（表示是否保存到输出目录，这里总是 True）
            # 第二个元素是文件路径列表
            vhs_filenames = (True, [output_path])
            
            logger.info("视频合并完成")
            return (vhs_filenames, video_info)
            
        except Exception as e:
            error_msg = f"视频合并失败: {str(e)}"
            logger.error(error_msg)
            
            # 返回错误信息，使用空的 VHS_FILENAMES 格式
            empty_vhs_filenames = (False, [])
            return (empty_vhs_filenames, f"❌ {error_msg}")
    
    @classmethod
    def IS_CHANGED(cls, file_list: Any, **kwargs):
        """
        确定节点输出是否需要重新计算
        
        Args:
            file_list (Any): 输入文件列表
            **kwargs: 其他参数
            
        Returns:
            str: 用于缓存的唯一标识符
        """
        # 基于所有输入参数生成唯一标识
        import hashlib
        
        # 组合所有输入参数
        inputs_str = str(file_list) + str(kwargs)
        
        # 如果文件列表包含文件路径，还要考虑文件的修改时间
        if isinstance(file_list, (list, tuple)):
            for file_path in file_list:
                if isinstance(file_path, str) and os.path.exists(file_path):
                    mtime = os.path.getmtime(file_path)
                    inputs_str += str(mtime)
        
        return hashlib.md5(inputs_str.encode()).hexdigest()


# 导出节点类
__all__ = ["VideoConcat"]