"""
FFmpeg 视频处理器

这个模块提供底层的视频处理功能，包括：
- 视频文件信息提取
- 视频合并和转码
- 音视频同步处理
- 错误处理和恢复机制
"""

import os
import subprocess
import tempfile
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import shutil

logger = logging.getLogger(__name__)


class VideoInfo:
    """视频信息数据结构"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.width = 0
        self.height = 0
        self.duration = 0.0
        self.frame_rate = 0.0
        self.has_audio = False
        self.audio_sample_rate: Optional[int] = None
        self.video_codec = ""
        self.audio_codec = ""
        self.bitrate = 0
        self.file_size = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'file_path': self.file_path,
            'width': self.width,
            'height': self.height,
            'duration': self.duration,
            'frame_rate': self.frame_rate,
            'has_audio': self.has_audio,
            'audio_sample_rate': self.audio_sample_rate,
            'video_codec': self.video_codec,
            'audio_codec': self.audio_codec,
            'bitrate': self.bitrate,
            'file_size': self.file_size
        }


class ConcatConfig:
    """视频合并配置"""
    
    def __init__(self):
        self.frame_rate = 30.0
        self.video_codec = "libx264"
        self.audio_codec = "aac"
        self.video_quality = "medium"
        self.audio_bitrate = "128k"
        self.pixel_format = "yuv420p"
        self.output_format = "mp4"
        # 质量预设映射
        self.quality_presets = {
            "low": {"crf": "28", "preset": "fast"},
            "medium": {"crf": "23", "preset": "medium"},
            "high": {"crf": "18", "preset": "slow"},
            "lossless": {"crf": "0", "preset": "veryslow"}
        }


class FFmpegProcessor:
    """FFmpeg 视频处理器"""
    
    def __init__(self):
        self.ffmpeg_path = self._find_ffmpeg()
        self.ffprobe_path = self._find_ffprobe()
        
    def _find_ffmpeg(self) -> str:
        """查找 FFmpeg 可执行文件"""
        ffmpeg_path = shutil.which("ffmpeg")
        if not ffmpeg_path:
            raise RuntimeError("FFmpeg 未找到，请确保已安装 FFmpeg 并添加到 PATH")
        return ffmpeg_path
    
    def _find_ffprobe(self) -> str:
        """查找 FFprobe 可执行文件"""
        ffprobe_path = shutil.which("ffprobe")
        if not ffprobe_path:
            raise RuntimeError("FFprobe 未找到，请确保已安装 FFmpeg 并添加到 PATH")
        return ffprobe_path
    
    def get_video_info(self, file_path: str) -> VideoInfo:
        """
        获取视频文件信息
        
        Args:
            file_path (str): 视频文件路径
            
        Returns:
            VideoInfo: 视频信息对象
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"视频文件不存在: {file_path}")
        
        video_info = VideoInfo(file_path)
        
        try:
            # 使用 ffprobe 获取视频信息
            cmd = [
                self.ffprobe_path,
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                file_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            
            # 解析格式信息
            if 'format' in data:
                format_info = data['format']
                video_info.duration = float(format_info.get('duration', 0))
                video_info.bitrate = int(format_info.get('bit_rate', 0))
                video_info.file_size = int(format_info.get('size', 0))
            
            # 解析流信息
            if 'streams' in data:
                for stream in data['streams']:
                    if stream['codec_type'] == 'video':
                        video_info.width = int(stream.get('width', 0))
                        video_info.height = int(stream.get('height', 0))
                        video_info.video_codec = stream.get('codec_name', '')
                        
                        # 计算帧率
                        r_frame_rate = stream.get('r_frame_rate', '0/1')
                        if '/' in r_frame_rate:
                            num, den = map(int, r_frame_rate.split('/'))
                            if den != 0:
                                video_info.frame_rate = num / den
                    
                    elif stream['codec_type'] == 'audio':
                        video_info.has_audio = True
                        video_info.audio_codec = stream.get('codec_name', '')
                        video_info.audio_sample_rate = int(stream.get('sample_rate', 0))
            
            logger.info(f"成功获取视频信息: {file_path}")
            return video_info
            
        except subprocess.CalledProcessError as e:
            logger.error(f"FFprobe 执行失败: {e}")
            raise RuntimeError(f"无法获取视频信息: {file_path}")
        except json.JSONDecodeError as e:
            logger.error(f"解析 FFprobe 输出失败: {e}")
            raise RuntimeError(f"解析视频信息失败: {file_path}")
        except Exception as e:
            logger.error(f"获取视频信息时发生错误: {e}")
            raise
    
    def validate_video_files(self, file_list: List[str]) -> Tuple[List[VideoInfo], List[str]]:
        """
        验证视频文件列表
        
        Args:
            file_list (List[str]): 视频文件路径列表
            
        Returns:
            Tuple[List[VideoInfo], List[str]]: (有效视频信息列表, 错误信息列表)
        """
        valid_videos = []
        errors = []
        
        for file_path in file_list:
            try:
                video_info = self.get_video_info(file_path)
                valid_videos.append(video_info)
            except Exception as e:
                error_msg = f"文件 {file_path}: {str(e)}"
                errors.append(error_msg)
                logger.warning(error_msg)
        
        return valid_videos, errors
    
    def analyze_compatibility(self, video_infos: List[VideoInfo]) -> Dict[str, Any]:
        """
        分析视频兼容性
        
        Args:
            video_infos (List[VideoInfo]): 视频信息列表
            
        Returns:
            Dict[str, Any]: 兼容性分析结果
        """
        if not video_infos:
            return {"compatible": False, "reason": "没有有效的视频文件"}
        
        analysis = {
            "compatible": True,
            "needs_transcoding": False,
            "reasons": [],
            "recommended_settings": {},
            "file_count": len(video_infos)
        }
        
        # 检查分辨率一致性
        resolutions = [(v.width, v.height) for v in video_infos]
        if len(set(resolutions)) > 1:
            analysis["needs_transcoding"] = True
            analysis["reasons"].append("视频分辨率不一致")
            # 使用最常见的分辨率
            from collections import Counter
            most_common_res = Counter(resolutions).most_common(1)[0][0]
            analysis["recommended_settings"]["resolution"] = most_common_res
        
        # 检查帧率一致性
        frame_rates = [v.frame_rate for v in video_infos if v.frame_rate > 0]
        if len(set(frame_rates)) > 1:
            analysis["needs_transcoding"] = True
            analysis["reasons"].append("视频帧率不一致")
            # 使用最常见的帧率
            from collections import Counter
            most_common_fps = Counter(frame_rates).most_common(1)[0][0]
            analysis["recommended_settings"]["frame_rate"] = most_common_fps
        
        # 检查编码格式
        video_codecs = [v.video_codec for v in video_infos if v.video_codec]
        audio_codecs = [v.audio_codec for v in video_infos if v.audio_codec]
        
        if len(set(video_codecs)) > 1:
            analysis["reasons"].append("视频编码格式不一致")
        
        if len(set(audio_codecs)) > 1:
            analysis["reasons"].append("音频编码格式不一致")
        
        # 检查音频轨道
        has_audio_list = [v.has_audio for v in video_infos]
        if not all(has_audio_list) and any(has_audio_list):
            analysis["reasons"].append("部分视频缺少音频轨道")
        
        return analysis
    
    def concat_videos(self, file_list: List[str], output_path: str, config: ConcatConfig) -> Dict[str, Any]:
        """
        合并视频文件
        
        Args:
            file_list (List[str]): 要合并的视频文件列表
            output_path (str): 输出文件路径
            config (ConcatConfig): 合并配置
            
        Returns:
            Dict[str, Any]: 合并结果信息
        """
        if not file_list:
            raise ValueError("文件列表不能为空")
        
        if len(file_list) == 1:
            # 只有一个文件，直接复制
            shutil.copy2(file_list[0], output_path)
            output_info = self.get_video_info(output_path)
            return {
                "success": True,
                "output_path": output_path,
                "output_info": output_info.to_dict(),
                "method": "copy"
            }
        
        # 验证输入文件
        video_infos, errors = self.validate_video_files(file_list)
        if errors:
            logger.warning(f"发现 {len(errors)} 个文件错误: {errors}")
        
        if not video_infos:
            raise RuntimeError("没有有效的视频文件可以合并")
        
        # 分析兼容性
        compatibility = self.analyze_compatibility(video_infos)
        
        try:
            if compatibility["needs_transcoding"]:
                # 需要转码的合并方式
                result = self._concat_with_transcoding(video_infos, output_path, config)
            else:
                # 直接合并（更快，无质量损失）
                result = self._concat_direct(video_infos, output_path)
            
            # 获取输出文件信息
            output_info = self.get_video_info(output_path)
            result.update({
                "success": True,
                "output_path": output_path,
                "output_info": output_info.to_dict(),
                "compatibility_analysis": compatibility
            })
            
            return result
            
        except Exception as e:
            logger.error(f"视频合并失败: {e}")
            # 清理可能的不完整输出文件
            if os.path.exists(output_path):
                try:
                    os.remove(output_path)
                except:
                    pass
            raise
    
    def _concat_direct(self, video_infos: List[VideoInfo], output_path: str) -> Dict[str, Any]:
        """
        直接合并视频（无转码）
        
        Args:
            video_infos (List[VideoInfo]): 视频信息列表
            output_path (str): 输出路径
            
        Returns:
            Dict[str, Any]: 合并结果
        """
        # 创建临时文件列表
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_list_path = f.name
            for video_info in video_infos:
                # 转义文件路径中的特殊字符
                escaped_path = video_info.file_path.replace("'", "\\'")
                f.write(f"file '{escaped_path}'\n")
        
        try:
            # 使用 concat demuxer 进行无损合并
            cmd = [
                self.ffmpeg_path,
                "-f", "concat",
                "-safe", "0",
                "-i", temp_list_path,
                "-c", "copy",  # 复制流，不重新编码
                "-y",  # 覆盖输出文件
                output_path
            ]
            
            logger.info(f"执行直接合并命令: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            return {
                "method": "direct_concat",
                "transcoding": False,
                "ffmpeg_output": result.stderr
            }
            
        finally:
            # 清理临时文件
            try:
                os.unlink(temp_list_path)
            except:
                pass
    
    def _concat_with_transcoding(self, video_infos: List[VideoInfo], output_path: str, config: ConcatConfig) -> Dict[str, Any]:
        """
        转码合并视频
        
        Args:
            video_infos (List[VideoInfo]): 视频信息列表
            output_path (str): 输出路径
            config (ConcatConfig): 合并配置
            
        Returns:
            Dict[str, Any]: 合并结果
        """
        # 先分析兼容性获取推荐设置
        compatibility = self.analyze_compatibility(video_infos)
        
        # 确定目标分辨率（优先使用推荐设置，否则使用最大分辨率）
        if "resolution" in compatibility.get("recommended_settings", {}):
            target_width, target_height = compatibility["recommended_settings"]["resolution"]
        else:
            # 使用最大分辨率作为目标
            target_width = max(v.width for v in video_infos)
            target_height = max(v.height for v in video_infos)
        
        # 确定目标帧率
        if "frame_rate" in compatibility.get("recommended_settings", {}):
            target_fps = compatibility["recommended_settings"]["frame_rate"]
        else:
            target_fps = config.frame_rate
        
        logger.info(f"目标分辨率: {target_width}x{target_height}, 目标帧率: {target_fps}")
        
        # 构建 FFmpeg 命令
        cmd = [self.ffmpeg_path]
        
        # 添加输入文件
        for video_info in video_infos:
            cmd.extend(["-i", video_info.file_path])
        
        # 构建 filter_complex 用于视频和音频处理
        filter_parts = []
        video_inputs = []
        audio_inputs = []
        
        for i, video_info in enumerate(video_infos):
            # 视频处理：缩放到目标分辨率并设置帧率
            video_filter = f"[{i}:v]scale={target_width}:{target_height}:force_original_aspect_ratio=decrease:flags=lanczos,pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={target_fps}[v{i}]"
            filter_parts.append(video_filter)
            video_inputs.append(f"[v{i}]")
            
            # 音频处理
            if video_info.has_audio:
                audio_inputs.append(f"[{i}:a]")
            else:
                # 为无音频的视频生成静音轨道
                duration = video_info.duration
                silent_audio = f"aevalsrc=0:duration={duration}:sample_rate=44100[silent{i}]"
                filter_parts.append(silent_audio)
                audio_inputs.append(f"[silent{i}]")
        
        # 合并所有视频和音频
        video_concat = "".join(video_inputs) + f"concat=n={len(video_infos)}:v=1:a=0[outv]"
        audio_concat = "".join(audio_inputs) + f"concat=n={len(video_infos)}:v=0:a=1[outa]"
        
        filter_parts.extend([video_concat, audio_concat])
        filter_complex = ";".join(filter_parts)
        
        # 添加滤镜和输出参数
        cmd.extend([
            "-filter_complex", filter_complex,
            "-map", "[outv]",
            "-map", "[outa]",
            "-c:v", config.video_codec,
            "-c:a", config.audio_codec,
            "-b:a", config.audio_bitrate,
            "-pix_fmt", config.pixel_format
        ])
        
        # 添加质量设置
        if config.video_codec == "libx264":
            quality_settings = config.quality_presets.get(config.video_quality, config.quality_presets["medium"])
            cmd.extend(["-crf", quality_settings["crf"], "-preset", quality_settings["preset"]])
        
        cmd.extend(["-y", output_path])
        
        logger.info(f"执行转码合并命令: {' '.join(cmd)}")
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            return {
                "method": "transcode_concat",
                "transcoding": True,
                "ffmpeg_output": result.stderr,
                "config_used": config.__dict__,
                "target_resolution": f"{target_width}x{target_height}",
                "target_fps": target_fps
            }
            
        except subprocess.CalledProcessError as e:
            error_msg = f"FFmpeg 执行失败（退出代码 {e.returncode}）"
            if e.stderr:
                error_msg += f"\n错误输出: {e.stderr}"
            if e.stdout:
                error_msg += f"\n标准输出: {e.stdout}"
            logger.error(error_msg)
            raise RuntimeError(error_msg)


# 导出类
__all__ = ["FFmpegProcessor", "VideoInfo", "ConcatConfig"]