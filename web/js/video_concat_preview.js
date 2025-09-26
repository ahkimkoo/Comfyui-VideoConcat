import { app } from "../../../scripts/app.js";
import { api } from "../../../scripts/api.js";

// 加载 CSS 样式
function loadCSS(href) {
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.type = "text/css";
    link.href = href;
    document.head.appendChild(link);
}

// 加载视频预览样式
try {
    loadCSS("./extensions/Comfyui-VideoConcat/css/video_concat_preview.css");
} catch (e) {
    console.warn("无法加载 VideoConcat 预览样式:", e);
}

// VideoConcat 节点扩展
app.registerExtension({
    name: "Comfyui.VideoConcat.VideoPreview",
    
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "VideoConcat") {
            // 保存原始的 onExecuted 方法
            const onExecuted = nodeType.prototype.onExecuted;
            
            nodeType.prototype.onExecuted = function(message) {
                // 调用原始方法
                if (onExecuted) {
                    onExecuted.apply(this, arguments);
                }
                
                // 处理视频预览
                this.handleVideoPreview(message);
            };
            
            // 添加视频预览处理方法
            nodeType.prototype.handleVideoPreview = function(message) {
                // 处理不同的数据来源
                let file_paths = null;
                
                // 方式1：从 message.Filenames 获取
                if (message && message.Filenames) {
                    const [save_output, paths] = message.Filenames;
                    if (save_output && paths && paths.length > 0) {
                        file_paths = paths;
                    }
                }
                
                // 方式2：从 this.widgets 获取输出值
                if (!file_paths && this.widgets) {
                    const filenamesWidget = this.widgets.find(w => w.name === "Filenames" || w.name === "video_path");
                    if (filenamesWidget && filenamesWidget.value) {
                        if (Array.isArray(filenamesWidget.value) && filenamesWidget.value.length === 2) {
                            const [save_output, paths] = filenamesWidget.value;
                            if (save_output && paths && paths.length > 0) {
                                file_paths = paths;
                            }
                        }
                    }
                }
                
                // 如果找到了文件路径，显示预览
                if (file_paths && file_paths.length > 0) {
                    const latest_video = file_paths[file_paths.length - 1];
                    this.showVideoPreview(latest_video);
                }
            };
            
            // 显示视频预览的方法
            nodeType.prototype.showVideoPreview = function(videoPath) {
                // 保存视频路径
                this.lastVideoPath = videoPath;
                
                // 移除旧的预览
                this.removeVideoPreview();
                
                // 创建视频预览容器
                const previewContainer = document.createElement("div");
                previewContainer.className = "video-concat-preview";
                
                // 创建视频元素
                const video = document.createElement("video");
                video.controls = true;
                video.preload = "metadata";
                video.muted = true; // 默认静音以避免自动播放问题
                
                // 设置视频源
                const videoUrl = api.apiURL(`/view?filename=${encodeURIComponent(videoPath.split('/').pop())}&type=output&subfolder=video_concat`);
                video.src = videoUrl;
                
                // 创建控制按钮容器
                const controlsContainer = document.createElement("div");
                controlsContainer.className = "controls-container";
                
                // 文件名显示
                const fileNameSpan = document.createElement("span");
                fileNameSpan.className = "filename";
                fileNameSpan.textContent = videoPath.split('/').pop();
                
                // 控制按钮容器
                const buttonsContainer = document.createElement("div");
                buttonsContainer.className = "buttons-container";
                
                // 打开视频按钮
                const openButton = document.createElement("button");
                openButton.textContent = "打开";
                openButton.className = "btn-open";
                openButton.onclick = () => {
                    window.open(videoUrl, '_blank');
                };
                
                // 保存按钮
                const saveButton = document.createElement("button");
                saveButton.textContent = "保存";
                saveButton.className = "btn-save";
                saveButton.onclick = () => {
                    const link = document.createElement("a");
                    link.href = videoUrl;
                    link.download = videoPath.split('/').pop();
                    link.click();
                };
                
                // 隐藏预览按钮
                const hideButton = document.createElement("button");
                hideButton.textContent = "隐藏";
                hideButton.className = "btn-hide";
                hideButton.onclick = () => {
                    this.removeVideoPreview();
                };
                
                // 组装控制按钮
                buttonsContainer.appendChild(openButton);
                buttonsContainer.appendChild(saveButton);
                buttonsContainer.appendChild(hideButton);
                
                // 组装控制容器
                controlsContainer.appendChild(fileNameSpan);
                controlsContainer.appendChild(buttonsContainer);
                
                // 组装预览容器
                previewContainer.appendChild(video);
                previewContainer.appendChild(controlsContainer);
                
                // 添加到节点
                this.addDOMWidget("video_preview", "VIDEO_PREVIEW", previewContainer, {
                    serialize: false,
                    hideOnZoom: false
                });
                
                // 保存预览容器引用
                this.videoPreviewContainer = previewContainer;
                
                // 视频加载事件
                video.addEventListener('loadedmetadata', () => {
                    console.log(`视频预览加载完成: ${videoPath}`);
                });
                
                video.addEventListener('error', (e) => {
                    console.error(`视频预览加载失败: ${videoPath}`, e);
                    video.style.display = 'none';
                    
                    // 显示错误信息
                    const errorDiv = document.createElement("div");
                    errorDiv.className = "error-message";
                    errorDiv.textContent = "视频预览加载失败";
                    previewContainer.insertBefore(errorDiv, controlsContainer);
                });
            };
            
            // 移除视频预览的方法
            nodeType.prototype.removeVideoPreview = function() {
                if (this.videoPreviewContainer) {
                    const widget = this.widgets?.find(w => w.name === "video_preview");
                    if (widget) {
                        this.removeWidget(widget);
                    }
                    this.videoPreviewContainer = null;
                }
            };
            
            // 节点创建时的初始化
            const onNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function() {
                if (onNodeCreated) {
                    onNodeCreated.apply(this, arguments);
                }
                
                // 添加右键菜单项
                const originalGetExtraMenuOptions = this.getExtraMenuOptions;
                this.getExtraMenuOptions = function(_, options) {
                    if (originalGetExtraMenuOptions) {
                        originalGetExtraMenuOptions.apply(this, arguments);
                    }
                    
                    if (this.videoPreviewContainer) {
                        options.push({
                            content: "隐藏视频预览",
                            callback: () => {
                                this.removeVideoPreview();
                            }
                        });
                        
                        options.push({
                            content: "刷新视频预览",
                            callback: () => {
                                // 重新显示最后的预览
                                if (this.lastVideoPath) {
                                    this.showVideoPreview(this.lastVideoPath);
                                }
                            }
                        });
                    } else {
                        // 如果没有预览，尝试从输出中获取
                        options.push({
                            content: "显示视频预览",
                            callback: () => {
                                this.tryShowPreviewFromOutput();
                            }
                        });
                    }
                };
                
                // 尝试从输出中显示预览
                this.tryShowPreviewFromOutput = function() {
                    if (this.outputs && this.outputs.length > 0) {
                        // 查找 Filenames 输出
                        const filenamesOutput = this.outputs.find(o => o.name === "Filenames");
                        if (filenamesOutput && filenamesOutput.widget) {
                            const value = filenamesOutput.widget.value;
                            if (value && Array.isArray(value) && value.length === 2) {
                                const [save_output, file_paths] = value;
                                if (save_output && file_paths && file_paths.length > 0) {
                                    const latest_video = file_paths[file_paths.length - 1];
                                    this.showVideoPreview(latest_video);
                                }
                            }
                        }
                    }
                };
            };
        }
    }
});