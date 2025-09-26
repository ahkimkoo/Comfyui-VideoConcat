"""
错误处理和日志系统

这个模块提供统一的错误处理、日志记录和中间件功能：
- 自定义异常类型
- 日志配置和管理
- 错误处理装饰器
- 性能监控中间件
"""

import logging
import functools
import time
import os
import traceback
from typing import Any, Callable, Dict, Optional, Union
from pathlib import Path
import threading


class VideoProcessingError(Exception):
    """视频处理相关的基础异常类"""
    
    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or "GENERIC_ERROR"
        self.details = details or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'error_type': self.__class__.__name__,
            'message': self.message,
            'error_code': self.error_code,
            'details': self.details
        }


class FileNotFoundError(VideoProcessingError):
    """文件未找到异常"""
    
    def __init__(self, file_path: str, message: str = None):
        message = message or f"文件未找到: {file_path}"
        super().__init__(message, "FILE_NOT_FOUND", {"file_path": file_path})


class InvalidFileFormatError(VideoProcessingError):
    """无效文件格式异常"""
    
    def __init__(self, file_path: str, expected_format: str = None, message: str = None):
        message = message or f"无效的文件格式: {file_path}"
        details = {"file_path": file_path}
        if expected_format:
            details["expected_format"] = expected_format
        super().__init__(message, "INVALID_FORMAT", details)


class FFmpegError(VideoProcessingError):
    """FFmpeg 执行错误"""
    
    def __init__(self, command: str, return_code: int, stderr: str, message: str = None):
        message = message or f"FFmpeg 执行失败 (返回码: {return_code})"
        super().__init__(message, "FFMPEG_ERROR", {
            "command": command,
            "return_code": return_code,
            "stderr": stderr
        })


class InsufficientDiskSpaceError(VideoProcessingError):
    """磁盘空间不足异常"""
    
    def __init__(self, required_space: int, available_space: int, path: str):
        message = f"磁盘空间不足。需要: {required_space} bytes, 可用: {available_space} bytes"
        super().__init__(message, "DISK_SPACE_ERROR", {
            "required_space": required_space,
            "available_space": available_space,
            "path": path
        })


class LoggerManager:
    """日志管理器"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self.loggers = {}
        self._setup_logging()
    
    def _setup_logging(self):
        """设置日志配置"""
        # 创建日志目录
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        # 基础日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 详细日志格式（用于文件）
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 配置根日志记录器
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # 文件处理器 - 一般日志
        file_handler = logging.FileHandler(log_dir / "video_concat.log", encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(detailed_formatter)
        
        # 文件处理器 - 错误日志
        error_handler = logging.FileHandler(log_dir / "error.log", encoding='utf-8')
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        
        # 清除现有处理器
        root_logger.handlers.clear()
        
        # 添加处理器
        root_logger.addHandler(console_handler)
        root_logger.addHandler(file_handler)
        root_logger.addHandler(error_handler)
    
    def get_logger(self, name: str) -> logging.Logger:
        """获取指定名称的日志记录器"""
        if name not in self.loggers:
            logger = logging.getLogger(name)
            self.loggers[name] = logger
        return self.loggers[name]


def setup_logging():
    """设置日志系统"""
    LoggerManager()


def error_handler(
    default_return: Any = None,
    log_error: bool = True,
    raise_on_error: bool = True,
    error_message: str = None
):
    """
    错误处理装饰器
    
    Args:
        default_return (Any): 出错时的默认返回值
        log_error (bool): 是否记录错误日志
        raise_on_error (bool): 是否重新抛出异常
        error_message (str): 自定义错误消息
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__module__)
            
            try:
                return func(*args, **kwargs)
            except VideoProcessingError as e:
                # 视频处理相关的已知错误
                if log_error:
                    logger.error(f"视频处理错误在 {func.__name__}: {e.message}", 
                               extra={"error_details": e.details})
                
                if raise_on_error:
                    raise
                else:
                    return default_return
                    
            except Exception as e:
                # 未知错误
                error_msg = error_message or f"在 {func.__name__} 中发生未知错误: {str(e)}"
                
                if log_error:
                    logger.error(error_msg, exc_info=True)
                
                if raise_on_error:
                    # 包装为 VideoProcessingError
                    raise VideoProcessingError(
                        error_msg,
                        "UNKNOWN_ERROR",
                        {"original_error": str(e), "traceback": traceback.format_exc()}
                    )
                else:
                    return default_return
        
        return wrapper
    return decorator


def performance_monitor(log_performance: bool = True):
    """
    性能监控装饰器
    
    Args:
        log_performance (bool): 是否记录性能日志
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__module__)
            
            start_time = time.time()
            
            try:
                result = func(*args, **kwargs)
                
                if log_performance:
                    execution_time = time.time() - start_time
                    logger.info(f"{func.__name__} 执行完成，耗时: {execution_time:.2f}秒")
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(f"{func.__name__} 执行失败，耗时: {execution_time:.2f}秒, 错误: {str(e)}")
                raise
        
        return wrapper
    return decorator


def validate_file_access(file_path: str, check_read: bool = True, check_write: bool = False):
    """
    验证文件访问权限
    
    Args:
        file_path (str): 文件路径
        check_read (bool): 检查读取权限
        check_write (bool): 检查写入权限
        
    Raises:
        FileNotFoundError: 文件不存在
        PermissionError: 权限不足
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)
    
    if check_read and not os.access(file_path, os.R_OK):
        raise PermissionError(f"没有读取权限: {file_path}")
    
    if check_write and not os.access(file_path, os.W_OK):
        raise PermissionError(f"没有写入权限: {file_path}")


def check_disk_space(path: str, required_space: int):
    """
    检查磁盘空间
    
    Args:
        path (str): 路径
        required_space (int): 需要的空间（字节）
        
    Raises:
        InsufficientDiskSpaceError: 磁盘空间不足
    """
    try:
        stat = os.statvfs(path)
        available_space = stat.f_bavail * stat.f_frsize
        
        if available_space < required_space:
            raise InsufficientDiskSpaceError(required_space, available_space, path)
            
    except AttributeError:
        # Windows 系统
        import shutil
        available_space = shutil.disk_usage(path).free
        
        if available_space < required_space:
            raise InsufficientDiskSpaceError(required_space, available_space, path)


class ProgressTracker:
    """进度跟踪器"""
    
    def __init__(self, total_steps: int, description: str = ""):
        self.total_steps = total_steps
        self.current_step = 0
        self.description = description
        self.start_time = time.time()
        self.logger = logging.getLogger(__name__)
    
    def update(self, step_count: int = 1, message: str = ""):
        """更新进度"""
        self.current_step += step_count
        progress = (self.current_step / self.total_steps) * 100
        
        elapsed_time = time.time() - self.start_time
        if self.current_step > 0:
            estimated_total = elapsed_time * self.total_steps / self.current_step
            eta = estimated_total - elapsed_time
        else:
            eta = 0
        
        log_message = f"{self.description} 进度: {progress:.1f}% ({self.current_step}/{self.total_steps})"
        if message:
            log_message += f" - {message}"
        if eta > 0:
            log_message += f" - 预计剩余: {eta:.1f}秒"
        
        self.logger.info(log_message)
    
    def complete(self, message: str = ""):
        """标记完成"""
        total_time = time.time() - self.start_time
        log_message = f"{self.description} 完成，总耗时: {total_time:.2f}秒"
        if message:
            log_message += f" - {message}"
        
        self.logger.info(log_message)


def sanitize_filename(filename: str) -> str:
    """
    清理文件名，移除非法字符
    
    Args:
        filename (str): 原始文件名
        
    Returns:
        str: 清理后的文件名
    """
    import re
    
    # 移除或替换非法字符
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # 移除控制字符
    filename = re.sub(r'[\x00-\x1f\x7f]', '', filename)
    
    # 处理保留名称（Windows）
    reserved_names = ['CON', 'PRN', 'AUX', 'NUL'] + [f'COM{i}' for i in range(1, 10)] + [f'LPT{i}' for i in range(1, 10)]
    if filename.upper() in reserved_names:
        filename = f"_{filename}"
    
    # 限制长度
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        max_name_length = 255 - len(ext)
        filename = name[:max_name_length] + ext
    
    return filename


# 初始化日志系统
setup_logging()

# 导出
__all__ = [
    'VideoProcessingError', 'FileNotFoundError', 'InvalidFileFormatError',
    'FFmpegError', 'InsufficientDiskSpaceError', 'LoggerManager',
    'error_handler', 'performance_monitor', 'validate_file_access',
    'check_disk_space', 'ProgressTracker', 'sanitize_filename'
]