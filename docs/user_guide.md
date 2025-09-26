# ComfyUI 视频批处理插件用户指南

## 目录
- [安装](#安装)
- [快速开始](#快速开始)
- [节点详解](#节点详解)
- [工作流示例](#工作流示例)
- [常见问题](#常见问题)
- [故障排除](#故障排除)

## 安装

### 前置要求
- ComfyUI（最新版本）
- Python 3.8+
- FFmpeg 4.0+（用于视频处理）

### 安装步骤

1. **克隆插件到 ComfyUI 目录**
   ```bash
   cd ComfyUI/custom_nodes/
   git clone https://github.com/your-repo/ComfyUI-VideoConcat.git
   ```

2. **安装依赖**
   ```bash
   cd ComfyUI-VideoConcat
   pip install -r requirements.txt
   ```

3. **验证 FFmpeg 安装**
   ```bash
   ffmpeg -version
   ffprobe -version
   ```

4. **重启 ComfyUI**
   重启 ComfyUI 后，插件节点将出现在节点列表中。

## 快速开始

### 基础工作流

1. **添加 BatchFilename 节点**
   - 在 `video/utils` 分类中找到 `Batch Filename Manager`
   - 拖拽到工作区

2. **连接文件选择器**
   - 可以连接 VideoHelperSuite 的 `Select Filename` 节点
   - 或直接输入文件路径

3. **添加 VideoConcat 节点**
   - 在 `video/processing` 分类中找到 `Video Concatenation`
   - 将 BatchFilename 的输出连接到 VideoConcat 的 `file_list` 输入

4. **配置参数**
   - 设置输出格式、编码器、质量等参数
   - 点击执行开始合并

### 简单示例

```
[Select Filename] → [BatchFilename] → [VideoConcat] → [输出视频]
     ↓                    ↓              ↓
[video1.mp4]    → [文件列表]  → [merged.mp4]
[video2.mp4]
[video3.mp4]
```

## 节点详解

### BatchFilename 节点

**功能**: 构建和管理视频文件列表

**输入参数**:
- `file` (必需): 要添加的单个文件路径
- `file_list` (可选): 现有的文件列表

**输出**:
- `file_list`: 更新后的文件列表

**使用场景**:
- 逐步构建多文件列表
- 与 VideoHelperSuite 插件协作
- 文件列表的管理和去重

**特性**:
- 自动处理空列表输入
- 支持重复文件检测
- 与现有插件兼容

### VideoConcat 节点

**功能**: 合并多个视频文件为单个文件

**输入参数**:

**必需参数**:
- `file_list`: 要合并的视频文件列表

**可选参数**:
- `frame_rate` (float, 默认 30.0): 输出视频帧率
- `output_format` (选择, 默认 mp4): 输出格式
  - 选项: mp4, avi, mov, mkv, webm
- `video_codec` (选择, 默认 libx264): 视频编码器
  - 选项: libx264, libx265, libvpx-vp9, libaom-av1
- `audio_codec` (选择, 默认 aac): 音频编码器
  - 选项: aac, mp3, opus, vorbis
- `video_quality` (选择, 默认 medium): 视频质量预设
  - 选项: low, medium, high, lossless
- `audio_bitrate` (选择, 默认 128k): 音频比特率
  - 选项: 64k, 128k, 192k, 256k, 320k
- `output_filename` (字符串, 可选): 自定义输出文件名

**输出**:
- `video_path`: 合并后的视频文件路径
- `video_info`: 视频信息摘要

**特性**:
- 自动处理音视频同步
- 智能格式转换
- 详细的错误处理
- 进度反馈

## 工作流示例

### 示例 1: 基础视频合并

**场景**: 合并3个相同格式的视频文件

```
工作流结构:
[Load Video 1] → [BatchFilename 1]
[Load Video 2] → [BatchFilename 2] → [VideoConcat] → [Save Video]
[Load Video 3] → [BatchFilename 3]
```

**配置**:
- BatchFilename: 依次连接，构建文件列表
- VideoConcat: 使用默认设置（30fps, mp4, libx264）

### 示例 2: 高质量合并

**场景**: 合并多个视频并输出高质量结果

**VideoConcat 配置**:
- video_quality: high
- video_codec: libx265
- audio_bitrate: 256k
- output_format: mkv

### 示例 3: 快速预览合并

**场景**: 快速生成低质量预览

**VideoConcat 配置**:
- video_quality: low
- frame_rate: 15.0
- audio_bitrate: 64k
- output_format: webm

### 示例 4: 混合格式处理

**场景**: 合并不同格式、分辨率的视频

**特点**:
- 插件自动检测格式差异
- 启用转码模式统一格式
- 保持音画同步

**推荐配置**:
- video_codec: libx264（兼容性好）
- video_quality: medium（平衡质量和大小）
- frame_rate: 30.0（标准帧率）

## 高级使用

### 批量处理工作流

对于大量文件的批处理：

1. **使用循环节点**（如果可用）
2. **分批处理**（避免内存问题）
3. **质量验证**（处理后检查输出）

### 性能优化

**提高处理速度**:
- 使用 `direct_concat` 模式（相同格式文件）
- 选择较快的编码预设
- 减少不必要的格式转换

**减少文件大小**:
- 适当降低比特率
- 使用更高效的编码器（如 libx265）
- 选择合适的输出格式

### 与其他插件集成

**VideoHelperSuite 集成**:
```
[VHS Select Filename] → [BatchFilename] → [VideoConcat]
```

**AnimateDiff 集成**:
```
[AnimateDiff] → [VHS Save Video] → [BatchFilename] → [VideoConcat]
```

## 常见问题

### Q: 支持哪些视频格式？
A: 支持所有 FFmpeg 支持的格式，包括：
- 输入: mp4, avi, mov, mkv, webm, flv, wmv, 3gp 等
- 输出: mp4, avi, mov, mkv, webm

### Q: 如何处理音视频不同步？
A: 插件自动处理同步问题：
- 统一时间基准
- 为无音频视频生成静音轨道
- 保持原始音画关系

### Q: 文件顺序重要吗？
A: 是的，合并按照文件列表中的顺序进行。BatchFilename 节点保持添加顺序。

### Q: 可以合并多少个文件？
A: 理论上没有限制，但受系统内存和磁盘空间限制。建议单次合并不超过50个文件。

### Q: 输出文件在哪里？
A: 默认输出到 `ComfyUI/output/video_concat/` 目录，可通过 `output_filename` 参数自定义。

## 故障排除

### 错误: "FFmpeg 未找到"

**原因**: 系统中未安装 FFmpeg 或未添加到 PATH

**解决方案**:
1. 安装 FFmpeg: https://ffmpeg.org/download.html
2. 确保添加到系统 PATH
3. 重启 ComfyUI

### 错误: "文件不存在"

**原因**: 指定的视频文件路径无效

**解决方案**:
1. 检查文件路径是否正确
2. 确保文件存在且可访问
3. 检查文件权限

### 错误: "合并失败"

**可能原因**:
- 磁盘空间不足
- 文件损坏
- 格式不兼容
- 权限问题

**解决方案**:
1. 检查磁盘空间
2. 验证输入文件完整性
3. 尝试不同的编码设置
4. 检查输出目录权限

### 性能问题

**合并速度慢**:
- 使用更快的编码预设
- 减少输出质量要求
- 确保输入文件在本地存储

**内存使用过多**:
- 减少同时处理的文件数量
- 分批处理大量文件
- 降低处理质量设置

### 质量问题

**输出质量差**:
- 提高 video_quality 设置
- 增加音频比特率
- 使用无损编码（文件会很大）

**文件过大**:
- 降低质量设置
- 使用更高效的编码器
- 调整比特率设置

## 技术支持

如果遇到问题：

1. **检查日志**: 查看 `logs/video_concat.log` 文件
2. **验证环境**: 确保 FFmpeg 正常工作
3. **查看示例**: 参考 `examples/` 目录中的示例代码
4. **报告 Bug**: 在项目 GitHub 页面提交 issue

## 版本更新

定期检查插件更新：
```bash
cd ComfyUI/custom_nodes/ComfyUI-VideoConcat
git pull origin main
pip install -r requirements.txt --upgrade
```

---

*更多详细信息请参考项目文档或联系技术支持。*