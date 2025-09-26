# VideoConcat 节点视频预览功能

## 🎯 功能概述

VideoConcat 节点现在具备了完整的视频预览功能，模仿 VideoHelperSuite 的 Video Combine 节点界面，提供了丰富的视频预览和控制功能。

## ✨ 功能特性

### 🖥️ 视频预览界面
- **自动预览**：视频合并完成后自动显示预览
- **内嵌播放器**：支持标准的视频控制（播放、暂停、进度条、音量）
- **响应式设计**：适应不同的节点大小和屏幕尺寸
- **美观界面**：现代化的暗色主题设计

### 🎮 控制功能
- **打开视频**：在新标签页中打开视频文件
- **保存视频**：直接下载视频文件到本地
- **隐藏预览**：隐藏当前的视频预览
- **刷新预览**：重新加载视频预览

### 🔧 技术特性
- **VHS 兼容**：输出格式完全兼容 VideoHelperSuite
- **错误处理**：优雅处理视频加载失败
- **性能优化**：预加载元数据，减少带宽使用
- **无障碍支持**：支持键盘导航和屏幕阅读器

## 📁 文件结构

```
/Users/cherokee/Project/Comfyui-VideoConcat/
├── web/
│   ├── js/
│   │   └── video_concat_preview.js    # 视频预览 JavaScript 逻辑
│   └── css/
│       └── video_concat_preview.css   # 视频预览样式文件
├── nodes/
│   └── video_concat.py               # 后端节点实现（已更新）
└── __init__.py                       # 插件初始化（定义 WEB_DIRECTORY）
```

## 🎨 界面设计

### 预览容器结构
```
┌─────────────────────────────────┐
│        Video Player             │
│     (with controls)             │
├─────────────────────────────────┤
│ filename.mp4      [打开][保存][隐藏] │
└─────────────────────────────────┘
```

### 样式特点
- **现代化设计**：圆角边框、渐变背景、阴影效果
- **悬停效果**：按钮和容器的交互反馈
- **颜色编码**：不同功能按钮使用不同颜色（蓝色-打开，绿色-保存，红色-隐藏）
- **响应式布局**：在小屏幕上自动调整布局

## ⚙️ 技术实现

### 前端架构
```javascript
// 主要组件
├── 节点扩展注册
├── 预览数据处理
├── 视频预览显示
├── 控制按钮功能
├── 错误处理
└── 右键菜单集成
```

### 后端支持
```python
# VideoConcat 节点更新
├── VHS_FILENAMES 输出格式
├── 输出目录管理
├── 文件路径标准化
└── 错误处理机制
```

## 🚀 使用方法

### 基本使用
1. 在 ComfyUI 中添加 VideoConcat 节点
2. 连接输入（文件列表或 BatchFilename 输出）
3. 配置合并参数（帧率、编码器等）
4. 执行工作流
5. 查看自动显示的视频预览

### 预览控制
- **自动显示**：合并完成后自动显示
- **手动控制**：右键节点选择"显示/隐藏视频预览"
- **刷新预览**：右键选择"刷新视频预览"

## 🔗 兼容性

### VideoHelperSuite 兼容
- ✅ **输出格式**：VHS_FILENAMES 格式
- ✅ **文件结构**：标准输出目录结构
- ✅ **接口规范**：完全兼容的节点接口

### ComfyUI 集成
- ✅ **节点系统**：标准的 ComfyUI 节点
- ✅ **Web 扩展**：使用 ComfyUI 的前端扩展机制
- ✅ **输出管理**：集成到 ComfyUI 的输出系统

## 📋 配置选项

### 输出设置
```python
# 合并参数
frame_rate: float = 30.0        # 输出帧率
output_format: str = "mp4"      # 输出格式
video_codec: str = "libx264"    # 视频编码器
audio_codec: str = "aac"        # 音频编码器
video_quality: str = "medium"   # 视频质量
audio_bitrate: str = "128k"     # 音频比特率
output_filename: str = ""       # 自定义文件名
```

### 预览设置
```javascript
// 预览配置
maxWidth: 300px          // 最大预览宽度
autoplay: false          // 不自动播放
muted: true             // 默认静音
preload: "metadata"     // 预加载模式
controls: true          // 显示控制条
```

## 🛠️ 开发扩展

### 添加新功能
```javascript
// 在 video_concat_preview.js 中扩展
nodeType.prototype.customFunction = function() {
    // 自定义功能实现
};
```

### 样式定制
```css
/* 在 video_concat_preview.css 中修改 */
.video-concat-preview {
    /* 自定义样式 */
}
```

## 🔧 故障排除

### 常见问题

1. **预览不显示**
   - 检查输出文件是否存在
   - 确认文件路径正确
   - 查看浏览器开发者工具的错误信息

2. **视频无法播放**
   - 确认视频格式支持
   - 检查文件是否完整
   - 尝试刷新预览

3. **样式问题**
   - 清除浏览器缓存
   - 检查 CSS 文件是否正确加载
   - 确认文件路径正确

### 调试方法
```javascript
// 在浏览器控制台中调试
console.log("VideoConcat 节点实例:", node);
console.log("输出文件路径:", filePaths);
console.log("预览容器:", node.videoPreviewContainer);
```

## 🎉 总结

VideoConcat 节点现在提供了完整的视频预览功能，包括：

- 🎬 **实时预览**：视频合并完成即可预览
- 🎨 **美观界面**：现代化的用户界面设计
- 🔧 **丰富功能**：完整的播放控制和文件操作
- 🔗 **完美兼容**：与 VideoHelperSuite 完全兼容
- ⚡ **高性能**：优化的加载和渲染性能

这个实现使得 VideoConcat 节点在功能和用户体验上都达到了专业级别，为 ComfyUI 用户提供了强大而便捷的视频处理工具。